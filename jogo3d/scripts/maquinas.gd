class_name Maquinas
extends Node3D
## Área de serviço e casa de máquinas: gerador, painel, rádio do Mauro e o que mudou ali.
## O gerador é a única coisa que devolve luz depois das 22h43, e só para estes dois cômodos.

const SALAS := ["servico", "maquinas"]

var mundo: Mundo
var comodos: Comodos
var girando := true                   # o gerador
var _lampadas := []                   # [luz, material, energia]
var _setimo := false                  # o disjuntor sem nome, desligado
var _disco := 0.0
var _volta := 0.0
var _t := 0.0
var _noite := 0                       # descarta o que ficou esperando da noite anterior


func montar() -> void:
	for x in [["servico", "lampada_nua", Vector3(12.22, 2.35, -8.9), "#ffd9a0", 0.9, 7.5, true], ["maquinas", "lampada_grade", Vector3(9.75, 2.32, -16.65), "#ffd9a0", 1.2, 7.0, true]]:
		var l := comodos._luz(x[0], x[2], x[3], x[4], x[5], x[6], false)
		var mat: StandardMaterial3D = Pecas.material("mat_lampada").duplicate()
		for g: MeshInstance3D in peca(x[1]).find_children("*", "MeshInstance3D", true, false):
			for i in g.mesh.get_surface_count():
				if g.get_surface_override_material(i) == Pecas.material("mat_lampada"):
					g.set_surface_override_material(i, mat)
		_lampadas.append([l, mat, x[4]])
	for n in ["porta_painel", "tampa", "disjuntor_7", "pendente", "volante", "disco"]:
		comodos._casas[peca(n)] = peca(n).transform
	for lado in ["porta_e", "porta_d"]:
		var no: Node3D = peca("armario_ferramentas").find_child(lado, true, false)
		comodos._casas[no] = no.transform
	var s := mundo.sons
	s.por("gerador", peca("gerador").global_position + Vector3(0, 0.7, 0), 0, true, 1.5)
	s.por("gerador_pega", peca("gerador").global_position + Vector3(0, 0.7, 0), 0, false, 2.0)
	s.por("disjuntor", peca("painel").global_position, 0, false, 1.6)
	s.por("viga_range", Vector3(10.3, 3.0, -17.0), 3, false, 4.0)
	_registrar()


func peca(nome: String) -> Node3D:
	for s: String in SALAS:
		var no: Node3D = comodos._salas[s].find_child(nome, true, false)
		if no:
			return no
	return null


func _em(nome: String, sobe := 0.0, frente := 0.0) -> Vector3:
	var no := peca(nome)
	return no.global_position + Vector3(0, sobe, 0) + no.global_basis.z.normalized() * frente


