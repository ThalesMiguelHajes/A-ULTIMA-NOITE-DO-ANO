class_name Exterior
extends Node3D
## Portão, estacionamento e varanda. Medidas em MUNDO.md.

const CHAO := -0.45

var mundo: Mundo
var _taca: Node3D
var _caixa: Node3D
var _luzes: Array[OmniLight3D] = []
var _braco: Node3D


func _ready() -> void:
	_montar()
	_objetos()
	# só a recepção tem luz com sombra; nada de fora precisa entrar nela
	for g in find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mundo.sons.por("vidro_quebra", Vector3(-1.2, 0.3, 4.3), 6, false, 6.0)


func _montar() -> void:
	if Pecas.existe("exterior/terreno"):
		Pecas.por(self, "exterior/terreno", Vector3.ZERO)
	else:
		Pecas.caixa(self, Vector3(0, CHAO - 0.05, 17.5), Vector3(24, 0.1, 17), "mat_cascalho")
		Pecas.caixa(self, Vector3(0, CHAO - 0.08, 30), Vector3(90, 0.1, 60), "mat_grama")
	# chão da abertura, além do terreno modelado
	Pecas.caixa(self, Vector3(0, CHAO - 0.12, 210), Vector3(90, 0.1, 320), "mat_grama")
	Pecas.caixa(self, Vector3(0, CHAO - 0.06, 205), Vector3(5, 0.06, 330), "mat_terra")
	Pecas.colisao(self, Vector3(0, CHAO - 0.1, 22), Vector3(44, 0.2, 34))
	if Pecas.existe("exterior/varanda"):
		Pecas.por(self, "exterior/varanda", Vector3.ZERO)
	else:
		Pecas.caixa(self, Vector3(0.5, -0.05, 4.58), Vector3(26, 0.1, 2.85), "mat_madeira_clara")
		Pecas.caixa(self, Vector3(0.5, 2.75, 4.8), Vector3(26.4, 0.08, 3.6), "mat_metal_escuro")
		for i in 8:
			Pecas.caixa(self, Vector3(-12.3 + i * 3.66, 1.35, 5.9), Vector3(0.14, 2.7, 0.14), "mat_madeira_escura")
		for i in 3:
			Pecas.caixa(self, Vector3(-2.2, -0.1 - i * 0.15, 6.2 + i * 0.4), Vector3(2, 0.15, 0.4), "mat_madeira_clara")
	Pecas.colisao(self, Vector3(0.5, -0.1, 4.6), Vector3(26, 0.2, 2.9))
	# rampa da escada e guarda-corpo dos dois lados dela
	Pecas.colisao(self, Vector3(-2.2, -0.325, 6.65), Vector3(2.0, 0.2, 1.46), Vector3(18.5, 0, 0))
	Pecas.colisao(self, Vector3(-7.85, 0.5, 5.98), Vector3(9.3, 1.4, 0.1))
	Pecas.colisao(self, Vector3(6.15, 0.5, 5.98), Vector3(14.7, 1.4, 0.1))
	Pecas.colisao(self, Vector3(-12.55, 1, 4.6), Vector3(0.1, 3, 3))
	Pecas.colisao(self, Vector3(13.55, 1, 4.6), Vector3(0.1, 3, 3))
	Pecas.colisao(self, Vector3(-8.4, 1, 3.05), Vector3(8.4, 3, 0.2))
	Pecas.colisao(self, Vector3(8.9, 1, 3.05), Vector3(9.5, 3, 0.2))
	if Pecas.existe("exterior/casa_fora"):
		Pecas.por(self, "exterior/casa_fora", Vector3.ZERO)
	else:
		Pecas.caixa(self, Vector3(-8.4, 1.35, 3.0), Vector3(8.4, 2.9, 0.2), "mat_madeira_escura")
		Pecas.caixa(self, Vector3(8.9, 1.35, 3.0), Vector3(9.3, 2.9, 0.2), "mat_madeira_escura")
		Pecas.caixa(self, Vector3(0.5, 4.2, -1), Vector3(27, 2.6, 8), "mat_metal_escuro")
		for x in [-9.5, -6.5, 6.5, 10.5]:
			Pecas.caixa(self, Vector3(x, 1.5, 3.12), Vector3(1.3, 1.1, 0.05), "mat_lampada")
	if Pecas.existe("exterior/portao"):
		Pecas.por(self, "exterior/portao", Vector3.ZERO)
	else:
		for x in [-2.3, 2.3]:
			Pecas.caixa(self, Vector3(x, 0.75, 34), Vector3(0.5, 2.4, 0.5), "mat_madeira_escura")
			Pecas.caixa(self, Vector3(x, 2.15, 34), Vector3(0.28, 0.4, 0.28), "mat_lampada")

	Pecas.por(self, "objetos/carro_fora", Mundo.CARRO, 0, Vector3(1.85, 1.6, 4.7), true, "mat_metal_escuro")
	Pecas.colisao(self, Mundo.CARRO + Vector3(0, 0.8, 0), Vector3(1.85, 1.6, 4.7))
	Pecas.por(self, "objetos/caminhonete", Vector3(10, CHAO, 12), 0, Vector3(1.8, 1.7, 4.6))
	Pecas.colisao(self, Vector3(10, CHAO + 0.8, 12), Vector3(1.8, 1.7, 4.6))
	Pecas.por(self, "exterior/cadeira_balanco", Vector3(1.8, 0, 4.0), 0, Vector3(0.6, 1.0, 0.7))
	Pecas.por(self, "exterior/cadeira_balanco", Vector3(3.2, 0, 4.0), -12, Vector3(0.6, 1.0, 0.7))
	Pecas.por(self, "exterior/banquinho", Vector3(8.6, 0, 4.2), 0, Vector3(0.4, 0.45, 0.4))
	for x in [-4.2, -0.4, 5.4]:
		Pecas.por(self, "exterior/vaso_hortensia", Vector3(x, 0, 5.6), 0, Vector3(0.45, 0.7, 0.45), true, "mat_planta")
	for p in [Vector3(-10.5, CHAO, 10), Vector3(-10.5, CHAO, 24), Vector3(12.4, CHAO, 24), Vector3(4, CHAO, 9.6)]:
		Pecas.por(self, "exterior/luminaria_jardim", p, 0, Vector3(0.14, 1.3, 0.14), true, "mat_metal_escuro")

	# três luzes de verdade; o resto é material aceso na neblina
	for d in [[Vector3(-2.2, 2.3, 4.9), 1.0, 7.0], [Vector3(7.5, 2.3, 4.9), 0.8, 7.0], [Vector3(0, 2.0, 33), 1.4, 9.0]]:
		var l := OmniLight3D.new()
		l.position = d[0]
		l.light_color = Color("#ffc985")
		l.light_energy = d[1]
		l.set_meta("base", d[1])
		l.omni_range = d[2]
		add_child(l)
		_luzes.append(l)

	_mata()
	# fim do trecho 1: cerca e mata fechada
	for w in [[Vector3(-16.5, 1, 21), Vector3(0.4, 4, 32)], [Vector3(17.5, 1, 21), Vector3(0.4, 4, 32)],
		[Vector3(0, 1, 35.6), Vector3(36, 4, 0.4)], [Vector3(-14.6, 1, 7.2), Vector3(4.2, 4, 0.4)], [Vector3(15.6, 1, 7.2), Vector3(4.2, 4, 0.4)],
		[Vector3(-12.6, 1, 6.6), Vector3(0.2, 4, 1.2)], [Vector3(13.6, 1, 6.6), Vector3(0.2, 4, 1.2)]]:
		Pecas.colisao(self, w[0], w[1])


