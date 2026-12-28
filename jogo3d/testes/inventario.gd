extends Node
## O bolso com o dedo e com o teclado: abrir, pegar, girar, achar o detalhe, usar, recomeçar a noite, salvar e continuar.
## godot --headless --path . --fixed-fps 60 res://testes/inventario.tscn

var mundo: Mundo
var inv: Inventario
var falhas := 0


func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1


func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout


func manda(ev: InputEvent) -> void:
	Input.parse_input_event(ev)
	Input.flush_buffered_events()
	await get_tree().process_frame


func dedo(p: Vector2, desce: bool, i := 0) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = get_viewport().get_screen_transform() * p
	e.pressed = desce
	await manda(e)


func toca(p: Vector2) -> void:
	await dedo(p, true)
	await dedo(p, false)
	await espera(0.3)


func arrasta(de: Vector2, ate: Vector2, i := 0) -> void:
	for k in 12:
		var e := InputEventScreenDrag.new()
		e.index = i
		e.position = get_viewport().get_screen_transform() * de.lerp(ate, (k + 1) / 12.0)
		e.relative = (ate - de) / 12.0
		await manda(e)


func tecla(k: Key) -> void:
	for desce in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = desce
		await manda(e)
	await espera(0.3)


func calado() -> void:
	while not mundo.atento():
		if mundo.ui.foto_aberta:
			mundo.ui.foto_aberta.pressed.emit()
		mundo.jogador.usar.emit()
		await espera(0.1)
	await espera(0.2)


func hora(m: float) -> void:
	Estado.minuto = m
	mundo.situar_tudo()


func usa(id: String) -> void:
	await calado()
	mundo.usar(id)
	await espera(0.3)


## Roda uma cena e escolhe, em cada pergunta, a opção com um destes trechos; senão, a última.
func conversa(id: String, quer: Array) -> Array:
	await calado()
	var ditas := []
	var ouve := func(_q: String, t: String, _p: bool) -> void: ditas.append(t)
	mundo.cenas.falou.connect(ouve)
	mundo.cenas.rodar(id)
	var t := 0.0
	while mundo.cenas.ocupada() and t < 90.0:
		await espera(0.1)
		t += 0.1
		var c := mundo.cenas
		if c._opcoes.is_empty() or c._escolhida >= 0:
			continue
		var qual := c._opcoes.size() - 1
		for i in c._opcoes.size():
			ditas.append("? " + c._opcoes[i]["texto"])
			if quer.any(func(q): return q in c._opcoes[i]["texto"]):
				qual = i
		var p: Vector2 = c._opcoes[qual]["ret"].get_center()
		await dedo(p, true)
		await dedo(p, false)
	mundo.cenas.falou.disconnect(ouve)
	ok(t < 90.0, "%s termina" % id)
	return ditas


func tem_fala(l: Array, trecho: String) -> bool:
	return l.any(func(t): return trecho in t)


func _ready() -> void:
	Estado.salvar_ligado = false
	Input.use_accumulated_input = false
	get_tree().create_timer(400).timeout.connect(func():
		print("FALHA tempo esgotado")
		get_tree().quit(1))
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	inv = mundo.inventario
	await espera(0.5)
	ok(not inv._botao.visible, "na viagem não há botão do bolso")
	inv.abrir()
	ok(not inv.aberto(), "nem dá para abrir")
	for x in mundo.get_children():
		if x is Abertura:
			x.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	Estado.nome = "Téo"
	_catalogo()
	await _abrir_e_fechar()
	await _pegar()
	await _girar()
	await _usar()
	await _guardar_e_recomecar()
	print("INVENTÁRIO: %s" % ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)


func _catalogo() -> void:
	var antes := falhas
	for id: String in Inventario.itens():
		var d := Inventario.dado(id)
		ok(d["nome"].length() <= 24, "%s: o nome cabe" % id)
		ok(d["textos"][-1][0] == "", "%s: sempre há um texto que vale" % id)
		for t in d["textos"]:
			ok(t[1].length() <= 125, "%s: texto curto (%d letras)" % [id, t[1].length()])
		if d.has("detalhe"):
			ok(d["detalhe"]["texto"].length() <= 105, "%s: detalhe curto" % id)
			ok(not d["detalhe"].has("pista") or Estado.dados["pistas"].has(d["detalhe"]["pista"]), "%s: a pista existe" % id)
			var virado := Inventario._giro_inicial(id) * Inventario._v(d["detalhe"]["lado"])
			ok(virado.z < 0.5, "%s: o detalhe começa escondido (%.2f)" % [id, virado.z])
		var no := inv.modelo(id)
		var c := Inventario._caixa(no, Transform3D.IDENTITY)
		ok(absf(c.get_longest_axis_size() - 1.0) < 0.12 and c.get_center().length() < 0.12, "%s: inteiro e no centro (%s)" % [id, c])
		no.free()
	ok(antes == falhas, "catálogo inteiro (%d objetos)" % Inventario.itens().size())


