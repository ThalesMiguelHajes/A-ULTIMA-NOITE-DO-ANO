class_name Eco
extends Node3D
## O que um lugar guardou de outra noite. Onde o ar treme, você chega perto e escuta: figuras translúcidas,
## vozes abafadas e uma coisa que você não sabia. As falas são as cenas "eco-…" de dados/noite2.txt.
## O primeiro aparece na sala de estar, depois da foto; os outros, quando você já aprendeu ("eco" em Estado.marcas).

## voce: de onde se assiste [x, z, giro]. gente: id -> [modelo, x, z, para onde olha x, z, pose]. "voce" é um vulto.
const LUGARES := {
	"sala": {"ponto": Vector3(-6.9, 1.25, -1.55), "voce": [-6.3, 0.55, 35.0], "gente": {
		"osvaldo": ["osvaldo", -9.7, -2.5, -8.2, 1.7], "gustavo": ["gustavo", -9.2, -2.5, -8.2, 1.7], "kaio": ["kaio", -8.7, -2.5, -8.2, 1.7], "leroy": ["leroy", -8.2, -2.5, -8.2, 1.7],
		"caio": ["caio", -7.7, -2.5, -8.2, 1.7], "agnes": ["agnes", -7.2, -2.5, -8.2, 1.7], "kim": ["kim", -6.7, -2.5, -7.4, 0.6], "helena": ["helena", -8.2, 1.2, -8.2, -2.5]}},
	"recepcao": {"ponto": Vector3(2.3, 1.25, 0.1), "voce": [0.9, 1.7, -35.0], "gente": {
		"livia": ["livia_trabalho", 2.5, -0.5, 1.6, -1.1], "beatriz": ["beatriz", 1.53, -1.61, 2.4, -0.5]}},
	"salao": {"ponto": Vector3(10.7, 1.25, 0.75), "voce": [11.7, -1.95, 135.0], "gente": {
		"helena": ["helena", 9.14, 0.08, 9.14, -2.0, "sentado"], "gustavo": ["gustavo", 8.26, 0.08, 8.26, -2.0, "sentado"],
		"caio": ["caio", 9.14, -1.28, 9.14, 1.0, "sentado"], "agnes": ["agnes", 10.02, -1.28, 10.02, 1.0, "sentado"], "kim": ["kim", 10.05, 0.95, 10.0, 0.0]}},
	"jogos": {"ponto": Vector3(-7.2, 1.25, -6.2), "voce": [-6.7, -7.9, 65.0], "gente": {
		"gustavo": ["gustavo", -9.4, -5.8, -8.7, -5.8], "helena": ["helena", -8.5, -5.75, -9.4, -5.8]}},
	"servico": {"ponto": Vector3(12.2, 1.25, -9.6), "voce": [12.35, -7.0, 0.0], "gente": {
		"mauro": ["mauro", 12.1, -10.2, 12.3, -7.0]}},
	"maquinas": {"ponto": Vector3(9.6, 1.25, -16.2), "voce": [10.7, -15.4, 50.0], "gente": {
		"mauro": ["mauro", 8.9, -16.9, 7.7, -17.4]}},
	"varanda": {"ponto": Vector3(-5.0, 1.25, 4.9), "voce": [-7.4, 5.0, -90.0], "gente": {
		"kim": ["kim", -5.2, 5.0, -4.6, 4.6], "voce": ["", -4.4, 4.5, 0, 0]}},
}
const COR := Color(0.66, 0.9, 0.95)
const FIGURA := "shader_type spatial;
render_mode unshaded, depth_draw_always, cull_back, shadows_disabled;
uniform sampler2D pele : source_color, hint_default_white;
uniform vec4 tinta : source_color = vec4(1.0);
uniform vec3 cor;
uniform float forca = 0.0;
varying float alto;
void vertex() { alto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y; }
void fragment() {
	vec3 t = texture(pele, UV).rgb * tinta.rgb;
	float luz = dot(t, vec3(0.3, 0.55, 0.15));
	float borda = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 1.7);
	float onda = 0.5 + 0.5 * sin(alto * 46.0 - TIME * 2.6);
	ALBEDO = cor * (0.16 + 1.15 * pow(luz, 0.7)) + cor * borda * 0.75;
	ALPHA = forca * clamp(0.5 + 0.45 * borda, 0.0, 1.0) * (0.9 + 0.1 * onda) * smoothstep(-0.02, 0.35, alto + 0.12);
}"
## O ar que treme: fios de luz subindo, sem copiar a tela (barato em celular).
const AR := "shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
uniform vec3 cor;
uniform float forca = 1.0;
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz)), 0.0), vec4(0.0, 1.0, 0.0, 0.0), vec4(normalize(cross(INV_VIEW_MATRIX[0].xyz, vec3(0.0, 1.0, 0.0))), 0.0), MODEL_MATRIX[3]);
}
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float x = p.x + 0.13 * sin(p.y * 7.0 - TIME * 1.7) + 0.05 * sin(p.y * 17.0 + TIME * 2.9);
	float fios = pow(0.5 + 0.5 * sin(x * 15.0 + 1.6 * sin(p.y * 3.0 - TIME)), 7.0);
	float corpo = exp(-x * x * 5.5) * smoothstep(0.0, 0.16, p.y) * (1.0 - smoothstep(0.55, 1.0, p.y));
	ALBEDO = cor;
	ALPHA = forca * corpo * (0.13 + 0.62 * fios * (0.7 + 0.3 * sin(TIME * 2.2 + p.y * 9.0)));
}"

