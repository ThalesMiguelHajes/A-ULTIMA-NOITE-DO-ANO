class_name Deposito
extends Node3D
## O depósito, entre a cozinha e a casa de máquinas: décadas de réveillon em prateleira, sem lâmpada que preste.
## A chave é do Mauro e mora no bolso de uma capa do corredor. A porta dos fundos fica atrás de uma estante.

const PASTA := "arquitetura/"
## A que distância uma pessoa andando abre cada porta (o corredor passa rente à do depósito).
const RAIO := {"porta_deposito": 1.0, "porta_fundos": 0.0}
const BREU := 0.045                   # quanto sobra da luz de fora lá dentro
const CHEGA := 1085                   # Mauro vem às 18h05 e sai às 18h20
const SAI := 1100
const ANDA := 1.25                    # quanto a estante corre, em três empurrões
const DE_TACAS := [[8.15, 0.0, -12.95, 8.0], [8.15, 0.30, -12.95, -5.0], [7.88, 0.0, -11.62, 96.0], [8.15, 0.60, -12.95, 3.0], [10.62, 0.0, -11.10, 90.0], [10.62, 0.30, -11.10, 84.0],
	[7.88, 0.30, -11.62, 84.0], [5.05, 0.865, -13.70, 4.0], [9.0, 0.0, -11.05, -8.0], [9.0, 0.30, -11.05, 2.0], [10.62, 0.60, -11.10, 97.0], [9.0, 0.60, -11.05, -14.0]]

var mundo: Mundo
var comodos: Comodos
var claro := 1.0                      # 1 = luz normal; perto de 0 = breu (Mundo._aplicar_clima usa)
var empurroes := 0

var _sala: Node3D
var _estante: Node3D
var _latas := []
var _calco: Node3D
var _tranca: Node3D
var _lampada_mat := StandardMaterial3D.new()
var _lampada := OmniLight3D.new()
var _lampiao: Node3D
var _luz_lampiao: OmniLight3D
var _luz_esquecida: OmniLight3D       # a lanterna que já está ligada na prateleira
var _esquecida: Node3D
var _chave: Node3D
var _caixa: Node3D                    # a que o Mauro tem nos braços
var _tacas := []
var _veus := []
var _brilhos := MultiMeshInstance3D.new()
var _casa := {}
var _apalpou := 0
var _piscou := false
var _estava_aberta := false
var _t := 0.0


# ---------------------------------------------------------------- montar

## Antes das portas: a sala, e as duas folhas que Comodos vai mover.
func montar_sala() -> void:
	_sala = Node3D.new()
	_sala.name = "deposito"
	comodos.add_child(_sala)
	comodos._salas["deposito"] = _sala
	var casca := Pecas.por(_sala, PASTA + "deposito", Vector3.ZERO)
	Comodos._sem_sombra(casca)
	for n in ["coisas_sul", "coisas_oeste", "coisas_meio", "estante_fundos"]:       # só a tralha faz sombra
		var g: GeometryInstance3D = casca.find_child(n, true, false)
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_estante = casca.find_child("estante_fundos", true, false)
	_latas = [casca.find_child("lata_1", true, false), casca.find_child("lata_2", true, false)]
	_calco = casca.find_child("calco", true, false)
	_esquecida = casca.find_child("lanterna_acesa", true, false)
	comodos._miudos["deposito"] = [casca.find_child("globo", true, false), casca.find_child("lampada", true, false)]
	for no: Node3D in [_estante, _latas[0], _latas[1], _calco]:
		_casa[no] = no.position
	var corpo := Pecas.colisao(_estante, Vector3(0.65, 1.0, 0.21), Vector3(1.30, 2.0, 0.42))
	corpo.name = "corpo"
	for x in [["porta_deposito", Vector3(11.1535, 0, -11.5), 90.0], ["porta_fundos", Vector3(9.0, 0, -13.9965), 0.0]]:
		var p := Pecas.por(comodos, PASTA + x[0], x[1], x[2])
		Comodos._sem_sombra(p)
		for b in p.find_children("*", "StaticBody3D", true, false):
			b.free()
		comodos.portas[x[0]] = {"folhas": [p.find_child("folha", true, false)]}
	var tr := Pecas.por(_sala, PASTA + "tranca_fundos", Vector3(8.932, 1.02, -13.974))
	Comodos._sem_sombra(tr)
	_tranca = tr.find_child("tranca", true, false)


