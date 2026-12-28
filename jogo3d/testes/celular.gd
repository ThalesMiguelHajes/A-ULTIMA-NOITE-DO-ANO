extends Node
## Usa o celular com toques de verdade (InputEventScreenTouch pelo Input), com e sem
## emulate_mouse_from_touch, e confere o Estado e que nada chega ao jogo.
## godot --headless --path . --fixed-fps 60 res://testes/celular.tscn

class Espia extends Node:
	## No lugar do jogador 3D: guarda o que sobra para _unhandled_input.
	var visto: Array = []
	func _unhandled_input(ev: InputEvent) -> void:
		if not ev is InputEventMouseMotion or ev.button_mask != 0:
			visto.append(ev)

var falhas := 0
var espia := Espia.new()
var cel: Celular
var sons: Array = []
var abriu := 0
var fechou := 0


func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1


func _ready() -> void:
	Estado.salvar_ligado = false
	Input.use_accumulated_input = false
	get_tree().create_timer(300).timeout.connect(func():
		print("FALHA tempo esgotado")
		get_tree().quit(1))
	add_child(espia)
	for emula in [false, true]:
		print("== emulate_mouse_from_touch = ", emula)
		Input.emulate_mouse_from_touch = emula
		await _tudo()
	await _margens()
	print("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas)
	get_tree().quit(falhas)


func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout


func manda(ev: InputEvent) -> void:
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func dedo(pos: Vector2, desce: bool, i := 0) -> void:
	var ev := InputEventScreenTouch.new()
	ev.index = i
	ev.position = get_viewport().get_final_transform() * pos
	ev.pressed = desce
	manda(ev)
	await get_tree().process_frame


func arrasta(de: Vector2, ate: Vector2, i := 0) -> void:
	await dedo(de, true, i)
	for k in 10:
		var ev := InputEventScreenDrag.new()
		ev.index = i
		ev.position = get_viewport().get_final_transform() * de.lerp(ate, (k + 1) / 10.0)
		ev.relative = (ate - de) / 10.0
		manda(ev)
		await get_tree().process_frame
	await dedo(ate, false, i)


func tecla(k: Key) -> void:
	for desce in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = k
		ev.physical_keycode = k
		ev.pressed = desce
		manda(ev)
		await get_tree().process_frame


func acha(nome: String) -> Control:
	return cel.find_child(nome, true, false) as Control


func toca(nome: String) -> void:
	var c := acha(nome)
	if c == null:
		ok(false, "existe na tela: " + nome)
		return
	var p := c.get_global_transform() * (c.size / 2)
	await dedo(p, true)
	await dedo(p, false)


func tecla_celular(nome: String) -> bool:
	return acha(nome) != null


func quieto(c: String) -> void:
	while cel.respondendo(c):
		await get_tree().process_frame


func _tudo() -> void:
	Estado.recomecar_do_zero()
	Estado.dar("noite-2")                        # os assuntos por mensagem começam na segunda noite
	cel = Celular.new()
	cel.vibrar = false
	add_child(cel)
	sons = []
	abriu = 0
	fechou = 0
	cel.som_pedido.connect(func(n): sons.append(n))
	cel.abriu.connect(func(): abriu += 1)
	cel.fechou.connect(func(): fechou += 1)
	await espera(0.1)

	# fechado: o jogo recebe os toques dele
	espia.visto = []
	await dedo(Vector2(300, 400), true)
	await dedo(Vector2(300, 400), false)
	ok(espia.visto.any(func(e): return e is InputEventScreenTouch), "fechado, toque no meio chega ao jogo")

	# aviso, botão do canto
	Estado.dar("abertura")
	await espera(0.6)
	ok(tecla_celular("aviso") and "mensagem" in sons, "mensagem nova avisa e pede som")
	await quieto("pousada")
	ok(cel.ultimo_texto("pousada") == "A estrada tem neblina. Dirija devagar.", "as três mensagens chegam")
	await espera(4.0)
	ok(not tecla_celular("aviso"), "aviso some sozinho")

	# um polegar andando quando o celular abre: o jogo recebe o cancelamento
	espia.visto = []
	await dedo(Vector2(200, 500), true, 0)
	espia.visto = []
	var b := acha("botao_celular")
	await dedo(b.position + b.size / 2, true, 1)
	await dedo(b.position + b.size / 2, false, 1)
	await get_tree().process_frame
	ok(cel.aberto() and abriu == 1, "botão do canto abre")
	var solto := espia.visto.filter(func(e): return e is InputEventScreenTouch and not e.pressed and e.canceled and e.index == 0)
	ok(solto.size() == 1, "o polegar que andava é solto no jogo")
	var tocou := espia.visto.filter(func(e): return (e is InputEventScreenTouch or e is InputEventMouseButton) and not e.canceled)
	ok(tocou.is_empty(), "o toque no botão não chega ao jogo")
	espia.visto = []
	await dedo(Vector2(200, 500), false, 0)
	await espera(0.5)
	ok(cel._app == "inicio" and tecla_celular("aviso_pousada"), "com mensagem nova, abre no início e mostra ela")

	# mensagens
	Estado.dar("beatriz")
	Estado.dar("mauro")
	await toca("app_mensagens")
	await espera(0.5)
	await toca("contato_pousada")
	await espera(0.2)
	ok(not Estado.nao_lidas.has("pousada") and not cel.nao_lida("pousada"), "abrir a conversa marca como lida")
	ok(cel.find_children("assunto_*", "", true, false).is_empty(), "contato sem assunto não tem botões")
	await toca("voltar")
	await toca("contato_beatriz")
	await espera(0.2)
	await toca("assunto_b-oi")
	ok(Estado.tem("b-oi") and Estado.historico["beatriz"].size() == 4, "enviar grava tudo no Estado")
	ok(cel.visiveis("beatriz") == 1 and "digitar" in sons, "na tela, só a minha por enquanto")
	ok(cel.find_children("assunto_*", "", true, false).is_empty(), "sem assuntos enquanto respondem")
	await espera(1.3)
	ok(cel.digitando("beatriz"), "aparece digitando")
	await espera(1.4)
	ok(cel.visiveis("beatriz") == 2, "respostas uma a uma")
	# fecha no meio
	await dedo(Vector2(60, 360), true)
	await dedo(Vector2(60, 360), false)
	ok(not cel.aberto() and fechou == 1, "tocar fora fecha")
	ok(espia.visto.is_empty(), "nenhum toque vazou até aqui")
	ok(Estado.historico["beatriz"].size() == 4, "fechar no meio não perde nada")
	await quieto("beatriz")
	ok(cel.nao_lida("beatriz") and tecla_celular("aviso"), "o resto chega como mensagem nova")
	await toca("aviso")
	await espera(0.5)
	ok(cel.aberto() and cel._app == "mensagens" and not cel.nao_lida("beatriz"), "tocar no aviso abre a conversa")
	ok(cel.visiveis("beatriz") == 4 and tecla_celular("assunto_b-frente"), "conversa inteira e assunto novo")
	await toca("assunto_b-frente")
	await tecla(KEY_TAB)
	await espera(0.3)
	await tecla(KEY_TAB)
	await espera(0.4)
	ok(cel.aberto() and cel._app == "mensagens", "TAB fecha e volta para onde estava")
	await quieto("beatriz")

	# rolar não aperta botão
	for i in 12:
		Estado._anotar("beatriz", "outro", "linha %d" % i)
	cel._mudou()
	await espera(0.4)
	var rol: Control = cel._telas["mensagens"]._rol
	var fim: float = rol.posicao()
	var meio := rol.get_global_transform() * (rol.size / 2)
	await arrasta(meio, meio + Vector2(0, 160))
	ok(fim > 0.0 and rol.posicao() < fim - 80.0 and cel.aberto(), "a conversa rola com o dedo")

	# pistas
	for p in ["p-relogio", "p-computador", "p-chaves"]:
		Estado.dar(p)
	await tecla(KEY_ESCAPE)
	ok(not cel.aberto(), "ESC fecha")
	await espera(0.3)
	cel.abrir_em("pistas")
	await espera(0.5)
	await toca("pista_p-relogio")
	await espera(0.4)
	await toca("ligar")
	await espera(0.3)
	var antes: int = Estado.marcas.size()
	await toca("pista_p-chaves")
	await espera(1.2)
	ok(sons[-1] == "ligar_erro" and Estado.marcas.size() == antes and tecla_celular("largar"), "ligação errada: nada muda e o fio continua na mão")
	await toca("pista_p-computador")
	await espera(4.0)
	ok(Estado.tem("c-sete") and sons[-1] == "ligar_ok" and tecla_celular("conclusao"), "ligação certa dá a conclusão")
	await toca("conclusao")
	await espera(0.4)
	ok(tecla_celular("pista_c-sete"), "a conclusão fica na mesa")

	# fechar no meio da cena de conclusão também não perde
	Estado.dar("p-pneus")
	Estado.dar("p-pinha")
	cel._mudou()
	cel._telas["pistas"]._pegar_fio("p-pneus")
	cel._telas["pistas"]._tocou("p-pinha")
	await espera(0.6)
	cel.fechar()
	await espera(0.5)
	ok(Estado.tem("c-volta"), "fechar durante a conclusão não perde")

	# mapa
	Estado.visitar("varanda")
	cel.posicao_jogador = Vector3(2, 0, 5)
	cel.abrir_em("mapa")
	await espera(1.8)
	var mapa: Control = cel._telas["mapa"]
	ok(mapa._visitados() == ["varanda"], "o mapa só tem o que foi visitado")
	ok(cel.lugares_por_desenhar().is_empty(), "lugar novo é desenhado uma vez")
	var o: Vector2 = mapa._origem
	await arrasta(Vector2(640, 360), Vector2(700, 360))
	ok(mapa._origem.x > o.x + 30, "o mapa arrasta")

	# lanterna
	await toca("voltar")
	await espera(0.7)
	ok(cel._app == "inicio" and not tecla_celular("app_lanterna"), "sem a lanterna, nada na tela")
	cel.lanterna(true)
	ok(not cel.lanterna_ligada, "e não liga")
	Estado.dar("lanterna")
	cel._mudou()
	var luz := []
	cel.lanterna_mudou.connect(func(l): luz.append(l))
	await toca("app_lanterna")
	await toca("app_lanterna")
	ok(luz == [true, false], "liga e desliga")

	# todo alvo tem pelo menos 72 px depois da folga, e as teclas não vazam
	espia.visto = []
	for app in ["inicio", "mensagens", "pistas", "mapa"]:
		cel.abrir_em(app)
		await espera(0.8)
		for p in [Vector2(5, 5), Vector2(640, 360), Vector2(1000, 90)]:
			var dentro: bool = cel._ap.get_rect().has_point(p)
			if dentro:
				await dedo(p, true, 1)
				await dedo(p, false, 1)
		await espera(0.5)
	await tecla(KEY_E)
	var rato := InputEventMouseButton.new()
	rato.button_index = MOUSE_BUTTON_LEFT
	rato.position = cel._ap.position + Vector2(200, 60)
	for desce in [true, false]:
		rato = rato.duplicate()
		rato.pressed = desce
		manda(rato)
		await get_tree().process_frame
	var vazou := espia.visto.filter(func(e): return not (e is InputEventKey and not e.pressed))
	ok(vazou.is_empty(), "nenhum toque, clique ou tecla vazou (%d)" % vazou.size())

	# a noite recomeça com o celular aberto e gente digitando
	cel.abrir_conversa("mauro")
	await espera(0.6)
	cel.enviar("mauro", "m-oi")
	Estado.recomecou.emit()
	Estado.recomecar_noite()
	ok(not cel.aberto() and not cel.respondendo("mauro") and cel.visiveis("mauro") == Estado.historico["mauro"].size(), "recomeço fecha o celular e a conversa fica inteira")
	cel.mostrar_botao(false)
	await tecla(KEY_TAB)
	ok(not cel.aberto(), "em cena, sem botão nem TAB")
	espia.visto = []
	await dedo(b.position + b.size / 2, true)
	await dedo(b.position + b.size / 2, false)
	ok(not espia.visto.is_empty() and not cel.aberto(), "e o canto volta a ser do jogo")
	cel.queue_free()
	await espera(0.3)


func _margens() -> void:
	var v := Celular.recuos(Rect2(90, 0, 2250, 1080), Vector2(2400, 1080), Vector2(1600, 720))
	ok(v.is_equal_approx(Vector4(60, 0, 40, 0)), "recuo do entalhe na escala da interface")
	ok(Celular.recuos(Rect2(), Vector2(100, 100), Vector2(1280, 720)) == Vector4.ZERO, "aparelho sem informação: sem recuo")
	cel = Celular.new()
	cel.margens_teste = Vector4(60, 0, 40, 20)
	add_child(cel)
	var livre: Rect2 = cel._livre()
	for app in ["inicio", "pistas"]:
		cel.abrir_em(app)
		await espera(0.8)
		ok(livre.encloses(cel._ap.get_rect()), "aparelho dentro da área segura: " + app)
	cel.fechar()
	ok(livre.encloses(cel._botao.get_rect()), "botão dentro da área segura")
	cel.queue_free()
	await espera(0.3)
