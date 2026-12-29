class_name Trilha
extends Node3D
## Trecho 5: a trilha na mata, o lago, a antena e a construção interditada.
## Modelos em modelos/trilha (ferramentas/blender/tri_*.py). O que se abre por um lado fica aberto para sempre
## (marcas "atalho-…"); o resto volta ao lugar quando a noite recomeça.

const PASTA := "trilha/"
const TORRE := Vector3(2.0, 2.5, -46.8)
const PLATAFORMA := 5.2
const CERCA := Rect2(-1.7, -50.3, 7.4, 7.3)              # x, z
const PREDIO := Rect2(-33.0, -61.0, 12.0, 6.5)
const TETO_X := -25.0                                     # a leste daqui a laje caiu
const DEQUE := Rect2(-60.3, -10.1, 9.9, 2.2)
const SOLTA := Vector3(-31.0, 1.36, -51.0)                # a chapa solta do tapume
const ESCURO := 1363                                      # 22h43
const BARCO := Vector3(-57.3, -0.72, -11.0)

## Por onde se anda aqui (entram em Comodos.CAMINHOS). "h_" são os nós dos chalés.
const CAMINHOS := {
	"t_entrada": [Vector3(-29.6, -0.3, -18), "h_trilha", "t_pedra"],
	"t_pedra": [Vector3(-27, 0.5, -26.5), "t_tronco", "t_oeste", "t_leste"],
	"t_oeste": [Vector3(-31.4, 0.9, -32.5), "t_oeste2"],
	"t_oeste2": [Vector3(-30.6, 1.1, -38), "t_poste"],
	"t_leste": [Vector3(-21, 0.9, -30.5), "t_leste2"],
	"t_leste2": [Vector3(-19.3, 1.2, -36.5), "t_poste"],
	"t_poste": [Vector3(-24.6, 1.2, -42), "t_obra", "t_curva"],
	"t_obra": [Vector3(-25.2, 1.4, -49.2), "t_chapa"],
	"t_chapa": [Vector3(-30.4, 1.4, -49.6), "t_patio"],
	"t_patio": [Vector3(-30.4, 1.4, -52.4), "t_predio", "t_oeste_obra"],
	"t_predio": [Vector3(-27.7, 1.4, -55.6), "t_dentro"],
	"t_dentro": [Vector3(-29.8, 1.4, -57.2)],
	"t_oeste_obra": [Vector3(-34.6, 1.4, -55.8), "t_norte"],
	"t_norte": [Vector3(-45, 1.85, -50.4), "t_norte2"],
	"t_norte2": [Vector3(-50.4, 1.85, -42.6), "t_barranco"],
	"t_barranco": [Vector3(-53, 1.7, -36.9)],
	"t_curva": [Vector3(-10.8, 1.9, -41), "t_antena", "t_mirante"],
	"t_mirante": [Vector3(-8.4, 1.6, -35.5)],
	"t_antena": [Vector3(-3.4, 2.5, -42.0), "t_antena2"],
	"t_antena2": [Vector3(6.6, 2.5, -42.4)],
	"t_tronco": [Vector3(-38.4, 0.36, -28), "t_margem"],
	"t_margem": [Vector3(-45.6, 0.05, -23.3), "t_lago"],
	"t_lago": [Vector3(-50.2, -0.38, -19.3), "t_lago2", "t_praia"],
	"t_praia": [Vector3(-53.6, -0.4, -27)],
	"t_lago2": [Vector3(-49.5, -0.4, -9), "t_deque", "t_lago3"],
	"t_deque": [Vector3(-55, -0.27, -9)],
	"t_lago3": [Vector3(-46.4, -0.45, -2), "h_lago"],
	"t_faixa": [Vector3(18.6, -0.42, -4), "t_faixa2"],
	"t_faixa2": [Vector3(17, 1.4, -36)],
}

var mundo: Mundo
var _dentro := false                 # o jogador está na minha parte do mapa
var _breu := 0.0                     # 0 céu aberto, 1 mata fechada: quanto da luz do céu se perde
var _alto := 0.0                     # em cima da torre a neblina fica para baixo
var _agua: ShaderMaterial
var _farol: MeshInstance3D
var _luz_farol := OmniLight3D.new()
var _lampada: MeshInstance3D
var _luz_obra := OmniLight3D.new()
var _margem: MeshInstance3D          # a luz do outro lado do lago
var _portoes := {}                   # id -> {folha, col, abre, aberto}
var _chapa: Node3D
var _chapa_col: StaticBody3D
var _prancha: Node3D
var _tampa: Node3D
var _barco: Node3D
var _pe: Node3D
var _vulto: Sprite3D
var _torcida := false                # o receptor está na sua mão
var _voltando: Array = []            # [Pessoa, até que minuto]
var _some_vulto := 0.0
var _vultos := 0                     # quantos já apareceram nesta noite
var _espera_vulto := 40.0
var _andou_ate := 0.0
var _parado := 0.0
var _passo_devido := false
var _apagou_margem := 0.0
var _t := 0.0


## Esta posição é do trecho 5? (os chalés ficam entre x -45 e -15, com z acima de -14)
static func aqui(p: Vector3) -> bool:
	return Comodos.ao_ar_livre(p) and p.z < 10.0 and (p.x < -45.0 or p.z < -14.2 or p.x > 15.0 or p.x > 13.5 and p.z < 7.0)


## Daqui a neblina já escondeu a pousada (de cima da torre, não).
func longe_da_casa(p: Vector3) -> bool:
	return aqui(p) and (p.z < (-17.0 if p.x < 0.0 else -19.0) or p.x < -52.0) and _alto < 0.01 and p.y < TORRE.y + 3.0


static func na_obra(p: Vector3) -> bool:
	return p.x > -36.2 and p.x < -17.6 and p.z > -62.2 and p.z < -50.9


static func no_predio(p: Vector3) -> bool:
	return PREDIO.has_point(Vector2(p.x, p.z))


## A chuva não entra aqui.
static func coberto(p: Vector3) -> bool:
	return no_predio(p) and p.x < TETO_X


func _ready() -> void:
	_materiais()
	_montar()
	_atalhos()
	_luzes()
	_sons()
	_registrar()
	for g: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


# ---------------------------------------------------------------- montar

func _materiais() -> void:
	var m := Pecas._materiais
	var chao := ShaderMaterial.new()
	chao.shader = load("res://scripts/chao_mata.gdshader")
	chao.set_shader_parameter("grama", load("res://texturas/mat_grama/cor.jpg"))
	chao.set_shader_parameter("terra", load("res://texturas/mat_terra/cor.jpg"))
	m["mat_mata_chao"] = chao

	var ruido := FastNoiseLite.new()
	ruido.frequency = 0.03
	ruido.fractal_octaves = 3
	var tex := NoiseTexture2D.new()
	tex.width = 128
	tex.height = 128
	tex.seamless = true
	tex.as_normal_map = true
	tex.bump_strength = 5.0
	tex.noise = ruido
	_agua = ShaderMaterial.new()
	_agua.shader = load("res://scripts/agua_mata.gdshader")
	_agua.set_shader_parameter("ondas", tex)
	m["mat_tri_agua"] = _agua

	var tela := StandardMaterial3D.new()
	tela.albedo_texture = load("res://texturas/alambrado.png")
	tela.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	tela.alpha_scissor_threshold = 0.4
	tela.cull_mode = BaseMaterial3D.CULL_DISABLED
	tela.vertex_color_use_as_albedo = true
	m["mat_alambrado"] = tela

	var con := StandardMaterial3D.new()
	con.albedo_texture = load("res://texturas/mat_concreto/cor.jpg")
	con.roughness = 0.92
	con.vertex_color_use_as_albedo = true
	con.uv1_scale = Vector3.ONE / 2.4
	m["mat_concreto"] = con

	m["mat_tri_brilho"] = _aceso(Color("#ff2a12"))
	m["mat_tri_lampada"] = _aceso(Color("#ffc27a"))