## Depois de tudo: luzes, sons e o que se examina.
func montar() -> void:
	var lamp: MeshInstance3D = _sala.find_child("lampada", true, false)
	_lampada_mat.albedo_color = Color("#6b6354")
	_lampada_mat.emission = Color("#ffb45a")
	_lampada_mat.emission_energy_multiplier = 1.6
	lamp.set_surface_override_material(0, _lampada_mat)
	_lampada = comodos._luz("deposito", Vector3(8.35, 2.30, -11.95), "#ffd9a0", 0.0, 7.0, false, false)
	# a lanterna que ninguém ligou
	_luz_esquecida = comodos._luz("deposito", Vector3(4.86, 1.36, -11.47), "#ffe6b0", 0.0, 2.3, false, false)
	for g: MeshInstance3D in [_esquecida]:
		for i in g.mesh.get_surface_count():
			var o := g.mesh.surface_get_material(i)
			if o and o.resource_name == "mat_lampada":
				var m := StandardMaterial3D.new()
				m.albedo_color = Color("#ffe9bd")
				m.emission_enabled = true
				m.emission = Color("#ffdf9e")
				m.emission_energy_multiplier = 1.4
				g.set_surface_override_material(i, m)
	_lampiao = Pecas.por(self, PASTA + "lampiao", Vector3.ZERO)
	Comodos._sem_sombra(_lampiao)
	_luz_lampiao = OmniLight3D.new()
	_luz_lampiao.light_color = Color("#ffb066")
	_luz_lampiao.omni_range = 6.0
	_luz_lampiao.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	_luz_lampiao.position.y = 0.24
	_lampiao.add_child(_luz_lampiao)
	_caixa = Pecas.por(self, PASTA + "caixa_tacas_dep", Vector3.ZERO)
	Comodos._sem_sombra(_caixa)
	# a chave, com a etiqueta para fora do bolso da capa do meio
	_chave = Pecas.por(comodos._salas["servico"], PASTA + "chave_deposito", Vector3(13.105, 1.13, -8.47), -90)
	_chave.scale = Vector3.ONE * 1.5
	Comodos._sem_sombra(_chave)
	for l: Array in DE_TACAS:
		var c := Pecas.por(_sala, PASTA + "caixa_tacas_dep", Vector3(l[0], l[1], l[2]), l[3])
		Comodos._sem_sombra(c)
		c.set_meta("corpo", Pecas.colisao(c, Vector3(0, 0.15, 0), Vector3(0.44, 0.30, 0.32)))
		_tacas.append(c)
	# de fora, o vão é um buraco escuro
	for v: Array in [[Vector3(10.985, 1.05, -11.95), -90.0], [Vector3(9.45, 1.05, -13.985), 180.0]]:
		var q := MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = Vector2(0.92, 2.12)
		var mt := StandardMaterial3D.new()
		mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mt.cull_mode = BaseMaterial3D.CULL_DISABLED
		mt.albedo_color = Color(0.012, 0.012, 0.014, 0.86)
		qm.material = mt
		q.mesh = qm
		q.position = v[0]
		q.rotation_degrees.y = v[1]
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_sala.add_child(q)
		_veus.append(q)
	_montar_brilhos()
	var s := mundo.sons
	s.por("estante_arrasta" if ResourceLoader.exists("res://sons/estante_arrasta.ogg") else "viga_range")
	_registrar()


func peca(nome: String) -> Node3D:
	return _sala.find_child(nome, true, false)


# ---------------------------------------------------------------- escuro

