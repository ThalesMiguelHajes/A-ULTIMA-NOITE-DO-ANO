extends Node
## O depósito e a Lanterna: bateria, botão e tecla, escuro, chave na capa, estante, porta dos fundos entre noites, cena do Mauro.
## godot --headless --path . --fixed-fps 60 res://testes/deposito.tscn
var mundo: Mundo
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func livre() -> void:
	while not mundo.jogador.livre or not mundo.atento():
		mundo.ui.adiantar()
		mundo.jogador.afastar()
		await get_tree().process_frame

func usa(id: String) -> void:
	await livre()
	mundo.usar(id)

func hora(m: float, noite := 0) -> void:
	Estado.noites = noite
	Estado.minuto = m
	mundo.situar_tudo()

func por(p: Vector3) -> void:
	mundo.jogador.position = p
	await espera(0.3)

func olha(p: Vector3, alvo: Vector3) -> void:
	mundo.jogador.position = p
	var d := alvo - p - Vector3(0, 1.6, 0)
	mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
	await espera(0.4)

func anda(a: Vector3, b: Vector3) -> bool:
	mundo.jogador.position = a
	for i in 60 * 5:
		var d := b - mundo.jogador.position
		d.y = 0
		if d.length() < 0.25:
			return true
		mundo.jogador.velocity = d.normalized() * 2.0
		mundo.jogador.move_and_slide()
		await get_tree().physics_frame
	return false

func tecla(k: Key) -> void:
	for desce in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = desce
		get_viewport().push_input(e, true)
		await get_tree().process_frame

func dedo(p: Vector2) -> void:
	for desce in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = p
		e.pressed = desce
		get_viewport().push_input(e, true)
		await get_tree().process_frame

func _solto(p: Vector3) -> bool:
	var forma := CapsuleShape3D.new()
	forma.radius = 0.26
	forma.height = 1.6
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = forma
	q.transform = Transform3D(Basis(), Vector3(p.x, 0.95, p.z))
	q.exclude = [mundo.jogador.get_rid()]
	return mundo.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()

func _alcanca(id: String) -> bool:
	var p := mundo.ponto_de(id)
	for r in [0.8, 1.1, 1.4, 1.65]:
		for i in 12:
			var a := p + Vector3(cos(i * TAU / 12), 0, sin(i * TAU / 12)) * r
			a.y = 0.02
			if Comodos.de(a) != "deposito" or not _solto(a):
				continue
			mundo.jogador.position = a
			var d := p - a - Vector3(0, 1.58, 0)
			mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
			await espera(0.05)
			if mundo.foco_id == id:
				return true
	return false