## Lâmpada que a neblina não apaga: é por ela que se acha o caminho.
static func _aceso(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = cor
	m.disable_fog = true
	return m


func _montar() -> void:
	for n: String in ["trilha_chao", "trilha_mata", "marcos", "tronco", "cabos", "fitas", "agua", "deque", "antena", "obra", "fundos_casa"]:
		var no := Pecas.por(self, PASTA + n, Vector3.ZERO)
		no.name = n
		for g: GeometryInstance3D in no.find_children("*", "GeometryInstance3D", true, false):
			g.visibility_range_end = {"trilha_chao": 68.0, "trilha_mata": 66.0, "antena": 62.0, "fundos_casa": 60.0, "agua": 90.0, "obra": 60.0}.get(n, 38.0)
	for x: Array in [["poste", Vector3(-26.3, 1.16, -43.5), 20.0], ["placa_estacao", Vector3(-22.6, 1.25, -44.0), -28.0], ["placa_nadar", Vector3(-51.0, -0.55, -6.1), 78.0],
			["mochila", Vector3(-32.45, 1.02, -35.6), 78.0], ["caixa_pesca", Vector3(-58.4, -0.27, -9.72), 12.0], ["caixa_forca", Vector3(-0.75, 2.5, -42.35), 0.0],
			["exterior", Vector3.ZERO, 0.0]]:
		if x[0] == "exterior":
			continue
		var no := Pecas.por(self, PASTA + x[0], x[1], x[2])
		no.name = x[0]
		_alcance(no, 34.0)
	_tampa = get_node("caixa_forca").find_child("tampa", true, false)
	var g := Pecas.por(self, "externos/guarda_chuva_aberto", Vector3(-18.35, 1.92, -34.6))
	g.rotation = Vector3(PI - 0.22, 0.7, 0.15)
	_alcance(g, 26.0)
	var b := Pecas.por(self, "externos/galochas", Vector3(-10.9, 1.14, -28.6), 205.0)
	_alcance(b, 22.0)
	_barco = Pecas.por(self, PASTA + "barco", BARCO)
	_alcance(_barco, 40.0)
	_pe = Pecas.por(_barco, PASTA + "pe_de_cabra", Vector3(0.12, 0.245, 0.12), 74.0)
	_alcance(_pe, 14.0)
	_pegadas()
	_arvores()
	_podar_mata_da_frente()


## A mata de papel que cercava o estacionamento entra no caminho: aqui a mata é outra.
func _podar_mata_da_frente() -> void:
	for f: MeshInstance3D in mundo.exterior.find_children("mata_patio*", "MeshInstance3D", true, false):
		var nova := ArrayMesh.new()
		for s in f.mesh.get_surface_count():
			var a := f.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var antes: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var fica := PackedInt32Array()
			for i in range(0, antes.size(), 3):
				var p := f.global_transform * ((v[antes[i]] + v[antes[i + 1]] + v[antes[i + 2]]) / 3.0)
				if not (p.z < -14.0 or p.x < -45.0 or p.x > 14.0 and p.z < 9.5):
					fica.append_array([antes[i], antes[i + 1], antes[i + 2]])
			if fica.is_empty():
				continue
			a[Mesh.ARRAY_INDEX] = fica
			nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			nova.surface_set_material(nova.get_surface_count() - 1, f.get_active_material(s))
		f.mesh = nova


static func _alcance(no: Node, longe: float) -> void:
	for g: GeometryInstance3D in no.find_children("*", "GeometryInstance3D", true, false):
		g.visibility_range_end = longe


## Muitas árvores em poucos desenhos: um grupo a cada 40 m.
func _arvores() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://modelos/trilha/montagem.json"))
	for nome: String in d:
		var no: Node3D = load("res://modelos/%s.glb" % (PASTA + nome if nome == "arvore" else "exterior/" + nome)).instantiate()
		Pecas.vestir(no)
		var grupos := {}
		for p: Array in d[nome]:
			grupos.get_or_add(Vector2i(floori(p[0] / 40.0), floori(p[2] / 40.0)), []).append(Exterior._lugar(p))
		for f: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
			for s in f.mesh.get_surface_count():
				f.mesh.surface_set_material(s, f.get_active_material(s))
			for k: Vector2i in grupos:
				var meio := Vector3(k.x * 40.0 + 20.0, 0, k.y * 40.0 + 20.0)
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = f.mesh
				mm.instance_count = grupos[k].size()
				for i in mm.instance_count:
					mm.set_instance_transform(i, Transform3D(grupos[k][i].basis, grupos[k][i].origin - meio) * f.transform)
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = mm
				mi.position = meio
				mi.visibility_range_end = 68.0
				add_child(mi)
		no.free()


## Seis pares indo para o lago, sempre no mesmo lugar.
func _pegadas() -> void:
	var img := Image.create(32, 64, false, Image.FORMAT_RGBA8)
	for y in 64:
		for x in 32:
			var a := Vector2((x - 15.5) / 11.0, (y - 20.0) / 19.0).length()       # a sola
			var b := Vector2((x - 15.5) / 9.0, (y - 51.0) / 10.5).length()        # o salto
			img.set_pixel(x, y, Color(0.045, 0.036, 0.026, 0.78 * smoothstep(1.0, 0.8, minf(a, b))))
	img.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.roughness = 0.25
	var q := PlaneMesh.new()
	q.size = Vector2(0.115, 0.29)
	q.material = m
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = q
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 6
	var l: Array[Transform3D] = []
	var linha := [Vector3(-29.75, -0.40, -15.2), Vector3(-29.4, -0.27, -18.2), Vector3(-26.9, 0.17, -22.6), Vector3(-27.4, 0.5, -26.2), Vector3(-33, 0.62, -29.2), Vector3(-37.4, 0.42, -28.3)]
	for quem in 6:
		var fora := sorte.randf_range(-0.55, 0.55)
		var tam := sorte.randf_range(0.86, 1.12)
		var lado := 1.0
		for i in linha.size() - 1:
			var a: Vector3 = linha[i]
			var b: Vector3 = linha[i + 1]
			var dir := (b - a).normalized()
			var ao_lado := Vector3(-dir.z, 0, dir.x)
			var n := int(a.distance_to(b) / 0.66)
			for k in n:
				lado = -lado
				if sorte.randf() < 0.3:                  # a chuva já levou
					continue
				var p := a.lerp(b, (k + sorte.randf_range(-0.15, 0.15)) / n) + ao_lado * (fora + lado * 0.09)
				l.append(Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.z) + sorte.randf_range(-0.12, 0.12)).scaled(Vector3.ONE * tam), p))
	mm.instance_count = l.size()
	for i in l.size():
		mm.set_instance_transform(i, l[i])
	var mi := MultiMeshInstance3D.new()
	mi.name = "pegadas"
	mi.multimesh = mm
	mi.visibility_range_end = 40.0
	add_child(mi)