## Dá para enxergar lá dentro?
func iluminado() -> bool:
	return mundo.lanterna_acesa() or (_lampiao.visible and Comodos.de(_lampiao.global_position) == "deposito")


func _piscar_lampada() -> void:
	if not mundo.recepcao.energia:
		return
	mundo.sons.toca("luminaria_falha")
	var tw := create_tween()
	for f in [1.0, 0.25, 0.8, 0.0]:
		tw.tween_callback(func():
			_lampada.light_energy = 1.1 * f
			_lampada_mat.emission_enabled = f > 0.0)
		tw.tween_interval(0.09 if f < 1.0 else 0.28)


func _apalpar() -> void:
	mundo.pensa(["Papelão. Papelão. Uma coisa peluda. Escolhi acreditar que é enfeite.",
		"Bati a canela num ferro que não saiu do lugar. Assim eu não vou longe.",
		"Uma prateleira, e uma lata que quase veio junto. No escuro eu derrubo esta casa."][_apalpou % 3])
	_apalpou += 1


# ---------------------------------------------------------------- examinar

func _registrar() -> void:
	var m := mundo
	var I := func(id: String, p: Variant, nome: String, verbo: String, f: Callable, alcance := 1.9, vale := Callable()) -> void:
		m.registrar(id, p, nome, verbo, f, alcance, func(): return iluminado() and (not vale.is_valid() or vale.call()))
	# corredor
	m.registrar("chave_deposito", func(): return _chave.global_position + Vector3(0, -0.05, 0), "Barbante vermelho", "Puxar", func():
		Estado.fato("leva-chave-deposito")
		_chave.visible = false
		m.pensa("Uma chave com \"DEPÓSITO\" na etiqueta. Ela mora no bolso de uma capa de chuva." if not Estado.tem("p-chave-deposito") else "A chave do depósito, no bolso da mesma capa.", "p-chave-deposito"), 1.7,
		func(): return _chave.visible)
	# no escuro
	m.registrar("apalpar", func(): return m.jogador.camera.global_position - m.jogador.camera.global_basis.z * 0.8 - Vector3(0, 0.1, 0), "Alguma coisa", "Apalpar", _apalpar, 2.0,
		func(): return not iluminado() and Comodos.de(m.jogador.global_position) == "deposito" and _longe_das_portas())
	m.registrar("interruptor_d", Vector3(10.97, 1.26, -11.32), "Interruptor", "Apertar", func():
		if not m.recepcao.energia:
			m.pensa("Clique. Nada. Desta vez a lâmpada tem desculpa.")
			return
		_piscar_lampada()
		m.pensa("A lâmpada acendeu, viu o estado do lugar e desistiu."), 1.5)
	# festa
	I.call("caixas_anos", Vector3(5.75, 1.55, -10.50), "Caixas de réveillon", "Olhar", func():
		m.pensa("98/99, 03/04, 11/12, 17/18. A letra é sempre a mesma. Nem ficou tremida com os anos."), 2.0)
	I.call("caixa_ano", Vector3(6.86, 0.93, -10.52), "Caixa \"deste ano\"", "Abrir", func():
		m.pensa("A festa deste ano, já encaixotada: confete usado, rolhas, vela pela metade. Hoje ainda é dia 19.", "p-confete"), 1.9)
	I.call("letreiro_ano", Vector3(7.95, 0.55, -10.55), "Letreiro", "Olhar", func():
		m.pensa("1, 9 e 9, de madeira, com lâmpada em volta. O quarto número sumiu. O ano novo ficou por conta de cada um."))
	I.call("cadeiras_d", Vector3(9.62, 0.95, -10.65), "Cadeiras empilhadas", "Olhar", func():
		m.pensa("Seis cadeiras iguais às do salão. Aqui vem gente que não cabe na mesa, ou já veio."))
	I.call("globo", func(): return peca("globo").global_position, "Globo espelhado", "Iluminar", _olhar_globo, 2.0)
	I.call("tacas_d", func(): return _tacas[0].global_position + Vector3(0, 0.35, 0) if _tacas[0].visible else _estante.global_position + Vector3(0.30, 0.86, 0.42),
		"Caixa de taças", "Olhar", _olhar_tacas, 1.9)
	# parede oeste
	I.call("perdidos_d", Vector3(4.55, 0.98, -12.57), "Caixa de perdidos", "Mexer", func():
		m.pensa("Urso, guarda-chuva, um pé de sapato. E um saco com a data de hoje: isqueiro, palheta e pinhão.", "p-achados"))
	m.registrar("lanternas_d", Vector3(4.58, 1.36, -11.50), "Lanternas", "Olhar", func():
		if _esquecida.visible:
			m.pensa("Cinco lanternas na prateleira, quatro sem pilha. A do meio já estava acesa quando eu entrei.", "p-lanterna")
		else:
			m.pensa("Quatro lanternas, e pilhas de outro tamanho. Nesta casa, lanterna e pilha não se falam."), 1.9, func(): return iluminado() or _esquecida.visible)
	I.call("socorro_d", Vector3(4.55, 0.88, -11.38), "Primeiros socorros", "Abrir", func():
		m.pensa("Gaze, esparadrapo e um remédio vencido em 1991. A pousada é de 98. Já veio com a casa."))
	I.call("cobertores_d", Vector3(4.58, 0.32, -11.55), "Cobertores", "Olhar", func():
		m.pensa("Cobertor xadrez, cobertor xadrez e um cinza, grosso, de quartel. Tem um número costurado na ponta."))
	I.call("caixote_d", Vector3(4.60, 0.42, -13.50), "Caixote", "Olhar", func():
		m.jogador.olhar_de_perto(Vector3(4.60, 0.40, -13.60), 44.0, 2.0)
		m.pensa("Carimbo P-2. Válvulas de rádio e relatórios grudados de umidade. Pousada não faz relatório.", "p-caixote"), 2.0)
	# norte e meio
	I.call("ferramentas_d", Vector3(5.75, 1.52, -13.92), "Quadro de ferramentas", "Olhar", func():
		m.pensa("Cada ferramenta tem o contorno pintado. Faltam um martelo, duas chaves e um alicate. O Mauro sabe de cor quais."))
	I.call("janela_d", Vector3(6.10, 2.36, -13.92), "Janela pregada", "Olhar", func():
		m.pensa("Três tábuas, pregadas por dentro. Não é contra ladrão. É contra vista."), 2.1)
	I.call("lampadas_d", Vector3(6.28, 1.48, -11.92), "Caixa de lâmpadas", "Olhar", func():
		m.pensa("Quarenta lâmpadas novas. Nenhuma tem a rosca do teto. Alguém comprou com fé."))
	I.call("tubos_d", Vector3(10.68, 0.92, -10.55), "Tubos de papelão", "Olhar", func():
		m.pensa("Um dos tubos diz PLANTA, NÃO DOBRAR. Está vazio, e por dentro não tem poeira nenhuma.", "p-tubo"))
	# a estante dos fundos
	for i in 2:
		I.call("lata_%d" % (i + 1), func(): return _latas[i].global_position + Vector3(0, 0.2, 0.12), "Lata de tinta", "Tirar", _tirar_lata.bind(i), 1.8,
			func(): return not _fora() and not Estado.fatos.has("estante-lata-%d" % (i + 1)))
	I.call("calco", func(): return _calco.global_position + Vector3(-0.05, 0.05, 0), "Calço de madeira", "Tirar", _tirar_calco, 1.8,
		func(): return not _fora() and not Estado.fatos.has("estante-calco"))
	I.call("estante_fundos", func(): return _estante.global_position + Vector3(0.65, 1.15, 0.42), "Estante de aço", "Empurrar", _empurrar, 2.0, func(): return not _fora())
	I.call("tranca_fundos", Vector3(9.55, 1.04, -13.95), "Barra de ferro", "Levantar", _levantar, 1.8,
		func(): return _fora() and not Estado.tem("atalho-deposito"))
	m.itens["porta_fundos"]["vale"] = func():
		if comodos.portas["porta_fundos"]["aberta"]:
			return false
		return Comodos.de(m.jogador.position) == "maquinas" or Estado.tem("atalho-deposito")


