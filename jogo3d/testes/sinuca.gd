extends Node
## A partida de sinuca: física, Gustavo, uma partida inteira com o dedo, derrota, desistência e tudo de volta no lugar.
## godot --headless --path . --fixed-fps 60 res://testes/sinuca.tscn
const F := preload("res://scripts/sinuca.gd").Fisica
var mundo: Mundo
var s: Sinuca
var falhas := 0
var momentos := []
var sua_vez := 0.0
var vez_dele := 0.0
var pior_vez := 0.0
var segundos := 0.0

func ok(c: bool, t: String) -> void:
	print("%5.1f " % (Time.get_ticks_msec() / 1000.0), ("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(seg: float) -> void:
	await get_tree().create_timer(seg).timeout

func toque(i: int, p: Vector2, desce: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = get_viewport().get_screen_transform() * p
	e.pressed = desce
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func arrasta(i: int, p: Vector2, rel: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = i
	e.position = get_viewport().get_screen_transform() * p
	e.relative = get_viewport().get_screen_transform().basis_xform(rel)
	Input.parse_input_event(e)
	Input.flush_buffered_events()

## Gira a mira com o dedo até o ângulo pedido, como uma pessoa: rápido de longe, devagar de perto.
func mira(ang: float) -> void:
	var p := Vector2(500, 400)
	toque(0, p, true)
	for i in 900:
		var falta := wrapf(ang - s.angulo, -PI, PI)
		if absf(falta) < 0.0004:
			break
		var px := signf(falta) * (30.0 if absf(falta) > 0.13 else (8.0 if absf(falta) > 0.02 else (2.0 if absf(falta) > 0.0016 else 0.5)))
		arrasta(0, p, Vector2(px, 0))
		if i % 6 == 0:
			await get_tree().process_frame
	toque(0, p, false)

## Puxa a barra da direita até a força pedida e solta.
func bate(forca: float) -> void:
	var p := (s._trilho()[0] as Vector2)
	toque(1, p, true)
	for i in 10:
		var q := p + Vector2(0, (0.07 + 0.93 * forca) * s._curso * (i + 1) / 10.0)
		arrasta(1, q, Vector2(0, 10))
		await get_tree().process_frame
	toque(1, p + Vector2(0, 100), false)

func foto_do_mundo() -> Dictionary:
	var c := mundo.comodos
	var d := {"livre": mundo.jogador.livre, "cam": get_viewport().get_camera_3d(), "fov": mundo.jogador.camera.fov, "onde": mundo.jogador.camera.global_transform, "relogio": Estado.correndo,
		"celular": mundo.celular.get("_botao_ligado"), "som": mundo.sons._tocadores["bolas"].volume_db, "nos": c._salas["jogos"].find_children("*", "MeshInstance3D", true, false).map(func(m): return m.is_visible_in_tree())}
	for n in ["bola_branca", "bola_8", "bola_1"]:
		d[n] = c._peca("jogos", n).global_transform
	for q in mundo.pessoas:
		var p: Pessoa = mundo.pessoas[q]
		d[q] = [p.position, p.visible, p.ocupada, p.andando(), snappedf(p.rotation.y, 0.01)]
	return d

func compara(a: Dictionary, quando: String) -> void:
	var b := foto_do_mundo()
	var dif := a.keys().filter(func(k): return a[k] != b[k])
	ok(dif.is_empty(), "tudo no lugar %s %s" % [quando, dif.map(func(k): return [k, a[k], b[k]])])
	ok(not s._raiz.visible and not s._camada.visible and not s.is_processing() and not s.is_processing_input(), "nada da partida ficou na tela " + quando)

func _process(delta: float) -> void:
	segundos += delta
	if s and s.estado in [Sinuca.PENSA, Sinuca.BATENDO] and s.vez == 1:
		vez_dele += delta
		pior_vez = maxf(pior_vez, vez_dele)
	else:
		vez_dele = 0.0

func fisica() -> void:
	var f = F.new()
	var g := RandomNumberGenerator.new()
	var pior := 0.0
	var fugiu := 0
	var ganhou := 0
	var mais_longa := 0
	var passos := 0
	var cairam := 0
	var usec := 0
	for n in 200:
		g.seed = n
		f.zerar()
		for i in F.N:
			f.p[i] = f.vaga(i if i > 0 else 1, Vector2(g.randf_range(-1.0, 1.0), g.randf_range(-0.45, 0.45))) if i > 0 else Vector2(g.randf_range(-1.0, 1.0), g.randf_range(-0.45, 0.45))
		f.p[0] = f.vaga(0, f.p[0])
		f.tacada(Vector2.from_angle(g.randf() * TAU), g.randf_range(0.5, 4.3))
		var energia := INF
		var k := 0
		while not f.parada and k < 240 * 12:
			var t0 := Time.get_ticks_usec()
			f.passo()
			usec += Time.get_ticks_usec() - t0
			k += 1
			var e := 0.0
			for i in F.N:
				if f.viva[i] == 0:
					continue
				e += f.v[i].length_squared() + 0.4 * f.u[i].length_squared()
				var p: Vector2 = f.p[i]
				var no_buraco: bool = F.BURACOS.any(func(b): return p.distance_to(b) < 0.1)
				if (absf(p.x) > F.MX - F.R + 0.001 or absf(p.y) > F.MZ - F.R + 0.001) and not no_buraco:
					fugiu += 1
				for j in range(i + 1, F.N):
					if f.viva[j] == 1:
						pior = maxf(pior, 2.0 * F.R - p.distance_to(f.p[j]))
			if e > energia * 1.0001 + 1e-6:
				ganhou += 1
			energia = e
		passos += k
		mais_longa = maxi(mais_longa, k)
		for i in F.N:
			cairam += f.caiu[i]
	ok(fugiu == 0, "200 tacadas: nenhuma bola passa da tabela (%d)" % fugiu)
	ok(pior < 0.001, "nem entra na outra (pior %.2f mm)" % (pior * 1000.0))
	ok(ganhou == 0, "a energia nunca sobe (%d passos)" % ganhou)
	ok(mais_longa < 9 * 240, "param sozinhas (a mais longa: %.1f s)" % (mais_longa / 240.0))
	print("      %d caíram; %.1f us por passo, %.2f ms por quadro" % [cairam, float(usec) / passos, 4.0 * usec / passos / 1000.0])
	# choque de frente: a parada fica com quase tudo
	f.zerar()
	for i in F.N:
		f.p[i] = Vector2(-0.9 + i * 0.1, 0.4)
	f.p[0] = Vector2(-0.3, 0)
	f.p[1] = Vector2(-0.3 + 2.0 * F.R + 0.002, 0)
	f.tacada(Vector2.RIGHT, 1.0)
	while f.v[1] == Vector2.ZERO:
		f.passo()
	ok(absf(f.v[1].x - 0.97) < 0.03 and absf(f.v[0].x) < 0.06 and f.v[1].y == 0.0, "choque de frente passa a velocidade adiante")
	var finais := []
	for r in 2:
		var h = F.new()
		for i in F.N:
			h.p[i] = Sinuca.ARRUMACAO[i]
		h.tacada(Vector2.from_angle(0.17), 4.0)
		while not h.parada:
			h.passo()
		finais.append(h.p.duplicate())
	ok(finais[0] == finais[1], "a mesma tacada dá o mesmo resultado")

func pontaria() -> void:
	var x := Sinuca.new()
	x._rng.seed = 7
	for modo in [[1.0, "mirando certo"], [x.pontaria, "de verdade"]]:
		x.pontaria = modo[0]
		var certas := 0
		var brancas := 0
		var com_bola := 0
		for n in 300:
			x.fis.zerar()
			for i in F.N:
				x.fis.viva[i] = 1 if i < 3 + n % 4 else 0
				x.fis.p[i] = x.fis.vaga(maxi(i, 1), Vector2(x._rng.randf_range(-1.0, 1.0), x._rng.randf_range(-0.45, 0.45)))
			x.fis.p[0] = x.fis.vaga(0, x.fis.p[0])
			com_bola += 1 if x.melhor_tacada()[2] else 0
			x.sortear_tacada()
			x.fis.tacada(Vector2.from_angle(x.angulo), x._vel)
			while not x.fis.parada:
				x.fis.passo()
			brancas += x.fis.caiu[0]
			certas += 1 if Array(x.fis.caiu).slice(1).has(1) else 0
		print("      Gustavo %s: %d%% (com bola na mira %d%%, branca %d%%)" % [modo[1], certas / 3, com_bola / 3, brancas / 3])
		if modo[0] < 1.0:
			ok(certas > 300 * 0.36 and certas < 300 * 0.54, "acerta perto de 45%")
	x.free()

## Joga com o dedo até acabar. boa = mira para encaçapar; senão, dá um toquinho para o lado errado.
func robo(boa: bool, treme := 0.0) -> void:
	await get_tree().process_frame
	while s.jogando():
		await get_tree().process_frame
		if s.estado == Sinuca.MIRA and s._cam_t >= 1.0:
			var t := s.melhor_tacada()
			var ang: float = t[0] + randfn(0.0, treme) if boa else (Vector2.ZERO - s.fis.p[0]).angle() + 2.8
			await mira(ang)
			var forca := pow(clampf((float(t[1]) - 0.35) / 3.95, 0.02, 1.0), 1.0 / 1.6) if boa else 0.12
			var antes := s.tacadas
			await bate(forca)
			await espera(0.4)
			if s.jogando() and s.tacadas != antes + 1:
				ok(false, "a tacada com o dedo saiu")
				return

func _ready() -> void:
	seed(5)
	RenderingServer.render_loop_enabled = false  # com janela (para testar o mouse), nem precisa desenhar
	fisica()
	pontaria()
	get_window().size = Vector2i(1280, 720)      # sem tela, a janela nasce quadrada
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await espera(0.5)
	for a in mundo.get_children():
		if a is Abertura:
			a.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	Estado.minuto = 1106
	mundo.situar_tudo()
	mundo.jogador.position = Vector3(-8.0, 0.02, -5.7)
	mundo.jogador.virar_para(0.5, -0.4)
	await espera(1.0)
	s = Sinuca.new()
	s.mundo = mundo
	mundo.add_child(s)
	s.momento.connect(func(n): momentos.append(n))
	var antes := foto_do_mundo()
	var minuto := Estado.minuto

	# desistir em cada pedaço da partida
	s.semente = 3
	s.momento.connect(func(n): if n == "desistiu": s.desistir())      # chamar de novo não pode dar volta
	s.acabou.connect(func(_v): momentos.append("acabou"))
	for quando in ["na chegada", "com o taco puxado", "com as bolas rolando", "na vez do Gustavo"]:
		momentos.clear()
		s.jogar()
		if quando != "na chegada":
			await espera(1.5)
			ok(get_viewport().get_camera_3d() == s._cam and not mundo.jogador.livre, "a câmera é a da mesa")
			if quando == "com o taco puxado":
				var p := (s._trilho()[0] as Vector2)
				toque(1, p, true)
				arrasta(1, p + Vector2(0, 150), Vector2(0, 150))
				await espera(0.2)
				ok(s.forca > 0.6, "puxar dá força (%.2f)" % s.forca)
				arrasta(1, p + Vector2(0, 5), Vector2(0, -145))
				toque(1, p, false)
				await espera(0.3)
				ok(s.estado == Sinuca.MIRA and s.tacadas == 0, "voltar ao zero cancela")
				toque(1, p, true)
				arrasta(1, p + Vector2(0, 150), Vector2(0, 150))
			else:
				await mira((Vector2.ZERO - s.fis.p[0]).angle() + 2.8)
				await bate(0.1)
				while s.estado != (Sinuca.ROLANDO if quando == "com as bolas rolando" else Sinuca.PENSA):
					await get_tree().process_frame
				await espera(0.3)
		if quando == "com as bolas rolando":     # pelo botão, com o dedo
			var b := s._botao_sair().get_center()
			toque(0, b, true)
			await get_tree().process_frame
			toque(0, b, false)
		else:
			s.desistir()
		ok(not s.jogando(), "desistir %s encerra na hora" % quando)
		ok(momentos.slice(-2) == ["desistiu", "acabou"] and momentos.count("desistiu") == 1, "avisa \"desistiu\" uma vez, antes de acabar")
		compara(antes, quando)
		await get_tree().process_frame
	ok(mundo.ui._menu == null, "o toque em Sair não chega ao botão de pausa embaixo dele")

	# a branca na caçapa passa a vez e volta ao começo; pausar para a mesa
	momentos.clear()
	s.jogar()
	await espera(1.4)
	s.fis.p[0] = Vector2(-0.95, 0.38)
	await mira((F.BOCAS[3] - s.fis.p[0]).angle())
	await bate(0.4)
	while s.estado != Sinuca.ROLANDO:
		await get_tree().process_frame
	mundo.ui.pausar()
	await get_tree().process_frame
	var ali := s.fis.p.duplicate()
	await espera(0.5)
	ok(s.fis.p == ali and s.estado == Sinuca.ROLANDO, "a pausa para as bolas")
	get_tree().paused = false
	mundo.ui._fechar_menu()
	while s.estado == Sinuca.ROLANDO:
		await get_tree().process_frame
	ok("branca_caiu" in momentos and not "jogador_errou" in momentos and s.vez == 1, "branca na caçapa passa a vez %s" % [momentos])
	ok(s.fis.viva[0] == 1 and s.fis.p[0].distance_to(Sinuca.ARRUMACAO[0]) < 0.2, "e volta ao ponto inicial")
	s.desistir()
	compara(antes, "depois da pausa")
	s.free()                                     # sair da árvore no meio também devolve tudo
	s = Sinuca.new()
	s.mundo = mundo
	mundo.add_child(s)
	s.jogar()
	await espera(1.0)
	mundo.remove_child(s)
	mundo.add_child(s)
	compara(antes, "tirada da árvore no meio")
	s.momento.connect(func(n): momentos.append(n))

	# parado por 40 s, a partida espera
	s.jogar()
	Engine.time_scale = 6.0
	await espera(42.0)
	Engine.time_scale = 1.0
	ok(s.estado == Sinuca.MIRA, "40 s sem mexer: continua esperando")
	# mouse: mira, roda, puxa, bate
	mundo.jogador.no_pc = true
	var ang := s.angulo
	var falso := InputEventMouseButton.new()
	falso.device = InputEvent.DEVICE_ID_EMULATION
	falso.button_index = MOUSE_BUTTON_LEFT
	falso.pressed = true
	s._input(falso)
	ok(not s._mouse_puxando, "clique falso do toque não conta")
	var bt := InputEventMouseButton.new()
	bt.button_index = MOUSE_BUTTON_WHEEL_DOWN
	bt.pressed = true
	s._mouse(bt)
	ok(absf(s.angulo - ang) > 0.001 and absf(s.angulo - ang) < 0.003, "a roda ajusta fino")
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		bt.button_index = MOUSE_BUTTON_LEFT
		s._mouse(bt)
		var mv := InputEventMouseMotion.new()
		mv.relative = Vector2(0, 160)
		s._mouse(mv)
		ok(s.forca > 0.6, "puxar o mouse dá força")
		bt = bt.duplicate()
		bt.pressed = false
		s._mouse(bt)
		await espera(0.3)
		ok(s.tacadas == 1, "soltar bate")
	else:
		print("      (sem captura de mouse aqui: puxar com o mouse não foi testado)")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var esc := InputEventKey.new()
	esc.physical_keycode = KEY_ESCAPE
	esc.pressed = true
	Input.parse_input_event(esc)
	Input.flush_buffered_events()
	ok(not s.jogando(), "Esc sai")
	mundo.jogador.no_pc = antes.get("no_pc", false)
	compara(antes, "depois do Esc")

	# partidas inteiras com o dedo, com o relógio acelerado
	Engine.time_scale = 2.5
	for n in 5:
		momentos.clear()
		s.semente = 11 + n
		segundos = 0.0
		robo(true, 0.0 if n == 0 else 0.02)      # as outras, com mão de gente
		var venceu: bool = await s.jogar()
		print("      partida %d: %s em %.0f s, %d tacadas %s" % [n, "venceu" if venceu else "perdeu", segundos, s.tacadas, momentos])
		ok(venceu == (s.placar[0].size() >= 3) and maxi(s.placar[0].size(), s.placar[1].size()) >= 3, "acaba com 3 bolas de alguém (%d a %d)" % [s.placar[0].size(), s.placar[1].size()])
		ok(segundos < 180.0, "é curta")
		if n == 0:
			ok(venceu, "o robô vence com o dedo")
		compara(antes, "no fim da partida")
		ok(momentos[0] == "comecou", "avisa que começou")
		await espera(0.3)
	s.pontaria = 1.0
	momentos.clear()
	robo(false)
	ok(not await s.jogar() and s.placar[1].size() >= 3, "quem não acerta nada perde %s" % [momentos])
	compara(antes, "na derrota")
	ok("gustavo_encacapou" in momentos and "jogador_errou" in momentos, "os momentos saem para as falas")
	ok(pior_vez > 1.0 and pior_vez <= 4.0, "o Gustavo nunca demora (a mais longa: %.1f s)" % pior_vez)
	ok(Estado.minuto - minuto < 2.0, "a noite esperou")
	print("SINUCA: " + ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