var mundo: Mundo
var ativo := ""                      # o lugar que está sendo visto agora
var _gente := {}                     # id -> Pessoa, ou Sprite3D para o vulto
var _olham := {}                     # id -> ponto
var _materiais := {}                 # id -> [ShaderMaterial]
var _escondidos: Array = []
var _ar := {}                        # lugar -> malha do ar que treme
var _shader := Shader.new()
var _veu: CanvasLayer
var _abafa := AudioEffectLowPassFilter.new()
var _canal := -1


func montar() -> void:
	_shader.code = FIGURA
	var s := Shader.new()
	s.code = AR
	var malha := QuadMesh.new()
	malha.size = Vector2(0.95, 1.9)
	for l: String in LUGARES:
		var m := ShaderMaterial.new()
		m.shader = s
		m.set_shader_parameter("cor", Vector3(COR.r, COR.g, COR.b))
		var no := MeshInstance3D.new()
		no.mesh = malha
		no.material_override = m
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		no.custom_aabb = AABB(Vector3(-0.6, -1, -0.6), Vector3(1.2, 2, 1.2))
		no.position = LUGARES[l]["ponto"] - Vector3(0, 0.25, 0)
		no.visible = false
		add_child(no)
		_ar[l] = no
		mundo.registrar("eco-" + l, LUGARES[l]["ponto"], "O ar treme aqui", "Escutar", func(): mundo.cenas.rodar("eco-" + l), 2.2, func(): return disponivel(l))


## Uma vez por noite em cada lugar. O da sala é o que ensina: começa quando a foto é tirada.
func disponivel(l: String) -> bool:
	if Estado.noites < 1 or Estado.fatos.has("cena:eco-" + l) or Estado.hora() >= 1437:
		return false
	return Estado.tem("eco") or l == "sala" and Estado.hora() >= 1131


func _process(_delta: float) -> void:
	if ativo != "":
		if mundo.cenas.ativa == "":              # a cena foi cancelada no meio
			_limpar()
			return
		for id: String in _olham:                # eles não estão falando com você
			_gente[id].alvo_olhar = _olham[id]
	var aqui := Comodos.de(mundo.jogador.position)
	for l: String in _ar:
		var p: Vector3 = LUGARES[l]["ponto"]
		_ar[l].visible = ativo == "" and mundo.jogando and disponivel(l) and (Comodos.de(p) == aqui or p.distance_to(mundo.jogador.position) < 6.0)


# ---------------------------------------------------------------- mostrar e desfazer

func mostrar(l: String) -> void:
	if ativo != "":
		_limpar()
	ativo = l
	_abafar(true)
	await mundo.ui.escurecer(1.0, 0.45).finished
	if ativo != l:
		return
	var d: Dictionary = LUGARES[l]
	for p: Pessoa in mundo.pessoas.values():     # o agora sai de cena
		if p.visible and p.position.distance_to(d["ponto"]) < 11.0:
			p.visible = false
			_escondidos.append(p)
	for id: String in d["gente"]:
		_por(id, d["gente"][id])
	mundo.noite1.faz_vai(d["voce"])
	_cortina(true)
	mundo.ui.escurecer(0.0, 0.8)
	var tw := create_tween()
	tw.tween_method(_forca_de_todos, 0.0, 1.0, 1.3)
	await tw.finished