func _longe_das_portas() -> bool:
	var j := mundo.jogador.position
	return j.distance_to(Vector3(11.07, j.y, -11.95)) > 1.3 and j.distance_to(Vector3(9.45, j.y, -14.07)) > 1.2


func _olhar_tacas() -> void:
	var n := _tacas.filter(func(c): return c.visible).size()
	if n == 0:
		mundo.pensa("Taças, 24 unidades, frágil. Alguém embalou cada uma em jornal, e o jornal não tem data.")
	else:
		mundo.pensa("A mesma caixa de taças, %d vezes. A mesma mancha no mesmo canto. Ontem não eram tantas." % (n + 1), "p-tacas")


func _olhar_globo() -> void:
	mundo.pensa("Um globo espelhado, careca de um lado. Botei luz nele, e o depósito virou festa por um instante.")
	_brilhos.visible = true
	var tw := create_tween()
	tw.tween_method(func(f: float):
		_brilhos.rotation.y = f * 0.9
		(_brilhos.material_override as StandardMaterial3D).albedo_color.a = 0.75 * sin(PI * f), 0.0, 1.0, 5.0)
	tw.tween_callback(func(): _brilhos.visible = false)


## Os pontos de luz do globo, numa esfera em volta dele, colados no que houver mais perto: teto e paredes.
func _montar_brilhos() -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var q := QuadMesh.new()
	q.size = Vector2(0.075, 0.06)
	mm.mesh = q
	mm.instance_count = 46
	var r := RandomNumberGenerator.new()
	r.seed = 9
	var c := Vector3(7.12, 1.965, -12.10)
	for i in mm.instance_count:
		var d := Vector3(r.randf_range(-1, 1), r.randf_range(-0.35, 0.75), r.randf_range(-1, 1)).normalized()
		var t := 9.0
		for e in [[Vector3.UP, 2.88], [Vector3.LEFT, -4.18], [Vector3.RIGHT, 10.97], [Vector3.BACK, -10.18], [Vector3.FORWARD, 13.97]]:
			var v: float = d.dot(e[0])
			if v > 0.01:
				t = minf(t, (e[1] - c.dot(e[0])) / v)
		mm.set_instance_transform(i, Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT), d * t * 0.985))
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(0.85, 0.92, 1.0, 0.0)
	_brilhos.multimesh = mm
	_brilhos.material_override = m
	_brilhos.position = c
	_brilhos.visible = false
	_brilhos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sala.add_child(_brilhos)


