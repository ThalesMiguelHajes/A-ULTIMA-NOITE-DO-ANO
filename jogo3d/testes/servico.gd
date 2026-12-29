extends Node
## Área de serviço e casa de máquinas: trancas, gerador, painel, medidor, rádio do Mauro e o fim da noite.
## godot --headless --path . --fixed-fps 60 res://testes/servico.tscn
var mundo: Mundo
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

## Usa quando o jogador está livre (de perto, a câmera prende por uns segundos).
func usa(id: String) -> void:
	while not mundo.jogador.livre or not mundo.atento():      # uma coisa de cada vez: passa as frases até poder
		mundo.ui.adiantar()
		await get_tree().process_frame
	mundo.usar(id)

func hora(m: float, noite := 0) -> void:
	Estado.noites = noite
	Estado.minuto = m
	mundo.situar_tudo()

func por(p: Vector3) -> void:
	mundo.jogador.position = p
	await espera(0.3)

## Anda de verdade, com colisão, de um ponto ao outro.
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
	var c := mundo.comodos
	var q := c.maquinas
	# trancada quando Mauro não está; com ele lá dentro, abre
	hora(1150)
	await por(Vector3(10.2, 0.02, -6.05))
	await usa("porta_servico")
	await espera(1.0)
	ok(await anda(Vector3(10.2, 0.02, -6.05), Vector3(12.2, 0.02, -6.05)), "entro no corredor")
	ok(await anda(Vector3(12.2, 0.02, -6.05), Vector3(12.2, 0.02, -13.2)), "o corredor está livre até o fundo")
	await usa("porta_maquinas")
	await espera(1.0)
	ok(c.portas["porta_maquinas"]["abertura"] == 0.0, "sem Mauro, trancada")
	hora(1070)
	ok(Comodos.de(mundo.pessoas["mauro"].position) == "maquinas", "Mauro começa a noite na casa de máquinas")
	await espera(1.0)
	await usa("porta_maquinas")
	await espera(1.0)
	ok(c.portas["porta_maquinas"]["abertura"] > 0.9, "com ele, abre")
	ok(await anda(Vector3(12.2, 0.02, -13.2), Vector3(12.2, 0.02, -15.2)), "entro na casa de máquinas")
	await espera(6.0)
	await usa("porta_maquinas")
	await espera(1.0)
	ok(Estado.tem("atalho-maquinas"), "por dentro, destranco para sempre")
	hora(1150)
	await por(Vector3(12.2, 0.02, -13.2))
	await usa("porta_maquinas")
	await espera(1.0)
	ok(c.portas["porta_maquinas"]["abertura"] > 0.9, "agora abre sem ele")
	# tudo se alcança de algum lugar livre em volta
	Estado.noites = 2
	hora(1150, 2)
	for id: String in ["botas", "varal", "capas", "pegadas", "deposito", "tomada_servico", "gerador", "painel", "medidor", "caderno", "ferramentas", "viga", "relogio_q", "mancha", "alcapao", "planta_antiga", "tomada_maquinas"]:
		var p: Vector3 = mundo.ponto_de(id)
		var achou := ""
		for i in 24:
			var a: Vector3 = p + Vector3(cos(i * TAU / 8), 0, sin(i * TAU / 8)) * [0.9, 1.3, 1.65][i / 8]
			a.y = 0.02
			if Comodos.de(a) != Comodos.de(p) or not _livre(a):
				continue
			mundo.jogador.position = a
			var d: Vector3 = p - a - Vector3(0, 1.58, 0)
			mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
			await espera(0.05)
			if mundo.foco_id == id:
				achou = str(a)
				break
		ok(achou != "", "alcanço %s de %s" % [id, achou])
	for id in ["botas", "pegadas", "viga", "relogio_q", "mancha", "alcapao", "planta_antiga", "caderno"]:
		await usa(id)
		await espera(0.1)
	ok(Estado.tem_todas(["p-bota", "p-pegadas", "p-viga", "p-relogio-q", "p-mancha", "p-alcapao", "p-planta", "p-caderno"]), "cada coisa dá a sua pista")
	# painel e medidor
	await usa("painel")
	await espera(1.0)
	await usa("painel")
	ok(q._setimo and Estado.tem("p-setimo"), "o sétimo disjuntor desliga")
	await usa("medidor")
	ok(not Estado.tem("p-medidor"), "com luz, o medidor ainda não diz nada")
	# rádio do Mauro
	hora(1330)
	await espera(0.2)
	ok(q.peca("radio_mauro").visible, "Mauro leva o rádio com ele")
	await usa("radio_mauro")
	ok(not Estado.tem("p-10473"), "na primeira noite, 104.73 é chiado")
	hora(1330, 1)
	await espera(1.0)
	await usa("radio_mauro")
	ok(Estado.tem("p-10473"), "na segunda, é a conversa do carro")
	hora(1150)
	await por(Vector3(12.2, 0.02, -15.0))
	await espera(0.2)
	ok(not q.peca("radio_mauro").visible, "sem ele, o rádio não está")
	# apagão: Mauro some na nossa frente, o disco gira, o gerador pega
	hora(1362.6, 1)
	await por(Vector3(12.2, 0.02, -15.2))
	await espera(6.0)
	ok(not mundo.pessoas["mauro"].visible and Estado.tem("p-sumiu"), "Mauro some no apagão")
	ok(not q.girando and q._lampadas[1][0].light_energy == 0.0, "o gerador para e a luz some")
	await usa("medidor")
	ok(Estado.tem("p-medidor"), "e o disco continua")
	await usa("gerador")
	await espera(4.0)
	ok(q.girando and q._lampadas[1][0].light_energy > 0.5 and Estado.tem("p-gerador"), "eu ligo o gerador")
	ok(not mundo.recepcao.energia, "o resto da pousada continua no escuro")
	hora(1362.9, 3)
	await espera(14.0)
	ok(q.girando, "na quarta noite ele liga sozinho")
	# Lívia vem procurar Mauro; Beatriz vem atrás
	hora(1366, 1)
	await por(Vector3(8.6, 0.02, -15.2))
	var chegou := false
	for i in 60 * 130:
		await get_tree().process_frame
		if Comodos.de(mundo.pessoas["livia"].position) == "maquinas" and not mundo.pessoas["livia"].andando():
			chegou = true
			break
	ok(chegou, "Lívia chega andando à casa de máquinas às %s" % Estado.hora_texto())
	hora(1393, 1)
	ok(Comodos.de(mundo.pessoas["beatriz"].position) == "servico", "Beatriz no corredor às 23h13")
	while mundo.cenas.ocupada():                 # as três batidas das 23h06
		await get_tree().process_frame
	hora(1436.8, 1)
	await espera(1.5)
	ok(Estado.tem("p-ultimo"), "23h57: a viga estala")
	print("SERVIÇO E MÁQUINAS: " + ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)


## Cabe uma pessoa ali?
func _livre(p: Vector3) -> bool:
	var f := CapsuleShape3D.new()
	f.radius = 0.24
	f.height = 1.6
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = f
	q.transform.origin = p + Vector3(0, 0.9, 0)
	q.exclude = [mundo.jogador.get_rid()]
	return mundo.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()