func _por(id: String, x: Array) -> void:
	var onde := Vector3(x[1], 0, x[2])
	if id == "voce":                             # você, visto de fora: só o vulto
		var v := Sprite3D.new()
		v.texture = load("res://texturas/silhueta.png")
		v.pixel_size = 1.75 / 512.0
		v.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		v.position = onde + Vector3(0, 0.875, 0)
		v.modulate = Color(0.1, 0.16, 0.19, 0.0)
		add_child(v)
		_gente[id] = v
		return
	var p := Pessoa.nova(self, id, x[0])
	p.mundo = mundo
	p.position = onde
	p.parada = x[5] if x.size() > 5 else "parado"
	_olham[id] = Vector3(x[3], 1.45, x[4])
	p.alvo_olhar = _olham[id]
	p._virar_para(_olham[id], 1.0)
	_gente[id] = p
	mundo.cenas.corpos[id] = p
	_materiais[id] = []
	for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in m.mesh.get_surface_count():
			var era := m.get_active_material(i) as BaseMaterial3D
			var novo := ShaderMaterial.new()
			novo.shader = _shader
			novo.set_shader_parameter("cor", Vector3(COR.r, COR.g, COR.b))
			if era:
				novo.set_shader_parameter("tinta", era.albedo_color)
				if era.albedo_texture:
					novo.set_shader_parameter("pele", era.albedo_texture)
			m.set_surface_override_material(i, novo)
			_materiais[id].append(novo)


func _forca(f: float, id: String) -> void:
	if _gente.get(id) is Sprite3D:
		_gente[id].modulate.a = 0.72 * f
	for m: ShaderMaterial in _materiais.get(id, []):
		m.set_shader_parameter("forca", f)


func _forca_de_todos(f: float) -> void:
	for id: String in _gente:
		if not _gente[id].has_meta("sumiu"):
			_forca(f, id)


func andar(id: String, ate: Vector3) -> void:
	var q: Node3D = _gente.get(id)
	if q is Pessoa:
		_olham[id] = ate + Vector3(0, 1.4, 0)
		q.ir([ate])
	elif q:
		create_tween().tween_property(q, "position", ate + Vector3(0, 0.875, 0), q.position.distance_to(ate) / Pessoa.PASSO)


## Some no ar, de uma vez, no meio do gesto.
func sumir(id: String) -> void:
	if not _gente.has(id):
		return
	_gente[id].set_meta("sumiu", true)
	var tw := create_tween()
	tw.tween_method(_forca.bind(id), 1.0, 0.0, 0.7)
	await tw.finished


func desfazer() -> void:
	if ativo == "":
		return
	var tw := create_tween()
	tw.tween_method(_forca_de_todos, 1.0, 0.0, 0.9)
	await tw.finished
	if ativo != "":
		await mundo.ui.escurecer(1.0, 0.3).finished
		_limpar()
		mundo.ui.escurecer(0.0, 0.6)


func _limpar() -> void:
	ativo = ""
	mundo.cenas.olhar(null)
	for id: String in _gente:
		mundo.cenas.corpos.erase(id)
		_gente[id].queue_free()
	_gente = {}
	_olham = {}
	_materiais = {}
	for p: Pessoa in _escondidos:
		p.visible = true
	_escondidos = []
	_cortina(false)
	_abafar(false)


## Um véu frio nas bordas: enquanto ele está ali, não é agora.
func _cortina(sim: bool) -> void:
	if _veu == null:
		_veu = CanvasLayer.new()
		_veu.layer = 0
		add_child(_veu)
		var r := ColorRect.new()
		r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var s := Shader.new()
		s.code = "shader_type canvas_item;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = dot(p * vec2(0.75, 0.85), p * vec2(0.75, 0.85));
	COLOR = vec4(0.03, 0.09, 0.12, 0.34 + 0.5 * smoothstep(0.25, 1.2, d + 0.04 * sin(TIME * 0.9 + p.x * 3.0)));
}"
		var m := ShaderMaterial.new()
		m.shader = s
		r.material = m
		_veu.add_child(r)
	_veu.visible = sim


## Tudo o que toca passa por um filtro, como se viesse do outro lado de uma parede.
func _abafar(sim: bool) -> void:
	if _canal < 0:
		_abafa.cutoff_hz = 520.0
		_canal = AudioServer.get_bus_effect_count(0)
		AudioServer.add_bus_effect(0, _abafa)
	AudioServer.set_bus_effect_enabled(0, _canal, sim)


func _exit_tree() -> void:
	if _canal >= 0 and _canal < AudioServer.get_bus_effect_count(0):
		AudioServer.remove_bus_effect(0, _canal)
		_canal = -1
