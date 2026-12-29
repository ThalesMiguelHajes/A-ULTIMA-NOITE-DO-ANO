class_name Exterior
extends Node3D
## Portão, estacionamento e varanda. Medidas em MUNDO.md.

const CHAO := -0.45

var mundo: Mundo
var _taca: Node3D
var _caixa: Node3D
var _forma: CollisionShape3D
var _queda: Tween
var _luzes: Array[OmniLight3D] = []
var _casa: Node3D
var _varanda: Node3D
var _estrada_longe := Node3D.new()
var _atras: Array[Node3D] = []        # árvores atrás da casa: de dentro, não se vê


func _ready() -> void:
	_montar()
	_objetos()
	# só a recepção tem luz com sombra; nada de fora precisa entrar nela
	for g in find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mundo.sons.por("vidro_quebra", Vector3(-1.2, 0.3, 4.3), 6, false, 6.0)


func _montar() -> void:
	Pecas.por(self, "exterior/terreno", Vector3.ZERO)
	_varanda = Pecas.por(self, "exterior/varanda", Vector3.ZERO)
	_casa = Pecas.por(self, "exterior/casa_fora", Vector3.ZERO)
	for b in _casa.find_children("col_norte*", "StaticBody3D", true, false):
		b.free()                                 # os cômodos de trás têm as próprias paredes
	Pecas.por(self, "exterior/portao", Vector3.ZERO)
	Pecas.por(self, "exterior/mata_fundo", Vector3.ZERO)

	# o carro detalhado de perto e o simples de longe; a colisão vem no modelo
	for v in [["objetos/carro_fora", 0.0, 9.0], ["objetos/carro_fora_longe", 9.0, 0.0]]:
		var c := Pecas.por(self, v[0], Mundo.CARRO)
		for g: GeometryInstance3D in c.find_children("*", "GeometryInstance3D", true, false):
			g.visibility_range_begin = v[1]
			g.visibility_range_end = v[2]
		for f in ["farol_e", "farol_d"]:             # parado, de farol apagado
			var g: MeshInstance3D = c.find_child(f, true, false)
			g.material_override = Pecas.material("farol_apagado")
		if v[1] > 0.0:
			for b in c.find_children("*", "StaticBody3D", true, false):
				b.free()
	Pecas.por(self, "objetos/caminhonete", Vector3(10, CHAO, 12), 0, Vector3(1.8, 1.7, 4.6))
	Pecas.colisao(self, Vector3(10, CHAO + 0.8, 12), Vector3(1.8, 1.7, 4.6))
	Pecas.por(self, "exterior/banquinho", Vector3(8.6, 0, 4.2), 0, Vector3(0.4, 0.45, 0.4))

	# três luzes de verdade; o resto é material aceso na neblina
	for d in [[Vector3(-2.2, 2.3, 4.9), 1.0, 7.0], [Vector3(7.5, 2.3, 4.9), 0.8, 7.0], [Vector3(0, 2.9, 33.4), 1.4, 9.0]]:
		var l := OmniLight3D.new()
		l.position = d[0]
		l.light_color = Color("#ffc985")
		l.light_energy = d[1]
		l.set_meta("base", d[1])
		l.omni_range = d[2]
		add_child(l)
		_luzes.append(l)

	_montagem()
	add_child(_estrada_longe)
	_prolongar_estrada()
	# fim do trecho 1: cerca e mata fechada
	for w in [[Vector3(-14.95, 1, 21), Vector3(0.4, 4, 32)], [Vector3(14.95, 1, 21), Vector3(0.4, 4, 32)],
		[Vector3(0, 1, 35.6), Vector3(36, 4, 0.4)], [Vector3(-13.7, 1, 7.2), Vector3(2.4, 4, 0.4)], [Vector3(14.3, 1, 7.2), Vector3(1.6, 4, 0.4)],
		[Vector3(-12.6, 1, 6.6), Vector3(0.2, 4, 1.2)], [Vector3(13.6, 1, 6.6), Vector3(0.2, 4, 1.2)]]:
		Pecas.colisao(self, w[0], w[1])