## As pegadas assentam no chão de verdade: só dá para medir depois que a física existe.
func _assentar_pegadas() -> void:
	var mm: MultiMesh = get_node("pegadas").multimesh
	for i in mm.instance_count:
		var t := mm.get_instance_transform(i)
		var r := _raio(t.origin + Vector3(0, 1.5, 0), t.origin - Vector3(0, 1.5, 0))
		if r.is_empty():
			continue
		var n: Vector3 = r["normal"]
		t.basis = Basis(Quaternion(Vector3.UP, n)) * t.basis
		t.origin = r["position"] + n * 0.012
		mm.set_instance_transform(i, t)


func _raio(a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b)
	q.exclude = [mundo.jogador.get_rid()]
	return get_world_3d().direct_space_state.intersect_ray(q)


## A altura do chão debaixo de um ponto; a própria altura se não houver chão.
func chao(p: Vector3) -> float:
	var r := _raio(p + Vector3(0, 1.1, 0), p - Vector3(0, 3.0, 0))
	return p.y if r.is_empty() else float(r["position"].y)


# ---------------------------------------------------------------- portões, chapa, prancha

## Um portão de tela: a folha gira na dobradiça e a parede dele some junto.
func _portao(id: String, dobradica: Vector3, giro: float, abre: float) -> void:
	var folha := Pecas.por(self, PASTA + "portao_tela", dobradica, giro)
	_alcance(folha, 36.0)
	var meio := dobradica + Basis(Vector3.UP, deg_to_rad(giro)) * Vector3(0.6, 1.2, 0)
	_portoes[id] = {"folha": folha, "col": Pecas.colisao(self, meio, Vector3(1.24, 2.6, 0.1), Vector3(0, giro, 0)), "fechado": giro, "abre": abre, "aberto": false}


func _abrir(id: String, sim := true, ja := false) -> void:
	var p: Dictionary = _portoes[id]
	if p["aberto"] == sim and not ja:
		return
	p["aberto"] = sim
	p["col"].collision_layer = 0 if sim else 1
	var alvo := deg_to_rad(p["fechado"] + (p["abre"] if sim else 0.0))
	if p.has("tw") and p["tw"]:
		p["tw"].kill()
	if ja:
		p["folha"].rotation.y = alvo
	else:
		p["tw"] = create_tween().set_trans(Tween.TRANS_SINE)
		p["tw"].tween_property(p["folha"], "rotation:y", alvo, 0.9)


## Pano de tela com dois canos, para fechar o que sobra dos lados do portão.
func _tela(a: Vector3, b: Vector3) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var c := a.distance_to(b) / 0.32
	var alto := 2.1
	for i: int in [0, 1, 2, 0, 2, 3]:
		var q: Array = [[a, Vector2.ZERO], [b, Vector2(c, 0)], [b + Vector3(0, alto, 0), Vector2(c, alto / 0.32)], [a + Vector3(0, alto, 0), Vector2(0, alto / 0.32)]][i]
		st.set_normal((b - a).cross(Vector3.UP).normalized())
		st.set_color(Color(0.75, 0.75, 0.75))
		st.set_uv(q[1])
		st.add_vertex(q[0])
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = Pecas.material("mat_alambrado")
	m.visibility_range_end = 36.0
	add_child(m)
	var cano := CylinderMesh.new()
	cano.top_radius = 0.032
	cano.bottom_radius = 0.032
	cano.height = 2.7
	cano.radial_segments = 7
	cano.rings = 1
	for p: Vector3 in [a, b]:
		var k := MeshInstance3D.new()
		k.mesh = cano
		k.material_override = Pecas.material("mat_metal_escuro")
		k.position = p + Vector3(0, 1.05, 0)
		k.visibility_range_end = 36.0
		add_child(k)
	var d := b - a
	Pecas.colisao(self, (a + b) / 2 + Vector3(0, 1.2, 0), Vector3(d.length(), 2.8, 0.1), Vector3(0, rad_to_deg(atan2(-d.z, d.x)), 0))


const P_LESTE := Vector3(9.42, 2.36, -42.9)              # portão dos fundos da antena
const G_LESTE := 56.3

func _atalhos() -> void:
	_portao("cerca", Vector3(1.4, 2.5, -43.0), 0.0, 100.0)
	# o caminho do lado leste: portão no alto, com trava elétrica, e outro embaixo, com ferrolho por dentro
	var b := Basis(Vector3.UP, deg_to_rad(G_LESTE))
	_portao("atalho-antena", P_LESTE, G_LESTE, -100.0)
	_tela(P_LESTE + b * Vector3(-2.2, 0, 0), P_LESTE)
	_tela(P_LESTE + b * Vector3(1.24, 0, 0), P_LESTE + b * Vector3(3.4, -0.1, 0))
	_portao("atalho-tela", Vector3(14.95, -0.46, 9.1), 90.0, -100.0)
	_tela(Vector3(14.95, -0.46, 7.86), Vector3(14.95, -0.46, 7.1))
	_tela(Vector3(14.95, -0.46, 10.0), Vector3(14.95, -0.46, 9.1))
	# a chapa do tapume
	_chapa = Pecas.por(self, PASTA + "folha_tapume", SOLTA)
	_alcance(_chapa, 40.0)
	_chapa_col = Pecas.colisao(self, SOLTA + Vector3(0.6, 1.4, 0), Vector3(1.24, 3.4, 0.12))
	_prancha = Pecas.por(self, PASTA + "prancha", Vector3.ZERO)
	_alcance(_prancha, 34.0)


func _por_atalhos() -> void:
	for id: String in ["atalho-antena", "atalho-tela"]:
		_abrir(id, Estado.tem(id), true)
	_abrir("cerca", Estado.fatos.has("antena-aberta"), true)
	_abrir_chapa(Estado.tem("atalho-tapume"))
	_por_prancha(Estado.tem("atalho-prancha"))


func _abrir_chapa(sim: bool) -> void:
	_chapa.rotation = Vector3(0, deg_to_rad(76.0 if sim else 0.0), 0)
	_chapa_col.collision_layer = 0 if sim else 1


const NO_CHAO := Transform3D(Basis(Vector3(-0.874, 0, -0.486), Vector3(0, 1, 0), Vector3(0.486, 0, -0.874)), Vector3(-53.35, 1.84, -37.6))
var _na_rampa := Transform3D(Basis(Vector3.RIGHT, deg_to_rad(28.6)), Vector3(-53.05, 1.77, -36.65))