## Espalha a partir da porta, de palmo em palmo, sem atravessar nada.
func _ate_o_fundo() -> bool:
	var visto := {}
	var fila := [Vector2i(0, 0)]
	while not fila.is_empty():
		var c: Vector2i = fila.pop_back()
		var p := Vector3(9.9 + c.x * 0.12, 0, -11.95 + c.y * 0.12)
		if visto.has(c) or Comodos.de(p) != "deposito" or not _solto(p):
			continue
		visto[c] = true
		for v in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			fila.append(c + v)
	for alvo in [Vector2(5.4, -11.8), Vector2(6.6, -12.95), Vector2(6.8, -11.2), Vector2(9.45, -13.0)]:
		var sim := false
		for c: Vector2i in visto:
			sim = sim or Vector2(9.9 + c.x * 0.12, -11.95 + c.y * 0.12).distance_to(alvo) < 0.2
		if not sim:
			print("  não chega em ", alvo)
			return false
	return true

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
	mundo.noite1.set_process(false)
	mundo.cenas.cancelar()
	mundo.ui.em_cena(false)
	var c := mundo.comodos
	var d := c.deposito
	var l := mundo.lanterna

	# a lanterna: sem bateria não há botão nem tecla
	hora(1150)
	await por(Vector3(0.7, 0.02, -2.2))
	await livre()
	await tecla(KEY_F)
	ok(not l.botao.visible and not mundo.lanterna_acesa(), "sem bateria, nem botão nem tecla F")
	await usa("gaveta")
	ok(Estado.tem("lanterna") and Estado.fatos.has("leva-lanterna"), "a gaveta de perdidos dá a bateria")
	await espera(0.5)
	ok(l._gaveta.position.z < l._gaveta_quieta.z - 0.2, "a gaveta corre")
	await livre()
	await espera(1.5)
	ok(l._gaveta.position.is_equal_approx(l._gaveta_quieta), "e fecha quando o texto passa")
	ok(l.botao.visible, "aparece o botão")
	await tecla(KEY_F)
	ok(mundo.lanterna_acesa(), "F acende")
	await get_tree().process_frame
	ok(mundo._lanterna.visible, "e a luz existe")
	await tecla(KEY_F)
	ok(not mundo.lanterna_acesa(), "F apaga")
	var yaw := mundo.jogador.rotation.y
	await dedo(l.botao.get_global_rect().get_center())
	ok(mundo.lanterna_acesa(), "o dedo no botão acende, uma vez só")
	await dedo(l.botao.get_global_rect().get_center())
	ok(not mundo.lanterna_acesa() and is_equal_approx(yaw, mundo.jogador.rotation.y), "e apaga, sem mexer a câmera")
	ok(not l.botao.get_global_rect().intersects(mundo.celular._botao.get_global_rect()) and not l.botao.get_global_rect().intersects(mundo.inventario.botao.get_global_rect()) and get_viewport().get_visible_rect().encloses(l.botao.get_global_rect()), "o botão cabe e não cobre o do celular")
	mundo.celular.abrir()
	await espera(0.5)
	ok(not l.botao.visible, "com o celular aberto, o botão some")
	mundo.celular.fechar()
	await espera(0.6)

	# trancado; a chave só está na capa depois que o Mauro sai
	hora(1070)
	ok(not d._chave.visible, "cedo, a chave está com o Mauro")
	hora(1150)
	await por(Vector3(12.2, 0.02, -11.95))
	await usa("porta_deposito")
	await espera(0.8)
	ok(c.portas["porta_deposito"]["abertura"] == 0.0, "sem chave, trancado")
	ok(not await anda(Vector3(12.2, 0.02, -11.95), Vector3(10.0, 0.02, -11.95)), "e a porta segura")
	await olha(Vector3(12.4, 0.02, -8.47), d._chave.global_position)
	await livre()
	await espera(0.1)
	ok(mundo.foco_id == "chave_deposito", "o barbante aparece na capa (%s)" % mundo.foco_id)
	await usa("chave_deposito")
	ok(Estado.fatos.has("leva-chave-deposito") and Estado.tem("p-chave-deposito") and not d._chave.visible, "peguei a chave")
	await por(Vector3(12.2, 0.02, -11.95))
	await usa("porta_deposito")
	await espera(1.0)
	ok(await anda(Vector3(12.2, 0.02, -11.95), Vector3(9.8, 0.02, -11.95)), "com a chave, entro")
	await por(Vector3(8.6, 0.02, -11.6))
	ok(Comodos.de(mundo.jogador.position) == "deposito" and c._salas["deposito"].visible and not c._salas["cozinha"].visible, "só se desenha o depósito e o que o vão mostra")
	ok(Estado.lugares.has("deposito"), "o mapa ganha o depósito")

	# escuro
	await espera(5.5)
	ok(c.portas["porta_deposito"]["abertura"] == 0.0 and not c._salas["servico"].visible, "a porta fecha sozinha")
	ok(d.claro < 0.1 and mundo._env.ambient_light_energy < 0.03, "é um breu (%.3f)" % mundo._env.ambient_light_energy)
	await livre()
	await olha(Vector3(5.4, 0.02, -11.8), Vector3(4.55, 0.98, -12.57))
	ok(mundo.foco_id in ["apalpar", ""], "no escuro não se acha nada (%s)" % mundo.foco_id)
	await tecla(KEY_F)
	await espera(0.2)
	ok(mundo.foco_id == "perdidos_d", "com a lanterna, sim (%s)" % mundo.foco_id)

	# tudo o que se examina responde, e cabe na tela
	var antes := Estado.marcas.size()
	for x in [["caixas_anos", ""], ["caixa_ano", "p-confete"], ["letreiro_ano", ""], ["cadeiras_d", ""], ["globo", ""], ["tacas_d", ""], ["perdidos_d", "p-achados"], ["lanternas_d", ""],
			["socorro_d", ""], ["cobertores_d", ""], ["caixote_d", "p-caixote"], ["ferramentas_d", ""], ["janela_d", ""], ["lampadas_d", ""], ["tubos_d", "p-tubo"], ["interruptor_d", ""]]:
		await usa(x[0])
		await get_tree().process_frame
		if not mundo.ui.falando() or (x[1] != "" and not Estado.tem(x[1])):
			ok(false, "%s não responde" % x[0])
	ok(Estado.marcas.size() == antes + 4, "dezesseis coisas para examinar, quatro pistas")
	await livre()

	# tudo se alcança de algum lugar livre
	for id: String in ["interruptor_d", "caixas_anos", "caixa_ano", "letreiro_ano", "cadeiras_d", "globo", "tacas_d", "perdidos_d", "lanternas_d", "socorro_d", "cobertores_d", "caixote_d",
			"ferramentas_d", "janela_d", "lampadas_d", "tubos_d", "lata_1", "lata_2", "calco"]:
		ok(await _alcanca(id), "alcanço %s" % id)
	ok(_ate_o_fundo(), "dá para andar da porta até o fundo, dos dois lados")

	# a estante: peso, calço, lado certo
	await por(Vector3(8.9, 0.02, -12.4))
	await usa("estante_fundos")
	ok(d.empurroes == 0, "com as latas, nem se mexe")
	await usa("lata_1")
	await usa("lata_2")
	await usa("estante_fundos")
	ok(d.empurroes == 0, "com o calço, trava")
	await usa("calco")
	await por(Vector3(8.4, 0.02, -12.9))
	await usa("estante_fundos")
	ok(d.empurroes == 0, "do lado errado, não vai")
	ok(not mundo._vale("tranca_fundos"), "a barra ainda está fora de alcance")
	await por(Vector3(10.5, 0.02, -13.4))
	for i in 3:
		await usa("estante_fundos")
		await espera(0.8)
	ok(Estado.fatos.has("estante-fora") and absf(d._estante.position.x - (d._casa[d._estante].x - Deposito.ANDA)) < 0.01, "três empurrões, e a porta aparece")
	ok(not Estado.tem("atalho-deposito"), "mas ainda tem a barra")
	await por(Vector3(9.5, 0.02, -13.2))
	await usa("tranca_fundos")
	await espera(1.2)
	ok(Estado.tem("atalho-deposito") and c.portas["porta_fundos"]["abertura"] > 0.9, "a barra sai e a porta abre")
	ok(await anda(Vector3(9.45, 0.02, -13.0), Vector3(9.45, 0.02, -15.0)), "passo para a casa de máquinas")

	# a noite recomeça: a chave volta para o Mauro, o atalho fica
	mundo.celular.lanterna(false)
	Estado.recomecou.disconnect(mundo._fim_da_noite)
	Estado.recomecar_noite()
	Estado.minuto = 1150
	mundo.situar_tudo()
	mundo.jogador.livre = true
	mundo.jogando = true
	ok(Estado.noites == 1 and not Estado.fatos.has("leva-chave-deposito") and not Estado.fatos.has("leva-lanterna") and Estado.tem("lanterna"), "outra noite: sem chave, com a Lanterna")
	ok(d._chave.visible and d._fora() and d._estante.position.x < 7.7, "a chave está na capa, a estante continua fora do caminho")
	await por(Vector3(12.2, 0.02, -11.95))
	await usa("porta_deposito")
	await espera(0.8)
	ok(c.portas["porta_deposito"]["abertura"] == 0.0, "pela frente, trancado de novo")
	await por(Vector3(9.45, 0.02, -15.0))
	await usa("porta_fundos")
	await espera(1.0)
	ok(await anda(Vector3(9.45, 0.02, -15.0), Vector3(9.45, 0.02, -12.8)), "pelos fundos, entro")
	mundo.celular.lanterna(true)
	await usa("lanternas_d")
	ok(d._esquecida.visible and Estado.tem("p-lanterna"), "uma das lanternas já estava acesa")
	await por(Vector3(10.2, 0.02, -11.95))
	await usa("porta_deposito")
	await espera(1.0)
	ok(c.portas["porta_deposito"]["abertura"] > 0.9, "por dentro, a porta da frente abre")
	hora(1150, 3)
	await usa("tacas_d")
	ok(Estado.tem("p-tacas") and d._tacas.filter(func(x): return x.visible).size() == 8, "na quarta noite, as caixas de taças se multiplicaram")
	hora(1150, 9)
	await espera(0.2)
	ok(d._tacas.all(func(x): return x.visible) and _ate_o_fundo(), "e com todas elas ainda se passa")
	hora(1150, 3)
	await por(Vector3(0.7, 0.02, -2.2))
	await usa("gaveta")
	ok(Estado.fatos.has("leva-lanterna"), "a bateria também voltou para a gaveta")
	await livre()

	# Mauro, 18h05 às 18h20
	mundo.celular.lanterna(false)
	var m: Pessoa = mundo.pessoas["mauro"]
	hora(1084)
	mundo.jogador.position = Vector3(12.9, 0.02, -7.0)
	Estado.correndo = false
	Estado.minuto = 1085
	mundo._minuto(1085)
	var visto := false
	for i in 60 * 25:
		visto = visto or c.portas["porta_deposito"]["aberta"]
		if Comodos.de(m.position) == "deposito" and not m.andando():
			break
		await get_tree().process_frame
	ok(visto and d.mauro_la() and not m.andando(), "Mauro anda até o depósito, e a porta abre para ele")
	await espera(0.3)
	ok(d._lampiao.position.y == 0.0 and m.carga == d._caixa, "lampião no chão, caixa nos braços")
	await por(Vector3(12.2, 0.02, -11.95))
	await usa("porta_deposito")
	await espera(1.0)
	ok(await anda(Vector3(12.2, 0.02, -11.95), Vector3(10.2, 0.02, -11.95)), "com ele lá, não está trancado")
	ok(d.iluminado(), "com o lampião dá para ver")
	Estado.minuto = 1090
	await livre()
	mundo.noite1._folga = 0.0
	Estado.correndo = true
	mundo.noite1.set_process(true)
	for i in 60 * 6:
		if mundo.cenas.ativa == "mauro-deposito":
			break
		await get_tree().process_frame
	ok(mundo.cenas.ativa == "mauro-deposito", "a cena começa sozinha")
	Estado.laco("mauro", 5)
	var escolheu := false
	for i in 60 * 120:
		if mundo.cenas.ativa == "":
			break
		if not mundo.cenas._opcoes.is_empty() and not escolheu:
			escolheu = true
			ok(mundo.cenas._opcoes.size() == 4, "quatro saídas")
			mundo.cenas._escolhida = 1
		elif i % 20 == 0:
			mundo.ui.adiantar()
		await get_tree().process_frame
	mundo.noite1.set_process(false)
	ok(escolheu and mundo.cenas.ativa == "" and Estado.fatos.has("leva-chave-deposito"), "pedi a chave, e ele deu")
	await livre()
	await espera(0.3)
	ok(m.carga == null and d._caixa.visible, "ele larga a caixa")
	Estado.correndo = false
	Estado.minuto = 1100
	mundo._minuto(1100)
	Estado.minuto = 1101
	mundo._minuto(1101)
	await espera(6.0)
	ok(not d.mauro_la() and not d._chave.visible, "ele sai, e a chave está comigo")
	hora(1200)
	await espera(0.1)
	ok(not d._lampiao.visible and m.carga == null, "depois não sobra lampião")
	print("DEPÓSITO: %s" % ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