## Araucárias em multimesh: centenas de árvores em poucos desenhos.
func _mata() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1912
	var grupos := [[], []]
	for i in 420:
		var z := rng.randf_range(8.0, 350.0)
		var lado := -1.0 if rng.randf() < 0.5 else 1.0
		var perto := 18.5 if z < 36.0 else 5.0
		var p := Vector3(lado * (perto + pow(rng.randf(), 1.6) * 26.0), CHAO, z)
		var e := rng.randf_range(0.8, 1.35)
		grupos[i % 2].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(e, e, e)), p))
	for g in 2:
		var nome := "exterior/araucaria_%d" % (g + 1)
		var fontes: Array[MeshInstance3D] = []
		var no: Node3D
		if Pecas.existe(nome):
			no = load("res://modelos/%s.glb" % nome).instantiate()
			Pecas.vestir(no)
			for m in no.find_children("*", "MeshInstance3D", true, false):
				fontes.append(m)
		else:
			no = Node3D.new()
			fontes.append(Pecas.caixa(no, Vector3(0, 4, 0), Vector3(0.3, 8, 0.3), "mat_madeira_escura"))
			fontes.append(Pecas.caixa(no, Vector3(0, 8.2, 0), Vector3(4, 0.7, 4), "mat_planta"))
		for f in fontes:
			# um multimesh por trecho da estrada, para o que está longe não ser desenhado
			for parte in 6:
				var lista: Array = grupos[g].filter(func(t): return int((t.origin.z - 8.0) / 57.1) == parte)
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = f.mesh
				mm.instance_count = lista.size()
				for i in lista.size():
					mm.set_instance_transform(i, lista[i] * f.transform)
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = mm
				mi.material_override = f.get_active_material(0)
				mi.visibility_range_end = 110.0
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(mi)
		no.free()


