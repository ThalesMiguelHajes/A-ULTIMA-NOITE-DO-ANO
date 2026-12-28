class_name Recepcao
extends Node3D
## A recepção. Tudo pode ser examinado em qualquer ordem.

const BASE := 1.08
const FALHA := [[0.0, 0.07], [0.13, 0.17], [0.31, 0.58], [0.63, 0.66], [0.70, 0.74], [0.97, 1.42]]

var mundo: Mundo
var porta_aberta := false
var energia := true

var _relogio: Node3D
var _telefone: Node3D
var _porta: Node3D
var _porta_col: StaticBody3D
var _luz_mesa := OmniLight3D.new()
var _luz_teto := OmniLight3D.new()
var _tela_vp := SubViewport.new()
var _tela_hora: Label
var _t := 0.0
var _seg := -1
var _porta_pedida := 0.0             # segundos que a porta ainda fica aberta
var _em_cena := false
var _lampadas: Array = []
var _miudos: Array[Node3D] = []
var _perto := true
var _apagada := StandardMaterial3D.new()


func _ready() -> void:
	_montar_sala()
	_montar_objetos()
	_montar_luz()
	_montar_sons()
	_aliviar()
	Estado.pediu_efeito.connect(func(n): if n == "luz_falha": falhar_luz(true))


## Só o que é grande faz sombra, e de longe a sala é só o que se vê pela janela.
func _aliviar() -> void:
	for n in get_children():
		if not n is Node3D or n.scene_file_path == "":
			continue
		var nome: String = n.scene_file_path.get_file().get_basename()
		for g: GeometryInstance3D in n.find_children("*", "GeometryInstance3D", true, false):
			if not nome in ["balcao", "banco", "poltrona", "cabideiro", "vaso_samambaia"] and not g.name in ["paredes_fora", "vigas", "porta_varanda"]:
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if not nome in ["recepcao_casca", "balcao", "lustre", "relogio", "mapa_turistico", "quadro_paisagem", "porta_varanda"]:
			_miudos.append(n)


func zona(perto: bool) -> void:
	if perto == _perto:
		return
	_perto = perto
	for n in _miudos:
		n.visible = perto
	_luz_teto.shadow_enabled = perto and Comodos.SOMBRAS


func _montar_sala() -> void:
	if Pecas.existe("arquitetura/recepcao_casca"):
		Pecas.por(self, "arquitetura/recepcao_casca", Vector3.ZERO)
	else:
		for c in [[Vector3(0, -0.05, 0), Vector3(8, 0.1, 6), "mat_piso"], [Vector3(0, 2.95, 0), Vector3(8, 0.1, 6), "mat_teto"],
			[Vector3(0, 1.45, -3.07), Vector3(8, 2.9, 0.14), "mat_parede"], [Vector3(-4.07, 1.45, 0), Vector3(0.14, 2.9, 6), "mat_parede"],
			[Vector3(4.07, 1.45, 0), Vector3(0.14, 2.9, 6), "mat_parede"], [Vector3(-3.35, 1.45, 3.07), Vector3(1.3, 2.9, 0.14), "mat_parede"],
			[Vector3(-0.7, 1.45, 3.07), Vector3(2.0, 2.9, 0.14), "mat_parede"], [Vector3(-2.2, 2.52, 3.07), Vector3(1.0, 0.75, 0.14), "mat_parede"],
			[Vector3(3.25, 1.45, 3.07), Vector3(1.5, 2.9, 0.14), "mat_parede"], [Vector3(1.4, 0.45, 3.07), Vector3(2.2, 0.9, 0.14), "mat_parede"],
			[Vector3(1.4, 2.5, 3.07), Vector3(2.2, 0.8, 0.14), "mat_parede"]]:
			Pecas.caixa(self, c[0], c[1], c[2])
	Pecas.colisao(self, Vector3(0, -0.1, 0), Vector3(8.4, 0.2, 6.4))
	Pecas.colisao(self, Vector3(-3.4, 1.45, 3.08), Vector3(1.4, 3, 0.16))
	Pecas.colisao(self, Vector3(1.25, 1.45, 3.08), Vector3(5.9, 3, 0.16))
	Pecas.por(self, "arquitetura/balcao", Vector3(0.4, 0, -1.1), 0, Vector3(3.6, BASE, 0.65))
	Pecas.colisao(self, Vector3(0.4, 0.54, -1.1), Vector3(3.6, BASE, 0.65))
	var lustre := Pecas.por(self, "arquitetura/lustre", Vector3(0, 2.9, 0.6), 0, Vector3(0.8, 0.4, 0.8), false, "mat_metal_escuro")
	_apagada.albedo_color = Color("#3a352c")
	var lamp: Node = lustre.find_child("lustre_lampadas", true, false)
	if lamp:
		_lampadas.append(lamp)
	Pecas.por(self, "arquitetura/banco", Vector3(3.65, 0, 0.2), -90, Vector3(1.4, 0.45, 0.5))
	Pecas.colisao(self, Vector3(3.65, 0.4, 0.2), Vector3(0.5, 0.8, 1.4))