## Eixo e cota da estrada: as mesmas contas de ferramentas/blender/ext_relevo.py.
static func estrada_x(z: float) -> float:
	return sin((z - 40.0) / 13.0) * smoothstep(40.0, 56.0, z)


static func chao(z: float) -> float:
	if z < 34.0:
		return CHAO + 0.33 * smoothstep(25.0, 34.5, z)
	var d := z - 34.0
	return -0.12 + 0.088 * d * d / (d + 22.0)


## Posições sugeridas pela modelagem: [x, y, z, giro, escala, inclinação].
func _montagem() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://modelos/exterior/montagem.json"))
	for nome: String in d:
		if nome == "banquinho":
			continue                             # o da história fica onde Mauro senta
		var lista: Array = d[nome].map(func(p): return _lugar(p))
		if nome == "cadeira_balanco":
			lista = lista.filter(func(t): return t.origin.x < 8.0)
		elif nome == "pinha":
			for i in 7:
				lista.append(Transform3D(Basis(Vector3.UP, i * 0.7), Mundo.CARRO + Vector3(1.75 + fmod(i * 0.37, 0.8), 0, -1.6 + fmod(i * 0.53, 0.9))))
		var longe := 78.0 if nome.begins_with("araucaria") else (60.0 if nome in ["luminaria_jardim", "cerca_modulo"] else (14.0 if nome == "pinha" else 32.0))
		_varios(self, nome, lista, longe)
		if nome.begins_with("araucaria"):
			# a mesma mata, repetida subindo a estrada da abertura
			var mais := []
			for k in range(1, 8):
				for t: Transform3D in lista:
					var z: float = t.origin.z
					if z > 42.0:
						var z2: float = z + 66.0 * k
						mais.append(Transform3D(t.basis, t.origin + Vector3(estrada_x(z2) - estrada_x(z), chao(z2) - chao(z), z2 - z)))
			_varios(_estrada_longe, nome, mais, 78.0)


static func _lugar(p: Array) -> Transform3D:
	var b := Basis.from_euler(Vector3(0, deg_to_rad(p[3]), deg_to_rad(p[5]))).scaled(Vector3.ONE * float(p[4]))
	return Transform3D(b, Vector3(p[0], p[1], p[2]))


## Muitas cópias do mesmo modelo em poucos desenhos, um grupo a cada 40 m de estrada.
func _varios(pai: Node3D, nome: String, lista: Array, longe: float) -> void:
	var no: Node3D = load("res://modelos/exterior/%s.glb" % nome).instantiate()
	Pecas.vestir(no)
	var grupos := {}
	for t: Transform3D in lista:
		grupos.get_or_add(floori(t.origin.z / 40.0), []).append(t)
	for f: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		for chave: int in grupos:
			var g: Array = grupos[chave]
			var meio := Vector3.ZERO
			for t: Transform3D in g:
				meio += t.origin / g.size()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = f.mesh
			mm.instance_count = g.size()
			for i in g.size():
				mm.set_instance_transform(i, Transform3D(g[i].basis, g[i].origin - meio) * f.transform)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.position = meio
			mi.visibility_range_end = longe
			for s in f.mesh.get_surface_count():
				f.mesh.surface_set_material(s, f.get_active_material(s))
			pai.add_child(mi)
			if chave < 0:
				_atras.append(mi)
	no.free()


