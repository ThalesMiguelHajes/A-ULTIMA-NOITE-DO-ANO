extends Node
## Quem já viu passa adiante: E, clique e toque devolvem o controle na hora, sem pegar outra coisa junto.
## godot --headless --path . --fixed-fps 60 res://testes/passar.tscn
const LIMITE := 0.5
var mundo: Mundo
var falhas := 0
var t := 0.0
var usos := 0

func ok(c: bool, s: String) -> void:
	print(("ok    " if c else "FALHA ") + s)
	falhas += 0 if c else 1

func _process(d: float) -> void:
	t += d

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func quadros(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func manda(e: InputEvent) -> void:
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func tecla(desce: bool, k := KEY_E, eco := false) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = desce
	e.echo = eco
	manda(e)

func dedo(desce: bool, p := Vector2(760, 300)) -> void:
	var e := InputEventScreenTouch.new()
	e.position = get_viewport().get_screen_transform() * p
	e.pressed = desce
	manda(e)

func clique(desce: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = get_viewport().get_screen_transform() * Vector2(640, 360)
	e.pressed = desce
	manda(e)

func aperta(modo: String) -> void:
	match modo:
		"E":
			tecla(true)
			await quadros(3)
			tecla(true, KEY_E, true)                 # a repetição do teclado não conta
			await quadros(3)
			tecla(false)
		"toque":
			dedo(true)
			await quadros(4)
			dedo(false)
		"clique":
			clique(true)
			await quadros(4)
			clique(false)

func solto() -> bool:
	return mundo.jogador.livre and mundo.atento() and mundo.ui.foto_aberta == null

## Aperta uma vez e mede quanto demora para poder andar e escolher de novo.
func mede(modo: String, nome: String) -> void:
	var de := t
	var n := usos
	aperta(modo)
	while not solto() and t - de < 12.0:
		await get_tree().process_frame
	var foi := t - de
	ok(foi < LIMITE, "%s, %s: controle de volta em %.2f s" % [nome, modo, foi])
	await espera(0.45)
	ok(usos == n and solto(), "%s, %s: o mesmo aperto não pegou mais nada" % [nome, modo])
	ok(absf(mundo.jogador.camera.fov - mundo.jogador.campo_normal()) < 0.1, "%s, %s: a vista voltou ao normal" % [nome, modo])

func de_frente(id: String, p: Vector3) -> void:
	mundo.jogador.position = p
	mundo.jogador.velocity = Vector3.ZERO
	await espera(0.1)
	var d := mundo.ponto_de(id) - mundo.jogador.camera.global_position
	mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
	await espera(0.1)

func hora(m: float, noite: int) -> void:
	Estado.noites = noite
	Estado.minuto = m
	mundo.situar_tudo()

func acabar() -> void:
	print("PASSAR: %s" % ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)

func _ready() -> void:
	Estado.salvar_ligado = false
	var com_tela := DisplayServer.get_name() != "headless"      # com tela dá para testar o clique com o mouse preso
	if com_tela:
		RenderingServer.render_loop_enabled = false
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
	Estado.correndo = false
	for id: String in mundo.itens:                   # conta tudo o que for usado
		var orig: Callable = mundo.itens[id]["usar"]
		mundo.itens[id]["usar"] = func():
			usos += 1
			orig.call()
	var j := mundo.jogador
	var u := mundo.ui
	hora(1150, 1)
	await espera(0.3)
	var onde := {"relogio": Vector3(0.4, 0.02, -1.9), "romano": Vector3(8.7, 0.02, -2.6), "medidor": Vector3.ZERO}
	var med := mundo.ponto_de("medidor")
	for i in 16:                                     # um ponto de onde o medidor fica em foco
		onde["medidor"] = Vector3(med.x + cos(i * TAU / 16) * 1.1, 0.02, med.z + sin(i * TAU / 16) * 1.1)
		await de_frente("medidor", onde["medidor"])
		if Comodos.de(onde["medidor"]) == "maquinas" and mundo.foco_id == "medidor":
			break
	for id: String in onde:
		for modo: String in ["E", "toque", "clique"]:
			for quando: float in [0.25, 1.3]:            # no meio da ida e já de perto
				j.no_pc = modo != "toque"
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if modo == "clique" else Input.MOUSE_MODE_VISIBLE
				if modo == "clique" and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
					continue                             # sem tela não há mouse preso
				await de_frente(id, onde[id])
				ok(mundo.foco_id == id, "%s em foco (%s)" % [id, mundo.foco_id])
				mundo.usar(id)
				await espera(quando)
				ok(not j.livre and j.de_perto() and u.falando(), "%s de perto" % id)
				await mede(modo, "%s aos %.2f s" % [id, quando])
	# sem apertar nada, o controle volta sozinho e o texto continua
	j.no_pc = true
	await de_frente("romano", onde["romano"])
	mundo.usar("romano")
	var de := t
	while not j.livre:
		await get_tree().process_frame
	ok(t - de < 2.6 and u.falando(), "sem apertar, volta em %.1f s e o texto fica" % (t - de))
	await mede("E", "só o texto")
	# sair andando também larga
	mundo.usar("romano")
	await espera(0.4)
	tecla(true, KEY_W)
	await quadros(2)
	ok(j.livre and u.falando(), "sair andando solta a câmera e deixa o texto")
	tecla(false, KEY_W)
	await mede("E", "o texto que ficou")
	# abrir o celular no meio não devolve o andar por engano
	mundo.usar("romano")
	await espera(0.4)
	mundo.celular.abrir()
	await espera(2.6)
	ok(not j.livre and mundo.celular.aberto(), "com o celular aberto, a câmera não solta o andar")
	mundo.celular.fechar()
	await espera(0.4)
	if u.falando():
		await mede("E", "depois do celular")

	# a polaroide
	mundo.comodos.foto = ImageTexture.create_from_image(Image.create(72, 66, false, Image.FORMAT_RGB8))
	mundo.comodos._polaroide.visible = true
	for modo: String in ["E", "toque", "clique"]:
		j.no_pc = modo != "toque"
		await de_frente("fotografia", Vector3(-8.2, 0.02, -2.3))
		mundo.usar("fotografia")
		await espera(0.4)
		ok(u.foto_aberta != null and not j.livre, "a foto está na mão")
		if modo == "clique" and com_tela:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			await mede(modo, "polaroide")
		elif modo == "clique":                       # sem tela o mouse não prende: o primeiro clique só fecha a foto
			await aperta(modo)
			await quadros(2)
			ok(u.foto_aberta == null and j.livre, "clique fecha a foto")
			while not mundo.atento():
				u.adiantar()
				await get_tree().process_frame
		else:
			await mede(modo, "polaroide")

	# conversa de várias frases: um aperto por frase
	j.no_pc = true
	await de_frente("caixa_som", Vector3(-6.3, 0.02, -8.2))
	mundo.usar("caixa_som")
	var frases := u._fila.size()
	var n := usos
	de = t
	for i in frases - 1:
		await espera(0.25)
		var antes := u._legenda.text
		await aperta("E")
		await espera(0.05)
		ok(u._legenda.text != antes and u.falando(), "frase %d passou" % (i + 1))
	await espera(0.25)
	await mede("E", "a última de %d frases (%.1f s ao todo)" % [frases, t - de])
	ok(usos == n, "e a gravação não começou de novo")

	# E segurado: em sequência, com tempo de bater o olho, e sem usar nada no fim
	mundo.usar("caixa_som")
	n = usos
	tecla(true)
	var trocas := []
	var ultima := u._legenda.text
	de = t
	while u.falando() and t - de < 30.0:
		await get_tree().process_frame
		if u._legenda.text != ultima:
			trocas.append(t - de)
			ultima = u._legenda.text
			de = t
	ok(trocas.size() == frases and trocas.min() > 0.7 and trocas.max() < 3.2, "segurando E, as frases passam sozinhas: %s" % [trocas.map(func(x): return snappedf(x, 0.1))])
	await espera(0.6)
	ok(usos == n, "e o E ainda apertado não usa nada")
	tecla(false)

	# móvel aberto fecha junto com o texto
	hora(1150, 0)
	await de_frente("geladeira", Vector3(4.86, 0.02, -8.6))
	mundo.usar("geladeira")
	await espera(0.6)
	ok(mundo.comodos._peca("cozinha", "interior").visible, "geladeira aberta")
	await mede("E", "geladeira")
	await espera(0.9)
	ok(not mundo.comodos._peca("cozinha", "interior").visible, "ela fecha logo, e dá para abrir de novo")

	if com_tela:                                     # a foto da cena espera o desenho, que aqui está desligado
		acabar()
		return
	# nas cenas: E passa a frase, segurado não; não escolhe nem engole a foto
	mundo.cenas.roteiro.cenas["p1"] = {"id": "p1", "quem": "", "de": 0, "ate": 9999, "se": "", "sempre": true, "passos": [
		{"t": "fala", "quem": "", "texto": "Primeira frase desta cena, de bom tamanho para ler."},
		{"t": "fala", "quem": "", "texto": "Segunda frase desta cena, também de bom tamanho."},
		{"t": "faz", "nome": "foto", "args": []},
		{"t": "fala", "quem": "", "texto": "Depois da foto."},
		{"t": "escolha", "seg": 0.0, "opcoes": [{"texto": "Uma", "se": "", "uma": false, "calado": false, "passos": []}, {"texto": "Outra", "se": "", "uma": false, "calado": false, "passos": []}]}]}
	mundo.cenas.rodar("p1")
	await espera(0.7)
	tecla(true)
	await quadros(3)
	ok(u._legenda.text.begins_with("Segunda"), "na cena, E passa a frase")
	for i in 90:
		tecla(true, KEY_E, true)
		await get_tree().process_frame
	ok(u._legenda.text.begins_with("Segunda"), "segurado, não: a próxima espera outro aperto")
	tecla(false)
	await aperta("E")
	de = t
	while u.foto_aberta == null and t - de < 6.0:
		await get_tree().process_frame
	ok(u.foto_aberta != null, "a foto aparece na cena")
	await espera(0.4)
	de = t
	aperta("E")
	while u._legenda.text != "Depois da foto." and t - de < 5.0:
		await get_tree().process_frame
	ok(t - de < LIMITE and u.foto_aberta == null, "E fecha a foto da cena em %.2f s" % (t - de))
	await espera(0.3)
	ok(u._legenda.text == "Depois da foto." and not j.livre, "e não come a frase seguinte")
	await espera(0.4)
	await aperta("E")
	await espera(0.1)
	ok(mundo.cenas._opcoes.size() == 2, "chegou a escolha")
	await aperta("E")
	await espera(0.3)
	ok(mundo.cenas._opcoes.size() == 2 and mundo.cenas._escolhida < 0, "E não escolhe por ninguém")
	tecla(true, KEY_1)
	await espera(0.2)
	tecla(false, KEY_1)
	ok(not mundo.cenas.ocupada() and j.livre, "a cena acaba e devolve o controle")
	acabar()