func _montar_objetos() -> void:
	var parede := Vector3(0.8, 0.6, 0.05)
	_relogio = Pecas.por(self, "objetos/relogio", Vector3(0.4, 1.9, -3), 0, Vector3(0.42, 1.25, 0.2), false)
	var computador := Pecas.por(self, "objetos/computador", Vector3(1.25, BASE, -1.12), 155, Vector3(0.42, 0.42, 0.42))
	_telefone = Pecas.por(self, "objetos/telefone", Vector3(-0.85, BASE, -1.05), 180, Vector3(0.24, 0.14, 0.22))
	var lum := Pecas.por(self, "objetos/luminaria", Vector3(-0.35, BASE, -1.1), 0, Vector3(0.2, 0.42, 0.2))
	var bulbo: Node = lum.find_child("lampada", true, false)
	if bulbo:
		_lampadas.append(bulbo)
	Pecas.por(self, "objetos/livro_hospedes", Vector3(0.35, BASE, -1.0), 0, Vector3(0.44, 0.05, 0.3))
	Pecas.por(self, "objetos/caneca", Vector3(1.85, BASE, -1.1), 0, Vector3(0.09, 0.1, 0.09))
	Pecas.por(self, "objetos/vaso_flores", Vector3(-1.22, BASE, -1.15), 0, Vector3(0.14, 0.35, 0.14))
	Pecas.por(self, "objetos/sineta", Vector3(0.78, BASE, -0.92), 0, Vector3(0.09, 0.07, 0.09))
	Pecas.por(self, "objetos/cartao_pousada", Vector3(-0.02, BASE, -0.88), 0, Vector3(0.1, 0.07, 0.03))
	Pecas.por(self, "objetos/quadro_chaves", Vector3(1.75, 1.65, -3), 0, parede, false)
	Pecas.por(self, "objetos/mapa_turistico", Vector3(4, 1.55, 0.2), -90, Vector3(0.9, 0.65, 0.03), false)
	Pecas.por(self, "objetos/tomada", Vector3(4, 0.35, -1.35), -90, Vector3(0.09, 0.12, 0.03), false)
	_tela_do_computador(computador)
	# decoração: modelos livres, sem interação
	for d in [["tapete", Vector3(-0.6, 0.01, 1.3), 0.0], ["poltrona", Vector3(-3.3, 0, 2.2), 125.0], ["mesa_canto", Vector3(-3.45, 0, 1.35), 90.0],
		["vaso_samambaia", Vector3(3.6, 0, -2.55), 0.0], ["cabideiro", Vector3(-1.1, 0, 2.7), 180.0], ["mala", Vector3(3.0, 0, 2.6), 200.0],
		["quadro_paisagem", Vector3(-1.5, 1.6, -2.99), 0.0], ["galochas", Vector3(-0.75, 0, 2.7), 170.0]]:
		if Pecas.existe("externos/" + d[0]):
			Pecas.por(self, "externos/" + d[0], d[1], d[2])

	_porta = Pecas.por(self, "arquitetura/porta_varanda", Vector3(-1.7, 0, 3.0), 180, Vector3(1.0, 2.15, 0.05))
	if not Pecas.existe("arquitetura/porta_varanda"):
		(_porta.get_child(0) as Node3D).position.x = 0.5
	for c in _porta.find_children("*", "StaticBody3D", true, false):
		c.queue_free()                           # a folha girando não pode empurrar ninguém
	_porta_col = Pecas.colisao(self, Vector3(-2.2, 1.05, 3.07), Vector3(1.0, 2.1, 0.12))

	var m := mundo
	m.registrar("relogio", Vector3(0.4, 2.15, -2.8), "Relógio", "Olhar", func():
		m.jogador.olhar_de_perto(Vector3(0.4, 2.2, -2.8), 32.0, 1.8)
		if Estado.hora() >= 1411:                # 23h31: os ponteiros enlouquecem
			m.pensa("Sete minutos de atraso a noite inteira. Agora os ponteiros vão e voltam, sem achar a hora.", "p-relogio")
		else:
			m.pensa("Ele diz %s. O meu celular diz %s. Sete minutos, cravados." % [Estado.hora_texto(7).replace(":", "h"), Estado.hora_texto().replace(":", "h")], "p-relogio"))
	m.registrar("computador", Vector3(1.25, BASE + 0.27, -1.2), "Computador", "Olhar", func():
		if m.jogador.position.z > -1.1:
			m.pensa("Daqui eu só vejo a nuca do monitor. A tela é para quem fica atrás do balcão.")
		elif not energia:
			m.pensa("Sem luz, a agenda do ano inteiro é um vidro preto.")
		else:
			m.jogador.olhar_de_perto(Vector3(1.25, BASE + 0.27, -1.2), 34.0, 1.8)
			m.pensa("%s, hora certa. Aperto o dia seguinte e a agenda volta para hoje: 19 de dezembro, 17h40." % Estado.hora_texto().replace(":", "h"), "p-computador"))
	m.registrar("telefone", Vector3(-0.85, BASE + 0.1, -1.05), "Telefone", "Tocar", _usar_telefone)
	m.registrar("luminaria", Vector3(-0.35, BASE + 0.3, -1.1), "Luminária", "Tocar", func():
		if Noite1.vale():
			m.pensa("Quente. Quando eu chego perto, a luz treme, como quem leva um susto." if energia else "Aperto o interruptor assim mesmo. Duas vezes. Vai que.")
		else:
			falhar_luz())
	m.registrar("livro", Vector3(0.35, BASE + 0.05, -1.0), "Livro de hóspedes", "Ler", func(): m.pensa("19 de dezembro em todas as linhas. E são cinco assinaturas só, se repetindo. Nenhuma é minha.", "p-livro"))
	m.registrar("caneca", Vector3(1.85, BASE + 0.06, -1.1), "Caneca", "Ler", func():
		if Estado.hora() < 1140:
			m.pensa("\"Hoje vai ser um bom dia.\" O café está quente, e ninguém está bebendo.", "p-caneca")
		else:
			m.pensa("\"Hoje vai ser um bom dia.\" São %s e o café ainda queima a mão." % Estado.hora_texto().replace(":", "h"), "p-caneca"))
	m.registrar("sineta", Vector3(0.78, BASE + 0.05, -0.92), "Sineta", "Tocar", func():
		if Noite1.vale():
			m.sons.toca("ligar_ok")
			var aqui := func(id: String) -> bool: return m.pessoas[id].visible and Comodos.de(m.pessoas[id].position) == "recepcao"
			if aqui.call("beatriz"):
				m.ui.falar([{"quem": "Beatriz", "texto": "Eu tô a um metro de você."}])
			elif aqui.call("livia"):
				m.ui.falar([{"quem": "Lívia", "texto": "Eu! Sou eu! Ninguém nunca toca a sineta!"}])
			else:
				m.pensa("Toquei. Ninguém veio. A sineta fez a parte dela.")
		else:
			m.pensa("Afunda até o fim e não sai som nenhum. Numa sineta não tem o que quebrar.", "p-sineta"))
	m.registrar("cartao", Vector3(-0.02, BASE + 0.05, -0.88), "Cartão da pousada", "Pegar", func():
		m.pegar("cartao")
		m.pensa("Beatriz, recepção. Tem o celular dela. Guardei o número." if Estado.dar("beatriz") else "O cartão da Beatriz. Esse número eu já guardei."))
	m.registrar("chaves", Vector3(1.75, 1.65, -2.95), "Quadro de chaves", "Olhar", func(): m.pensa("Seis ganchos, cinco chaves. Falta a do 06, o da \"infiltração\"." if Estado.fatos.has("livia-seis") or Estado.fatos.has("beatriz-seis") else "Seis ganchos, cinco chaves. A que falta é a do chalé 06.", "p-chaves"))
	m.registrar("mapa", Vector3(3.95, 1.55, 0.2), "Mapa da região", "Olhar", func(): m.pensa("A trilha passa pelo lago e acaba embaixo de uma etiqueta. Alguém tapou o que vinha depois.", "p-etiqueta"), 2.2)
	m.registrar("gaveta", Vector3(0.9, 0.75, -1.45), "Achados e perdidos", "Abrir", func():
		if Estado.dar("lanterna"):
			m.pensa("Guarda-chuva, óculos… e uma bateria que serve no meu celular. A lanterna voltou.")
		elif not Inventario.leva("foto-vale"):
			m.pegar("foto-vale")
			m.pensa("Embaixo dos óculos, uma foto velha do vale. Ninguém vem buscar. Então vim eu.")
		else:
			m.pensa("Guarda-chuva, óculos, um chaveiro velho. Ninguém volta por causa de um guarda-chuva.")
		, 1.5, func(): return m.jogador.position.z < -1.2)
	m.registrar("tomada", Vector3(3.97, 0.35, -1.35), "Tomada", "Carregar", func():
		Estado.salvar("recepcao")
		m.ui.salvou())
	m.registrar("beatriz", func(): return m.pessoas["beatriz"].olhos() - Vector3(0, 0.1, 0), func(): return m.noite1.nome_de("beatriz"), "Falar", func():
		if Noite1.vale():
			m.noite1.conversar("beatriz")
			return
		if Comodos.de(m.pessoas["beatriz"].position) == "recepcao":
			m.pensa("Falei na cara dela. Ela continuou digitando, sem errar uma tecla." if energia else "Falei na cara dela, no escuro. Ela só olhou o relógio do pulso.", "p-invisivel")
		else:
			m.pensa("Ela confere o relógio do pulso. Conferiu agora há pouco. Confere de novo.")
		, 2.3, func(): return m.pessoas["beatriz"].visible)
	m.registrar("porta", func(): return m.ponto_na_porta(Vector3(-2.2, 1.05, 3.07), Vector3.BACK), "Porta", "Abrir", func(): _porta_pedida = 4.0, 1.7, func(): return not porta_aberta)