func _por_prancha(sim: bool) -> void:
	_prancha.transform = _na_rampa if sim else NO_CHAO
	for c: CollisionShape3D in _prancha.find_children("*", "CollisionShape3D", true, false):
		c.set_deferred("disabled", not sim)


# ---------------------------------------------------------------- luz e som

func _luzes() -> void:
	_farol = find_child("antena_farol", true, false)
	_farol.visibility_range_end = 0.0
	_lampada = find_child("obra_lampada", true, false)
	for s in _lampada.mesh.get_surface_count():
		_lampada.set_surface_override_material(s, Pecas._materiais["mat_tri_lampada"])
	for x: Array in [[_luz_farol, TORRE + Vector3(0, 9.0, 0), "#ff3a22", 16.0], [_luz_obra, Vector3(-30.2, 3.45, -56.0), "#ffc27a", 7.0]]:
		x[0].position = x[1]
		x[0].light_color = Color(x[2])
		x[0].omni_range = x[3]
		x[0].light_energy = 0.0
		add_child(x[0])
	_margem = MeshInstance3D.new()
	var e := SphereMesh.new()
	e.radius = 0.09
	e.height = 0.18
	e.radial_segments = 8
	e.rings = 4
	_margem.mesh = e
	_margem.material_override = _aceso(Color("#e8c890"))
	_margem.position = Vector3(-80.2, 0.75, -15.5)
	_margem.visible = false
	add_child(_margem)
	_vulto = Sprite3D.new()
	_vulto.texture = load("res://texturas/silhueta.png")
	_vulto.pixel_size = 2.25 / 512.0
	_vulto.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	_vulto.modulate = Color(0, 0, 0, 0)
	_vulto.visible = false
	add_child(_vulto)


func _sons() -> void:
	var s := mundo.sons
	s.por("agua_lago", Vector3(-53.5, -0.5, -9.0), -4, true, 4.5)
	s.por("chuva_folhas", Vector3.INF, -60, true)
	for n in ["agua_lago", "chuva_folhas"]:
		s.toca(n)


func _calar() -> void:
	for n in ["agua_lago", "chuva_folhas"]:
		mundo.sons.para(n)


## O clima daqui: chamado por Mundo._aplicar_clima depois de fazer as contas dele.
func clima(env: Environment, ceu: DirectionalLight3D) -> void:
	if _breu > 0.0:
		env.ambient_light_energy *= lerpf(1.0, 0.42, _breu)
		ceu.light_energy *= lerpf(1.0, 0.25, _breu)
	if _alto > 0.0:
		env.fog_density *= lerpf(1.0, 0.42, _alto)
	_agua.set_shader_parameter("ceu", env.background_color)


## Quanto a copa fecha em cima deste ponto.
func _fecho(p: Vector3) -> float:
	if not _dentro:
		return 0.0
	if p.x < -47.5:
		return 0.25
	if no_predio(p):
		return 1.0
	if na_obra(p) or p.z < -40.0 and p.x > -6.0 and p.x < 10.0:
		return 0.4
	return 1.0


# ---------------------------------------------------------------- a noite

func situar(minuto: int) -> void:
	_voltando = []
	_torcida = false
	_vultos = 0
	_vulto.visible = false
	_por_atalhos()
	_tampa.rotation.y = deg_to_rad(-105.0 if Estado.fatos.has("antena-aberta") else 0.0)
	_pe.visible = not _leva_pe()
	if minuto >= 1291 and minuto < 1310:
		_mauro_na_torre()
	for n in ["agua_lago", "chuva_folhas"]:
		if minuto < Estado.FIM - 1 and mundo.sons._tocadores.has(n) and not mundo.sons._tocadores[n].playing:
			mundo.sons.toca(n)


func no_minuto(m: int) -> void:
	match m:
		1291: _mauro_na_torre()
		1310: _abrir("cerca", Estado.fatos.has("antena-aberta"))
		1316: mundo.pessoas["mauro"].position = Comodos.CAMINHOS["v_fim"][0]
		Estado.FIM - 1: _calar()


## 21h30: Mauro confere a torre. Ele sai pela varanda e, seis minutos depois, está aqui.
func _mauro_na_torre() -> void:
	var p: Pessoa = mundo.pessoas["mauro"]
	if p.ocupada:
		return
	p.ir([])
	p.position = MAURO
	p.encarar(TORRE + Vector3(0.6, 1.3, 0.9))
	p.alvo_olhar = Vector3.INF
	_abrir("cerca", true)

const MAURO := Vector3(2.55, 2.5, -44.35)

func montar_rotinas() -> void:
	mundo.pessoas["mauro"].rotina.append_array([
		{"as": 1291, "por": [MAURO], "olha": TORRE + Vector3(0.6, 0, 0.9)},
		{"as": 1310, "por": [Vector3(2.0, 2.5, -42.2), Vector3(6.6, 2.5, -42.6), Vector3(8.6, 2.45, -43.6), Vector3(12.6, 2.2, -41.2), Vector3(17, 1.4, -36)], "some": true},
		{"as": 1316, "ate": "v_fim", "some": true, "ja": true}])
	mundo.cenas.mais_acoes.append(self)
	mundo.cenas.juntar("res://dados/trilha.txt")
	mundo.cenas.acabou.connect(_acabou_cena)


func _leva_pe() -> bool:
	return Estado.fatos.has("leva-pe-de-cabra")


func _process(delta: float) -> void:
	_t += delta
	if Engine.get_physics_frames() > 3 and not has_meta("assentou"):
		set_meta("assentou", true)
		_assentar_pegadas()
	var j := mundo.jogador.global_position
	_dentro = aqui(j)
	visible = _dentro or j.x < -20.0 and j.z < 3.0 or j.x > 9.0 and j.z > 3.0 and j.z < 24.0
	var f := _fecho(j)
	_breu = move_toward(_breu, f, delta * 0.5)
	_alto = move_toward(_alto, 1.0 if _dentro and j.y > TORRE.y + 3.0 else 0.0, delta * 0.8)
	if _dentro:
		if not Estado.fatos.has("na-mata"):
			Estado.fatos["na-mata"] = true
	else:
		Estado.fatos.erase("na-mata")
	mundo.sons.volume("chuva_folhas", linear_to_db(maxf(_breu * 0.55 * (0.5 if coberto(j) else 1.0), 0.001)))
	_farol_pisca()
	if not visible:
		return
	_barco.position.y = BARCO.y + sin(_t * 0.9) * 0.018
	_barco.rotation = Vector3(sin(_t * 0.7) * 0.03, 0.09 + sin(_t * 0.23) * 0.05, sin(_t * 1.1) * 0.02)
	var h := Estado.minuto
	_agua.set_shader_parameter("chuva", 1.0 if mundo._chuva.emitting else 0.0)
	_agua.set_shader_parameter("casa", smoothstep(1363.0, 1363.6, h) * (1.0 - smoothstep(1370.0, 1370.3, h)))
	_lampada_da_obra(j, delta)
	_luz_da_margem(j, delta)
	if mundo.jogando and _dentro:
		_presenca(j, delta)
		_no_chao()
		_voltar()
		if mundo.jogador.livre and not mundo.cenas.ocupada() and Estado.correndo and not mundo.ui.falando():
			_a_comecar(j)


