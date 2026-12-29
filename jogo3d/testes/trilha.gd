extends Node
## Trilha, lago, antena e obra.
## godot --headless --path . --fixed-fps 60 res://testes/trilha.tscn -- --parte=andar|borda|coisas|cenas|fim
var mundo: Mundo
var tri: Trilha
var falhas := 0
var parte := "coisas"
var quer := []
var acerta := true

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func hora(m: float) -> void:
	Estado.minuto = m
	mundo.situar_tudo()

## Passa os minutos um a um, como no jogo.
func ate(m: int) -> void:
	while mundo.cenas.ocupada():
		await get_tree().process_frame
	while Estado.hora() < m:
		Estado.minuto = float(Estado.hora() + 1)
		Estado.minuto_mudou.emit(Estado.hora())

func por(p: Vector3, olha := Vector3.INF) -> void:
	mundo.jogador.position = p
	mundo.jogador.velocity = Vector3.ZERO
	if olha != Vector3.INF:
		var d := olha - p - Vector3(0, 1.6, 0)
		mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
	await espera(0.3)

func calado() -> void:
	while not mundo.atento():
		mundo.ui.adiantar()
		await get_tree().process_frame

func usa(id: String) -> void:
	await calado()
	ok(mundo._vale(id), "dá para usar %s" % id)
	mundo.usar(id)
	await get_tree().process_frame