func _abrir_e_fechar() -> void:
	await calado()
	ok(Inventario.no_bolso().is_empty(), "a noite começa de bolso vazio")
	ok(inv._botao.visible and inv._botao.size.x >= 72 and inv._botao.size.y >= 72, "botão grande na tela")
	ok(not inv._botao.get_global_rect().intersects(mundo.celular._botao.get_global_rect()), "sem encostar no do celular")
	await toca(inv._botao.get_global_rect().get_center())
	ok(inv.aberto() and not mundo.celular.aberto(), "o dedo abre o bolso, e só ele")
	ok(not mundo.jogador.livre and not mundo.celular._botao.visible, "abriu: você para e o celular sai da frente")
	var m := Estado.minuto
	await espera(0.6)
	ok(Estado.minuto > m, "a noite continua, como no celular")
	await tecla(KEY_TAB)
	ok(not inv.aberto() and not mundo.celular.aberto(), "TAB fecha e não abre o celular junto")
	ok(mundo.jogador.livre and mundo.celular._botao.visible and inv._botao.visible, "fechou: tudo volta")
	await tecla(KEY_I)
	ok(inv.aberto(), "I abre")
	await tecla(KEY_I)
	ok(not inv.aberto(), "I fecha")
	await tecla(KEY_I)
	await tecla(KEY_ESCAPE)
	ok(not inv.aberto() and not get_tree().paused, "Esc fecha, sem pausar")
	await tecla(KEY_I)
	get_tree().root.propagate_notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await espera(0.4)
	ok(not inv.aberto() and not get_tree().paused, "o voltar do Android fecha, sem pausar")
	await tecla(KEY_I)
	await toca(inv._painel.position + inv._fechar_r.get_center())
	ok(not inv.aberto(), "o X fecha")
	mundo.celular.abrir()
	await espera(0.5)
	await tecla(KEY_I)
	ok(not inv.aberto(), "com o celular na mão, I não abre")
	mundo.celular.fechar()
	await espera(0.5)
	mundo.pensa("Uma frase na tela.")
	await espera(0.3)
	await tecla(KEY_I)
	ok(not inv.aberto(), "com texto na tela, I não abre")
	await toca(inv._botao.get_global_rect().get_center())
	ok(not inv.aberto(), "nem o botão")
	await calado()
	var campo := LineEdit.new()
	add_child(campo)
	campo.grab_focus()
	await tecla(KEY_I)
	ok(not inv.aberto(), "escrevendo, o I é só uma letra")
	campo.free()
	await tecla(KEY_I)
	mundo.ui.falar([{"quem": "Kaio", "texto": "Alguém viu a minha prensa?"}])
	await espera(6.0)
	ok(mundo.ui.falando() and mundo.ui._legenda.text == "", "com o bolso aberto, a frase espera")
	inv.fechar()
	await espera(0.3)
	ok(mundo.ui._legenda.text == "Alguém viu a minha prensa?", "fechou, dá para ler")
	await calado()
	await tecla(KEY_I)
	mundo.cenas.rodar("kim-papo")
	await espera(0.5)
	ok(not inv.aberto() and mundo.cenas.ativa == "kim-papo", "uma cena fecha o bolso")
	await tecla(KEY_I)
	ok(not inv.aberto() and not inv._botao.visible, "e em cena ele não abre")
	mundo.cenas.cancelar()
	Estado.correndo = true
	mundo.jogador.livre = true
	await calado()