## De sete em sete segundos, com ou sem energia na pousada.
func _farol_pisca() -> void:
	var f := fmod(_t, 7.0)
	var aceso := f < 0.7
	_farol.visible = aceso
	_luz_farol.light_energy = 1.5 * sin(minf(f / 0.7, 1.0) * PI) if aceso and visible else 0.0


## Quem anda aqui pisa no chão que existe, não numa cota só.
func _no_chao() -> void:
	for p: Pessoa in mundo.pessoas.values():
		if p.visible and aqui(p.position) and not p.has_meta("no_ar"):
			p.position.y = lerpf(p.position.y, chao(p.position), 0.35)
			if p.andando():
				p._caminho[0].y = p.position.y


# ---------------------------------------------------------------- o que não se explica

## A luz da obra: acesa enquanto você está longe.
func _lampada_da_obra(j: Vector3, delta: float) -> void:
	var d := Vector2(j.x + 30.2, j.z + 56.0).length()
	var quer := Estado.hora() >= 1130 and not Estado.fatos.has("obra-apagou")
	if quer and d < 9.5:
		Estado.fato("obra-apagou")
		quer = false
		mundo.sons.toca("luminaria_falha")
	_lampada.visible = quer or _luz_obra.light_energy > 0.05
	_luz_obra.light_energy = move_toward(_luz_obra.light_energy, 1.1 if quer else 0.0, delta * (0.8 if quer else 6.0))


## 20h10 a 20h45: alguém com uma luz na outra margem, onde não há caminho. Some se você olha demais.
func _luz_da_margem(j: Vector3, delta: float) -> void:
	var h := Estado.hora()
	var pode := h >= 1210 and h < 1245 and not Estado.fatos.has("margem-apagou") and j.x < -45.0
	if pode and _margem.visible:
		var d := _margem.global_position - mundo.jogador.camera.global_position
		if d.normalized().dot(-mundo.jogador.camera.global_basis.z) > 0.985:
			_apagou_margem += delta
			if _apagou_margem > 9.0:
				Estado.fato("margem-apagou")
		_margem.position.z = -15.5 + sin(_t * 0.21) * 2.4
		_margem.scale = Vector3.ONE * (1.0 + 0.25 * sin(_t * 5.3) * sin(_t * 1.9))
	elif not pode:
		_apagou_margem = 0.0
	_margem.visible = pode


## Longe, no fim da curva, alguém em pé. E um passo a mais na madeira, depois que você para.
func _presenca(j: Vector3, delta: float) -> void:
	var andou := mundo.jogador.andou
	if andou > _andou_ate + 0.002:
		_andou_ate = andou
		_parado = 0.0
		_passo_devido = _passo_devido or DEQUE.has_point(Vector2(j.x, j.z)) and j.x < -55.0
	else:
		_parado += delta
		if _passo_devido and _parado > 0.75:
			_passo_devido = false
			if Estado.hora() >= 1160 and not Estado.fatos.has("passo-a-mais"):
				Estado.fato("passo-a-mais")
				mundo.sons.toca("passos_madeira_2")
	if _vulto.visible:
		var cam := mundo.jogador.camera
		var d := _vulto.global_position + Vector3(0, 0.3, 0) - cam.global_position
		if d.normalized().dot(-cam.global_basis.z) > 0.95:
			_some_vulto += delta
		if _some_vulto > 1.3 or d.length() < 10.0 or d.length() > 30.0:
			_vulto.modulate.a = move_toward(_vulto.modulate.a, 0.0, delta * 3.0)
			if _vulto.modulate.a <= 0.0:
				_vulto.visible = false
				_espera_vulto = randf_range(70.0, 130.0)
		else:
			_vulto.modulate.a = move_toward(_vulto.modulate.a, 0.62, delta * 0.5)
		return
	_espera_vulto -= delta
	if _espera_vulto > 0.0 or _vultos >= 3 or Estado.hora() < 1190 or mundo.cenas.ocupada():
		return
	_espera_vulto = 6.0
	var frente := -mundo.jogador.global_basis.z
	for n: String in CAMINHOS:
		var p: Vector3 = CAMINHOS[n][0]
		var d := p - j
		if d.length() > 14.0 and d.length() < 21.0 and d.normalized().dot(frente) > 0.7 and not mundo.alguem_perto(p, 9.0) and not no_predio(p):
			var r := _raio(mundo.jogador.camera.global_position, p + Vector3(0, 1.5, 0))
			if r.is_empty():
				_vulto.position = Vector3(p.x, chao(p) + 1.12, p.z)
				_vulto.visible = true
				_some_vulto = 0.0
				_vultos += 1
				return


# ---------------------------------------------------------------- examinar

