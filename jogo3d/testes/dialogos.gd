extends Node
## Nenhum diálogo corta o outro, e dá tempo de ler. godot --headless --path . --fixed-fps 60 res://testes/dialogos.tscn
var mundo: Mundo
var falhas := 0
var t := 0.0
var ouvidas := []                    # [texto, começou, durou]

func ok(c: bool, s: String) -> void:
	print(("ok    " if c else "FALHA ") + s)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func dedo(i: int, p: Vector2, desce: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = p
	e.pressed = desce
	get_viewport().push_input(e, true)

func _process(d: float) -> void:
	t += d
	if mundo == null:
		return
	var x: String = mundo.ui._legenda.text
	if ouvidas.is_empty() or ouvidas[-1][0] != x:
		ouvidas.append([x, t, 0.0])
	ouvidas[-1][2] = t - ouvidas[-1][1]

func durou(x: String) -> float:
	for o in ouvidas:
		if o[0] == x:
			return o[2]
	return -1.0

func ordem(x: String) -> int:
	for i in ouvidas.size():
		if ouvidas[i][0] == x:
			return i
	return -1

func _ready() -> void:
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await espera(0.5)
	for x in mundo.get_children():
		if x is Abertura:
			x.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	mundo.noite1.set_process(false)
	mundo.cenas.cancelar()
	mundo.ui.em_cena(false)
	await espera(0.5)
	mundo.cenas.roteiro.cenas["t1"] = {"id": "t1", "quem": "", "de": 0, "ate": 9999, "se": "", "sempre": true, "passos": [
		{"t": "fala", "quem": "", "texto": "Primeira frase da cena de teste."}, {"t": "fala", "quem": "", "texto": "Segunda frase da cena de teste."}]}
	var u: Interface = mundo.ui
	var a := "Uma conversa no corredor, primeira parte."
	var b := "Uma conversa no corredor, segunda parte."
	u.falar([{"quem": "Lívia", "texto": a}, {"quem": "Mauro", "texto": b}])
	await espera(0.6)
	u.falar([{"quem": "", "texto": "Um pensamento velho."}])
	u.falar([{"quem": "", "texto": "Um pensamento novo."}])
	mundo.cenas.rodar("t1")                          # chega no meio da conversa dos outros
	ok(mundo.cenas.ocupada() and mundo.cenas.ativa == "", "a cena espera a vez")
	u.falar([{"quem": "Agnes", "texto": "Isto chegou tarde."}])
	while mundo.cenas.ocupada():
		await get_tree().process_frame
	ok(durou(a) >= u.tempo_de(a) and durou(b) >= u.tempo_de(b), "a conversa do corredor foi até o fim (%.1f s, %.1f s)" % [durou(a), durou(b)])
	ok(ordem(b) >= 0 and ordem(b) < ordem("Primeira frase da cena de teste."), "e só depois a cena começou")
	ok(durou("Primeira frase da cena de teste.") >= 2.4, "cada frase da cena fica o bastante")
	ok(ordem("Isto chegou tarde.") < 0 and ordem("Um pensamento velho.") < 0 and ordem("Um pensamento novo.") < 0, "nada solto entrou no meio")
	# o dedo que anda não pula; o toque curto pula
	mundo.cenas.roteiro.cenas["t1"]["passos"][0]["texto"] = "Frase com o dedo andando na tela."
	mundo.cenas.roteiro.cenas["t1"]["passos"][1]["texto"] = "Frase com um toque curto."
	mundo.cenas.rodar("t1")
	await espera(0.7)
	dedo(0, Vector2(200, 500), true)
	await espera(0.8)
	dedo(0, Vector2(260, 420), false)
	while u._legenda.text != "Frase com um toque curto.":
		await get_tree().process_frame
	ok(durou("Frase com o dedo andando na tela.") >= u.tempo_de("Frase com o dedo andando na tela.") - 0.1, "andar não pula a fala")
	dedo(0, Vector2(700, 300), true)
	dedo(0, Vector2(700, 300), false)
	await espera(0.2)
	ok(mundo.cenas.ocupada(), "o toque no susto da troca não pula")
	await espera(0.5)
	dedo(0, Vector2(700, 300), true)
	await espera(0.1)
	dedo(0, Vector2(700, 300), false)
	await espera(0.3)
	ok(not mundo.cenas.ocupada(), "o toque curto adianta")
	# com um texto na tela, nada mais se oferece; E (ou um toque) passa a frase, e tudo volta
	while not mundo.atento():
		await get_tree().process_frame
	mundo.jogador.livre = true
	Estado.minuto = 1100
	mundo.situar_tudo()
	mundo.jogador.position = Vector3(-7.0, 0.02, 1.6)
	mundo.jogador.virar_para(PI / 2 + 0.55, -0.45)
	await espera(0.3)
	ok(not mundo.ui.pontos.is_empty() or mundo.foco_id != "", "há coisas para tocar na sala")
	mundo.usar("radio")
	await espera(0.1)
	var na_tela: String = u._legenda.text
	ok(na_tela != "" and mundo.foco_id == "" and u.pontos.is_empty(), "com texto na tela, as opções somem")
	mundo.usar("sofa")
	ok(not Estado.tem("p-chave"), "e não dá para usar outra coisa")
	var fila := u._fila.size()
	await espera(0.3)
	mundo.jogador.usar.emit()
	await espera(0.2)
	ok(u._legenda.text != na_tela and u._fila.size() == fila - 1, "E passa a frase na hora")
	while not mundo.atento():
		mundo.jogador.usar.emit()
		await espera(0.1)
	await espera(0.1)
	ok(not mundo.ui.pontos.is_empty() or mundo.foco_id != "", "acabou o texto, as opções voltam")
	mundo.usar("sofa")
	ok(Estado.tem("p-chave"), "e dá para usar de novo")
	print("DIÁLOGOS: %s" % ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