func _registrar() -> void:
	var m := mundo
	# área de serviço
	m.registrar("botas", _em("bota_livia", 0.2), "Botas de borracha", "Olhar", func():
		m.pensa("A menor tem lodo escuro seco na sola. Estranho: lá fora só tem cascalho.", "p-bota"), 1.9)
	m.registrar("varal", _em("varal", 1.6), "Panos de prato", "Olhar", func():
		m.pensa("Panos de prato pingando. Com esta umidade, secam em março." if Estado.noites == 0 else "Os mesmos panos, pingando nas mesmas poças."), 2.0)
	m.registrar("capas", _em("capas", 1.3), "Capas de chuva", "Olhar", func(): m.pensa("Capas de chuva amarelas, secas. Com esta chuva toda, ninguém usou." if Estado.hora() >= 1290 else "Capas de chuva amarelas, todas no gancho. Alguém aqui não confia na previsão do tempo."), 1.9)
	m.registrar("pegadas", Vector3(12.2, 0.05, -9.5), "Pegadas", "Olhar", func():
		m.pensa("Lodo, do fundo do corredor até a porta da cozinha. Nenhuma pegada volta.", "p-pegadas"), 2.4, func(): return peca("pegadas_lodo").visible)
	m.registrar("deposito", Vector3(11.2, 1.1, -11.95), "Porta do depósito", "Abrir", func(): m.pensa("Depósito, trancado. Pela fresta sai cheiro de papelão molhado."))
	# casa de máquinas
	m.registrar("gerador", _em("gerador", 0.85), "Gerador", "Tocar", _tocar_gerador, 2.1)
	m.registrar("painel", _em("painel", 0.0, 0.1), "Painel de disjuntores", "Mexer", _mexer_painel, 1.9)
	m.registrar("medidor", _em("medidor", 0.0, 0.1), "Medidor de consumo", "Olhar", _olhar_medidor, 1.9)
	m.registrar("caderno", _em("caderno", 0.03), "Caderno", "Ler", func():
		m.pensa("Ele circulou três frequências: 101.37, 104.73 e 106.66. A quarta está riscada até furar o papel.", "p-caderno"), 1.9)
	m.registrar("radio_mauro", _em("radio_mauro", 0.08), "Rádio portátil", "Tocar", _tocar_radio, 1.9, func(): return peca("radio_mauro").visible)
	m.registrar("ferramentas", _em("armario_ferramentas", 1.0, 0.25), "Armário de ferramentas", "Abrir", func():
		var g := peca("armario_ferramentas")
		if absf((g.find_child("porta_e", true, false) as Node3D).rotation.y) < 0.01:
			comodos._abre_portas(g, 4.0)
			m.pensa("Ferramentas, luvas, óleo. O cadeado está aberto: aqui, ele é só enfeite."), 1.9)
	m.registrar("viga", Vector3(9.6, 2.85, -15.6), "Viga de metal", "Olhar", func():
		m.pensa("Amassada no meio, com solda nova. O resto do teto é ferrugem velha.", "p-viga"), 2.2)
	m.registrar("relogio_q", _em("relogio_destruido", 0.06), "Relógio quebrado", "Olhar", func():
		m.jogador.olhar_de_perto(_em("relogio_destruido"), 34.0, 2.8)
		m.pensa("Quebrado no chão, parado às 23h59. Ninguém se deu ao trabalho de varrer.", "p-relogio-q"), 1.9)
	m.registrar("mancha", Vector3(10.25, 0.02, -15.5), "Mancha no piso", "Olhar", func():
		m.pensa("O piso em volta está gasto de tanto esfregar. A mancha não saiu. E a viga fica bem em cima.", "p-mancha"), 2.1)
	m.registrar("alcapao", _em("alcapao", 0.08), "Alçapão", "Abrir", func():
		if _treme():
			m.pensa("O cadeado está batendo. Aqui em cima não tem luz, e lá embaixo tem alguma coisa ligada.", "p-alcapao")
		else:
			m.pensa("Cadeado. Pela fresta sobe um ar morno, como de motor.", "p-alcapao"), 2.0)
	m.registrar("planta_antiga", _em("planta_antiga", 0.0, 0.03), "Papel na parede", "Olhar", func():
		m.jogador.olhar_de_perto(_em("planta_antiga"), 36.0, 3.2)
		m.pensa("Uma planta velha, com um corredor desenhado embaixo da casa. Antes este papel não estava aqui.", "p-planta"), 2.0, func(): return peca("planta_antiga").visible)
	for s: String in SALAS:
		var no: Node3D = comodos._salas[s].find_child("tomada", true, false)
		m.registrar("tomada_" + s, no.global_position + no.global_basis.z.normalized() * 0.03, "Tomada", "Carregar", comodos._carregar.bind(s))


# ---------------------------------------------------------------- mexer

func _tocar_gerador() -> void:
	if girando:
		mundo.pensa("Encostei e o motor engasgou. Tirei a mão, ele voltou, e eu fingi que não era comigo.")
		_piscar()
	elif not mundo.recepcao.energia:
		_dar_partida()


func _dar_partida(sozinho := false) -> void:
	var noite := _noite
	mundo.sons.toca("gerador_pega")
	await get_tree().create_timer(2.6).timeout
	if noite != _noite or girando:
		return
	_ligar(true)
	if Comodos.de(mundo.jogador.position) != "maquinas":
		return
	if sozinho:
		mundo.pensa("O gerador pegou. Ninguém encostou nele, nem eu.")
		return
	mundo.pensa("Encostei a mão e o motor pegou. A luz voltou, só aqui nos fundos.", "p-gerador")
	var livia: Pessoa = mundo.pessoas["livia"]
	if livia.visible and Comodos.de(livia.position) == "maquinas":
		livia.olhar(mundo.jogador.camera.global_position, 5.0)
		await get_tree().create_timer(4.5).timeout
		if noite == _noite:
			mundo.ui.falar([{"quem": "Lívia", "texto": "Foi você? Como é que você fez isso?" if Noite1.vale() else "Mauro? Foi você que ligou?"}])


func _mexer_painel() -> void:
	var porta := peca("porta_painel")
	var casa: Transform3D = comodos._casas[porta]
	mundo.sons.toca("disjuntor")
	if porta.transform.basis.is_equal_approx(casa.basis):
		create_tween().set_trans(Tween.TRANS_SINE).tween_property(porta, "rotation:y", casa.basis.get_euler().y - deg_to_rad(115), 0.6)
		mundo.pensa("Sete disjuntores, seis etiquetas. O sétimo não diz o que liga.", "p-setimo")
		return
	_setimo = not _setimo
	var d := peca("disjuntor_7")
	create_tween().tween_property(d, "rotation:x", comodos._casas[d].basis.get_euler().x + (deg_to_rad(44) if _setimo else 0.0), 0.08)
	if not _setimo:
		mundo.pensa("Liguei o sétimo de volta. O disco do medidor acalmou.")
	else:
		mundo.pensa("Desliguei o sétimo. Nada apagou, e o disco do medidor disparou." if girando else "Desliguei o sétimo. Já estava tudo escuro, e mesmo assim o disco do medidor disparou.")