func _pegar() -> void:
	mundo.pegar("isqueiro")
	await espera(0.6)
	ok(inv._aviso != null and not inv._novos.is_empty(), "pegou: aviso discreto e marca no botão")
	ok(mundo.atento() and mundo.jogador.livre, "o aviso não prende ninguém")
	mundo.deixar("isqueiro")
	await espera(0.4)
	ok(not Inventario.leva("isqueiro") and inv._novos.is_empty(), "deixou: sai do bolso")
	await usa("sofa")
	ok(Inventario.leva("chave") and Estado.tem("p-chave") and not mundo.comodos._chave.visible, "a chave do sofá vai para o bolso e some do sofá")
	hora(1100)
	ok(not mundo.comodos._chave.visible, "e continua fora do sofá mais tarde")
	await usa("cartao")
	ok(Inventario.leva("cartao") and Estado.tem("beatriz"), "um cartão da pilha, e o contato de sempre")
	await usa("taca")
	ok(Inventario.leva("taca") and Estado.tem("p-taca") and not mundo.exterior._taca.visible, "a taça sai do balcão")
	hora(1110)
	ok(not mundo.exterior._taca.visible, "e não reaparece")
	mundo.jogador.position = Vector3(0.9, 0.05, -2.0)
	Estado.dar("lanterna")
	await usa("gaveta")
	ok(Inventario.leva("foto-vale"), "a foto velha estava nos perdidos")
	hora(1135)
	ok(mundo.comodos._polaroide.visible, "a foto da Helena está na mesa")
	await usa("fotografia")
	await calado()
	ok(Inventario.leva("foto") and not mundo.comodos._polaroide.visible, "a foto da Helena vai para o bolso")
	Estado.fato("leva-coisa_de-outro")           # como outro pedaço do jogo faria
	await espera(0.5)
	ok("coisa_de-outro" in Inventario.no_bolso() and Inventario.dado("coisa_de-outro")["nome"] == "Coisa de outro", "id desconhecido entra com um nome legível")
	await espera(17.0)
	ok(inv._aviso == null and inv._avisos.is_empty() and inv._fotinhos.is_empty(), "os avisos passam e não deixam nada para trás")


func _girar() -> void:
	await calado()
	await tecla(KEY_I)
	ok(inv._celulas.size() == Inventario.no_bolso().size(), "tudo na lista (%d)" % inv._celulas.size())
	for c in inv._celulas:
		await espera(0.05)
		inv._escolher(c["id"])
		ok(inv._nome.text != "" and inv._texto.text != "" and inv._eixo.get_child_count() == 1, "%s aparece" % c["id"])
	var alvo: Control = inv._celulas[0]["no"]
	await toca(alvo.get_global_rect().get_center())
	ok(inv.escolhido == inv._celulas[0]["id"], "o dedo escolhe")
	await tecla(KEY_RIGHT)
	ok(inv.escolhido == inv._celulas[1]["id"], "a seta também")
	inv._escolher("foto-vale")
	await espera(2.0)
	ok(not Inventario.viu("foto-vale"), "parado, o detalhe não se entrega")
	var meio: Vector2 = inv._painel.position + inv._palco.get_center()
	var antes := inv._eixo.basis
	await dedo(meio, true)
	await arrasta(meio, meio + Vector2(330, 0))
	ok(not antes.is_equal_approx(inv._eixo.basis), "o dedo gira")
	await espera(0.8)
	await dedo(meio + Vector2(330, 0), false)
	ok(Inventario.viu("foto-vale") and inv._achado.text != "", "virou: apareceu o que estava escrito atrás")
	ok(Estado.tem("p-torre"), "e veio a pista que já existia")
	ok(Estado.tem("sabe-girar") and inv._dica.text == "", "quem girou não precisa mais da dica")
	var longe := inv._longe
	await dedo(meio - Vector2(40, 0), true, 0)
	await dedo(meio + Vector2(40, 0), true, 1)
	await arrasta(meio + Vector2(40, 0), meio + Vector2(160, 0), 1)
	ok(inv._longe < longe, "dois dedos aproximam")
	await dedo(meio, false, 0)
	await dedo(meio, false, 1)
	longe = inv._longe
	var r := InputEventMouseButton.new()
	r.button_index = MOUSE_BUTTON_WHEEL_DOWN
	r.pressed = true
	r.position = get_viewport().get_screen_transform() * meio
	await manda(r)
	ok(inv._longe > longe, "a roda do mouse afasta")
	await tecla(KEY_I)
	ok(inv._vista == null and inv._fotinhos.is_empty(), "fechado, não gasta nada")