func _objetos() -> void:
	var m := mundo
	_caixa = Pecas.por(self, "exterior/caixa_tacas", Vector3(-1.3, 0, 4.35), 25, Vector3(0.4, 0.28, 0.3), true, "mat_madeira_clara")
	_taca = Node3D.new()
	add_child(_taca)
	Pecas.caixa(_taca, Vector3(0, 0.03, 0), Vector3(0.06, 0.06, 0.16), "mat_vidro")
	Pecas.por(self, "exterior/pinha", Mundo.CARRO + Vector3(1.9, 0.0, -1.2), 0, Vector3(0.1, 0.12, 0.1))
	for i in 14:
		Pecas.por(self, "exterior/pinha", Mundo.CARRO + Vector3(1.75 + fmod(i * 0.37, 0.8), 0, -1.6 + fmod(i * 0.53, 0.9)), i * 40.0, Vector3(0.1, 0.1, 0.1))

	m.registrar("pinhas", Mundo.CARRO + Vector3(2.0, 0.15, -1.2), "Pinhas", "Olhar", func(): m.pensa("Uma acabou de cair. As outras estão aqui há mais tempo.", "p-pinha"), 2.0)
	m.registrar("pneus", Vector3(-3, CHAO + 0.1, 21), "Marcas de pneu", "Olhar", func(): m.pensa("Vão até o portão e voltam. Muitas vezes. Sempre o mesmo pneu.", "p-pneus"), 2.4)
	m.registrar("banquinho", Vector3(8.6, 0.35, 4.2), "Banquinho", "Olhar", func():
		var novo := Estado.dar("mauro")
		m.pensa("Um papel no chão. 96.45 e 101.37. E um telefone: Mauro, manutenção." if novo else "96.45 e 101.37.", "p-frequencias"))
	m.registrar("taca", func(): return _taca.position + Vector3(0, 0.1, 0), "Taça", "Pegar", func(): m.pensa("A única inteira. Rolou até o meu pé.", "p-taca"), 1.8, func(): return _taca.visible)
	m.registrar("portao", Vector3(0, 0.9, 34), "Portão", "Olhar", func(): m.pensa("Estrada e neblina. Eu acabei de chegar por ali."), 2.6)
	m.registrar("caminhonete", Vector3(10, 0.6, 14.4), "Caminhonete", "Olhar", func(): m.pensa("Vermelha, velha. O motor está frio."), 2.2)
	for q in [["livia", "Moça do casaco amarelo"], ["osvaldo", "Senhor de poncho"], ["mauro", "Homem do rádio"], ["kaio", "Passageiro"], ["leroy", "Passageiro"], ["caio", "Passageiro"], ["agnes", "Passageira"], ["kim", "Passageira"]]:
		var id: String = q[0]
		m.registrar("pessoa-" + id, func(): return m.pessoas[id].olhos() - Vector3(0, 0.1, 0), q[1], "Falar", func(): _falar_com(id), 2.2, func(): return m.pessoas.has(id) and m.pessoas[id].visible)


func _falar_com(id: String) -> void:
	match id:
		"livia": mundo.pensa("Passou o olhar por mim como se eu fosse parede.")
		"osvaldo": mundo.pensa("Ele acena. Para alguém atrás de mim.")
		"mauro":
			mundo.pensa("Ele bate no rádio com a palma da mão. O chiado aumenta quando eu chego perto.")
		_: mundo.pensa("Viemos no mesmo carro. Não olha para mim.")


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	_caixa.visible = minuto >= 1063
	_taca.visible = minuto >= 1063
	_taca.position = Vector3(-2.0, 0, 5.3)
	_luz(minuto < 1363)


func no_minuto(minuto: int) -> void:
	if minuto == 1063:
		_quebrar_tacas()
	elif minuto == 1363:
		_luz(false)


func _luz(ligada: bool) -> void:
	for l in _luzes:
		l.light_energy = l.get_meta("base") if ligada else 0.0


func _quebrar_tacas() -> void:
	mundo.sons.toca("vidro_quebra")
	_caixa.visible = true
	_taca.visible = true
	_taca.position = Vector3(-1.3, 0, 4.4)
	# rola até você, se você estiver na varanda; senão, até a escada
	var j := mundo.jogador.global_position
	var alvo := Vector3(-2.0, 0, 5.3)
	if j.z > 3.3 and j.z < 6.0:
		alvo = Vector3(j.x, 0, j.z) + (Vector3(-1.3, 0, 4.4) - Vector3(j.x, 0, j.z)).normalized() * 0.35
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_property(_taca, "position", alvo, 2.6).set_delay(0.5)
	if j.distance_to(Vector3(-1.2, 0, 4.7)) < 12.0:
		mundo.ui.falar([{"quem": "Lívia", "texto": "Ah, não. De novo."}])
	for p in ["osvaldo", "kaio", "agnes"]:
		if mundo.pessoas[p].visible:
			mundo.pessoas[p].olhar(Vector3(-1.2, 1, 4.6), 3.0)
