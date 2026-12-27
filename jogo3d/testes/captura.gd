extends Node
## Joga a Parte 1 com toques de verdade na tela e fotografa cada passo.
## godot --path . --fixed-fps 60 --resolution 1280x720 -- --captura=/pasta
var cena: Node3D
var pasta := ""
var n := 0

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(pasta)
	RenderingServer.render_loop_enabled = false   # só desenha na hora da foto
	get_tree().create_timer(170).timeout.connect(func():
		print("CAPTURA: FALHA tempo esgotado em " + cena.roteiro.passo)
		get_tree().quit(1))
	_jogar()

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func foto(nome: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await RenderingServer.frame_post_draw
	n += 1
	get_viewport().get_texture().get_image().save_png("%s/%02d-%s.png" % [pasta, n, nome])
	print("FOTO %s passo=%s desenhos=%d tri=%d" % [nome, cena.roteiro.passo,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	RenderingServer.render_loop_enabled = false

func dedo(pos: Vector2, desce: bool, i := 0) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = pos
	e.pressed = desce
	get_viewport().push_input(e, true)

func arrasta(de: Vector2, ate: Vector2, i := 0) -> void:
	dedo(de, true, i)
	for k in 12:
		var e := InputEventScreenDrag.new()
		e.index = i
		e.position = de.lerp(ate, (k + 1) / 12.0)
		e.relative = (ate - de) / 12.0
		get_viewport().push_input(e, true)
		await get_tree().process_frame

## Vira para o ponto arrastando o dedo, como uma pessoa faria.
func virar(id: String) -> void:
	for t in 6:
		var j: Jogador = cena.jogador
		var d: Vector3 = cena.itens[id]["ponto"] - j.camera.global_position
		var dy := wrapf(atan2(-d.x, -d.z) - j.rotation.y, -PI, PI)
		var dp := atan2(d.y, Vector2(d.x, d.z).length()) - j.camera.rotation.x
		if absf(dy) < 0.05 and absf(dp) < 0.05:
			return
		var de := Vector2(900, 330)
		await arrasta(de, de + Vector2(-dy, -dp) / 0.0042, 1)
		dedo(de, false, 1)
		await get_tree().process_frame

func andar_ate(p: Vector3) -> void:
	# direcional de verdade: segura o polegar e empurra na direção certa
	var j: Jogador = cena.jogador
	var o := Vector2(210, 530)
	dedo(o, true, 0)
	var t := 0.0
	while Vector2(p.x - j.position.x, p.z - j.position.z).length() > 0.15 and t < 9.0:
		var l := j.global_basis.inverse() * (p - j.position)
		var e := InputEventScreenDrag.new()
		e.index = 0
		e.position = o + Vector2(l.x, l.z).normalized() * 95.0
		e.relative = Vector2.ZERO
		get_viewport().push_input(e, true)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	dedo(o, false, 0)
	if t >= 9.0:
		print("CAPTURA: FALHA não chegou em ", p, " parou em ", j.position)

func toca(id: String) -> void:
	await virar(id)
	await espera(0.3)
	await foto("antes-" + id)
	var pos: Vector2 = cena.jogador.camera.unproject_position(cena.itens[id]["ponto"])
	dedo(pos, true, 2)
	await get_tree().process_frame
	dedo(pos, false, 2)

func livre() -> void:
	await espera(0.3)
	while cena.ui.falando() or not cena.jogador.livre or cena.roteiro.ocupado or cena._atraso_falas > 0.0:
		await get_tree().process_frame
	await espera(0.9)

func _jogar() -> void:
	while not cena._comecou:
		await get_tree().process_frame
	await espera(2.2)
	await foto("inicio")
	await virar("relogio")
	await espera(1.2)
	await foto("achou-relogio")
	await andar_ate(Vector3(-1.85, 0, -0.6))
	await andar_ate(Vector3(-1.75, 0, -2.0))
	await andar_ate(Vector3(0.0, 0, -1.95))
	await toca("relogio")
	await espera(2.0)
	await foto("relogio-de-perto")
	await livre()
	await toca("computador")
	await espera(2.4)
	await foto("computador-de-perto")
	await livre()
	await toca("beatriz")
	await livre()
	await toca("luminaria")
	await espera(1.8)
	await foto("luz-falha")
	await livre()
	await toca("telefone")
	await espera(5.2)
	await virar("beatriz")
	await foto("beatriz-atende")
	await livre()
	await andar_ate(Vector3(-1.8, 0, -2.0))
	await andar_ate(Vector3(-1.9, 0, 1.6))
	await toca("porta")
	await espera(3.5)
	await foto("fim")
	print("CAPTURA: " + ("OK" if cena.roteiro.passo == "fim" else "FALHA parou em " + cena.roteiro.passo))
	get_tree().quit()