func _olhar_medidor() -> void:
	mundo.jogador.olhar_de_perto(_em("medidor", 0.0, 0.0), 30.0, 3.2)
	if not mundo.recepcao.energia:
		mundo.pensa("A pousada inteira sem luz, e o disco continua girando. Quem está gastando?", "p-medidor")
	else:
		mundo.pensa("O disco gira como se aqui fosse uma fábrica. É uma pousada com seis chalés.")


func _tocar_radio() -> void:
	if Estado.hora() >= Comodos.QUEDA and not Estado.tem("p-sumiu"):
		mundo.pensa("O rádio do Mauro, largado na bancada. Ele não larga este rádio nem para comer.", "p-sumiu")
		return
	mundo.sons.toca("radio_chiado")
	if not Estado.tem("p-caderno"):
		mundo.pensa("Chiado. O Mauro deixou o ponteiro entre duas estações, e não parece descuido.")
	elif Estado.noites == 0:
		mundo.pensa("104.73, uma das que ele circulou. Por enquanto, só chiado.")
	else:
		mundo.ui.falar([{"quem": "104.73", "texto": "Acabou o sinal. Ninguém mais acha a gente."}, {"quem": "104.73", "texto": "Tá falando com quem, Kim? …Com ninguém."},
			{"quem": "104.73", "texto": "Desceu todo mundo? …Cinco. Todo mundo."}, {"quem": "", "texto": "É a conversa do carro. A chegada, palavra por palavra."}])
		comodos._achar("p-10473")


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	_noite += 1
	_setimo = false
	peca("pegadas_lodo").visible = Estado.noites > 1
	peca("planta_antiga").visible = Estado.noites > 1
	_ligar(minuto < Comodos.QUEDA)


func no_minuto(minuto: int) -> void:
	var aqui := Comodos.de(mundo.jogador.position)
	match minuto:
		1213:
			_piscar()
		Comodos.QUEDA:
			_ligar(false)
			if aqui == "maquinas" and Estado.noites > 0:
				_mauro_sumiu()
			if Estado.noites > 2:                    # na quarta noite ele volta sozinho
				await get_tree().create_timer(6.0).timeout
				if not girando and not mundo.recepcao.energia:
					_dar_partida(true)
		1437:                                        # 23h57
			var livia: Pessoa = mundo.pessoas["livia"]
			if aqui == "maquinas" and livia.visible and Comodos.de(livia.position) == "maquinas":
				mundo.sons.toca("viga_range")
				if Noite1.vale():                    # na primeira noite, a cena final começa agora e fala por si
					comodos._achar("p-ultimo")
				else:
					mundo.pensa("A viga estalou. A Lívia está bem embaixo dela.", "p-ultimo")


func _mauro_sumiu() -> void:
	var noite := _noite
	await get_tree().create_timer(2.5).timeout
	if noite == _noite:
		mundo.pensa("A luz caiu e o Mauro sumiu. A porta não abriu. O rádio dele ficou na bancada.", "p-sumiu")


func _ligar(sim: bool) -> void:
	girando = sim
	if sim:
		mundo.sons.toca("gerador")
	else:
		mundo.sons.para("gerador")
	_luz(1.0 if sim else 0.0)
	var led := peca("luz_gerador")
	if led:
		led.visible = sim


func _luz(f: float) -> void:
	for x in _lampadas:
		x[0].light_energy = x[2] * f
		var m: StandardMaterial3D = x[1]
		m.emission_enabled = f > 0.2
		m.albedo_color = Color("#ffcf8f") if f > 0.2 else Color("#ffcf8f").darkened(0.8)


func _piscar() -> void:
	mundo.sons.toca("luminaria_falha")
	var tw := create_tween()
	for f in [0.1, 0.8, 0.0, 0.5, 0.1]:
		tw.tween_callback(func(): _luz(f if girando else 0.0))
		tw.tween_interval(0.13)
	tw.tween_callback(func(): _luz(1.0 if girando else 0.0))


func _treme() -> bool:
	return Estado.noites > 2 and Estado.hora() >= Comodos.QUEDA


func _process(delta: float) -> void:
	if not comodos._salas["maquinas"].visible:
		return
	_t += delta
	var mauro: Pessoa = mundo.pessoas["mauro"]
	peca("radio_mauro").visible = Estado.hora() >= Comodos.QUEDA or (mauro.visible and Comodos.de(mauro.position) == "maquinas")
	# o motor custa a parar, o disco não para nunca
	_volta = move_toward(_volta, 26.0 if girando else 0.0, delta * 9.0)
	peca("volante").rotate_object_local(Vector3.RIGHT, _volta * delta)
	_disco += delta * (9.0 if _setimo else 2.6)
	peca("disco").rotation.y = _disco
	var balanco := sin(_t * 1.7) * (0.045 if girando else 0.012)
	peca("pendente").rotation.z = balanco
	_lampadas[1][0].position.x = 9.75 + sin(balanco) * 0.8
	var tampa := peca("tampa")
	tampa.position = comodos._casas[tampa].origin + (Vector3(0, absf(sin(_t * 31.0)) * 0.006, 0) if _treme() else Vector3.ZERO)