func _montar_luz() -> void:
	_luz_teto.position = Vector3(0, 2.2, 0.6)
	_luz_teto.light_color = Color("#ffc07a")
	_luz_teto.omni_range = 7.5
	_luz_teto.shadow_enabled = Comodos.SOMBRAS
	_luz_teto.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	_luz_teto.shadow_opacity = 0.8
	add_child(_luz_teto)
	_luz_mesa.position = Vector3(-0.35, 1.55, -1.1)
	_luz_mesa.light_color = Color("#ffd08a")
	_luz_mesa.omni_range = 3.2
	add_child(_luz_mesa)
	_acender()


func _acender() -> void:
	_luz_teto.light_energy = 0.75 if energia else 0.0
	_luz_mesa.light_energy = 0.42 if energia else 0.0
	_tela_hora.get_parent().modulate = Color.WHITE if energia else Color(0.05, 0.06, 0.07)
	for l in _lampadas:
		l.material_override = null if energia else _apagada
	_tela_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _montar_sons() -> void:
	var s := mundo.sons
	var tel := _telefone.position
	s.por("relogio_tique", Vector3(0.4, 1.9, -2.8), 6)
	s.por("relogio_taque", Vector3(0.4, 1.9, -2.8), 6)
	s.por("relogio_bate", Vector3(0.4, 1.9, -2.8), 4, false, 5.0)
	s.por("ambiente_sala", Vector3(0, 1, 0), 6, true, 2.5)
	s.por("corrente_zumbido", Vector3(-0.35, 1.4, -1.1), -10, true, 1.2)
	s.por("luminaria_falha", Vector3(-0.35, 1.4, -1.1))
	s.por("telefone_toque", tel, 4, false, 5.0)
	s.por("telefone_atende", tel)
	s.por("telefone_desliga", tel)
	s.por("telefone_chiado", tel, 2, true, 2.0)
	s.por("porta_abre", Vector3(-2.2, 1, 3))
	s.toca("ambiente_sala")
	s.toca("corrente_zumbido")


