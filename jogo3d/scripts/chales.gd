class_name Chales
extends Node3D
## O caminho coberto e os seis chalés. Medidas em MUNDO.md; o que se lê em cada um, em ChalesCoisas;
## as conversas, em dados/chales.txt. Em cada chalé, a frente é +Z e a parede da frente fica em z = 0.

const CHAO := -0.45
const PISO := -0.15
## número: [canto da frente, giro]
const CASAS := {1: [Vector3(-22.7, PISO, 4.8), 180.0], 2: [Vector3(-38.8, PISO, 6.6), -90.0], 3: [Vector3(-40.3, PISO, -2.5), 0.0],
	4: [Vector3(-30.5, PISO, -0.8), 0.0], 5: [Vector3(-22.7, PISO, -0.8), 0.0], 6: [Vector3(-35.2, PISO, -9.4), 0.0]}
const MEIA := 2.7
const FUNDO := 4.8
const VARANDA := 1.5
const PORTA := Vector3(1.2, 0, -0.07)
## Por onde as pessoas andam aqui; "h_1v" é a varanda do 01 e "h_1d", a entrada, por dentro.
const NOS := {
	"h_ponte": [Vector3(-15.45, -0.35, 7.72), "f_chales"],
	"h_curva": [Vector3(-17.7, CHAO, 5.7), "h_ponte"],
	"h_sobe": [Vector3(-19.5, CHAO, 2.7), "h_curva"],
	"h_5": [Vector3(-21.5, CHAO, 1.9), "h_sobe"],
	"h_1": [Vector3(-23.9, CHAO, 2.0), "h_5"],
	"h_4": [Vector3(-29.3, CHAO, 2.0), "h_1"],
	"h_6": [Vector3(-34.4, CHAO, 2.0), "h_4"],
	"h_3": [Vector3(-39.1, CHAO, 1.8), "h_6"],
	"h_oeste": [Vector3(-41.6, CHAO, 2.5), "h_3"],
	"h_2": [Vector3(-42.0, CHAO, 7.8), "h_oeste"],
	"h_fita": [Vector3(-34.2, CHAO, -5.2), "h_6"],
	"h_t1": [Vector3(-32.0, CHAO, -7.2), "h_fita"],
	"h_t2": [Vector3(-30.7, CHAO, -10.0), "h_t1"],
	"h_trilha": [Vector3(-30.0, CHAO, -13.5), "h_t2"],
	"h_l1": [Vector3(-43.2, CHAO, 0.6), "h_oeste"],
	"h_lago": [Vector3(-44.5, CHAO, -2.0), "h_l1"],
}
## Os esteios da passarela, da pousada até o 02.
const PASSARELA := [Vector2(-13.7, 8.95), Vector2(-15.45, 7.72), Vector2(-17.2, 6.5), Vector2(-18.4, 4.3), Vector2(-20.1, 2.1), Vector2(-22.7, 2), Vector2(-25.3, 2),
	Vector2(-27.9, 2), Vector2(-30.5, 2), Vector2(-33.1, 2), Vector2(-35.7, 2), Vector2(-38.3, 2), Vector2(-40.9, 2), Vector2(-42, 3.2), Vector2(-42, 5.8), Vector2(-42, 8.4)]
const LANTERNAS := [0, 2, 4, 6, 8, 10, 12, 14]       # em que esteio; a do 06 nunca firma
const RUIM := 5
const QUEDA := 1363
const RUIDO := [1267, 1275]                          # 21h07 a 21h14: alguém anda dentro do 06
const PASTA := "chales/"
const LADO := {1: "kaio", 2: "caio", 3: "kim", 4: "helena", 5: "gustavo"}
## Quem volta e pega você lá dentro, na primeira noite: chalé -> [pessoa, de, até]
const FLAGRA := {1: ["leroy", 1265, 1286], 2: ["caio", 1267, 1286], 3: ["kim", 1265, 1285], 4: ["helena", 1265, 1284], 5: ["gustavo", 1137, 1160]}
## Fatos que o código dá e o roteiro consulta.
const FATOS := ["leva-chave-03", "leva-fita-06", "ch-letra", "ch-contagem", "ch-laudo", "ch-guitarra", "ch-sal", "ch-lanches", "ch-cartao", "ch-urso", "ch-mochila", "ch-postal",
	"ch-travesseiro", "ch-carta", "ch-reserva", "ch-lista", "ch-fotos", "ch-recibo", "ch-retrato", "ch-maleta", "ch-passeio"]

var mundo: Mundo
var casas := {}                       # número -> {no, dentro, porta…}
var coisas := ChalesCoisas.new()
var _lamp: MultiMesh                  # as lâmpadas das lanternas
var _brilho := []                     # 0..1, uma por lanterna
var _luzes: Array[OmniLight3D] = []   # três luzes de verdade, que seguem quem anda
var _fontes: Array[Vector3] = []      # lanternas e luzes de varanda
var _de_quem := [-1, -1, -1]
var _chuva2 := GPUParticles3D.new()
var _escuro: StandardMaterial3D       # janela sem ninguém
var _ponta: Node3D
var _pegadas := Node3D.new()
var _t := 0.0
var _passo_06 := 0.0
var _passeio := {}
var _escondido := {}


# ---------------------------------------------------------------- contas de lugar

static func eixo(n: int) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(CASAS[n][1])), CASAS[n][0])


static func aqui(n: int, p: Vector3) -> Vector3:
	return eixo(n) * p


## Dentro de qual chalé está o ponto? 0 = nenhum.
static func qual(p: Vector3) -> int:
	if p.x > -19.9 or p.x < -43.7 or p.z > 9.7 or p.z < -14.3:
		return 0
	for n: int in CASAS:
		var l := eixo(n).affine_inverse() * p
		if absf(l.x) < MEIA and l.z < -0.07 and l.z > -FUNDO:
			return n
	return 0


static func no_terreno(p: Vector3) -> bool:
	return p.x < -15.0 and p.x > -45.0 and p.z > -14.0 and p.z < 10.0


## Daqui em diante quem decide o que se alcança é este arquivo.
static func cuida(a: Vector3, p: Vector3) -> bool:
	return a.x < -14.9 or p.x < -14.9


