extends Node
## Joga sozinho e sem juízo: anda, vira, toca em tudo, abre e fecha o celular, pausa, aperta
## "voltar". Procura travamento, vazamento de memória e lugar de onde não se sai.
## godot --headless --path . --fixed-fps 30 res://testes/macaco.tscn -- --semente=1 --seg=45
var mundo: Mundo
var falhas := 0
var rng := RandomNumberGenerator.new()

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func arg(n: String, padrao: float) -> float:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % n):
			return a.get_slice("=", 1).to_float()
	return padrao

func dedo(i: int, p: Vector2, desce: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = p
	e.pressed = desce
	get_viewport().push_input(e, true)

func arrasta(i: int, p: Vector2, r: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = i
	e.position = p
	e.relative = r
	get_viewport().push_input(e, true)

func novo() -> void:
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await get_tree().create_timer(0.5).timeout

func pula_abertura() -> void:
	for a in mundo.get_children():
		if a is Abertura and a.t < Abertura.FIM - 1.0:
			a.t = Abertura.FIM - 1.0
			a.saiu = true
		elif a is Fluxo and a._t > 1.2 and a.is_processing_input():
			a._sair()

func _ready() -> void:
	rng.seed = int(arg("semente", 1))
	if rng.seed == 1:
		await _salvar_e_voltar()
	Estado.salvar_ligado = false
	Estado.recomecar_do_zero()
	await novo()
	if arg("noite", 0) > 0:                      # começa de uma noite em que ninguém lembra de você
		Estado.nome = "Téo"
		Estado.dar("eco")
		Estado.noites = int(arg("noite", 0)) - 1
		Estado.recomecar_noite()
		mundo.situar_tudo()
	var fim := Time.get_ticks_msec() + arg("seg", 45) * 1000.0
	var quadros := 0
	var mem := []
	var nos := []
	var noite := -1
	var pe := Vector2(210, 530)
	while Time.get_ticks_msec() < fim:
		pula_abertura()
		if Estado.noites != noite:
			noite = Estado.noites
			mem.append(OS.get_static_memory_usage() / 1048576.0)
			nos.append(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
		var j := mundo.jogador
		if j.position.y < -3.0 or absf(j.position.x) > 40.0 and mundo.jogando:
			ok(false, "saiu do mundo em %s às %s" % [j.position, Estado.hora_texto()])
			break
		match rng.randi() % 15:
			0, 1, 2, 3:
				dedo(0, pe, true)
				var rumo := Vector2.from_angle(rng.randf() * TAU) * 95.0
				for k in rng.randi_range(10, 60):
					arrasta(0, pe + rumo, Vector2.ZERO)
					await get_tree().process_frame
				dedo(0, pe + rumo, false)
			4, 5, 6:
				var de := Vector2(rng.randf_range(700, 1200), rng.randf_range(100, 600))
				var r := Vector2(rng.randf_range(-60, 60), rng.randf_range(-15, 15))
				dedo(1, de, true)
				for k in 8:
					arrasta(1, de + r * k, r)
					await get_tree().process_frame
				dedo(1, de + r * 8, false)
			7, 8:
				var p := Vector2(rng.randf_range(0, 1280), rng.randf_range(0, 720))
				dedo(2, p, true)
				await get_tree().process_frame
				dedo(2, p, false)
			9, 10:
				if mundo.jogando:
					var ids := mundo.itens.keys()
					mundo.usar(ids[rng.randi() % ids.size()])
			11:
				if mundo.jogando:
					mundo.celular.abrir_em(["mensagens", "pistas", "mapa", "inicio"][rng.randi() % 4])
					for c in ["beatriz", "mauro"]:
						var a: Array = Estado.assuntos(c)
						if not a.is_empty():
							Estado.enviar(c, a[0]["id"])
			12:
				get_tree().root.propagate_notification([NOTIFICATION_WM_GO_BACK_REQUEST, NOTIFICATION_APPLICATION_PAUSED][rng.randi() % 2])
				await get_tree().process_frame
			13:
				mundo.jogador.position = [Vector3(-2.2, 0.1, 5), Vector3(0, 0.1, 1), Vector3(2, 0, 20), Vector3(9, 0.1, 5), Vector3(0, 0.1, -2)][rng.randi() % 5] if mundo.jogando else mundo.jogador.position
			14:                                      # E, às vezes segurado
				var e := InputEventKey.new()
				e.physical_keycode = KEY_E
				e.pressed = true
				Input.parse_input_event(e)
				for k in rng.randi_range(1, 50):
					await get_tree().process_frame
				e = e.duplicate()
				e.pressed = false
				Input.parse_input_event(e)
		await get_tree().process_frame
		if get_tree().paused:
			mundo.ui._fechar_menu()
			get_tree().paused = false
		quadros += 1
		if mundo.jogando:
			Estado.avancar(1.5)                  # noites mais curtas, para caber várias no teste
	print("noites=%d hora=%s memória por noite (MB)=%s nós=%s" % [Estado.noites, Estado.hora_texto(), mem.map(func(x): return snappedf(x, 0.1)), nos])
	ok(Estado.noites >= 1, "passou pela virada da noite")
	ok(nos.size() < 3 or nos[-1] <= nos[1] + 5, "nada se acumula de uma noite para outra")
	print("MACACO: " + ("OK" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)

func _salvar_e_voltar() -> void:
	for f in [Estado.ARQUIVO, Estado.SESSAO]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
	await novo()
	while not mundo.jogando:
		pula_abertura()
		await get_tree().process_frame
	mundo.jogador.position = Vector3(1.0, 0.02, 1.0)
	Estado.dar("p-caneca")
	Estado.avancar(120.0)
	await get_tree().create_timer(1.5).timeout
	ok(FileAccess.file_exists(Estado.ARQUIVO), "guardou sozinho depois de uma descoberta")
	get_tree().root.propagate_notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await get_tree().process_frame
	ok(get_tree().paused and mundo.ui._menu != null and mundo.ui._menu.find_children("*", "Button", true, false).size() == 5, "\"voltar\" abre a pausa em vez de fechar")
	get_tree().paused = false
	var hora := Estado.hora()
	mundo.queue_free()                       # como se o jogo tivesse fechado sozinho
	await get_tree().process_frame
	Estado.marcas = {}
	Estado.minuto = 0
	Estado._ler_sessao()
	ok(Estado.queda != "", "sabe que fechou sozinho: %s" % Estado.queda)
	await novo()
	ok(mundo.ui._menu != null, "oferece continuar")
	mundo.ui._menu.find_children("*", "Button", true, false)[0].pressed.emit()
	await get_tree().create_timer(0.3).timeout
	ok(mundo.jogando and mundo.jogador.position.distance_to(Vector3(1, 0, 1)) < 0.3, "voltou ao mesmo lugar %s" % mundo.jogador.position)
	ok(Estado.tem("p-caneca") and absi(Estado.hora() - hora) <= 1, "com as pistas e a hora")
	mundo.queue_free()
	await get_tree().process_frame