func _tela_do_computador(no: Node3D) -> void:
	_tela_vp.size = Vector2i(320, 240)
	add_child(_tela_vp)
	var f := ColorRect.new()
	f.color = Color("#0d2a3d")
	f.size = Vector2(320, 240)
	_tela_vp.add_child(f)
	var rot := func(t: String, tam: int, y: float) -> Label:
		var l := Label.new()
		l.text = t
		l.add_theme_font_size_override("font_size", tam)
		l.add_theme_color_override("font_color", Color("#bfe6f2"))
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.position = Vector2(0, y)
		l.size = Vector2(320, 30)
		f.add_child(l)
		return l
	_tela_hora = rot.call("", 84, 74)
	rot.call("POUSADA VALE DO CEDRO", 20, 14)
	rot.call("sexta, 19/12/2025", 22, 178)
	var tela: MeshInstance3D = no.find_child("tela", true, false)
	if tela:
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_texture = _tela_vp.get_texture()
		tela.material_override = m


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	energia = minuto < 1363
	_porta_pedida = 0.0
	_em_cena = false
	mundo.sons.para("telefone_chiado")
	_acender()
	no_minuto(minuto)


func no_minuto(minuto: int) -> void:
	_tela_hora.text = Estado.hora_texto()
	_tela_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	if (minuto - 7) % 60 == 0 and minuto > Estado.INICIO:
		_bater_horas(((minuto - 7) / 60 - 1) % 12 + 1)
	match minuto:
		1070 when Estado.noites > 0:             # 17h50: no meio de uma frase, Beatriz olha para você
			if Comodos.de(mundo.jogador.position) == "recepcao":
				mundo.pessoas["beatriz"].olhar(mundo.jogador.camera.global_position, 4.0)
		1213:                                    # 20h13: primeira oscilação
			falhar_luz(true)
		1363:                                    # 22h43: queda de energia
			energia = false
			_acender()