static func caminhos() -> Dictionary:
	var d := NOS.duplicate(true)
	for n: int in CASAS:
		var pe := "h_%d" % n if n != 6 else "h_fita"
		d["h_%dp" % n] = [aqui(n, Vector3(1.2, -0.3, VARANDA + 0.62)), pe]
		d["h_%dv" % n] = [aqui(n, Vector3(1.2, 0, 0.75)), "h_%dp" % n]
		if n != 6:
			d["h_%dd" % n] = [aqui(n, Vector3(1.2, 0, -0.9)), "h_%dv" % n]
	return d


# ---------------------------------------------------------------- montar

func _ready() -> void:
	_chao()
	_passarela()
	for n: int in CASAS:
		_casa(n)
	_luz()
	_limites()
	for g: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mundo.sons.por("porta_abre", Vector3.INF)
	for i in 4:                                     # os do 06 têm lugar, e saem abafados
		var st := "res://sons/passos_madeira_%d.ogg" % (i + 1)
		if ResourceLoader.exists(st):
			var p := AudioStreamPlayer3D.new()
			p.stream = load(st)
			p.position = aqui(6, Vector3(-0.6, 0.2, -2.0))
			p.unit_size = 1.4
			p.max_distance = 14.0
			p.attenuation_filter_cutoff_hz = 900.0
			p.volume_db = 2.0
			p.name = "passo%d" % i
			add_child(p)


func _chao() -> void:
	Pecas.por(self, PASTA + "chales_chao", Vector3.ZERO)
	Pecas.por(self, PASTA + "chales_mata", Vector3.ZERO)
	# o vulto da mata que fechava o pátio sai de onde agora há caminho
	for nome in ["mata_patio", "terreno_borda"]:
		var m: MeshInstance3D = mundo.exterior.find_child(nome, true, false) if mundo.exterior else null
		if m:
			var junto: bool = nome == "terreno_borda"
			podar(m, func(a: Vector3, b: Vector3, c: Vector3) -> bool:
				var d := [a, b, c].map(func(v: Vector3): return v.x > -46.0 and v.x < (-15.0 if junto else -14.0) and v.z > (-14.0 if junto else -15.0) and v.z < (10.0 if junto else 10.5))
				return not d.has(false) if junto else d.has(true))


## Tira da malha os triângulos em que `sai` diz sim.
static func podar(m: MeshInstance3D, sai: Callable) -> void:
	var nova := ArrayMesh.new()
	for s in m.mesh.get_surface_count():
		var arr := m.mesh.surface_get_arrays(s)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
		var fica := PackedInt32Array()
		for i in range(0, idx.size(), 3):
			if not sai.call(v[idx[i]], v[idx[i + 1]], v[idx[i + 2]]):
				fica.append_array([idx[i], idx[i + 1], idx[i + 2]])
		if fica.is_empty():
			continue
		arr[Mesh.ARRAY_INDEX] = fica
		nova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		nova.surface_set_material(nova.get_surface_count() - 1, m.get_active_material(s))
	for s in m.get_surface_override_material_count():
		m.set_surface_override_material(s, null)
	m.mesh = nova


## Muitas cópias de um modelo em um desenho por material.
func _varios(modelo: String, nomes: Array, onde: Array, longe := 0.0) -> Array:
	var no: Node3D = load("res://modelos/%s.glb" % modelo).instantiate()
	Pecas.vestir(no)
	var r := []
	for nome: String in nomes:
		var f: MeshInstance3D = no.find_child(nome, true, false)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = nome == "lampada"
		mm.mesh = f.mesh
		mm.instance_count = onde.size()
		for i in onde.size():
			mm.set_instance_transform(i, onde[i] * f.transform)
		for s in f.mesh.get_surface_count():
			f.mesh.surface_set_material(s, f.get_active_material(s))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.visibility_range_end = longe
		add_child(mi)
		r.append(mi)
	no.free()
	return r


func _passarela() -> void:
	var l := []
	for i in PASSARELA.size() - 1:
		var a: Vector2 = PASSARELA[i]
		var b: Vector2 = PASSARELA[i + 1]
		if i == PASSARELA.size() - 2:              # o último começa pela ponta, para ter esteio lá
			var x := a
			a = b
			b = x
		var d := b - a
		l.append(Transform3D(Basis(Vector3.UP, atan2(-d.y, d.x)).scaled_local(Vector3(d.length() / 2.6, 1, 1)), Vector3(a.x, CHAO, a.y)))
	_varios(PASTA + "passarela", ["passarela"], l)
	for t: Transform3D in l:                        # só os esteios seguram alguém
		for s in [-0.92, 0.92]:
			Pecas.colisao(self, t * Vector3(0, 1.0, s), Vector3(0.12, 2.2, 0.12))
	var onde := []
	for k: int in LANTERNAS:
		var a: Vector2 = PASSARELA[k]
		var d := (PASSARELA[mini(k + 1, PASSARELA.size() - 1)] - PASSARELA[maxi(k - 1, 0)] as Vector2).normalized()
		var n := Vector2(-d.y, d.x) * (0.55 if k % 4 == 0 else -0.55)
		onde.append(Transform3D(Basis(Vector3.UP, k * 0.7), Vector3(a.x + n.x, CHAO + 2.32, a.y + n.y)))
		_fontes.append(onde[-1].origin + Vector3(0, -0.32, 0))
		_brilho.append(0.0)
	var r := _varios(PASTA + "lanterna_ferro", ["lanterna_ferro", "lampada"], onde)
	_lamp = r[1].multimesh
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	r[1].material_override = m