func _registrar() -> void:
	var m := mundo
	var diz := func(id: String, p: Vector3, nome: String, texto: String, pista := "", alcance := 1.9, vale := Callable(), verbo := "Olhar") -> void:
		m.registrar("t_" + id, p, nome, verbo, func(): m.pensa(texto, pista), alcance, vale)
	# ---- a trilha
	diz.call("pegadas", Vector3(-28.6, 0.0, -20.0), "Pegadas", "Seis pares no barro, todos indo. Encaixei o pé num deles. É o meu número, e por aqui eu ainda não tinha passado.", "p-trilha", 1.9)
	diz.call("pedra", Vector3(-26.2, 1.35, -29.7), "Pedra", "De longe é um bicho deitado. De perto é uma pedra. De longe de novo, continuo achando que é bicho.", "", 2.6)
	diz.call("mochila", Vector3(-32.3, 1.25, -35.6), "Mochila", "Ficha de manutenção, carimbo P-2. Três serviços marcados: um às 17:40, um às 17:40 e outro às 17:40. Pontualidade não falta.", "p-mochila", 2.1, Callable(), "Abrir")
	diz.call("guarda_chuva", Vector3(-18.5, 1.6, -34.6), "Guarda-chuva", "Aberto, de cabeça para baixo, cheio até a borda. Nunca vi um guarda-chuva perder de tanto.", "", 2.3)
	diz.call("poste", Vector3(-26.2, 1.9, -43.35), "Poste", "Três cabos da grossura do meu pulso descem pelo poste e entram na terra. Mais adiante saem: um vai para cada lado da mata.", "", 2.2)
	diz.call("placa", Vector3(-22.6, 2.7, -44.0), "Placa", "\"Estação Meteorológica Experimental, área restrita.\" Nunca soube que previsão do tempo precisava de segredo.", "p-estacao", 2.8)
	diz.call("fita", Vector3(-21.95, 2.1, -46.4), "Fita zebrada", "Quem amarrou deu três nós. Quem passou depois só abaixou a cabeça.", "", 2.4)
	diz.call("galocha", Vector3(-10.9, 1.3, -28.6), "Galochas", "Um par de galochas, lado a lado, bicos virados para o mato. Alguém tirou antes de continuar. Com capricho.", "", 2.0)
	# ---- o lago
	m.registrar("t_nadar", Vector3(-51.0, 0.8, -6.1), "Placa", "Ler", func():
		if j_atras_da_placa():
			m.pensa("No verso, quase sem tinta: \"Estação, 400 m\", e uma seta para o meio do mato. Primeiro foi placa de lá. Depois virou placa de lago.", "p-verso")
		else:
			m.pensa("\"Proibido nadar.\" Com este frio, nem precisava escrever. O verso também tem alguma coisa pintada."), 2.0)
	diz.call("tabua", Vector3(-59.05, -0.2, -9.42), "Tábua riscada", "L + B, pra sempre. Embaixo, a canivete, uma fila de dezembros: 09, 10, 11, 13… O último é 24.", "p-tabua", 1.7, Callable(), "Ler")
	diz.call("banco", Vector3(-59.15, 0.25, -8.75), "Banco", "Duas tiras de fita adesiva e, entre elas, um retângulo limpo do tamanho de um gravador. Alguém prendeu um aqui, virado para a água.", "p-banco", 1.6)
	diz.call("pesca", Vector3(-58.4, -0.1, -9.72), "Caixa de pesca", "Três carretéis e nenhum anzol. Ou essa pessoa pesca na base da fé, ou não era para pescar que ela vinha.", "", 1.6, Callable(), "Abrir")
	m.registrar("t_barco", func(): return _barco.global_position + Vector3(0, 0.35, 0.1), "Bote", "Olhar", _ver_barco, 2.6)
	m.registrar("t_agua", Vector3(-55.5, -0.4, -7.2), "Água", "Olhar", _ver_agua, 2.6, func(): return DEQUE.has_point(Vector2(m.jogador.global_position.x, m.jogador.global_position.z)))
	m.registrar("t_margem", _ponto_da_margem, "Luz na outra margem", "Olhar", func():
		Estado.fato("margem-apagou")
		m.pensa("Uma luz fraca, na altura da mão de uma pessoa. Daquele lado não tem caminho. Fiquei olhando, e ela apagou.", "p-margem"), 60.0, func(): return _margem.visible)
	# ---- a antena
	m.registrar("t_forca", Vector3(-0.75, 3.75, -42.1), "Caixa de força", "Mexer", _mexer_na_forca, 1.9)
	m.registrar("t_receptor", Vector3(1.32, 3.86, -45.6), "Receptor", "Sintonizar", _sintonizar, 1.9)
	diz.call("ponteiros", Vector3(2.66, 3.9, -45.65), "Painel de ponteiros", "Rede, fase, linha, retorno. Os quatro ponteiros andam juntos e param juntos, sete minutos atrás do meu celular.", "p-ponteiros", 1.9)
	diz.call("p2", Vector3(2.66, 3.2, -45.7), "Placa da torre", "\"Projeto Pêndulo. Transmissor P-2. 1987.\" A placa dizia tempo. Não disse que tipo.", "p-p2", 1.9, Callable(), "Ler")
	m.registrar("t_escada", Vector3(2.0, 4.1, -45.5), "Escada da torre", "Subir", _subir, 1.6, func(): return m.jogador.global_position.y < TORRE.y + 3.0)
	m.registrar("t_descer", Vector3(2.0, TORRE.y + PLATAFORMA + 0.6, -45.45), "Escada da torre", "Descer", _descer, 1.7, func(): return m.jogador.global_position.y > TORRE.y + 3.0)
	m.registrar("t_farol", func(): return m.jogador.camera.global_position + (_farol.global_position - m.jogador.camera.global_position).normalized() * 3.0, "Luz da torre", "Olhar", _ver_farol, 9.0,
		func(): return _dentro and m.jogador.global_position.distance_to(TORRE) < 11.0 and m.jogador.camera.global_basis.z.y < -0.45)
	# ---- a obra
	m.registrar("t_tapume", SOLTA + Vector3(0.9, 1.35, 0.0), "Chapa solta", "Puxar", _puxar_chapa, 1.8, func(): return not Estado.tem("atalho-tapume"))
	diz.call("embargo", Vector3(-27.2, 2.85, -50.95), "Aviso", "\"Obra embargada, proibida a entrada, sem data para retomar.\" O musgo já cobriu a areia. Pressa ninguém tem.", "", 2.2, func(): return m.jogador.global_position.z > -51.0, "Ler")
	var dentro := func(): return no_predio(m.jogador.global_position)
	diz.call("mesa", Vector3(-28.8, 2.2, -60.2), "Papéis na mesa", "Papel molhado grudado em papel molhado. Só o carimbo sobreviveu: P-2.", "", 1.8, dentro)
	diz.call("diario", Vector3(-28.08, 2.22, -60.15), "Diário da obra", "Setembro, outubro, novembro de 1991. As últimas páginas dizem \"igual a ontem\". Depois do dia 19 não dizem mais nada.", "p-diario", 1.8, dentro, "Ler")
	diz.call("cinco", Vector3(-27.0, 3.02, -60.7), "Foto rachada", "Cinco pessoas de jaleco na frente da torre. O vidro trincou em cima de um rosto só, e bem no meio dele.", "p-cinco", 2.0, dentro)
	diz.call("armario", Vector3(-32.4, 2.6, -55.45), "Armário", "Capacetes, dois macacões, uma lanterna sem pilha. Cada macacão tem o crachá no peito, com a foto virada para dentro.", "", 1.9, dentro)
	diz.call("chapa", Vector3(-31.4, 2.0, -59.3), "Sacos de cimento", "O cimento endureceu dentro do saco, um por cima do outro, bem em cima de uma chapa de ferro. Em 1991 dava para carregar. Hoje é uma pedra só.", "p-chapa", 2.2, dentro)
	diz.call("lampada", Vector3(-30.2, 3.5, -56.0), "Lâmpada", "Apagada, e ainda queima o dedo. O fio sobe pela laje e não chega em interruptor nenhum.", "", 2.0, dentro)
	# ---- os atalhos
	m.registrar("t_prancha", Vector3(-52.6, 1.9, -38.4), "Prancha de obra", "Empurrar", _empurrar_prancha, 2.4, func(): return not Estado.tem("atalho-prancha") and m.jogador.global_position.y > 1.0)
	diz.call("barranco", Vector3(-53.05, 1.2, -36.1), "Barranco", "Dois metros de barro liso. Lá em cima aparece a ponta de uma prancha. Daqui, só serve de provocação.", "", 2.2,
		func(): return not Estado.tem("atalho-prancha") and m.jogador.global_position.y < 0.6)
	m.registrar("t_portao_alto", P_LESTE + Basis(Vector3.UP, deg_to_rad(G_LESTE)) * Vector3(1.1, 1.05, 0), "Portão da mata", "Abrir", _portao_alto, 1.8, func(): return not _portoes["atalho-antena"]["aberto"])
	m.registrar("t_portao_baixo", Vector3(14.95, 0.6, 8.0), "Portão de tela", "Abrir", _portao_baixo, 1.8, func(): return not _portoes["atalho-tela"]["aberto"])


func j_atras_da_placa() -> bool:
	var placa: Node3D = get_node("placa_nadar")
	return (mundo.jogador.global_position - placa.position).dot(placa.basis.z) < 0.0


