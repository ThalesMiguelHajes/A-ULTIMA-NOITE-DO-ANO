extends Node
## Joga o trecho 1 com toques de verdade e fotografa.
## godot --path . --fixed-fps 60 --resolution 1280x720 -- --captura=/pasta
var mundo: Mundo
var pasta := ""
var n := 0
var falhas := 0

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(pasta)
	RenderingServer.render_loop_enabled = false
	_jogar()

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func foto(nome: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await RenderingServer.frame_post_draw
	n += 1
	get_viewport().get_texture().get_image().save_png("%s/%02d-%s.png" % [pasta, n, nome])
	print("FOTO %s %s vídeo=%dMB desenhos=%d tri=%d" % [nome, Estado.hora_texto(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	RenderingServer.render_loop_enabled = false

func dedo(pos: Vector2, desce: bool, i := 0) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = pos
	e.pressed = desce
	get_viewport().push_input(e, true)

func arrasta(de: Vector2, ate: Vector2) -> void:
	dedo(de, true, 1)
	for k in 8:
		var e := InputEventScreenDrag.new()
		e.index = 1
		e.position = de.lerp(ate, (k + 1) / 8.0)
		e.relative = (ate - de) / 8.0
		get_viewport().push_input(e, true)
		await get_tree().process_frame
	dedo(ate, false, 1)

func virar(p: Vector3) -> void:
	for t in 6:
		var j := mundo.jogador
		var d := p - j.camera.global_position
		var dy := wrapf(atan2(-d.x, -d.z) - j.rotation.y, -PI, PI)
		var dp := atan2(d.y, Vector2(d.x, d.z).length()) - j.camera.rotation.x
		if absf(dy) < 0.04 and absf(dp) < 0.04:
			return
		await arrasta(Vector2(900, 330), Vector2(900, 330) + Vector2(-dy, -dp) / 0.0042)
		await get_tree().process_frame

func andar(p: Vector3) -> void:
	var j := mundo.jogador
	var o := Vector2(210, 530)
	dedo(o, true, 0)
	var t := 0.0
	while Vector2(p.x - j.position.x, p.z - j.position.z).length() > 0.2 and t < 20.0:
		var l := j.global_basis.inverse() * (p - j.position)
		var e := InputEventScreenDrag.new()
		e.index = 0
		e.position = o + Vector2(l.x, l.z).normalized() * 95.0
		get_viewport().push_input(e, true)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	dedo(o, false, 0)
	ok(t < 20.0, "andou até %s (parou em %s)" % [p, j.position])

func tocar(id: String, pista := "") -> void:
	await virar(mundo.ponto_de(id))
	await espera(0.2)
	var pos := mundo.jogador.camera.unproject_position(mundo.ponto_de(id))
	dedo(pos, true, 2)
	await get_tree().process_frame
	dedo(pos, false, 2)
	await espera(0.3)
	if pista != "":
		await espera(2.2 if pista == "p-faisca" else 0.0)
		ok(Estado.tem(pista), "%s deu %s" % [id, pista])
	while not mundo.jogador.livre:
		await get_tree().process_frame

func _jogar() -> void:
	await espera(6.0)
	await foto("carro-radio")
	await espera(11.5)
	await foto("carro-no-meio-do-nada")
	await espera(6.5)
	ok(Estado.tem("p-seis") and Estado.historico.has("pousada"), "a reserva chegou no carro")
	await foto("carro-mensagem")
	await espera(10.6)
	await foto("carro-cachorro")
	await espera(3.3)
	await virar(mundo.get_children().filter(func(c): return c is Abertura)[0]._cachorro.global_position + Vector3(0, 0.4, 0))
	await foto("carro-cachorro-olha")
	await virar(mundo.jogador.camera.global_position + Vector3(0, -0.1, -5))
	await espera(13.2)
	await foto("carro-portao")
	await espera(6.0)
	await foto("carro-aceno")
	while not mundo.jogando:
		await get_tree().process_frame
	ok(Estado.hora() == 1060, "controle às 17h40")
	await espera(2.0)
	await foto("chegada")
	await andar(Vector3(-2.6, 0, 19.5))
	await tocar("pneus", "p-pneus")
	await andar(Vector3(-3.2, 0, 13.8))
	await tocar("pinhas", "p-pinha")
	await virar(Vector3(2, 1.5, 3))
	await espera(3.0)
	await foto("estacionamento")
	await andar(Vector3(-2.2, 0, 8.4))
	await virar(Vector3(-2.2, 1.4, 3))
	await foto("escada")
	await andar(Vector3(-2.2, 0, 5.4))
	ok(absf(mundo.jogador.position.y) < 0.06, "subiu a escada (y=%.2f)" % mundo.jogador.position.y)
	while Estado.hora() < 1064:
		await get_tree().process_frame
	await tocar("taca", "p-taca")
	await virar(Vector3(9, 1.0, 4.4))
	await foto("varanda")
	await andar(Vector3(8.0, 0, 5.2))
	await tocar("banquinho", "p-frequencias")
	ok(Estado.tem("mauro"), "achou o número de Mauro")
	await virar(Vector3(0, 1.2, 30))
	await foto("varanda-fora")
	await andar(Vector3(-2.2, 0, 4.4))
	while not mundo.recepcao.porta_aberta:
		await tocar("porta")
		await espera(0.8)
	await andar(Vector3(-2.2, 0, 2.0))
	await virar(Vector3(0.6, 1.5, -2.5))
	await foto("recepcao")
	await andar(Vector3(-2.0, 0, -0.8))
	await andar(Vector3(-1.8, 0, -2.0))
	await andar(Vector3(0.0, 0, -2.1))
	await tocar("relogio", "p-relogio")
	await tocar("computador", "p-computador")
	await tocar("beatriz", "p-invisivel")
	await foto("beatriz")
	await tocar("luminaria", "p-faisca")
	await tocar("cartao")
	ok(Estado.tem("beatriz"), "achou o número de Beatriz")
	await tocar("gaveta")
	ok(Estado.tem("lanterna"), "bateria da lanterna na gaveta")
	mundo.celular.abrir()
	await espera(1.2)
	await foto("celular-inicio")
	mundo.celular.abrir_conversa("beatriz")
	await espera(1.0)
	Estado.enviar("beatriz", "b-oi")
	mundo.celular.abrir_conversa("beatriz")
	await espera(1.5)
	await foto("celular-conversa")
	mundo.celular.abrir_em("pistas")
	await espera(1.8)
	await foto("celular-pistas")
	mundo.celular.abrir_em("mapa")
	await espera(4.0)
	await foto("celular-mapa")
	mundo.celular.fechar()
	await espera(1.0)
	ok(Estado.ligar("p-relogio", "p-computador")["ok"], "ligou relógio e computador")
	# salta no tempo para ver a noite e o recomeço
	Estado.avancar((1300 - Estado.minuto) * 1680.0 / 379.0)
	mundo.situar_tudo()
	await espera(0.5)
	await virar(Vector3(1.4, 1.4, 3))
	await foto("noite-recepcao")
	Estado.avancar((1370 - Estado.minuto) * 1680.0 / 379.0)
	await espera(0.5)
	await foto("sem-energia")
	Estado.avancar(5000.0)
	await espera(6.0)
	ok(Estado.noites == 1 and mundo.jogador.sentado, "23h59: de volta ao carro")
	ok(Estado.tem("c-sete") and not Estado.tem("b-falou"), "lembra das pistas, Beatriz esqueceu")
	await foto("segunda-noite")
	while not mundo.jogando:
		await get_tree().process_frame
	ok(Estado.hora() == 1060 and mundo.pessoas["kaio"].visible, "a segunda noite começou")
	print("CAPTURA: " + ("OK" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
