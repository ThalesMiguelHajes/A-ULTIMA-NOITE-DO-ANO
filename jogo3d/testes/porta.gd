extends Node
## A porta da varanda, com o dedo e sem ninguém por perto, dos dois lados; e se tudo o que
## se toca pode mesmo ser tocado de algum lugar onde o jogador chega.
## godot --headless --path . --fixed-fps 60 res://testes/porta.tscn
var mundo: Mundo
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func toca(p: Vector2) -> void:
	for desce in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = get_viewport().get_screen_transform() * p
		e.pressed = desce
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await get_tree().process_frame
		await get_tree().process_frame

func mira(p: Vector3) -> void:
	var d := p - mundo.jogador.camera.global_position
	mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))

func por(p: Vector3) -> void:
	mundo.jogador.position = p
	mundo.jogador.velocity = Vector3.ZERO
	await get_tree().physics_frame
	await get_tree().physics_frame

## Anda com o direcional da tela até o outro lado.
func anda_z(z: float) -> bool:
	var j := mundo.jogador
	var a := InputEventScreenTouch.new()
	a.index = 0
	a.position = Vector2(210, 530)
	a.pressed = true
	get_viewport().push_input(a, true)
	for i in 240:
		var l := j.global_basis.inverse() * Vector3(-2.2 - j.position.x, 0, z - j.position.z)
		var e := InputEventScreenDrag.new()
		e.index = 0
		e.position = Vector2(210, 530) + Vector2(l.x, l.z).normalized() * 95.0
		get_viewport().push_input(e, true)
		await get_tree().physics_frame
		if absf(j.position.z - z) < 0.2:
			break
	var s := a.duplicate()
	s.pressed = false
	get_viewport().push_input(s, true)
	return absf(j.position.z - z) < 0.3

func _ready() -> void:
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await espera(0.5)
	for a in mundo.get_children():
		if a is Abertura:
			a.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	# ninguém para abrir a porta por nós
	for p in mundo.pessoas.values():
		p.ocupada = true
		p.process_mode = Node.PROCESS_MODE_DISABLED
		p.visible = false
		p.position = Vector3(0, -50, 0)
	await toca(Vector2(640, 60))
	for caso in [["de fora", 4.4, 1.6, true], ["de fora, colado e olhando reto", 3.42, 1.6, false], ["de dentro", 1.7, 4.5, true], ["de dentro, colado e olhando reto", 2.72, 4.5, false]]:
		for modo in ["botão", "toque na porta"]:
			await por(Vector3(-2.2, 0.03, 0.0 if caso[1] < 3.0 else 5.6))
			await espera(5.0)                        # longe, a porta fecha sozinha
			await por(Vector3(-2.2, 0.03, caso[1]))
			ok(not mundo.recepcao.porta_aberta, "%s: a porta está fechada" % caso[0])
			if caso[3]:
				mira(Vector3(-2.2, 1.05, 3.07))
			else:
				mundo.jogador.virar_para(0.0 if caso[1] > 3.07 else PI, 0.0)
			while not mundo.atento():                # alguém falando: a porta espera
				mundo.ui.adiantar()
				await get_tree().process_frame
			await espera(0.2)
			ok(mundo.foco_id == "porta", "%s: a porta fica em foco (foco: '%s')" % [caso[0], mundo.foco_id])
			if modo == "botão":
				await toca(mundo.ui._botao.get_global_rect().get_center())
			else:
				await toca(mundo.jogador.camera.unproject_position(Vector3(-2.45, 1.65, 3.07)))
			await espera(0.8)
			ok(mundo.recepcao.porta_aberta, "%s, %s: abriu (livre=%s, último=%s, foco=%s)" % [caso[0], modo, mundo.jogador.livre, mundo._ultimo, mundo.foco_id])
			ok(await anda_z(caso[2]), "%s, %s: passou (z=%.2f)" % [caso[0], modo, mundo.jogador.position.z])
	mundo.recepcao._porta_pedida = 0.0
	await por(Vector3(0, 0.03, 0))
	await espera(5.0)
	# cada coisa tem de poder ser focada de algum ponto livre
	var espaco := mundo.get_world_3d().direct_space_state
	var forma := CapsuleShape3D.new()
	forma.radius = 0.24
	forma.height = 1.6
	mundo.comodos._polaroide.visible = true
	for id: String in mundo.itens:
		if id.begins_with("pessoa-") or id == "beatriz" or id == "taca":
			continue
		if id in ["pegadas", "planta_antiga", "ir_embora"]:
			continue                             # só existem em certas noites: vão nos testes delas
		var alvo := mundo.ponto_de(id)
		if id == "chave_deposito" or Comodos.de(alvo) == "deposito":
			continue                             # o depósito pede a Lanterna: vai no teste dele
		var achou := false
		for r in [1.0, 1.35, 1.65, 2.1, 2.5]:
			for k in 16:
				var p: Vector3 = alvo + Vector3(cos(k * TAU / 16), 0, sin(k * TAU / 16)) * r
				p.y = 0.0 if p.z < 5.9 else Exterior.chao(p.z)
				var q := PhysicsShapeQueryParameters3D.new()
				q.shape = forma
				q.transform = Transform3D(Basis(), p + Vector3(0, 0.95, 0))
				q.exclude = [mundo.jogador.get_rid()]
				if not espaco.intersect_shape(q, 1).is_empty():
					continue
				mundo.jogador.position = p + Vector3(0, 0.03, 0)
				mundo.jogador.camera.force_update_transform()
				mira(mundo.ponto_de(id))
				mundo._achar_foco()
				if mundo.foco_id == id:
					achou = true
					break
			if achou:
				break
		ok(achou, "dá para usar: %s" % id)
	print("PORTA: " + ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
