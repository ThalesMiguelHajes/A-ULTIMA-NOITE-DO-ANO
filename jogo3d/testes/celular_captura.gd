extends Node
## Fotografa cada tela do celular por cima da recepção.
## xvfb-run -a -s "-screen 0 1700x800x24" godot --path . --rendering-driver opengl3 --audio-driver Dummy
##   --fixed-fps 60 --resolution 1280x720 res://testes/celular_captura.tscn -- --pasta=/onde/salvar [--so=nome]

var cel := Celular.new()
var pasta := "user://celular"
var so := ""
var n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--pasta="):
			pasta = a.trim_prefix("--pasta=")
		if a.begins_with("--so="):
			so = a.trim_prefix("--so=")
	DirAccess.make_dir_recursive_absolute(pasta)
	RenderingServer.render_loop_enabled = false
	get_tree().create_timer(400).timeout.connect(func():
		print("CAPTURA: FALHA tempo esgotado")
		get_tree().quit(1))
	Estado.salvar_ligado = false
	Estado.recomecar_do_zero()
	if ResourceLoader.exists("res://cenas/recepcao.tscn"):
		var cena: Node = load("res://cenas/recepcao.tscn").instantiate()
		add_child(cena)
		for i in 3:
			await get_tree().process_frame
		for f in cena.find_children("*", "CanvasLayer", true, false):
			f.visible = false
	add_child(cel)
	_roteiro()


func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout


func foto(nome: String) -> void:
	n += 1
	if so != "" and not so in nome:
		return
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png("%s/%dx%d-%02d-%s.png" % [pasta, img.get_width(), img.get_height(), n, nome])
	print("FOTO %02d-%s desenhos=%d" % [n, nome, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	RenderingServer.render_loop_enabled = false


func toque(nome: String) -> void:
	var c := cel.find_child(nome, true, false) as Control
	if c == null:
		print("CAPTURA: FALHA não achei " + nome)
		return
	var p := c.get_global_transform() * (c.size / 2)
	for desce in [true, false]:
		var ev := InputEventScreenTouch.new()
		ev.position = p
		ev.pressed = desce
		get_viewport().push_input(ev, true)
		await get_tree().process_frame


func quieto(c: String) -> void:
	while cel.respondendo(c):
		await get_tree().process_frame


func _roteiro() -> void:
	await espera(0.5)
	Estado.dar("abertura")
	await espera(1.0)
	await foto("aviso-mensagem")
	await quieto("pousada")
	await espera(4.0)
	Estado.dar("p-sineta")
	await espera(0.6)
	await foto("aviso-pista")
	cel.abrir_em("inicio")
	await espera(0.12)
	await foto("subindo")
	await espera(0.6)
	await foto("inicio")
	Estado.dar("lanterna")
	cel.lanterna(true)
	cel._mudou()
	await foto("inicio-lanterna")
	Estado.dar("beatriz")
	Estado.dar("mauro")
	await toque("app_mensagens")
	await espera(0.5)
	await foto("contatos")
	await toque("contato_pousada")
	await espera(0.3)
	await foto("conversa-pousada")
	await toque("voltar")
	await toque("contato_beatriz")
	await espera(0.3)
	await toque("assunto_b-oi")
	await espera(1.6)
	await foto("digitando")
	await quieto("beatriz")
	for p in ["p-faisca", "p-chaves", "p-relogio", "p-computador"]:
		Estado.dar(p)
	await espera(0.6)
	await foto("assuntos")
	await toque("assunto_b-luz")
	await quieto("beatriz")
	await espera(0.6)
	await foto("conversa-longa")
	Estado.recomecar_noite()
	Estado.dar("b-falou")
	cel._mudou()
	await espera(0.6)
	await foto("outra-noite")
	await toque("voltar")
	await toque("voltar")
	await espera(0.5)
	await toque("app_pistas")
	await espera(0.28)
	await foto("virando")
	await espera(0.6)
	await foto("pistas-poucas")
	for p in Estado.dados["pistas"]:
		if not p.begins_with("c-"):
			Estado.dar(p)
	await espera(0.3)
	await foto("pistas-fim")
	cel._telas["pistas"]._rol.ir_para(0, false)
	await foto("pistas-comeco")
	await toque("pista_p-sineta")
	await espera(0.6)
	await foto("pista-aberta")
	await toque("ligar")
	await espera(0.4)
	await foto("fio-na-mao")
	await toque("pista_p-chaves")
	await espera(0.62)
	await foto("fio-caindo")
	await espera(0.6)
	await toque("pista_p-faisca")
	await espera(1.6)
	await foto("concluindo")
	await espera(2.6)
	await foto("conclusao")
	await toque("conclusao")
	await espera(0.5)
	cel._telas["pistas"]._rol.ir_para(0, false)
	await foto("mesa-com-conclusao")
	cel._telas["pistas"]._rol.ir_para(400, false)
	await foto("mesa-meio")
	for p in ["c-corrente", "p-invisivel", "p-seis"]:
		cel._telas["pistas"].montar()
		cel._telas["pistas"]._abrir(p)
		await espera(0.6)
		await foto("aberta-" + p)
	Estado.visitar("estacionamento")
	Estado.visitar("varanda")
	cel.posicao_jogador = Vector3(-1.5, 0, 10.5)
	cel.rumo = 0.5
	cel.abrir_em("mapa")
	await espera(0.9)
	await foto("mapa-desenhando")
	await espera(1.2)
	await foto("mapa-dois-lugares")
	Estado.visitar("recepcao")
	Estado.visitar("portao")
	cel.posicao_jogador = Vector3(-1.5, 0, 1.6)
	cel._mudou()
	await espera(1.6)
	await foto("mapa-tudo")
	cel.fechar()
	await espera(0.5)
	await foto("fechado")
	print("CAPTURA: OK")
	cel.queue_free()
	await get_tree().process_frame
	get_tree().quit()