## A luz está longe demais para o alcance da mão: o ponto fica na direção dela.
func _ponto_da_margem() -> Vector3:
	var c := mundo.jogador.camera.global_position
	return c + (_margem.global_position - c).normalized() * 3.0


func _ver_barco() -> void:
	if _leva_pe() or not _pe.visible:
		mundo.pensa("Dois palmos de chuva dentro do bote. Se eu contar que pensei em sair remando, ninguém acredita.")
		return
	mundo.pegar("pe-de-cabra")
	_pe.visible = false
	mundo.pensa("O bote tem dois palmos de chuva e um pé de cabra em cima do banco. Para pescar é que não é. Fica comigo.")


func _ver_agua() -> void:
	var h := Estado.hora()
	if h >= 1363 and h < 1370:
		mundo.pensa("A pousada está no escuro, eu vi apagar. Na água, as janelas dela estão todas acesas.", "p-reflexo")
	elif h >= 1370:
		mundo.pensa("Agora a casa apagou na água também. Sete minutos depois da outra." if Estado.tem("p-reflexo") else "Preto em cima, preto embaixo. O deque parece mais curto do que é.")
	elif h >= 1160:
		mundo.pensa("A casa está toda acesa lá atrás. A água mostra o céu, o mato e o deque. A casa, não.")
	else:
		mundo.pensa("A chuva não para de furar a água. Fundo, não vejo nenhum. Tudo bem por mim.")


# ---------------------------------------------------------------- a antena

func _mexer_na_forca() -> void:
	if _portoes["cerca"]["aberto"]:
		mundo.pensa("A trava está solta. O fio continua estalando, por hábito.")
	elif Estado.tem("p-faisca"):
		mundo.sons.toca("corrente_zumbido")
		_tampa.rotation.y = deg_to_rad(-105.0)
		await get_tree().create_timer(0.5).timeout
		mundo.sons.toca("disjuntor")
		Estado.fato("antena-aberta")
		_abrir("cerca")
		mundo.pensa("Encosto nos fios. Os dedos formigam, a caixa estala, e o portão da cerca cede sem ninguém empurrar.")
	else:
		mundo.pensa("Um fio sai daqui e termina na trava do portão da cerca. Sem fechadura, sem botão. Só a corrente decide quem entra.")


func _sintonizar() -> void:
	if Estado.tem("atalho-antena"):
		mundo.pensa("Continua na 101.37. Alguém conta, para, e conta de novo do mesmo número.")
		return
	_torcida = true
	var j := mundo.jogador
	j.livre = false
	j.soltar_dedos()
	Estado.correndo = false
	var chiado: Node = mundo.sons._tocadores.get("telefone_chiado")
	var antes: Vector3 = chiado.position if chiado is Node3D else Vector3.ZERO
	mundo.sons.mover("telefone_chiado", Vector3(1.32, 3.9, -45.2))
	var noite := Estado.noites
	var r := Sintonia.new()
	r.mundo = mundo
	r.certo = (101.37 - 88.0) / 20.0
	mundo.add_child(r)
	var ouviu: bool = await r.acabou
	if chiado is Node3D:
		chiado.position = antes
	if noite != Estado.noites or not _torcida:
		return
	_torcida = false
	j.livre = mundo.jogando
	Estado.correndo = mundo.jogando
	if not ouviu:
		mundo.pensa("Só chiado. A voz passa e não fica. Dá para tentar de novo.")
		return
	mundo.ui.falar([{"quem": "Rádio", "texto": "…confirma o intervalo?"}, {"quem": "Rádio", "texto": "Seis horas e dezenove. Igual."},
		{"quem": "", "texto": "Do lado da mata, alguma coisa destrava com um estalo. O portão dos fundos."}])
	if Estado.dar("p-torre-radio"):
		mundo.sons.toca("ideia")
	Estado.dar("atalho-antena")
	mundo.guardar()
	await get_tree().create_timer(1.2).timeout
	mundo.sons.toca("disjuntor")
	_abrir("atalho-antena")


func _portao_alto() -> void:
	mundo.pensa("Trava elétrica, sem lugar para chave. O fio dela volta para a torre, para o aparelho com a escala de rádio." if mundo.jogador.global_position.x < 9.8
		else "Deste lado não tem trava, nem maçaneta, nem nada. Só tela. Quem abre isto está lá em cima.")


func _portao_baixo() -> void:
	if mundo.jogador.global_position.x < 14.95:
		mundo.pensa("Um portão de tela no fim da cerca, com o ferrolho do outro lado. Um caminho segue por trás da casa.")
		return
	Estado.dar("atalho-tela")
	mundo.guardar()
	mundo.sons.toca("porta_destranca")
	_abrir("atalho-tela")
	mundo.pensa("O ferrolho corre fácil, engraxado. Do outro lado está o estacionamento. Este eu deixo aberto.")


func _subir() -> void:
	await _levar(TORRE + Vector3(-0.75, PLATAFORMA + 0.05, 0.85), PI + 0.5)
	if Estado.fatos.has("subiu-torre"):
		return
	Estado.fato("subiu-torre")
	mundo.pensa("Daqui o vale cabe numa olhada. O lago fica atrás da obra. A pousada está bem ali embaixo, na direção da escada: o caminho mais curto passa por trás dela.")


func _descer() -> void:
	await _levar(TORRE + Vector3(0, 0.05, 1.75), PI)


func _levar(p: Vector3, giro: float) -> void:
	var j := mundo.jogador
	var noite := Estado.noites
	j.livre = false
	j.soltar_dedos()
	await mundo.ui.escurecer(1.0, 0.4).finished
	if noite != Estado.noites or not mundo.jogando:
		return
	j.position = p
	j.velocity = Vector3.ZERO
	j.virar_para(giro, -0.05)
	mundo.ui.escurecer(0.0, 0.6)
	j.livre = true


func _ver_farol() -> void:
	mundo.pensa("A pousada inteira no escuro, e a luz da torre continua: acende, conto sete, acende. Ela não depende da casa." if Estado.hora() >= ESCURO
		else "Uma luz vermelha lá no alto. Acende, conto até sete, acende de novo. Boa para avisar avião. Aqui não passa avião.", "p-farol" if Estado.hora() >= ESCURO else "")


# ---------------------------------------------------------------- a obra

func _puxar_chapa() -> void:
	var de_dentro := mundo.jogador.global_position.z < SOLTA.z
	if not _leva_pe() and not de_dentro:
		mundo.pensa("Esta chapa balança. Dois pregos ainda seguram um lado, e com a mão eles não saem.")
		return
	Estado.dar("atalho-tapume")
	mundo.guardar()
	mundo.sons.toca("viga_range")
	_chapa_col.collision_layer = 0
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(_chapa, "rotation:y", deg_to_rad(76.0), 1.1)
	mundo.pensa("Um empurrão e os pregos soltam. A chapa gira para dentro e fica." if de_dentro else "O pé de cabra entra atrás do prego e a chapa gira para dentro, reclamando. Ninguém vem ver quem foi.")