func _casa(n: int) -> void:
	var d := {}
	casas[n] = d
	var no := Node3D.new()
	no.name = "chale_%d" % n
	no.transform = eixo(n)
	add_child(no)
	d["no"] = no
	var perto := Pecas.por(no, PASTA + "chale_fora", Vector3.ZERO)
	var longe := Pecas.por(no, PASTA + "chale_longe", Vector3.ZERO)
	for v in [[perto, 0.0, 15.0], [longe, 15.0, 0.0]]:
		for g: GeometryInstance3D in v[0].find_children("*", "GeometryInstance3D", true, false):
			g.visibility_range_begin = v[1]
			g.visibility_range_end = v[2]
	d["vidros"] = perto.find_children("vidro_*", "MeshInstance3D", true, false) + longe.find_children("vidro_*", "MeshInstance3D", true, false)
	d["lampada"] = perto.find_child("lampada_porta", true, false)
	_fontes.append(aqui(n, Vector3(0.42, 1.85, 0.42)))
	_placa(n, no)
	# a porta: a mesma folha da casa, abrindo para dentro
	var folha := Pecas.por(no, "arquitetura/porta_simples", Vector3(0.75, 0, -0.055), 0.0)
	for b in folha.find_children("*", "StaticBody3D", true, false):
		b.queue_free()
	for g: GeometryInstance3D in folha.find_children("*", "GeometryInstance3D", true, false):
		g.visibility_range_end = 22.0
	d["folha"] = folha
	d["col"] = Pecas.colisao(no, PORTA + Vector3(0, 1.05, 0), Vector3(0.9, 2.1, 0.12))
	d["abertura"] = 0.0
	d["aberta"] = false
	d["pedida"] = 0.0
	d["fresta"] = Pecas.caixa(no, PORTA + Vector3(0, 1.05, 0.0), Vector3(0.96, 2.14, 0.006), "mat_fresta")
	var dentro := Node3D.new()
	no.add_child(dentro)
	d["dentro"] = dentro
	Pecas.por(dentro, PASTA + ("chale_dentro" if n != 6 else "moveis_06"), Vector3.ZERO)
	if n == 6:
		_o_seis(d, perto)
	else:
		Pecas.por(dentro, PASTA + "moveis_%02d" % n, Vector3.ZERO).name = "moveis"
		var l := OmniLight3D.new()
		l.position = Vector3(0, 2.05, -1.65)
		l.light_color = Color("#ffc98f")
		l.omni_range = 5.2
		l.light_energy = 1.0
		dentro.add_child(l)
		d["luz"] = l
	dentro.visible = false


func _placa(n: int, no: Node3D) -> void:
	var placas: Node3D = load("res://modelos/chales/numeros.glb").instantiate()
	Pecas.vestir(placas)
	var p: MeshInstance3D = placas.find_child("numero_%d" % n, true, false)
	p.get_parent().remove_child(p)
	p.owner = null
	p.position = Vector3(0.42, 1.42, 0.035)
	p.scale = Vector3.ONE * 1.25
	p.visibility_range_end = 20.0
	no.add_child(p)
	placas.free()