## O relógio bate as horas dele: sete minutos depois de todo mundo.
func _bater_horas(vezes: int) -> void:
	var noite := Estado.noites
	for i in vezes:
		if noite != Estado.noites or not mundo.jogando:
			return
		mundo.sons.toca("relogio_bate")
		await get_tree().create_timer(2.0, false).timeout


func _process(delta: float) -> void:
	_t += delta
	# o relógio: sete minutos atrás; depois das 23h31, enlouquece
	var h := Estado.minuto - 7.0
	if Estado.hora() >= 1411:
		h += sin(_t * 0.7) * 200.0
	var pm: Node3D = _relogio.find_child("ponteiro_minuto", true, false)
	var ph: Node3D = _relogio.find_child("ponteiro_hora", true, false)
	var pe: Node3D = _relogio.find_child("pendulo", true, false)
	if pm:
		pm.rotation.z = -TAU * fmod(h, 60.0) / 60.0
		ph.rotation.z = -TAU * fmod(h, 720.0) / 720.0
	if pe:
		pe.rotation.z = sin(_t * PI) * 0.1
	if int(_t) != _seg:
		_seg = int(_t)
		if Estado.hora() < Estado.FIM - 1:
			mundo.sons.toca("relogio_tique" if _seg % 2 == 0 else "relogio_taque")
	# a porta abre para quem passa
	_porta_pedida -= delta
	var perto := mundo.alguem_perto(Vector3(-2.2, 0, 3.07), 1.5)
	var quer := perto or _porta_pedida > 0.0 or (porta_aberta and mundo.jogador.position.distance_to(Vector3(-2.2, 0, 3.07)) < 1.7)
	if quer != porta_aberta:
		porta_aberta = quer
		mundo.sons.toca("porta_abre")
		_porta_col.process_mode = Node.PROCESS_MODE_DISABLED if quer else Node.PROCESS_MODE_INHERIT
		_porta_col.collision_layer = 0 if quer else 1
	_porta.rotation_degrees.y = move_toward(_porta.rotation_degrees.y, 92.0 if porta_aberta else 180.0, 130.0 * delta)