# ---------------------------------------------------------------- a estante e a porta dos fundos

func _fora() -> bool:
	return Estado.tem("atalho-deposito") or Estado.fatos.has("estante-fora")


## Tira do lugar, sobe um pouco e pousa no chão, ao lado.
func _levar(no: Node3D, fim: Vector3) -> void:
	var a := no.position
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(no, "position", a + Vector3(0, 0.03, 0.42), 0.4)
	tw.tween_property(no, "position", Vector3(fim.x, fim.y + 0.10, fim.z), 0.6)
	tw.tween_property(no, "position", fim, 0.18)


func _chao_da_lata(i: int) -> Vector3:
	return Vector3(10.62 + 0.03 * i, 0, -12.62 + 0.30 * i)


func _tirar_lata(i: int) -> void:
	var outra := Estado.fatos.has("estante-lata-%d" % (2 - i))
	Estado.fato("estante-lata-%d" % (i + 1))
	_levar(_latas[i], _chao_da_lata(i))
	mundo.pensa("A outra também está cheia. Pelo menos as duas combinam." if outra else "Dezoito litros de tinta branca. Cheia. Claro que está cheia.")


func _tirar_calco() -> void:
	Estado.fato("estante-calco")
	_levar(_calco, Vector3(8.35, 0, -13.05))
	mundo.pensa("Uma cunha de madeira, batida a martelo no pé da estante. Alguém queria isto parado.")


