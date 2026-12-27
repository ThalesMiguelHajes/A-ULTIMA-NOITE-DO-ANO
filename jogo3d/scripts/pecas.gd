class_name Pecas
extends RefCounted
## Monta modelos no mundo. Modelo que ainda não existe vira uma caixa do tamanho certo.

const COR := {"mat_piso": "#5a3a24", "mat_teto": "#4a3422", "mat_parede": "#c9b592", "mat_madeira_escura": "#3f2718",
	"mat_madeira_clara": "#7d5836", "mat_cascalho": "#6f6d68", "mat_grama": "#3c4a33", "mat_terra": "#4d3b2b",
	"mat_metal_escuro": "#2d2f33", "mat_planta": "#33472f", "mat_lampada": "#ffd89a", "farol_apagado": "#aeb4b8", "mat_fresta": "#0d0805"}
## Metros cobertos por uma repetição da textura (a UV dos modelos é em metros).
const METROS := {"mat_madeira_escura": 2.0, "mat_madeira_clara": 1.0, "mat_piso": 2.0, "mat_parede": 2.0, "mat_teto": 1.89, "mat_tecido": 0.54,
	"mat_cascalho": 2.4, "mat_terra": 2.2, "mat_grama": 2.6, "mat_cor_telha": 3.5}
## Luzes ligadas na tomada: apagam quando a energia cai.
const ELETRICOS := ["mat_lampada", "mat_janela_acesa", "mat_cor_tubo_frio"]
static var _materiais := {}


static func existe(modelo: String) -> bool:
	return ResourceLoader.exists(_caminho(modelo))


## "externos/poltrona" aponta para a pasta de modelos livres; o resto, para modelos/.
static func _caminho(modelo: String) -> String:
	if modelo.begins_with("externos/"):
		var n := modelo.get_slice("/", 1)
		return "res://externos/%s/%s.glb" % [n, n]
	return "res://modelos/%s.glb" % modelo


## base: true quando a origem do modelo fica no chão (a caixa provisória sobe metade).
static func por(pai: Node, modelo: String, pos: Vector3, giro := 0.0, tam := Vector3.ONE, base := true, mat := "mat_madeira_escura") -> Node3D:
	var no: Node3D
	if existe(modelo):
		no = load(_caminho(modelo)).instantiate()
		vestir(no)
	else:
		no = Node3D.new()
		caixa(no, Vector3(0, tam.y / 2 if base else 0.0, 0), tam, mat)
	no.position = pos
	no.rotation_degrees.y = giro
	pai.add_child(no)
	return no


static func caixa(pai: Node, pos: Vector3, tam: Vector3, mat: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tam
	m.mesh = b
	m.position = pos
	m.material_override = material(mat)
	pai.add_child(m)
	return m


static func colisao(pai: Node, pos: Vector3, tam: Vector3, rot := Vector3.ZERO) -> StaticBody3D:
	var c := StaticBody3D.new()
	var f := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = tam
	f.shape = b
	c.add_child(f)
	c.position = pos
	c.rotation_degrees = rot
	pai.add_child(c)
	return c


## Troca os materiais do GLB pelos do jogo: mesmo nome, um material só no jogo inteiro.
static func vestir(no: Node) -> void:
	for m: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var orig := m.mesh.surface_get_material(i)
			if orig and orig.resource_name != "":
				m.set_surface_override_material(i, material(orig.resource_name, orig))


static func material(nome: String, orig: Material = null) -> Material:
	if _materiais.has(nome):
		return _materiais[nome]
	var m: StandardMaterial3D
	if orig is StandardMaterial3D:
		m = orig.duplicate()
	else:
		m = StandardMaterial3D.new()
		m.albedo_color = Color(COR.get(nome, "#888888"))
		if nome == "mat_lampada":
			m.emission_enabled = true
			m.emission = m.albedo_color
	m.vertex_color_use_as_albedo = true      # os modelos trazem sombra e tom por tábua
	if nome == "mat_lampada":
		m.albedo_color = Color("#ffcf8f")
		m.emission = Color("#ffa94d")
		m.emission_energy_multiplier = 0.9
	if nome.begins_with("mat_cor_carro"):
		# sem reflexo do céu no celular, metal puro fica preto
		m.metallic = minf(m.metallic, 0.12)
		m.albedo_color = m.albedo_color.lightened(0.10)
	if nome == "mat_planta":
		m.cull_mode = BaseMaterial3D.CULL_DISABLED   # folha tem dois lados
	var pasta := "res://texturas/%s/" % nome
	if ResourceLoader.exists(pasta + "cor.jpg"):
		m.albedo_texture = load(pasta + "cor.jpg")
		m.albedo_color = Color.WHITE
		if ResourceLoader.exists(pasta + "normal.jpg"):
			m.normal_enabled = true
			m.normal_texture = load(pasta + "normal.jpg")
		if ResourceLoader.exists(pasta + "rugosidade.jpg"):
			m.roughness_texture = load(pasta + "rugosidade.jpg")
		m.uv1_scale = Vector3.ONE / float(METROS.get(nome, 1.0))
	if orig != null:                 # caixa provisória não define o material do jogo
		_materiais[nome] = m
	return m


static func energia(ligada: bool) -> void:
	for n: String in ELETRICOS:
		var m: StandardMaterial3D = _materiais.get(n)
		if m:
			if not m.has_meta("cor"):
				m.set_meta("cor", m.albedo_color)
			m.emission_enabled = ligada
			m.albedo_color = m.get_meta("cor") if ligada else m.get_meta("cor").darkened(0.8)