## A estrada da abertura depois do fim do terreno modelado. Some quando o jogo começa.
func _prolongar_estrada() -> void:
	const XS := [-32.0, -14.0, -8.5, -5.5, -3.9, -3.3, -2.7, -1.3, -0.8, -0.3, 0.3, 0.8, 1.3, 2.7, 3.3, 3.9, 5.5, 8.5, 14.0, 32.0]
	var linhas := 118
	for terra in [false, true]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for l in linhas:
			for c in XS.size() - 1:
				if (absf(XS[c]) < 2.75 and absf(XS[c + 1]) < 2.75) != terra:
					continue
				for q in [[0, 0], [1, 0], [0, 1], [1, 0], [1, 1], [0, 1]]:
					var z: float = 114.6 + 4.0 * (l + q[1])
					var dx: float = XS[c + q[0]]
					var a := absf(dx)
					var x := estrada_x(z) + dx
					var y := chao(z) - 0.16 * exp(-pow((a - 3.3) / 0.55, 2.0)) + 1.5 * smoothstep(3.7, 8.5, a) + 0.6 * smoothstep(8.0, 25.0, a)
					var trilho := a > 0.7 and a < 1.4
					y -= 0.05 if trilho else 0.0
					var tom := (0.55 if trilho else 0.8) if terra else 0.75
					st.set_color(Color(tom, tom, tom))
					st.set_uv(Vector2(x, z))
					st.add_vertex(Vector3(x, y, z))
		st.index()
		st.generate_normals()
		st.generate_tangents()
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = Pecas.material("mat_terra" if terra else "mat_grama")
		_estrada_longe.add_child(mi)
	# os vultos da mata ao lado da estrada, dobrados para acompanhar a subida
	var orig: MeshInstance3D = find_child("mata_estrada", true, false)
	for k in range(1, 8):
		var malha := ArrayMesh.new()
		for s in orig.mesh.get_surface_count():
			var arr := orig.mesh.surface_get_arrays(s)
			var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			for i in vs.size():
				var z: float = vs[i].z
				var z2: float = z + 80.0 * k
				vs[i] += Vector3(estrada_x(z2) - estrada_x(z), chao(z2) - chao(z), z2 - z)
			arr[Mesh.ARRAY_VERTEX] = vs
			malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			malha.surface_set_material(s, orig.get_active_material(s))
		var mi := MeshInstance3D.new()
		mi.mesh = malha
		mi.visibility_range_end = 130.0
		_estrada_longe.add_child(mi)


## Só desenha o que dá para ver de onde o jogador está.
func zona(dentro: bool, na_estrada: bool) -> void:
	_estrada_longe.visible = na_estrada
	for n in _atras:
		n.visible = not dentro
	for n in _casa.get_children():
		if n is MeshInstance3D:
			n.visible = not dentro


func _objetos() -> void:
	var m := mundo
	_caixa = Pecas.por(self, "exterior/caixa_tacas", Vector3(-1.3, 0, 4.35), 25, Vector3(0.4, 0.28, 0.3), true, "mat_madeira_clara")
	_forma = _caixa.find_child("CollisionShape3D", true, false)
	_taca = _caixa.find_child("taca", true, false)
	_taca.reparent(self)
	_taca.rotation = Vector3(PI / 2, 0.6, 0)       # deitada, como quem rolou

	m.registrar("pinhas", Mundo.CARRO + Vector3(2.0, 0.15, -1.2), "Pinhas", "Olhar", func(): m.pensa("A que bateu no teto caiu aqui, em cima de um monte de outras. Todas lascadas do mesmo lado.", "p-pinha"), 2.0)
	m.registrar("pneus", Vector3(-3, CHAO + 0.1, 21), "Marcas de pneu", "Olhar", func(): m.pensa("Vão até o portão e voltam, uma por cima da outra. Comparei com o nosso pneu: é o mesmo.", "p-pneus"), 2.4)
	m.registrar("banquinho", Vector3(8.6, 0.35, 4.2), "Banquinho", "Olhar", func():
		var novo := Estado.dar("mauro")
		m.pensa("Um papel no chão: 96.45 e 101.37, a lápis. No verso, \"Mauro, manutenção\" e um telefone." if novo else "96.45 e 101.37. Deve ser estação de rádio.", "p-frequencias"))
	m.registrar("taca", func(): return _taca.position + Vector3(0, 0.1, 0), "Taça", "Pegar", func():
		m.pensa("A caixa toda virou caco, menos esta. O seu Osvaldo pôs no balcão, em pé, como quem guarda uma prova." if _taca.position.y > 0.5 else "A caixa toda virou caco, menos esta. Rolou até aqui sem um risco.", "p-taca"), 1.8, func(): return _taca.visible)
	_montar_cacos()
	m.registrar("portao", Vector3(0, 0.9, 34), "Portão", "Olhar", func(): m.pensa(_ver_portao()), 2.6)
	m.registrar("caminhonete", Vector3(10, 0.6, 14.4), "Caminhonete", "Olhar", func():
		m.pensa("A corda na caçamba está encharcada. O motor ainda estala, esfriando." if Estado.hora() >= 1363 else "Vermelha, com mais ferrugem que tinta. Na caçamba tem lona, corda e ferramenta."), 2.2)
	for id: String in ["livia", "osvaldo", "mauro", "helena", "gustavo", "kaio", "leroy", "caio", "agnes", "kim"]:
		m.registrar("pessoa-" + id, func(): return m.pessoas[id].olhos() - Vector3(0, 0.5 if m.pessoas[id].sentada() else 0.1, 0), func(): return m.noite1.nome_de(id), "Falar", func(): _falar_com(id), 2.4, func(): return m.pessoas.has(id) and m.pessoas[id].visible)