func _usar() -> void:
	# a chave
	await usa("gaveta_e")
	ok(Estado.tem("p-pendulo"), "a chave do bolso abre a gaveta")
	# a taça e a Lívia
	hora(1115)
	mundo.jogador.position = Vector3(-0.5, 0.05, 1.6)
	var l := await conversa("livia-papo", ["Esta aqui escapou"])
	ok(tem_fala(l, "vinte e quatro"), "a taça certa abre uma conversa com a Lívia")
	ok(not Inventario.leva("taca") and Estado.fatos.has("taca-devolvida"), "e fica com ela")
	hora(1116)
	ok(not mundo.exterior._taca.visible, "a taça devolvida não volta para o balcão")
	l = await conversa("livia-papo", [])
	ok(not tem_fala(l, "Esta aqui escapou"), "sem a taça, a opção não aparece")
	# a foto e a Agnes
	hora(1140)
	l = await conversa("agnes-foto", ["Fica com a foto"])
	ok(tem_fala(l, "É prova"), "a foto vai para a Agnes")
	await espera(0.4)
	ok(not Inventario.leva("foto"), "e sai do bolso")
	hora(1150)
	ok(not mundo.comodos._polaroide.visible, "sem voltar para a mesa")
	l = await conversa("agnes-foto", [])
	ok(not tem_fala(l, "Fica com a foto"), "sem a foto, a opção não aparece")
	# o isqueiro e Kim
	Estado.fato("isqueiro-achado")
	await espera(0.4)
	ok(Inventario.leva("isqueiro"), "achar o isqueiro no carro põe no bolso")
	Estado.dar("viu-isqueiro")
	l = await conversa("kim-papo", ["Achei isto embaixo"])
	ok(tem_fala(l, "nunca devolvi"), "quem viu o recado ouve de Kim o que ele quer dizer")
	await espera(0.4)
	ok(not Inventario.leva("isqueiro"), "o isqueiro volta para Kim")
	# o que se ganha em cena
	Estado.fato("corte")
	Estado.fato("ganhou-caneca")
	Estado.fato("tem-radio")
	await espera(0.4)
	ok(["guardanapo", "caneca", "radio"].all(Inventario.leva), "guardanapo, caneca e rádio vêm das cenas")
	Estado.dar("p-voz")
	l = await conversa("kaio-sala", ["repetiu o rádio"])
	await espera(0.4)
	ok(tem_fala(l, "Isto é sangue") and not Inventario.leva("guardanapo"), "o guardanapo vira a conta do Kaio")


func _guardar_e_recomecar() -> void:
	await calado()
	var levava := Inventario.no_bolso()
	ok(levava.size() >= 5, "levo %d coisas" % levava.size())
	# grava e lê de verdade, devolvendo o que houver no lugar
	var havia := FileAccess.get_file_as_string(Estado.ARQUIVO) if FileAccess.file_exists(Estado.ARQUIVO) else ""
	Estado.salvar_ligado = true
	Estado.salvar("carro")
	Estado.salvar_ligado = false
	Estado.fatos = {}
	var leu: bool = Estado.carregar()
	if havia != "":
		Estado._gravar(Estado.ARQUIVO, havia)
	else:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(Estado.ARQUIVO))
	ok(leu and Inventario.no_bolso() == levava, "salvou e continuou: o bolso é o mesmo")
	await tecla(KEY_I)
	ok(inv._celulas.size() == levava.size(), "e a lista também")
	Estado.minuto = Estado.FIM - 0.01            # a noite acaba com o bolso aberto
	while mundo.jogando:
		await get_tree().process_frame
	await espera(0.5)
	ok(not inv.aberto(), "o fim da noite fecha o bolso")
	var t := 0.0
	while not mundo.jogando and t < 120.0:
		await espera(0.2)
		t += 0.2
		for x in mundo.get_children():
			if x is Fluxo and x._t > 1.2 and x.is_processing_input():
				x._sair()
			elif x is Abertura:
				x.t = maxf(x.t, Abertura.FIM - 1.0)
				x.saiu = true
	ok(mundo.jogando and Estado.noites == 1, "outra noite")
	await espera(0.5)
	ok(Inventario.no_bolso().is_empty() and inv._novos.is_empty(), "de bolso vazio")
	ok(mundo.comodos._chave.visible, "a chave voltou para o sofá")
	ok(Estado.tem("p-chave") and Estado.tem("p-torre") and Inventario.viu("foto-vale"), "o que se descobriu fica")
	await usa("gaveta_e")
	ok("clipe" in mundo.ui._legenda.text, "a gaveta continua abrindo para quem já sabe")
	await usa("sofa")
	ok(Inventario.leva("chave") and not mundo.comodos._chave.visible, "e dá para pegar a chave de novo")
	ok(Inventario.habilidades().any(func(h): return h[0] == "Lanterna"), "a lanterna aprendida aparece")