## O interditado: a fita, a cortina com um vão, e atrás dela só o que cabe no vão.
func _o_seis(d: Dictionary, perto: Node3D) -> void:
	var no: Node3D = d["no"]
	perto.find_child("vidro_frente", true, false).hide()
	for nome in ["cortina_a", "cortina_b"]:
		var c: MeshInstance3D = d["dentro"].find_child(nome, true, false)
		c.get_parent().remove_child(c)
		c.owner = null
		no.add_child(c)
		c.visibility_range_end = 15.0
		d[nome] = c
	d["breu"] = Pecas.caixa(no, Vector3(-1.1, 1.45, -0.17), Vector3(1.6, 1.2, 0.01), "mat_fresta")
	d["breu"].visibility_range_end = 15.0
	var f := Pecas.por(no, PASTA + "fita_06", Vector3.ZERO)
	_ponta = f.find_child("ponta", true, false)
	_ponta.position = Vector3(1.79, 0.98, VARANDA + 0.02)
	for g: GeometryInstance3D in f.find_children("*", "GeometryInstance3D", true, false):
		g.visibility_range_end = 30.0
	Pecas.colisao(no, Vector3(1.2, 0.6, VARANDA), Vector3(1.2, 1.2, 0.08))      # por baixo da fita ninguém passa
	# noites depois: de lá até a porta do 03, descalço
	add_child(_pegadas)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.05, 0.05, 0.06, 0.55)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.roughness = 0.05
	var disco := CylinderMesh.new()
	disco.top_radius = 0.5
	disco.bottom_radius = 0.5
	disco.height = 0.004
	disco.radial_segments = 10
	disco.rings = 0
	disco.material = mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = disco
	var pts := [aqui(6, Vector3(1.2, 0, 0.6)), aqui(6, Vector3(1.2, 0, 1.4)), aqui(6, Vector3(1.0, -0.29, 2.3)), Vector3(-34.4, CHAO, -4.0), Vector3(-34.5, CHAO, 0.6), Vector3(-36.0, CHAO, 1.7), Vector3(-38.4, CHAO, 1.6), aqui(3, Vector3(1.2, -0.29, 2.3)), aqui(3, Vector3(1.2, 0, 1.4)), aqui(3, Vector3(1.2, 0, 0.35))]
	var ts := []
	var lado := 1.0
	for i in pts.size() - 1:
		var v: Vector3 = pts[i + 1] - pts[i]
		var rumo := Vector3(v.x, 0, v.z).normalized()
		for k in maxi(1, int(v.length() / 0.62)):
			var p: Vector3 = pts[i] + v * (k * 0.62 / v.length()) + rumo.cross(Vector3.UP) * 0.1 * lado + Vector3(0, 0.035, 0)
			lado = -lado
			var b := Basis(Vector3.UP, atan2(rumo.x, rumo.z))
			ts.append(Transform3D(b.scaled_local(Vector3(0.085, 1, 0.15)), p + rumo * 0.06))
			ts.append(Transform3D(b.scaled_local(Vector3(0.06, 1, 0.075)), p - rumo * 0.08))
	mm.instance_count = ts.size()
	for i in ts.size():
		mm.set_instance_transform(i, ts[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	_pegadas.add_child(mi)


func _luz() -> void:
	for i in 3:
		var l := OmniLight3D.new()
		l.light_color = Color("#ffbf78")
		l.light_energy = 0.0
		l.omni_range = 5.5
		l.omni_attenuation = 1.2
		add_child(l)
		_luzes.append(l)
	_escuro = StandardMaterial3D.new()
	_escuro.albedo_color = Color("#0d1014")
	_escuro.roughness = 0.12
	_escuro.metallic_specular = 0.7


## Cerca e barranco em volta. A trilha e o lago são de outro arquivo: sem ele, ficam fechados.
func _limites() -> void:
	for w in [[Vector3(-15.2, 1, -3.9), Vector3(0.3, 4, 20.2)], [Vector3(-30, 1, 10.1), Vector3(30.4, 4, 0.3)], [Vector3(-38.1, 1, -14.1), Vector3(13.8, 4, 0.3)],
			[Vector3(-21.9, 1, -14.1), Vector3(13.8, 4, 0.3)], [Vector3(-45.1, 1, -8.6), Vector3(0.3, 4, 10.8)], [Vector3(-45.1, 1, 4.6), Vector3(0.3, 4, 10.8)]]:
		Pecas.colisao(self, w[0], w[1])
	var l := []
	for k in 6:
		l.append([-15.35, 4.6 - 3.0 * k, 270.0])
	for k in 10:
		l.append([-16.6 - 3.0 * k, 9.85, 0.0])
	for k in 4:
		l.append([-17.0 - 3.0 * k, -13.8, 0.0])
	for k in 2:
		l.append([-39.7 - 3.0 * k, -13.8, 0.0])
	for z in [-12.3, -9.3, -6.3, 1.2, 4.2, 7.2]:
		l.append([-44.85, z, 270.0])
	if not ResourceLoader.exists("res://scripts/trilha.gd"):
		l.append([-30.0, -13.8, 0.0])
		l.append([-44.85, -2.2, 270.0])
		Pecas.colisao(self, Vector3(-30, 1, -14.1), Vector3(2.6, 4, 0.3))
		Pecas.colisao(self, Vector3(-45.1, 1, -2), Vector3(0.3, 4, 2.6))
	_varios("exterior/cerca_modulo", ["cerca_modulo"], l.map(func(c): return Transform3D(Basis(Vector3.UP, deg_to_rad(c[2])), Vector3(c[0], CHAO, c[1]))), 45.0)


# ---------------------------------------------------------------- quem anda por aqui

func montar_gente() -> void:
	mundo.cenas.mais_acoes.append(self)
	mundo.cenas.juntar("res://dados/chales.txt")
	mundo.cenas.acabou.connect(func(_id: String):
		if not _escondido.is_empty():
			_levantar())
	_rotinas()
	for n: int in CASAS:
		var id := "ch-porta-%d" % n
		mundo.registrar(id, func(): return mundo.ponto_na_porta(aqui(n, PORTA + Vector3(0, 1.1, 0)), eixo(n).basis.z), "Chalé %02d" % n, "Abrir" if n != 6 else "Olhar", _abrir.bind(n), 1.8,
			func(): return casas[n]["abertura"] < 0.5)
	coisas.mundo = mundo
	coisas.chales = self
	coisas.registrar()


func _rotinas() -> void:
	var P := func(quem: String, de: float, ate: String, em: Variant, olha: Variant, se := "", mais := {}) -> void:
		var d := {"as": de, "ate": ate, "se": se}
		if em != null:
			d["em"] = em
		if olha != null:
			d["olha"] = olha
		d.merge(mais)
		mundo.pessoas[quem].rotina.append(d)
	var pressa := {"pressa": 1.6}
	var no := func(quem: String, n: int, de: float, em: Vector3, olha: Vector3, se: String) -> void:
		P.call(quem, de, "h_%dd" % n, aqui(n, em), aqui(n, olha), se, {"pressa": 1.35})
	var fogo := Vector3(-8.2, 0, -3.6)
	# Helena e Gustavo sobem com a Lívia, largam o casaco e voltam para a sinuca
	no.call("helena", 4, 1090, Vector3(-0.1, 0, -1.6), Vector3(-1.0, 0, -3.0), "")
	P.call("helena", 1097, "j_sul", Vector3(-8.7, 0, -5.8), Vector3(-9.4, 0, -7.3), "", pressa)
	P.call("helena", 1102, "j_sul", Vector3(-8.7, 0, -5.8), Vector3(-9.4, 0, -7.3), "", pressa)
	no.call("gustavo", 5, 1090, Vector3(-0.75, 0, -1.4), Vector3(-1.1, 0, -0.5), "")
	P.call("gustavo", 1097, "j_oeste", Vector3(-10.85, 0, -7.0), Vector3(-8.9, 0, -7.2), "", pressa)
	P.call("gustavo", 1102, "j_oeste", Vector3(-10.85, 0, -7.0), Vector3(-8.9, 0, -7.2), "", pressa)
	# com a casa às escuras, ele vai olhar o envelope de novo
	no.call("gustavo", 5, 1363, Vector3(-0.75, 0, -1.4), Vector3(-1.1, 0, -0.5), "")
	P.call("gustavo", 1424, "s_lareira", Vector3(-8.6, 0, -2.5), fogo, "", pressa)

	# a primeira noite: cada um passa no seu quando dá
	var n0 := "noite=0"
	no.call("leroy", 1, 1133, Vector3(0.35, 0, -1.5), Vector3(0.2, 0, -2.3), n0)
	P.call("leroy", 1144, "s_lareira", Vector3(-7.72, 0, -2.8), fogo, n0, pressa)
	no.call("kaio", 1, 1133, Vector3(-1.1, 0, -1.5), Vector3(-1.1, 0, -0.5), n0)
	P.call("kaio", 1142, "v_leste", Vector3(7.3, 0, 4.7), Vector3(8.6, 0, 4.4), n0, pressa)
	no.call("gustavo", 5, 1137, Vector3(-0.75, 0, -1.4), Vector3(-1.1, 0, -0.5), n0)
	P.call("gustavo", 1160, "s_lareira", Vector3(-8.6, 0, -2.5), Vector3(-7, 0, -2.4), n0, pressa)
	no.call("agnes", 2, 1140, Vector3(-1.05, 0, -2.5), Vector3(-2.6, 0, -2.3), n0)
	P.call("agnes", 1163, "s_lareira", Vector3(-7.2, 0, -2.5), fogo, n0, pressa)
	no.call("leroy", 1, 1265, Vector3(0.35, 0, -1.5), Vector3(0.2, 0, -2.3), n0)
	P.call("leroy", 1286, "s_sul", Vector3(-7.5, 0, 0.35), fogo, n0, {"parada": "sentado", "pressa": 1.6})
	no.call("kim", 3, 1265, Vector3(0.95, 0, -1.7), Vector3(1.2, 0, 1.0), n0)
	P.call("kim", 1285, "r_frente", Vector3(-0.9, 0, 1.2), Vector3(-2.2, 0, 3), n0, pressa)
	no.call("helena", 4, 1265, Vector3(-0.1, 0, -1.6), Vector3(-1.0, 0, -3.0), n0)
	P.call("helena", 1284, "v_porta", Vector3(-6.0, 0, 5.2), Vector3(-6, 0, 14), n0, pressa)
	no.call("caio", 2, 1267, Vector3(0.85, 0, -1.7), Vector3(0.2, 0, -2.3), n0)
	P.call("caio", 1286, "v_porta", Vector3(-3.9, 0, 5.3), Vector3(-4.8, 0, 5.2), n0, pressa)

	# da segunda em diante, os cinco sobem atrás da Lívia e só voltam para a foto; e de novo depois da tempestade
	var n1 := "noite>=1"
	var foto := Vector3(-8.2, 1, 1.7)
	var canto := {"kaio": [1, Vector3(-1.1, 0, -1.5), Vector3(-1.1, 0, -0.5)], "leroy": [1, Vector3(0.35, 0, -1.5), Vector3(0.2, 0, -2.3)], "caio": [2, Vector3(0.85, 0, -1.7), Vector3(0.2, 0, -2.3)],
		"agnes": [2, Vector3(-1.05, 0, -2.5), Vector3(-2.6, 0, -2.3)], "kim": [3, Vector3(0.95, 0, -1.7), Vector3(1.2, 0, 1.0)]}
	var i := 0
	for q: String in canto:
		var c: Array = canto[q]
		if q == "agnes":                              # ela tem uma sinuca às 18h23: nem sobe
			P.call(q, 1091, "s_lareira", Vector3(-7.0, 0, -2.6), fogo, n1)
		else:
			no.call(q, c[0], 1091 + i / 2, c[1], c[2], n1)
			P.call(q, 1110, "s_lareira", Vector3(Mundo.FILA[i + 2], 0, Mundo.FILA_Z), foto, n1, pressa)
		no.call(q, c[0], 1290 + i / 2, c[1], c[2], n1)
		var volta: Dictionary = mundo.pessoas[q].rotina.filter(func(e): return e["as"] >= 1420 and not e.has("se"))[0]
		P.call(q, 1412, volta["ate"], volta["em"], fogo, n1, {"parada": volta["parada"], "pressa": 1.6})
		i += 1


## Há alguém neste chalé agora?
func quem_esta(n: int) -> String:
	for p: Pessoa in mundo.pessoas.values():
		if p.visible and qual(p.position) == n:
			return p.id
	return ""


## Por que a porta não abre, ou "".
func tranca(n: int) -> String:
	var h := Estado.hora()
	if qual(mundo.jogador.position) == n or quem_esta(n) != "" and n != 6:
		return ""
	if Noite1.vale():
		match n:
			1:
				if h < 1138:
					return "Trancada. Os dois ainda nem vieram ver onde vão dormir."
			2:
				if h < 1146:
					return "Trancada. Alguém colou um pedaço de papel no olho mágico, e a porta nem tem olho mágico."
			3:
				if not Estado.fatos.has("leva-chave-03"):
					return "Trancada. É o meu, e a chave ainda está com a Lívia."
			4:
				if h < 1096:
					return "Trancada. Tem papel de presente preso na fresta."
				if h >= 1230 and h < 1265:
					return "Trancada, e com um bilhete: \"Presentes. Nem tenta. H.\""
			5:
				if h < 1095:
					return "Trancada. Lá dentro, uma luzinha verde pisca."
	elif h < 1096 and n != 4 and n != 5:
		return "Trancada. Bati. Ninguém veio, e isso eu já sabia."
	return ""


func _abrir(n: int) -> void:
	if n == 6:
		coisas.porta_do_seis()
		return
	var t := tranca(n)
	if t != "":
		mundo.pensa(t)
		return
	var dono := quem_esta(n)
	if dono != "" and qual(mundo.jogador.position) == 0 and Noite1.vale():
		var f: String = {"kaio": "Entra. Limpa o pé.", "leroy": "Tá aberta.", "caio": "Entra, entra! Tem biscoito!", "agnes": "Entra logo, que esfria!", "kim": "Eu sei que é você. Entra.", "helena": "Um segundo! …Pronto, escondi. Entra!", "gustavo": "Depende. Trouxe comida?"}.get(dono, "Entra.")
		mundo.ui.falar([{"quem": mundo.noite1.nome_de(dono), "texto": f}])
	elif n == 3 and Noite1.vale() and not Estado.fatos.has("ch-abriu-3"):
		Estado.fato("ch-abriu-3")
		mundo.sons.toca("porta_destranca")
	casas[n]["pedida"] = 4.0


## A cena que está para começar aqui, na primeira noite.
func a_comecar(onde: String) -> String:
	if not onde.begins_with("chale"):
		return ""
	var n := int(onde.substr(5))
	if not FLAGRA.has(n):
		return ""
	var f: Array = FLAGRA[n]
	var id := "flagra-%02d" % n
	var p: Pessoa = mundo.pessoas[f[0]]
	if Estado.hora() < f[1] or Estado.hora() > f[2] or Estado.fatos.has("cena:" + id) or not p.visible or not p.andando() or qual(p.position) == n:
		return ""
	return id if p.position.distance_to(aqui(n, Vector3(1.2, 0, 1.6))) < 1.6 else ""


# ---------------------------------------------------------------- 18h10: a Lívia leva todo mundo

## [até onde ela vai, o que diz quando chega]
const PASSEIO := [
	["v_topo", ["Vamos subir? A chuva deu uma trégua. Trégua de serra: ainda molha."]],
	["h_ponte", ["Cuidado com a ponte. Eu já caí dela.", "Eu sei que ela tem dez centímetros."]],
	["h_sobe", ["As lanternas acendem uma de cada vez. O seu Osvaldo diz que é economia."]],
	["h_1", ["À esquerda, o 01, do Kaio e do Leroy. À direita, o 05. O Gustavo já fez aquilo parecer uma mudança."]],
	["h_4", ["O 04 é da Helena. Se aparecer glitter no seu sapato, foi lá."]],
	["h_6", ["Aquele ali tá com um problema de infiltração. O seu Osvaldo tá esperando a chuva passar pra consertar."]],
	["h_3", ["E o 02 é aquele da varanda pro lago. Daqui não se vê o lago. De lá também não, com esta neblina."]],
]

func _comecar_passeio() -> void:
	var l: Pessoa = mundo.pessoas["livia"]
	if not l.visible or l.conversando:
		return
	_passeio = {"i": 0, "espera": 0.0, "volta": false, "disse": false, "chamou": false}
	l.ocupada = true
	l._pressa = 1.5
	l.ir(mundo.comodos.rota(l.position, PASSEIO[0][0]))


func _passear(delta: float) -> void:
	var l: Pessoa = mundo.pessoas["livia"]
	if mundo.cenas.ocupada() or l.conversando and not _passeio["volta"]:
		return
	if _passeio["volta"]:
		if not l.andando():                       # entrou no escritório; sai de lá de uniforme
			l.visible = false
			l.ocupada = false
			l.conversando = false
			l.apressar(false)
			_passeio = {}
		return
	l.ocupada = true
	var d := l.position.distance_to(mundo.jogador.position)
	var junto := d < 16.0 and (Comodos.ao_ar_livre(mundo.jogador.position) or _passeio["i"] < 1)
	if Estado.minuto > 1100.5:                    # ela tem um balcão para tomar conta
		_entregar(junto and d < 6.0)
		return
	if l.andando():
		return
	if not _passeio["disse"]:
		if junto and d < 7.0:
			if mundo.ui.falando():
				return
			_passeio["disse"] = true
			_passeio["espera"] = 0.0
			if Noite1.vale():
				Estado.marcas.get_or_add("conhece-livia", Estado.marcas.size())
			mundo.ui.falar(PASSEIO[_passeio["i"]][1].map(func(t): return {"quem": "Lívia", "texto": t}))
			if _passeio["i"] != 5:                    # para o 06 ela não olha
				l.alvo_olhar = mundo.jogador.camera.global_position
		else:
			_passeio["espera"] += delta
			if junto and Noite1.vale() and _passeio["espera"] < 6.0:
				l.alvo_olhar = mundo.jogador.camera.global_position
				if _passeio["espera"] > 2.0 and not _passeio["chamou"] and not mundo.ui.falando():
					_passeio["chamou"] = true
					mundo.ui.falar([{"quem": "Lívia", "texto": "Vem! Aí você pega resfriado, e aqui você pega chalé."}])
				return
			_passeio["disse"] = true
		return
	_passeio["espera"] += delta
	if _passeio["espera"] < (0.4 if _passeio["i"] == 5 else 1.6) and junto:
		return
	l.alvo_olhar = Vector3.INF
	_passeio["i"] += 1
	_passeio["disse"] = false
	_passeio["chamou"] = false
	_passeio["espera"] = 0.0
	if _passeio["i"] >= PASSEIO.size():
		_entregar(junto and d < 6.0)
		return
	l._pressa = 1.85 if _passeio["i"] == 6 else 1.5   # passa ligeiro pelo 06
	l.ir(mundo.comodos.rota(l.position, PASSEIO[_passeio["i"]][0]))


## No fim, a chave do 03 na mão de quem veio.
func _entregar(junto: bool) -> void:
	var l: Pessoa = mundo.pessoas["livia"]
	_passeio["volta"] = true
	if junto and Noite1.vale() and not Estado.fatos.has("cena:passeio-chave"):
		Estado.fato("ch-passeio")
		await mundo.ui.calar()
		if Estado.hora() > 1104 or mundo.cenas.ocupada():
			return
		mundo.cenas.rodar("passeio-chave")
		await mundo.cenas.acabou
	if _passeio.is_empty():
		return
	l.alvo_olhar = Vector3.INF
	l.ocupada = true
	l.conversando = true                         # assim a troca de roupa espera ela entrar
	l._pressa = 2.0
	l.ir(mundo.comodos.rota(l.position, "e_meio"))


# ---------------------------------------------------------------- "@ ações" do roteiro

func _n(a: Array, i: int) -> float:
	return float(a[i]) if a.size() > i else 0.0


## O dono está na porta: passos, e a folha abre.
func faz_ch_porta(a: Array) -> void:
	var n := int(a[0])
	casas[n]["pedida"] = 30.0
	mundo.cenas.olhar(aqui(n, Vector3(1.2, 1.5, 0)))
	await get_tree().create_timer(0.7).timeout


## Você some atrás da cama, com o chão no nariz.
func faz_ch_esconde(a: Array) -> void:
	var n := int(a[0])
	var j := mundo.jogador
	await mundo.ui.escurecer(1.0, 0.25).finished
	_escondido = {"pos": j.position, "giro": j.rotation.y}
	j.set_physics_process(false)
	var onde := aqui(n, Vector3(-2.05, -0.75, -3.0) if n in [4, 5] else Vector3(-1.05, -0.75, -3.5))
	j.position = onde
	var alvo := aqui(n, Vector3(0.7, 1.2, -1.2))
	mundo.cenas.olhar(alvo)
	var v := alvo - onde - Vector3(0, 1.6, 0)
	j.virar_para(atan2(-v.x, -v.z), atan2(v.y, Vector2(v.x, v.z).length()))
	await mundo.ui.escurecer(0.0, 0.3).finished


## quem, chalé, x e z lá dentro
func faz_ch_entra(a: Array) -> void:
	var p: Pessoa = mundo.pessoas[a[0]]
	var n := int(a[1])
	mundo.cenas.prender(p)
	p.alvo_olhar = Vector3.INF
	p.apressar(false)
	p.ir([aqui(n, Vector3(1.2, 0, 0.75)), aqui(n, Vector3(1.2, 0, -0.8)), aqui(n, Vector3(_n(a, 2), 0, _n(a, 3)))])
	if _escondido.is_empty():
		mundo.cenas.olhar(p)
	await _chegar(p, 6.0)


func faz_ch_sai(a: Array) -> void:
	var p: Pessoa = mundo.pessoas[a[0]]
	var n := int(a[1])
	casas[n]["pedida"] = 12.0
	p.alvo_olhar = Vector3.INF
	p._pressa = 1.4
	p.ir([aqui(n, Vector3(1.2, 0, -0.8)), aqui(n, Vector3(1.2, 0, 0.75)), aqui(n, Vector3(1.2, -0.3, VARANDA + 0.62))] + mundo.comodos.rota(aqui(n, Vector3(1.2, -0.3, 2.4)), "v_topo"))
	var t := 0.0
	while t < 5.0 and qual(p.position) == n:
		await get_tree().process_frame
		t += get_process_delta_time()
	mundo.cenas.olhar(null)


func _chegar(p: Pessoa, seg: float) -> void:
	while seg > 0.0 and p.andando():
		await get_tree().process_frame
		seg -= get_process_delta_time()


func faz_ch_levanta(_a: Array) -> void:
	await mundo.ui.escurecer(1.0, 0.25).finished
	_levantar()
	await mundo.ui.escurecer(0.0, 0.3).finished


func _levantar() -> void:
	if _escondido.is_empty():
		return
	mundo.jogador.position = _escondido["pos"]
	mundo.jogador.set_physics_process(true)
	mundo.jogador.virar_para(_escondido["giro"])
	_escondido = {}


func faz_ch_perto(a: Array) -> void:
	mundo.cenas.olhar(aqui(int(a[0]), Vector3(_n(a, 1), _n(a, 2), _n(a, 3))))
	await get_tree().create_timer(0.3).timeout


func faz_ch_fita(_a: Array) -> void:
	mundo.sons.toca("examinar")
	_ponta.visible = false


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	_passeio = {}
	_levantar()
	for n: int in casas:
		casas[n]["pedida"] = 0.0
		casas[n]["aberta"] = false
		casas[n]["abertura"] = 0.0
	for i in _brilho.size():
		_brilho[i] = 1.0 if _acesa(i, minuto) else 0.0
	_ponta.visible = not Estado.fatos.has("leva-fita-06")
	_pegadas.visible = Estado.noites >= 2
	coisas.situar(minuto)


func no_minuto(minuto: int) -> void:
	if minuto == 1090:
		_comecar_passeio()
	coisas.situar(minuto)


## Elas acendem na ordem do caminho, com um atraso pequeno. A cada noite a serra perde mais uma.
func _acesa(i: int, minuto: float) -> bool:
	if i == RUIM or (Estado.noites >= 4 and i == 3):
		return false
	return minuto >= 1089.0 + i * 0.45 and minuto < QUEDA


func ve(onde: String) -> bool:
	return onde.begins_with("chale") and casas[int(onde.substr(5))]["dentro"].visible


## Dá para tocar em `p` daqui? Uma parede de chalé só se atravessa pela porta aberta.
func parede(id: String, a: Vector3, p: Vector3) -> bool:
	var da := qual(a)
	if id.begins_with("ch-porta-"):
		var n := int(id.substr(9))
		return da != n and (da != 0 or (eixo(n).affine_inverse() * a).z < 0.0)
	var dp := qual(p)
	if da != dp:
		if da != 0 and dp != 0:
			return true
		var n := maxi(da, dp)
		var x := eixo(n).affine_inverse()
		var la := x * a
		var lp := x * p
		if (la.z > -0.07) == (lp.z > -0.07) or casas[n]["abertura"] < 0.5:
			return true
		var c := la.lerp(lp, (la.z + 0.07) / (la.z - lp.z))
		return c.x < 0.75 or c.x > 1.65 or c.y > 2.1
	if da == 0:                                    # os dois do lado de fora: tem chalé no meio?
		if not Comodos.ao_ar_livre(a) or not Comodos.ao_ar_livre(p):
			return true
		for k in range(1, 12):
			if qual(a.lerp(p, k / 12.0)) != 0:
				return true
	return false


## Debaixo de telha a chuva cai dos lados. Devolve se quem joga está coberto aqui.
func chuva(p: Vector3, principal: GPUParticles3D) -> bool:
	var n := Vector3.ZERO
	var folga := 1.35
	var c := qual(p)
	if p.x < -14.0:
		for k: int in CASAS:
			var l := eixo(k).affine_inverse() * p
			if absf(l.x) < MEIA + 0.3 and l.z < VARANDA + 0.25 and l.z > -FUNDO - 0.3:
				n = eixo(k).basis.z
				folga = VARANDA + 0.4 - l.z
				if c == 0:
					folga += 0.1
	if n == Vector3.ZERO and p.x < -13.0 and p.z < 10.5:
		for i in PASSARELA.size() - 1:
			var a: Vector2 = PASSARELA[i]
			var b: Vector2 = PASSARELA[i + 1]
			var q := Vector2(p.x, p.z)
			var perto := Geometry2D.get_closest_point_to_segment(q, a, b)
			if q.distance_to(perto) < 1.2:
				var d := (b - a).normalized()
				n = Vector3(-d.y, 0, d.x)
	if n == Vector3.ZERO:
		_chuva2.emitting = false
		return false
	if _chuva2.get_parent() == null:
		_chuva2.process_material = principal.process_material
		_chuva2.draw_pass_1 = principal.draw_pass_1
		_chuva2.amount = 260
		_chuva2.lifetime = principal.lifetime
		_chuva2.visibility_aabb = principal.visibility_aabb.grow(10)
		add_child(_chuva2)
	var meia := 9.0 * (absf(n.x) + absf(n.z))
	principal.global_position = p + Vector3(0, 7.5, 0) + n * (meia + folga)
	_chuva2.global_position = p + Vector3(0, 7.5, 0) - n * (meia + (folga if c == 0 else FUNDO + 1.0))
	_chuva2.emitting = principal.emitting
	return true


func _process(delta: float) -> void:
	_t += delta
	var j := mundo.jogador.global_position
	var aberta := j.x < -5.0
	visible = j.x < 14.0 and j.z < 40.0 and not (Comodos.de(j) in ["recepcao", "salao", "cozinha", "servico", "maquinas", "escritorio", "jogos"])
	if not _passeio.is_empty() and mundo.jogando:
		_passear(delta)
	_acender(delta, j)
	if not aberta:
		for n: int in casas:
			casas[n]["dentro"].visible = false
	for n: int in casas:
		_porta(n, j, delta)
		_janelas(n)
	_seis(delta, j)
	coisas.no_quadro(delta, j)


func _porta(n: int, j: Vector3, delta: float) -> void:
	var d: Dictionary = casas[n]
	var meio := aqui(n, PORTA)
	var perto := j.distance_to(meio)
	if n == 6:
		d["dentro"].visible = perto < 7.0 and (eixo(6).affine_inverse() * j).z > 0.0
		d["breu"].visible = not d["dentro"].visible
		return
	d["pedida"] -= delta
	var passa: bool = mundo.pessoas.values().any(func(x): return x.visible and x.andando() and x.position.distance_to(meio) < 1.3)
	var quer: bool = passa or d["pedida"] > 0.0 or (d["aberta"] and Vector2(j.x - meio.x, j.z - meio.z).length() < 1.0)
	if quer != d["aberta"]:
		d["aberta"] = quer
		if perto < 16.0:
			mundo.sons.toca("porta_abre")
	d["col"].get_child(0).disabled = quer
	d["abertura"] = move_toward(d["abertura"], 1.0 if quer else 0.0, 1.8 * delta)
	d["folha"].rotation.y = d["abertura"] * deg_to_rad(95.0)
	d["fresta"].visible = d["abertura"] == 0.0
	var la := eixo(n).affine_inverse() * j
	d["dentro"].visible = qual(j) == n or (d["abertura"] > 0.0 and perto < 14.0 and la.z > -0.1)
	d["luz"].light_energy = 1.0 if mundo.recepcao.energia else 0.0


## Luz na janela de quem já passou por lá. O 06 nunca acende.
func iluminado(n: int) -> bool:
	if n == 6 or not mundo.recepcao.energia:
		return false
	var h := Estado.hora()
	return qual(mundo.jogador.position) == n or quem_esta(n) != "" or n in [4, 5] or h >= {1: 1138, 2: 1146, 3: 1096}[n]


func _janelas(n: int) -> void:
	var sim := iluminado(n)
	if casas[n].get("acesa") == sim:
		return
	casas[n]["acesa"] = sim
	for v: MeshInstance3D in casas[n]["vidros"]:
		v.material_override = null if sim else _escuro
	casas[n]["lampada"].material_override = null if sim else _escuro


## As lanternas, uma por uma, e as três luzes de verdade nas mais próximas que estão acesas.
func _acender(delta: float, j: Vector3) -> void:
	for i in _brilho.size():
		var alvo := 1.0 if _acesa(i, Estado.minuto) else 0.0
		if i == RUIM and Estado.minuto > 1091.0 and Estado.minuto < QUEDA:      # tenta, tenta e não firma
			alvo = 0.55 if fmod(_t, 7.3) < 0.09 or fmod(_t, 7.3) > 0.2 and fmod(_t, 7.3) < 0.24 else 0.0
			_brilho[i] = alvo
		_brilho[i] = move_toward(_brilho[i], alvo, delta * 2.5)
		_lamp.set_instance_color(i, Color("#ffc27a") * _brilho[i] + Color(0.05, 0.05, 0.055))
	var l := range(_fontes.size()).filter(func(i): return _forca(i) > 0.05 and _fontes[i].distance_to(j) < 26.0)
	l.sort_custom(func(a, b): return _fontes[a].distance_squared_to(j) < _fontes[b].distance_squared_to(j))
	l = l.slice(0, 2 if qual(j) > 0 else 3)
	for k in 3:
		if not _de_quem[k] in l:
			_luzes[k].light_energy = move_toward(_luzes[k].light_energy, 0.0, delta * 4.0)
			if _luzes[k].light_energy == 0.0:
				var livre := l.filter(func(i): return not i in _de_quem)
				_de_quem[k] = livre[0] if not livre.is_empty() else -1
				if _de_quem[k] >= 0:
					_luzes[k].position = _fontes[_de_quem[k]]
		else:
			_luzes[k].light_energy = move_toward(_luzes[k].light_energy, _forca(_de_quem[k]), delta * 3.0)


func _forca(i: int) -> float:
	if i < _brilho.size():
		return 1.25 * _brilho[i]
	return 0.8 if casas[i - _brilho.size() + 1].get("acesa", false) else 0.0


## 21h07: alguém anda lá dentro, e a cortina mexe. A fita balança o tempo todo.
func _seis(delta: float, j: Vector3) -> void:
	_ponta.rotation = Vector3(sin(_t * 2.1) * 0.35 + sin(_t * 5.3) * 0.12, sin(_t * 1.3) * 0.5, sin(_t * 3.1) * 0.2)
	var anda := tem_ruido()
	var c: Node3D = casas[6]["cortina_b"]
	c.position.x = lerpf(c.position.x, 0.035 * sin(_t * 1.7) if anda else 0.0, minf(1.0, delta * 2.0))
	if not anda or j.distance_to(aqui(6, PORTA)) > 13.0:
		return
	_passo_06 -= delta
	if _passo_06 <= 0.0:                        # quatro passos, uma pausa: quem anda também escuta
		_passo_06 = 0.75 if randi() % 5 > 0 else 2.6
		(get_node("passo%d" % (randi() % 4)) as AudioStreamPlayer3D).play()


func tem_ruido() -> bool:
	return Estado.hora() >= RUIDO[0] and Estado.hora() < RUIDO[1]