func dedo(p: Vector2, desce: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.position = p
	e.pressed = desce
	get_viewport().push_input(e, true)

func arrasta(p: Vector2, r: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.position = p
	e.relative = r
	get_viewport().push_input(e, true)

## Anda em linha reta com o corpo de verdade, na velocidade de verdade, vários passos por quadro. Diz se chegou.
func reto(alvo: Vector3, seg := 14.0, chega := 0.45) -> bool:
	var j := mundo.jogador
	j.sentado = true                              # o corpo é do teste
	var antes := j.global_position
	var preso := 0
	for q in int(seg * 60 / 20):
		await get_tree().physics_frame
		for i in 20:
			var d := Vector2(alvo.x - j.global_position.x, alvo.z - j.global_position.z)
			if d.length() < chega:
				j.sentado = false
				return true
			d = d.normalized() * Jogador.VELOCIDADE
			j.velocity = Vector3(d.x, 0.0 if j.is_on_floor() else j.velocity.y - 9.8 / 60.0, d.y)
			j.move_and_slide()
		preso = preso + 1 if antes.distance_to(j.global_position) < 0.15 else 0
		antes = j.global_position
		if preso > 6:
			break
	j.sentado = false
	return false

func onde() -> String:
	return "(%.1f, %.2f, %.1f)" % [mundo.jogador.position.x, mundo.jogador.position.y, mundo.jogador.position.z]

func trajeto(nome: String, pontos: Array) -> bool:
	for p: Vector3 in pontos:
		if not await reto(p):
			ok(false, "%s: parou em %s indo para %s" % [nome, onde(), p])
			return false
	ok(true, nome)
	return true

func nos(l: Array) -> Array:
	return l.map(func(n): return Trilha.CAMINHOS[n][0])

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--parte="):
			parte = a.get_slice("=", 1)
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await espera(0.5)
	for a in mundo.get_children():
		if a is Abertura:
			a.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	tri = mundo.trilha
	await call("_" + parte)
	print("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas)
	get_tree().quit(falhas)


# ---------------------------------------------------------------- a pé

func _outra_noite() -> void:
	Estado.noites = 1
	Estado.dar("noite-2")

func _andar() -> void:
	_outra_noite()
	hora(1100)
	Estado.correndo = false
	await por(nos(["t_entrada"])[0] + Vector3(0, 0.1, 0))
	await trajeto("da entrada ao lago, pelo tronco", nos(["t_pedra", "t_tronco"]) + [Trilha.TRONCO_A, Trilha.TRONCO_B] + nos(["t_margem", "t_lago", "t_lago2", "t_deque"]) + [Vector3(-59.4, -0.27, -9.0)])
	ok(mundo.jogador.position.y > -0.4, "em cima do deque, na ponta (%s)" % onde())
	await trajeto("do deque aos chalés", nos(["t_deque", "t_lago2", "t_lago3"]))
	await trajeto("pelo riacho, sem o tronco", nos(["t_lago3", "t_lago2", "t_lago", "t_margem"]) + [Vector3(-44.0, 0, -22.6), Vector3(-41.8, 0, -23.7), Vector3(-39.4, 0, -26.2)] + nos(["t_tronco", "t_pedra"]))
	await trajeto("a volta da mochila", nos(["t_oeste", "t_oeste2", "t_poste"]))
	await trajeto("a volta do guarda-chuva", nos(["t_leste2", "t_leste", "t_pedra", "t_leste", "t_leste2", "t_poste"]))
	await trajeto("a antena e o mirante", nos(["t_curva", "t_mirante"]) + [Vector3(-10.4, 1.2, -30.2)] + nos(["t_mirante", "t_curva", "t_antena", "t_antena2"]))
	ok(not await reto(TORRE_DENTRO, 6.0), "a cerca da torre está fechada")
	await trajeto("em volta da cerca", nos(["t_antena2"]))
	ok(not await reto(Vector3(12.6, 2.2, -41.2), 6.0), "o portão da mata está fechado")
	await trajeto("de volta à obra", nos(["t_antena", "t_curva", "t_poste", "t_obra", "t_chapa"]))
	ok(not await reto(nos(["t_patio"])[0], 5.0), "o tapume está fechado")
	await trajeto("o andaime", nos(["t_chapa", "t_obra"]) + [Vector3(-20.9, 1.4, -48.75)])
	# pelo outro lado do lago só se chega ao barranco
	await por(nos(["t_lago"])[0] + Vector3(0, 0.1, 0))
	await trajeto("a praia", nos(["t_praia"]) + [Vector3(-53.4, -0.3, -33.0)])
	ok(not await reto(nos(["t_barranco"])[0], 5.0), "o barranco não se sobe (%s)" % onde())
	ok(mundo._vale("t_barranco"), "e ele diz por quê")
	# tudo aberto
	for id in ["atalho-antena", "atalho-tela", "atalho-tapume", "atalho-prancha"]:
		Estado.dar(id)
	Estado.fato("antena-aberta")
	mundo.situar_tudo()
	await espera(0.2)
	await por(nos(["t_chapa"])[0] + Vector3(0, 0.1, 0))
	await trajeto("tapume, obra por dentro", nos(["t_patio", "t_predio", "t_dentro"]))
	ok(Trilha.coberto(mundo.jogador.position) and mundo.coberto(mundo.jogador.position), "não chove debaixo da laje")
	await trajeto("da obra ao lago pela prancha", nos(["t_predio", "t_patio", "t_oeste_obra", "t_norte", "t_norte2", "t_barranco"]) + [Vector3(-53.05, 0, -32.6)] + nos(["t_praia", "t_lago"]))
	await trajeto("e de volta, subindo", nos(["t_praia"]) + [Vector3(-53.05, 0, -32.6)] + nos(["t_barranco", "t_norte2"]))
	await por(nos(["t_antena"])[0] + Vector3(0, 0.1, 0))
	await trajeto("dentro da cerca da torre", [Vector3(2.0, 2.5, -42.2), TORRE_DENTRO, Vector3(2.0, 2.5, -42.2)])
	await trajeto("o caminho de trás até o estacionamento", nos(["t_antena2"]) + [Vector3(8.7, 2.4, -43.5), Vector3(10.6, 2.35, -42.4), Vector3(12.6, 2.2, -41.2)] + nos(["t_faixa2"]) + [Vector3(18.8, 0.5, -27), Vector3(19.3, -0.2, -15)] + nos(["t_faixa"]) + [Vector3(17.6, -0.4, 4.5), Vector3(16.6, -0.4, 8.4), Vector3(13.0, -0.4, 8.5), Vector3(4.0, -0.4, 9.5)])
	# a distância, em minutos do jogo, do ponto mais longe até a recepção
	var g := mundo.comodos
	var m := 0.0
	var antes: Vector3 = nos(["t_dentro"])[0]
	for p: Vector3 in nos(["t_predio", "t_patio", "t_chapa", "t_obra", "t_poste", "t_oeste2", "t_oeste", "t_pedra", "t_entrada"]) + [Vector3(-30, -0.45, -14), Vector3(-14, -0.45, 8), Vector3(0, 0, 4)]:
		m += antes.distance_to(p)
		antes = p
	ok(m / 9.3 < 20.0 and g != null, "da obra à varanda: %.0f m, %.0f minutos da noite" % [m, m / 9.3])

const TORRE_DENTRO := Vector3(2.0, 2.5, -44.6)


## Encosta em toda a borda, de todos os lados: ninguém cai do mundo, ninguém fica sem volta.
func _borda() -> void:
	_outra_noite()
	hora(1100)
	Estado.correndo = false
	for id in ["atalho-antena", "atalho-tela", "atalho-tapume", "atalho-prancha"]:
		Estado.dar(id)
	Estado.fato("antena-aberta")
	mundo.situar_tudo()
	mundo.set_process(false)
	await espera(0.2)
	var j := mundo.jogador
	var linhas := []
	var c := Trilha.CAMINHOS
	for n: String in c:
		for v in c[n].slice(1):
			if c.has(v):
				linhas.append([c[n][0], c[v][0]])
	linhas.append_array([[Vector3(12.6, 2.2, -41.2), Vector3(17, 1.4, -36)], [Vector3(17.6, -0.4, 4.5), Vector3(16.6, -0.4, 8.0)], [Vector3(-19.5, 1.4, -56), Vector3(-19.5, 1.4, -61)], [Vector3(-34.6, 1.4, -61), Vector3(-34.6, 1.4, -53)], [Vector3(-56, -0.27, -9), Vector3(-60, -0.27, -9)]])
	j.sentado = true
	var n := 0
	var caiu := []
	var preso := []
	var longe := 0.0
	for l: Array in linhas:
		var passos := maxi(1, int(l[0].distance_to(l[1]) / 2.2))
		for k in passos:
			var o: Vector3 = l[0].lerp(l[1], (k + 0.5) / passos)
			await get_tree().physics_frame
			o.y = tri.chao(o + Vector3(0, 0.6, 0)) + 0.06
			for g in 10:
				var dir := Vector3.FORWARD.rotated(Vector3.UP, TAU * g / 10.0 + k)
				j.global_position = o
				j.velocity = Vector3.ZERO
				await get_tree().physics_frame
				for i in 260:
					_passo(dir)
				n += 1
				var p := j.global_position
				longe = maxf(longe, Vector2(p.x - o.x, p.z - o.z).length())
				if p.y < -1.35 or tri._raio(p + Vector3(0, 0.6, 0), p - Vector3(0, 1.2, 0)).is_empty():
					caiu.append("%s de %s" % [onde(), o.snapped(Vector3.ONE * 0.1)])
					continue
				# e consegue sair dali: em alguma direção anda dois metros
				var sai := false
				for h in [g + 5, g + 4, g + 6, g + 3, g + 7]:
					j.global_position = p
					j.velocity = Vector3.ZERO
					var d2 := Vector3.FORWARD.rotated(Vector3.UP, TAU * h / 10.0 + k)
					for i in 90:
						_passo(d2)
					if Vector2(j.global_position.x - p.x, j.global_position.z - p.z).length() > 1.5:
						sai = true
						break
				if not sai:
					preso.append("(%.1f, %.2f, %.1f)" % [p.x, p.y, p.z])
	j.sentado = false
	ok(caiu.is_empty(), "%d empurrões contra a borda e ninguém caiu do mundo %s" % [n, caiu.slice(0, 8)])
	ok(preso.is_empty(), "ninguém ficou preso %s" % [preso.slice(0, 10)])
	print("      mais longe que se foi num empurrão: %.1f m" % longe)

func _passo(dir: Vector3) -> void:
	var j := mundo.jogador
	j.velocity = Vector3(dir.x * Jogador.VELOCIDADE, 0.0 if j.is_on_floor() else j.velocity.y - 9.8 / 60.0, dir.z * Jogador.VELOCIDADE)
	j.move_and_slide()


# ---------------------------------------------------------------- o que se examina

func _coisas() -> void:
	_outra_noite()
	hora(1100)
	Estado.correndo = false
	var t := mundo.itens
	var meus: Array = t.keys().filter(func(id: String): return id.begins_with("t_"))
	ok(meus.size() >= 20, "%d coisas para examinar" % meus.size())
	# em pé ao lado, olhando: o foco acha cada uma
	for x: Array in [["t_pegadas", Vector3(-29.0, -0.2, -18.6)], ["t_pedra", Vector3(-26.7, 0.5, -27.6)], ["t_mochila", Vector3(-31.2, 1.0, -35.4)], ["t_guarda_chuva", Vector3(-19.6, 1.2, -35.2)],
			["t_poste", Vector3(-25.0, 1.2, -42.6)], ["t_placa", Vector3(-23.2, 1.25, -42.2)], ["t_fita", Vector3(-23.3, 1.3, -45.3)], ["t_galocha", Vector3(-10.2, 1.2, -29.8)],
			["t_nadar", Vector3(-49.8, -0.4, -7.0)], ["t_tabua", Vector3(-58.4, -0.27, -9.1)], ["t_banco", Vector3(-58.1, -0.27, -9.0)], ["t_pesca", Vector3(-57.4, -0.27, -9.0)], ["t_barco", Vector3(-57.0, -0.27, -9.5)],
			["t_agua", Vector3(-55.5, -0.27, -8.4)], ["t_forca", Vector3(-0.8, 2.5, -41.3)], ["t_embargo", Vector3(-27.2, 1.4, -49.6)], ["t_tapume", Vector3(-30.3, 1.4, -49.9)], ["t_portao_alto", Vector3(8.8, 2.45, -43.6)],
			["t_portao_baixo", Vector3(13.7, -0.4, 8.5)]]:
		await _acha(x[0], x[1])
	Estado.fato("antena-aberta")
	mundo.situar_tudo()
	for x: Array in [["t_receptor", Vector3(1.3, 2.5, -44.5)], ["t_ponteiros", Vector3(2.7, 2.5, -44.5)], ["t_p2", Vector3(2.7, 2.5, -44.4)], ["t_escada", Vector3(2.0, 2.5, -44.5)]]:
		await _acha(x[0], x[1])
	for x: Array in [["t_mesa", Vector3(-28.8, 1.4, -59.0)], ["t_diario", Vector3(-28.0, 1.4, -59.0)], ["t_cinco", Vector3(-27.0, 1.4, -59.0)], ["t_armario", Vector3(-31.6, 1.4, -56.6)], ["t_chapa", Vector3(-30.2, 1.4, -58.2)], ["t_lampada", Vector3(-29.6, 1.4, -57.0)]]:
		await _acha(x[0], x[1])
	Estado.fatos.erase("antena-aberta")
	mundo.situar_tudo()

	# o pé de cabra e o tapume
	await por(Vector3(-30.3, 1.45, -49.9), Vector3(-30.1, 2.7, -51))
	await usa("t_tapume")
	ok(not Estado.tem("atalho-tapume"), "com a mão, a chapa não sai")
	await por(Vector3(-57.0, -0.2, -9.4), Trilha.BARCO)
	await usa("t_barco")
	ok(Estado.fatos.has("leva-pe-de-cabra") and not tri._pe.visible, "o pé de cabra foi para o bolso")
	ok(Inventario.dado("pe-de-cabra")["modelo"] == "trilha/pe_de_cabra", "e o bolso sabe o que ele é")
	await por(Vector3(-30.3, 1.45, -49.9), Vector3(-30.1, 2.7, -51))
	await usa("t_tapume")
	await espera(1.4)
	ok(Estado.tem("atalho-tapume") and await reto(Vector3(-30.4, 1.4, -52.4)), "a chapa girou e dá para passar")
	# a prancha, de cima
	await por(Vector3(-52.6, 1.95, -39.4), Vector3(-53, 1.8, -37.6))
	await usa("t_prancha")
	await espera(1.6)
	ok(Estado.tem("atalho-prancha") and await reto(Vector3(-53.0, 1.7, -37.0)) and await reto(Vector3(-53.05, 0, -32.4)), "a prancha virou rampa")
	# a antena: sem a Faísca não abre
	await por(Vector3(-0.8, 2.55, -41.3), Vector3(-0.75, 3.7, -42.2))
	await usa("t_forca")
	ok(not tri._portoes["cerca"]["aberto"], "sem a Faísca a cerca não abre")
	Estado.dar("p-faisca")
	await usa("t_forca")
	await espera(1.8)
	ok(tri._portoes["cerca"]["aberto"] and await trajeto_ok([Vector3(2.0, 2.5, -42.0), TORRE_DENTRO]), "com a Faísca abre")
	await por(Vector3(1.3, 2.55, -44.5), Vector3(1.3, 3.8, -45.7))
	await usa("t_receptor")
	var s: Sintonia = null
	for n in mundo.get_children():
		if n is Sintonia:
			s = n
	ok(s != null and not mundo.jogador.livre, "a Sintonia abriu na torre")
	for i in 900:
		if not is_instance_valid(s):
			break
		dedo(Vector2(600, 500), true)
		arrasta(Vector2(600, 500), Vector2(clampf(s.certo - s.valor, -0.01, 0.01) * s._tela.size.x * 1.5, 0))
		await get_tree().process_frame
	dedo(Vector2(600, 500), false)
	await espera(1.5)
	ok(Estado.tem("p-torre-radio") and Estado.tem("atalho-antena"), "101.37, e o portão da mata destravou")
	await calado()
	ok(mundo.jogador.livre and tri._portoes["atalho-antena"]["aberto"], "controle de volta")
	await por(Vector3(1.9, 2.55, -44.45), TORRE + Vector3(0, 1.5, 1.2))
	await usa("t_escada")
	await espera(1.5)
	ok(mundo.jogador.position.y > 7.0, "em cima da torre (%s)" % onde())
	for g in 12:
		await por(TORRE + Vector3(-0.75, Trilha.PLATAFORMA + 0.1, 0.85))
		await reto(mundo.jogador.position + Vector3.FORWARD.rotated(Vector3.UP, TAU * g / 12.0) * 4.0, 3.0)
		if mundo.jogador.position.y < 7.0:
			ok(false, "caiu da plataforma: %s" % onde())
	await por(TORRE + Vector3(-0.5, Trilha.PLATAFORMA + 0.1, 0.95), TORRE + Vector3(0, Trilha.PLATAFORMA, 1.2))
	await usa("t_descer")
	await espera(1.5)
	ok(mundo.jogador.position.y < 3.0 and mundo.jogador.livre, "e desce (%s)" % onde())
	# o portão de baixo abre pelo lado da mata
	await por(Vector3(13.8, -0.4, 8.5), Vector3(15, 0.6, 8.2))
	await usa("t_portao_baixo")
	ok(not tri._portoes["atalho-tela"]["aberto"], "do estacionamento o ferrolho não alcança")
	await por(Vector3(16.1, -0.35, 8.4), Vector3(14.9, 0.6, 8.2))
	await usa("t_portao_baixo")
	await espera(1.2)
	ok(await reto(Vector3(13.0, -0.4, 8.5)), "aberto, passa")

	# outra noite: os atalhos ficam, o resto volta
	await calado()
	Estado.fatos.clear()
	Estado.minuto = Estado.INICIO
	mundo.situar_tudo()
	await espera(0.2)
	ok(tri._portoes["atalho-antena"]["aberto"] and tri._portoes["atalho-tela"]["aberto"] and tri._chapa_col.collision_layer == 0 and tri._prancha.rotation.x > 0.3, "atalhos abertos na noite seguinte")
	ok(not tri._portoes["cerca"]["aberto"] and tri._pe.visible, "a cerca fechou e o pé de cabra voltou para o bote")

	# coisas de hora certa
	hora(1200)
	await por(Vector3(-55.5, -0.2, -8.5), Vector3(-55.5, -0.6, -7.0))
	await usa("t_agua")
	ok(not Estado.tem("p-reflexo"), "às 20h a água não mostra a casa")
	hora(1365)
	await usa("t_agua")
	ok(Estado.tem("p-reflexo"), "às 22h45 a casa está acesa na água")
	hora(1220)
	await por(Vector3(-59.0, -0.2, -9.0), tri._margem.position)
	await espera(0.5)
	ok(tri._margem.visible and mundo._vale("t_margem"), "a luz da outra margem")
	await usa("t_margem")
	await espera(0.2)
	ok(not tri._margem.visible and Estado.tem("p-margem"), "apagou")
	hora(1365)
	await por(Vector3(3.6, 2.55, -44.2))
	mundo.jogador.virar_para(0.6, 1.0)
	ok(mundo._vale("t_farol"), "a luz da torre, olhando para cima")
	await usa("t_farol")
	ok(Estado.tem("p-farol"), "acesa no apagão")
	hora(1300)
	Estado.fatos.erase("obra-apagou")
	await por(Vector3(-25.0, 1.5, -47.6))
	await espera(2.0)
	var acesa := tri._luz_obra.light_energy > 0.5
	await por(Vector3(-27.0, 1.5, -56.0))
	await espera(1.0)
	ok(acesa and tri._luz_obra.light_energy < 0.05, "a lâmpada da obra apaga quando se chega")
	# com o jogador longe a mata some, e a casa volta
	await por(Vector3(0, 0.05, 1.5))
	ok(not tri.visible and mundo.exterior.visible, "da recepção não se desenha a mata")
	await por(Vector3(-24.6, 1.3, -41.8))
	ok(tri.visible and not mundo.exterior.visible and not mundo.recepcao.visible, "da mata não se desenha a casa")

const TORRE := Trilha.TORRE

func trajeto_ok(l: Array) -> bool:
	for p in l:
		if not await reto(p):
			return false
	return true

func _acha(id: String, p: Vector3) -> void:
	await calado()
	mundo.jogador.position = p + Vector3(0, 0.1, 0)
	await espera(0.35)
	var alvo: Vector3 = mundo.itens[id]["ponto"].call() if mundo.itens[id]["ponto"] is Callable else mundo.itens[id]["ponto"]
	var d: Vector3 = alvo - mundo.jogador.camera.global_position
	mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
	await espera(0.1)
	mundo._achar_foco()
	ok(mundo.foco_id == id, "foco em %s (%s) de %s" % [id, mundo.foco_id, onde()])


# ---------------------------------------------------------------- as cenas

func _robo() -> void:
	while true:
		await get_tree().process_frame
		var c := mundo.cenas
		if c.ativa == "":
			continue
		if not c._opcoes.is_empty() and c._escolhida < 0:
			await espera(0.15)
			if c._opcoes.is_empty():
				continue
			var qual := c._opcoes.size() - 1
			for i in c._opcoes.size():
				if quer.any(func(q): return q in c._opcoes[i]["texto"]):
					qual = i
			var p: Vector2 = c._opcoes[qual]["ret"].get_center()
			dedo(p, true)
			await get_tree().process_frame
			dedo(p, false)
			await get_tree().process_frame
		elif not c._acao.is_empty() and not c._acao["ok"] and acerta:
			var onde_: Vector2 = c._acao["onde"]
			dedo(onde_, true)
			if Cenas.RUMO.has(c._acao["tipo"]):
				for k in 4:
					arrasta(onde_ + Cenas.RUMO[c._acao["tipo"]] * 30.0 * (k + 1), Vector2.ZERO)
			if c._acao["tipo"] == "segura":
				await espera(c._acao["total"])
			await get_tree().process_frame
			dedo(onde_, false)
		elif not c.olha_livre and c._acao.is_empty():
			dedo(Vector2(640, 200), true)
			dedo(Vector2(640, 200), false)

func passou(id: String, seg := 60.0) -> bool:
	var t := 0.0
	while t < seg and not (Estado.fatos.has("cena:" + id) and not mundo.cenas.ocupada()):
		await get_tree().process_frame
		t += get_process_delta_time()
	return Estado.fatos.has("cena:" + id) and not mundo.cenas.ocupada()

func _cenas() -> void:
	_robo()
	var kim: Pessoa = mundo.pessoas["kim"]
	var leroy: Pessoa = mundo.pessoas["leroy"]
	var mauro: Pessoa = mundo.pessoas["mauro"]
	for x: Array in [[true, "Eu vou na frente", "atravessou-tronco"], [false, "Eu vou na frente", "caiu-no-riacho"], [true, "Vai você", "segurou-kim-tronco"], [false, "Vai você", ""], [true, "Melhor ninguém", ""]]:
		acerta = x[0]
		quer = [x[1], "lago"]
		for f in ["cena:trilha-kim", "atravessou-tronco", "caiu-no-riacho", "segurou-kim-tronco"]:
			Estado.fatos.erase(f)
		await por(Vector3(-20, 0.1, -60))
		mundo.jogador.position = Vector3(-37.6, 0.6, -28.2)
		hora(1145)
		ok(await passou("trilha-kim"), "Kim no tronco: %s, %s" % [x[1], "certo" if acerta else "errado"])
		ok(x[2] == "" or Estado.fatos.has(x[2]), "deu em %s" % x[2])
		await espera(0.4)
		ok(mundo.jogador.livre and not mundo.jogador.sentado, "controle de volta (%s)" % onde())
		ok(mundo.jogador.position.y > -0.1 and tri.chao(mundo.jogador.position) > -0.2, "em terra firme")
		ok(kim.visible and kim.ocupada and kim.andando(), "Kim está indo embora")
	var t := 0.0
	while kim.ocupada and t < 60.0:
		await get_tree().process_frame
		t += get_process_delta_time()
	ok(not kim.ocupada, "Kim retomou a rotina em %.0f s" % t)
	await calado()
	hora(1178)
	ok(not kim.ocupada and kim.position.z > -14.0, "no jantar está na casa (%s)" % kim.position)

	for x: Array in [[true, "segurou-leroy"], [false, "leroy-caiu"]]:
		acerta = x[0]
		quer = ["Que nota"]
		for f in ["cena:trilha-leroy", "segurou-leroy", "leroy-caiu"]:
			Estado.fatos.erase(f)
		mundo.jogador.position = Vector3(-24.4, 1.5, -48.8)
		hora(1298)
		ok(await passou("trilha-leroy") and Estado.fatos.has(x[1]), "Leroy no andaime: %s" % x[1])
		await espera(0.4)
		ok(mundo.jogador.livre and absf(leroy.position.y - tri.chao(leroy.position)) < 0.4, "Leroy pisa no chão (%.2f)" % leroy.position.y)
	await ate(1334)
	await espera(0.3)
	ok(not leroy.ocupada, "Leroy de volta antes da árvore")

	hora(1290)
	await por(Vector3(1.0, 2.55, -41.8))
	await ate(1292)
	await espera(0.2)
	ok(mauro.visible and mauro.position.distance_to(Trilha.MAURO) < 0.6 and tri._portoes["cerca"]["aberto"], "Mauro na torre, a cerca aberta (%s)" % mauro.position)
	await por(Vector3(2.6, 2.55, -43.2))
	mundo.noite1.conversar("mauro")
	ok(await passou("mauro-antena"), "conversa com Mauro na torre")
	await ate(1310)
	await espera(3.0)
	ok(mauro.position.x > 2.5 or mauro.andando(), "Mauro sai pelo lado da mata (%s)" % mauro.position)
	await ate(1317)
	await espera(0.2)
	ok(not mauro.visible, "e some")
	await ate(1321)
	await espera(0.5)
	ok(mauro.position.z > -20.0, "às 22h01 está na casa, como sempre (%s)" % mauro.position)
	# de noite 2 em diante, nada disso
	Estado.noites = 1
	Estado.dar("noite-2")
	Estado.fatos.clear()
	mundo.jogador.position = Vector3(-37.6, 0.6, -28.2)
	hora(1145)
	await espera(1.0)
	ok(not Estado.fatos.has("cena:trilha-kim"), "na segunda noite ninguém vem atrás de mim")


# ---------------------------------------------------------------- o fim, longe

func _fim() -> void:
	_robo()
	quer = []
	var n := 0
	for x: Array in [["deque", Vector3(-59.0, -0.2, -9.0)], ["obra", Vector3(-29.0, 1.5, -57.0)], ["torre", TORRE + Vector3(-0.75, Trilha.PLATAFORMA + 0.1, 0.85)], ["trilha", Vector3(-24.6, 1.3, -41.8)]]:
		await espera(0.3)
		hora(1436)
		mundo.jogador.position = x[1]
		var noite := Estado.noites
		var t := 0.0
		while Estado.noites == noite and t < 150.0:
			await get_tree().process_frame
			t += get_process_delta_time()
		ok(Estado.noites == noite + 1, "%s: a noite acabou como para todos (%.0f s)" % [x[0], t])
		if n == 0:
			ok(Estado.tem("noite-2"), "a primeira noite fechou o ciclo")
		n += 1
		t = 0.0
		while not mundo.jogando and t < 200.0:
			for a in mundo.get_children():
				if a is Abertura:
					a.t = Abertura.FIM
			await get_tree().process_frame
			t += get_process_delta_time()
		ok(mundo.jogando and mundo.jogador.livre and mundo.jogador.position.z > 3.0, "recomeça na frente da pousada (%s)" % onde())
		await get_tree().physics_frame
		ok(mundo.sons._tocadores["agua_lago"].playing and mundo.sons._tocadores["chuva_folhas"].playing, "a água voltou a soar")