# ---------------------------------------------------------------- corrente

func falhar_luz(sozinha := false) -> void:
	if not energia:
		if not sozinha:
			mundo.pensa("Encostei e nada aconteceu. Sem energia na casa, eu e a luminária somos dois enfeites.")
		return
	mundo.sons.toca("luminaria_falha")
	var tw := create_tween()
	var t := 0.0
	for f: Array in FALHA:
		if f[0] > t:
			tw.tween_interval(f[0] - t)
		tw.tween_callback(func(): _luz_mesa.light_energy = 0.6 if energia else 0.0)
		tw.tween_interval(f[1] - f[0])
		tw.tween_callback(func(): _luz_mesa.light_energy = 0.02 if energia else 0.0)
		t = f[1]
	tw.tween_interval(0.3)
	tw.tween_callback(_acender)
	var b: Pessoa = mundo.pessoas["beatriz"]
	if not b.visible or Comodos.de(b.position) != "recepcao":
		if not sozinha:
			mundo.pensa("Os meus dedos formigam e a lâmpada falha. Nessa ordem.")
		return
	b.olhar(Vector3(-0.35, 1.4, -1.1), 4.5)
	if not sozinha:
		await get_tree().create_timer(1.8).timeout
		mundo.ui.falar([{"quem": "Beatriz", "texto": "De novo essa luminária."}])
		if Estado.dar("p-faisca"):
			mundo.sons.toca("ideia")


func _usar_telefone() -> void:
	var b: Pessoa = mundo.pessoas["beatriz"]
	if _em_cena:
		return
	if Noite1.vale():
		mundo.sons.toca("telefone_atende")
		mundo.pensa("Sem linha. Só chiado, e uma respiração que para quando eu prendo a minha." if energia else "Mudo. Nem o chiado.")
		return
	if not energia:
		mundo.pensa("Mudo. Sem energia, ele também não me sente.")
		return
	mundo.sons.toca("telefone_toque")
	if not b.visible or b.andando() or Comodos.de(b.position) != "recepcao":
		mundo.pensa("Encostei e ele tocou. Ninguém veio atender.")
		return
	_em_cena = true
	b.ocupada = true
	var noite := Estado.noites
	b.olhar(_telefone.position, 9.0)
	await get_tree().create_timer(2.0).timeout
	b.ir([Vector3(-0.7, 0, -1.9)])
	await get_tree().create_timer(2.6).timeout
	if noite != Estado.noites or not _em_cena:
		return
	var fone: Node3D = _telefone.find_child("monofone", true, false)
	mundo.sons.para("telefone_toque")
	mundo.sons.toca("telefone_atende")
	mundo.sons.toca("telefone_chiado")
	if fone:
		fone.visible = false
	mundo.ui.falar([{"quem": "Beatriz", "texto": "Pousada Vale do Cedro, boa noite." if Estado.hora() >= 1080 else "Pousada Vale do Cedro, boa tarde."},
		{"quem": "Beatriz", "texto": "Alô?"}, {"quem": "Beatriz", "texto": "…De novo isso."}])
	await mundo.ui.ate_passar(8.0, 1.5)         # ela desliga quando termina de falar
	mundo.sons.para("telefone_chiado")
	mundo.sons.toca("telefone_desliga")
	if fone:
		fone.visible = true
	if noite == Estado.noites:
		b.ir([Vector3(1.53, 0, -1.61)])
	b.ocupada = false
	_em_cena = false