## O que se vê do portão muda com a hora: 22h17 a araucária cai na estrada.
func _ver_portao() -> String:
	if Estado.hora() >= 1337:
		if Estado.fatos.has("arvore-fora"):
			return "O tronco ficou de lado. Passa um carro, apertado, com alguém corajoso dirigindo."
		return "Uma araucária inteira atravessada na estrada. De carro, daqui ninguém sai hoje."
	if Estado.tem("p-estrada"):
		return "Esta estrada eu já conheço: sai daqui e chega aqui."
	if Estado.hora() >= 1290:
		return "Chuva, lama e neblina. A estrada começa aqui e some em dez metros."
	if Estado.hora() < 1100:
		return "Duas lanternas de ferro e a estrada sumindo na neblina. A gente entrou por aqui agora há pouco."
	return "A estrada some na neblina em dez metros. Ninguém chegou depois da gente."


func _falar_com(id: String) -> void:
	if Noite1.vale():
		mundo.noite1.conversar(id)
		return
	if mundo.noites.conversar(id):
		return
	var escuro := Estado.hora() >= 1363
	var antes := "Ontem" if Estado.noites == 1 else "Na primeira noite"
	match id:
		"livia": mundo.pensa("Ela passou do meu lado chamando o Mauro. Eu respondi. Ela continuou chamando." if escuro else "Ela sorriu para a parede atrás de mim. Eu estou na frente da parede.")
		"osvaldo": mundo.pensa("Ele acena. Para alguém atrás de mim." if Estado.hora() < 1080 else "Dei boa noite. Ele ajeitou a boina e deu boa noite para %s." % ("a chuva" if Estado.hora() >= 1290 else "o cachorro, que nem está aqui"))
		"mauro": mundo.pensa("O rádio no cinto dele chia quando eu chego perto. Ele dá um tapa no rádio.")
		"helena": mundo.pensa("Ela conta as pessoas nos dedos. Para no meu, franze a testa e começa de novo.")
		"gustavo": mundo.pensa("Contei a melhor piada que eu sei. Ele riu, mas foi de outra coisa.")
		"kim":
			if Estado.feitos.has("kim-decorou") or Estado.feitos.has("mao-kim"):
				mundo.pensa("Ele abre e fecha o isqueiro. Olha para onde eu estou, e demora para desviar.")
			else:
				mundo.pensa("%s ele puxou assunto comigo no carro. Hoje olha através de mim." % antes)
		"kaio": mundo.pensa("Perguntei a hora. Ele olhou o relógio, falou a hora, e não foi para mim.")
		"leroy": mundo.pensa("Falei da guitarra. Ele continuou batucando no joelho, no mesmo compasso.")
		"caio": mundo.pensa("%s ele abraçava todo mundo que passava. Eu acabei de passar." % antes)
		"agnes": mundo.pensa("Ela esfrega os braços quando eu chego perto. Procura de onde vem o vento.")


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	var caiu := minuto >= 1063 and not Estado.fatos.has("tacas-salvas")
	_na_mao(false)
	_caixa.visible = true
	_levar_cacos(false)
	_caixa.position = PERTO_DO_BALCAO if not caiu else (CANTO if minuto >= 1077 else Vector3(-1.3, 0, 4.35))
	_caixa.rotation = Vector3(0, 0.44, 0)
	_espalhar(Vector3(-1.3, 0, 4.35))
	_cacos.visible = caiu and minuto < 1077
	if minuto < 1063 or not caiu and minuto < 1070:
		_na_mao(true)
	_taca.visible = caiu
	_taca_no_balcao() if minuto >= 1077 else _taca_deitada(Vector3(-2.0, 0.045, 5.3))
	_luz(minuto < 1363)