func _empurrar() -> void:
	var j := mundo.jogador.position
	var meio := _estante.position.x + 0.65
	if not (Estado.fatos.has("estante-lata-1") and Estado.fatos.has("estante-lata-2")):
		mundo.pensa("Nem se mexe: tem lata de tinta cheia embaixo. Pelas costas dela passa um vento com cheiro de diesel.")
		return
	if not Estado.fatos.has("estante-calco"):
		_tremer()
		mundo.pensa("Ela anda um dedo e trava. Tem um calço enfiado no pé da esquerda.")
		return
	if j.x < meio + 0.25:
		mundo.pensa("Daqui eu empurro contra a parede. Os riscos do chão vão para o outro lado: tem que ser da ponta direita.")
		return
	empurroes += 1
	_arrastar_som()
	create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT).tween_property(_estante, "position:x", _casa[_estante].x - ANDA * empurroes / 3.0, 0.7)
	if empurroes >= 3:
		Estado.fato("estante-fora")
		mundo.pensa("Atrás dela tem uma porta, com uma barra de ferro atravessada. Do lado de cá.")
	elif empurroes == 1:
		mundo.pensa("Foi. O pé caiu direitinho no risco do chão.")


func _tremer() -> void:
	_arrastar_som()
	var x := _estante.position.x
	var tw := create_tween()
	tw.tween_property(_estante, "position:x", x - 0.02, 0.12)
	tw.tween_property(_estante, "position:x", x, 0.2)


func _arrastar_som() -> void:
	mundo.sons.toca("estante_arrasta" if ResourceLoader.exists("res://sons/estante_arrasta.ogg") else "viga_range")


func _levantar() -> void:
	mundo.sons.toca("porta_destranca")
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(_tranca, "rotation:z", deg_to_rad(88), 0.7)
	Estado.dar("atalho-deposito")
	comodos.portas["porta_fundos"]["pedida"] = 4.0
	mundo.pensa("A barra saiu. Do outro lado é a casa de máquinas. Esta porta agora é minha também.")


## Comodos pergunta antes de abrir. Falso = não abre, e quem explica é o mundo.
func pode_abrir(id: String, aqui: String) -> bool:
	if id == "porta_fundos":
		if Estado.tem("atalho-deposito"):
			return true
		mundo.pensa("Não cede nem um dedo. Tem barra de ferro do outro lado, e alguma coisa pesada encostada.")
		return false
	if aqui == "deposito" or Estado.fatos.has("deposito-aberto") or mauro_la():
		return true
	if Estado.fatos.has("leva-chave-deposito"):
		Estado.fato("deposito-aberto")
		mundo.sons.toca("porta_destranca")
		return true
	if Estado.hora() > SAI:
		mundo.pensa("Trancado. Na maçaneta ficou um fiapo de barbante vermelho.")
	else:
		mundo.pensa("Trancado. Pela fresta sai cheiro de papelão molhado.")
	return false


# ---------------------------------------------------------------- Mauro

func mauro_la() -> bool:
	var p: Pessoa = mundo.pessoas["mauro"]
	return p.visible and Comodos.de(p.position) == "deposito"