func _empurrar_prancha() -> void:
	Estado.dar("atalho-prancha")
	mundo.guardar()
	mundo.sons.toca("viga_range")
	var q := NO_CHAO
	create_tween().set_trans(Tween.TRANS_SINE).tween_method(func(f: float): _prancha.transform = q.interpolate_with(_na_rampa, f), 0.0, 1.0, 1.3)
	for c: CollisionShape3D in _prancha.find_children("*", "CollisionShape3D", true, false):
		c.set_deferred("disabled", false)
	mundo.pensa("A prancha desce arrastando e encaixa no barro lá embaixo. Virou rampa. O lago fica logo depois da curva.")


# ---------------------------------------------------------------- as duas cenas

func _a_comecar(j: Vector3) -> void:
	if not Noite1.vale():
		return
	var h := Estado.hora()
	if h >= 1143 and h < 1167 and not Estado.fatos.has("cena:trilha-kim") and j.distance_to(Vector3(-38.0, 0.4, -28.1)) < 3.6 and j.x > -40.0:
		mundo.cenas.rodar("trilha-kim")
	elif h >= 1295 and h < 1322 and not Estado.fatos.has("cena:trilha-leroy") and j.z > -50.9 and Vector2(j.x + 20.6, j.z + 49.4).length() < 5.0:
		mundo.cenas.rodar("trilha-leroy")


func _segura(p: Pessoa, onde: Vector3) -> void:
	p.situar(Estado.hora())
	p.visible = true
	p.ocupada = true
	p.position = onde
	p._acomodar()


## Sai andando pelo caminho de volta e, fora da vista, retoma a rotina.
func _mandar_de_volta(quem: String, caminho: Array, ate: int) -> void:
	_voltando = [mundo.pessoas[quem], ate, caminho]


func _acabou_cena(_id: String) -> void:
	if _voltando.size() == 3:
		_voltando[0].ocupada = true
		_voltando[0].remove_meta("no_ar")
		_voltando[0].ir(_voltando[2])
		_voltando[0].apressar(true)


func _voltar() -> void:
	if _voltando.is_empty() or mundo.cenas.ocupada():
		return
	var p: Pessoa = _voltando[0]
	var longe := p.position.distance_to(mundo.jogador.position) > 17.0
	if Estado.hora() >= _voltando[1] or longe or not p.andando():
		_voltando = []
		p.situar(Estado.hora())


const PARA_CASA := [Vector3(-33, 0.6, -29.4), Vector3(-27.4, 0.5, -26.4), Vector3(-26.9, 0.15, -22.5), Vector3(-29.6, -0.3, -18), Vector3(-30, -0.45, -13.2)]

func faz_tr_kim(a: Array) -> void:
	var p: Pessoa = mundo.pessoas["kim"]
	if a[0] == "volta":
		_mandar_de_volta("kim", PARA_CASA, 1173)
		return
	var j := mundo.jogador.position
	_segura(p, Vector3(-33.4, 0.62, -29.4))
	var fim := j.lerp(p.position, 1.5 / maxf(j.distance_to(p.position), 1.6))
	p.apressar(true)
	mundo.cenas.olhar(p)
	p.ir([fim])
	await get_tree().create_timer(1.2).timeout


const TRONCO_A := Vector3(-39.1, 0.42, -27.44)
const TRONCO_B := Vector3(-45.5, 0.1, -23.4)
const RIACHO := Vector3(-41.5, -0.75, -24.7)

func faz_tr_tronco(a: Array) -> void:
	var meio := TRONCO_A.lerp(TRONCO_B, 0.5)
	if a[0] == "eu":
		var j := mundo.jogador
		j.sentado = true                         # enquanto isso quem leva é a cena
		j.velocity = Vector3.ZERO
		mundo.cenas.olhar(TRONCO_B + Vector3(-2, 1.0, 1))
		match a[1]:
			"meio":
				await _andar_eu([TRONCO_A, meio], 1.6)
			"fim":
				await _andar_eu([TRONCO_B], 1.5)
				j.sentado = false
				mundo.cenas.olhar(mundo.pessoas["kim"])
			"cai":
				mundo.sons.toca("viga_range")
				await _andar_eu([RIACHO], 7.0)
				if OS.has_feature("mobile"):
					Input.vibrate_handheld(300)
			"margem":
				mundo.cenas.olhar(mundo.pessoas["kim"])
				await _andar_eu([TRONCO_A + Vector3(0.9, 0.0, 0.2)], 2.0)
				j.sentado = false
		return
	var p: Pessoa = mundo.pessoas["kim"]
	mundo.cenas.olhar(p)
	p.alvo_olhar = Vector3.INF
	p.apressar(true)
	match a[1]:
		"meio": p.ir([TRONCO_A, meio])
		"fim": p.ir([TRONCO_B + Vector3(-0.5, 0, 0.2)])
		"cai": p.ir([RIACHO])
	while p.andando() and mundo.cenas.ativa != "":
		_no_chao()
		await get_tree().process_frame
	if a[1] == "fim":
		p.alvo_olhar = mundo.jogador.camera.global_position


func _andar_eu(pontos: Array, passo: float) -> void:
	var j := mundo.jogador
	for p: Vector3 in pontos:
		var tw := create_tween().set_trans(Tween.TRANS_SINE)
		tw.tween_property(j, "position", p + Vector3(0, 0.03, 0), maxf(j.position.distance_to(p) / passo, 0.15))
		await tw.finished


const ANDAIME := Vector3(-20.6, 2.96, -50.35)

func faz_tr_leroy(a: Array) -> void:
	var p: Pessoa = mundo.pessoas["leroy"]
	match a[0]:
		"chega":
			_segura(p, ANDAIME)
			p.set_meta("no_ar", true)
			mundo.cenas.olhar(p)
			await _andar_eu_ate(Vector3(-20.9, 1.4, -48.75))
		"escorrega":
			mundo.sons.toca("viga_range")
			create_tween().set_trans(Tween.TRANS_QUAD).tween_property(p, "position", ANDAIME + Vector3(0.25, -0.35, 0.35), 0.5)
			await get_tree().create_timer(0.45).timeout
		"desce", "cai":
			var tw := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.tween_property(p, "position", Vector3(-19.9, 1.42, -49.35), 0.9 if a[0] == "desce" else 0.38)
			await tw.finished
			p.curvado = 0.0 if a[0] == "desce" else 0.9
			if a[0] == "cai":
				mundo.sons.toca("viga_range")
			else:
				p.curvado = 0.0
		"volta":
			p.curvado = 0.0
			p.remove_meta("no_ar")
			_mandar_de_volta("leroy", [Vector3(-23.6, 1.38, -48.6), Vector3(-23.6, 1.3, -45.4), Vector3(-24.6, 1.2, -42), Vector3(-19.6, 1.2, -36.5), Vector3(-21, 0.9, -30.7), Vector3(-26.8, 0.3, -23.6), Vector3(-29.6, -0.3, -18)], 1333)


## Chega para perto andando, sem atravessar nada: o caminho até o andaime é aberto.
func _andar_eu_ate(p: Vector3) -> void:
	var j := mundo.jogador
	j.sentado = true
	await _andar_eu([Vector3(p.x, chao(Vector3(p.x, j.position.y, p.z)), p.z)], 2.0)
	j.sentado = false