const CANTO := Vector3(12.75, 0, 4.25)                 # onde o Osvaldo deixa a caixa dos cacos
const N_CACOS := 26
var _cacos := MultiMeshInstance3D.new()

func _montar_cacos() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v: Vector3 in [Vector3(-0.02, 0, -0.012), Vector3(0.022, 0.004, -0.004), Vector3(-0.004, 0, 0.02)]:
		st.set_normal(Vector3.UP)
		st.add_vertex(v)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.86, 0.93, 0.96, 0.55)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.roughness = 0.08
	m.metallic_specular = 0.9
	st.set_material(m)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = st.commit()
	mm.instance_count = N_CACOS
	_cacos.multimesh = mm
	_cacos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_cacos.visible = false
	add_child(_cacos)


## Sempre no mesmo desenho: em todas as noites eles caem igual.
func _espalhar(centro: Vector3) -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 1743
	for i in N_CACOS:
		var ang := sorte.randf() * TAU
		var d := sorte.randf_range(0.34, 0.85)
		var b := Basis.from_euler(Vector3(sorte.randf_range(-0.2, 0.2), sorte.randf() * TAU, 0)).scaled(Vector3.ONE * sorte.randf_range(0.5, 1.6))
		_cacos.multimesh.set_instance_transform(i, Transform3D(b, centro + Vector3(cos(ang) * d, 0.008, sin(ang) * d)))
	_cacos.multimesh.visible_instance_count = -1


func _taca_deitada(p: Vector3) -> void:
	_taca.rotation = Vector3(PI / 2, 0.6, 0)
	_taca.position = p


func _taca_no_balcao() -> void:
	_taca.rotation = Vector3.ZERO
	_taca.position = Vector3(-0.09, Recepcao.BASE, -1.2)


## Osvaldo ajuda: junta os cacos, põe a taça que sobrou no balcão e leva a caixa para o canto da varanda.
func _juntar(delta: float) -> void:
	var o: Pessoa = mundo.pessoas["osvaldo"]
	var ali := _cacos.visible and o.visible and not o.andando() and Vector2(o.position.x - _caixa.position.x, o.position.z - _caixa.position.z).length() < 1.5
	o.curvado = 1.0 if ali and not o.conversando else 0.0
	if ali and _cacos.multimesh.visible_instance_count != 0:
		_junta += delta * 0.7
		var n := maxi(N_CACOS - int(_junta), 0)
		_cacos.multimesh.visible_instance_count = n


var _junta := 0.0

func _levar_cacos(sim: bool) -> void:
	var o: Pessoa = mundo.pessoas.get("osvaldo")
	if o == null:
		return
	if sim and o.carga == null:
		_junta = 0.0
		_cacos.visible = false
		o.curvado = 0.0
		o.carregar(_caixa)
		_taca_no_balcao()
	elif not sim:
		_junta = 0.0
		if o.carga == _caixa:
			o.largar(self)
	if _forma:
		_forma.set_deferred("disabled", sim)


const PERTO_DO_BALCAO := Vector3(3.35, 0, -0.35)     # onde Lívia pousa a caixa, se ela chegar inteira

## A caixa das taças vai nos braços de Lívia até cair, ou até o balcão.
func _na_mao(sim: bool) -> void:
	var l: Pessoa = mundo.pessoas.get("livia")
	if _queda:
		_queda.kill()
	if l == null:
		return
	if sim and l.carga == null:
		l.carregar(_caixa)
	elif not sim and l.carga:
		l.largar(self)
	if _forma:
		_forma.set_deferred("disabled", sim)