## O lampião anda com ele e fica no chão enquanto ele mexe nas caixas.
func _com_mauro() -> void:
	var p: Pessoa = mundo.pessoas["mauro"]
	var h := Estado.hora()
	var onde := Comodos.de(p.position)
	var sim := p.visible and h >= CHEGA and h < SAI + 4 and onde in ["maquinas", "servico", "deposito"]
	_lampiao.visible = sim and (comodos._salas[onde] as Node3D).visible
	_luz_lampiao.visible = _lampiao.visible
	if sim:
		if p.andando() or onde != "deposito":
			_lampiao.position = p.position + p.global_basis * Vector3(-0.30, 0.52, 0.12)
		else:
			_lampiao.position = Vector3(8.95, 0, -12.95)
		_luz_lampiao.light_energy = 1.35 + sin(_t * 11.0) * 0.07 + sin(_t * 4.3) * 0.09
	var segura := sim and onde == "deposito" and not p.andando() and h < SAI - 1 and not Estado.fatos.has("cena:mauro-deposito")
	if segura and p.carga == null:
		p.carregar(_caixa)
	elif not segura and p.carga == _caixa:
		p.largar(self)
		_caixa.transform = Transform3D(Basis(Vector3.UP, 0.15), Vector3(7.86, 0, -12.10))
	_caixa.visible = h >= CHEGA and (p.carga == _caixa or _caixa.position.y < 0.01) and _sala.visible


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	var p: Pessoa = mundo.pessoas["mauro"]
	if p.carga == _caixa:
		p.largar(self)
	_caixa.transform = Transform3D(Basis(Vector3.UP, 0.15), Vector3(7.86, 0 if minuto >= SAI else 5, -12.10))
	_piscou = false
	_apalpou = 0
	empurroes = 3 if _fora() else 0
	for no: Node3D in _casa:
		no.position = _casa[no]
	_estante.position.x -= ANDA if _fora() else 0.0
	for i in 2:
		if _fora() or Estado.fatos.has("estante-lata-%d" % (i + 1)):
			_latas[i].position = _chao_da_lata(i)
	if _fora() or Estado.fatos.has("estante-calco"):
		_calco.position = Vector3(8.35, 0, -13.05)
	_tranca.rotation.z = deg_to_rad(88) if Estado.tem("atalho-deposito") else 0.0
	_esquecida.visible = Estado.noites > 0
	_luz_esquecida.light_energy = 0.3 if Estado.noites > 0 else 0.0
	_lampada.light_energy = 0.0
	_lampada_mat.emission_enabled = false
	_brilhos.visible = false
	for i in _tacas.size():
		_tacas[i].visible = i < (Estado.noites - 1) * 4
		(_tacas[i].get_meta("corpo") as StaticBody3D).collision_layer = 1 if _tacas[i].visible else 0
	_por_chave(minuto)


func no_minuto(minuto: int) -> void:
	_por_chave(minuto)
	if minuto == SAI + 1 and Estado.noites > 0 and Comodos.de(mundo.jogador.position) == "servico" and mundo.pessoas["mauro"].position.distance_to(mundo.jogador.position) < 8.0:
		mundo.ui.falar([{"quem": "Mauro", "texto": "Na capa do meio. Se um dia precisar, alguém acha."}])


func _por_chave(minuto: int) -> void:
	_chave.visible = minuto > SAI and not Estado.fatos.has("leva-chave-deposito")


func _process(delta: float) -> void:
	_t += delta
	var aqui := Comodos.de(mundo.jogador.global_position)
	var dentro := aqui == "deposito"
	var pd: Dictionary = comodos.portas["porta_deposito"]
	var fresta: float = 0.05 * float(pd["abertura"]) if dentro else 0.0        # a luz do corredor entra um pouco
	var fundo := 0.45 if _lampiao.visible and Comodos.de(_lampiao.position) == "deposito" else BREU + fresta     # o lampião rebate em tudo
	claro = move_toward(claro, fundo if dentro else 1.0, delta * 2.2)
	_com_mauro()
	# a porta fecha, a lâmpada pisca uma vez
	var aberta: bool = pd["abertura"] > 0.0
	if _estava_aberta and not aberta and dentro and not _piscou and mundo.jogando:
		_piscou = true
		_piscar_lampada()
	_estava_aberta = aberta
	if _sala.visible:
		var a := 0.86
		if _lampiao.visible and Comodos.de(_lampiao.position) == "deposito":
			a = 0.15
		elif mundo.lanterna_acesa():
			a = 0.25
		for v: MeshInstance3D in _veus:
			v.visible = not dentro
			(v.mesh.surface_get_material(0) as StandardMaterial3D).albedo_color.a = a