func _process(delta: float) -> void:
	_juntar(delta)
	var o: Pessoa = mundo.pessoas["osvaldo"]
	if o.carga and not o.andando() and o.position.x > 11.5:
		_levar_cacos(false)
		create_tween().tween_property(_caixa, "position", CANTO, 0.6).set_trans(Tween.TRANS_SINE)
	var l: Pessoa = mundo.pessoas.get("livia")
	if l == null or l.carga == null:
		return
	var na_cena := mundo.cenas.ativa in ["tacas", "tacas-outra"] and not Estado.fatos.has("tacas-salvas")
	l.balanco = move_toward(l.balanco, 1.0 if na_cena else 0.0, delta * (0.35 if na_cena else 1.5))
	if Estado.fatos.has("tacas-salvas") and (mundo.cenas.ativa in ["checkin", "hospede"] or not l.andando() and not l.conversando and l.position.distance_to(Vector3(2.7, l.position.y, -0.5)) < 0.4):
		_na_mao(false)
		_queda = create_tween().set_trans(Tween.TRANS_SINE).set_parallel()
		_queda.tween_property(_caixa, "position", PERTO_DO_BALCAO, 0.8)
		_queda.tween_property(_caixa, "rotation", Vector3(0, 0.44, 0), 0.8)


func no_minuto(minuto: int) -> void:
	if minuto == 1063:
		if not Estado.fatos.has("cena:tacas") and not Estado.fatos.has("cena:tacas-outra"):
			quebrar_tacas()
	elif minuto == 1077:
		if not Estado.fatos.has("tacas-salvas"):
			_levar_cacos(true)
	elif minuto == 1363:
		_luz(false)


func _luz(ligada: bool) -> void:
	for l in _luzes:
		l.light_energy = l.get_meta("base") if ligada else 0.0
	Pecas.energia(ligada)


func quebrar_tacas(com_fala := true) -> void:
	_na_mao(false)
	var l: Pessoa = mundo.pessoas["livia"]
	var chao := l.position + l.basis.z.normalized() * 0.55 if l.visible else Vector3(-1.3, 0, 4.4)
	chao.y = 0.0
	_caixa.visible = true
	_queda = create_tween()                      # escapa das mãos, tomba e bate
	_queda.set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_queda.tween_property(_caixa, "position", chao, 0.42)
	_queda.tween_property(_caixa, "rotation", Vector3(0.12, _caixa.rotation.y + 0.5, 0.2), 0.42)
	_queda.chain().tween_property(_caixa, "rotation", Vector3(0, _caixa.rotation.y + 0.6, 0), 0.16)
	var j := mundo.jogador.global_position
	await get_tree().create_timer(0.42).timeout
	mundo.sons.toca("vidro_quebra")
	_espalhar(chao)
	_cacos.visible = true
	for e: Dictionary in mundo.pessoas["osvaldo"].rotina:
		if e.has("cacos"):
			e["em"] = chao + Vector3(0.72, 0, 0.22)
			e["olha"] = chao
	_taca.visible = true
	_taca_deitada(chao + Vector3(0, 0.045, 0))
	# rola até você, se você estiver na varanda; senão, até a escada
	var alvo := Vector3(-2.0, 0, 5.3)
	if j.z > 3.3 and j.z < 6.0:
		alvo = Vector3(j.x, 0, j.z) + (chao - Vector3(j.x, 0, j.z)).normalized() * 0.35
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_property(_taca, "position", alvo + Vector3(0, 0.045, 0), 2.6).set_delay(0.3)
	if com_fala and j.distance_to(Vector3(-1.2, 0, 4.7)) < 12.0:
		mundo.ui.falar([{"quem": "Lívia", "texto": "Ah, não. De novo." if Estado.noites > 0 else "Meu Deus! Desculpa! Eu juro que normalmente sou mais cuidadosa."},
			{"quem": "Osvaldo", "texto": "Larga isso, menina, que eu junto. Vai atender o pessoal."}])
	for p in ["osvaldo", "kaio", "agnes"]:
		if mundo.pessoas[p].visible:
			mundo.pessoas[p].olhar(chao + Vector3(0, 1, 0), 3.0)
