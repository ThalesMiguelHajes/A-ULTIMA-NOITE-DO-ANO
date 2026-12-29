class_name Inventario
extends CanvasLayer
## O que está no bolso nesta noite: um botão embaixo do celular (I no PC), a lista e o objeto em 3D, que gira com o dedo.
##
## Um objeto está com você enquanto existir o fato "leva-<id>" em Estado.fatos: some sozinho quando a noite recomeça.
## Quem pega ou larga usa mundo.pegar(id) e mundo.deixar(id). O catálogo é dados/itens.json:
##   textos: [[condição, texto]…], vale o primeiro verdadeiro     modelo: caminho, ou lista do preferido ao reserva
##   vem / vai: condições que põem e tiram do bolso sozinhas, para o que se ganha ou entrega numa cena do roteiro
##   detalhe: o que só se vê girando. "lado" é a face, nos eixos do modelo; "pista" é opcional
## Id fora do catálogo aparece com um embrulho e um texto padrão.

signal abriu
signal fechou
signal achou_detalhe(id: String)

const Base := preload("res://scripts/celular/base.gd")
const AMBAR := Color("#e8b75c")
const FRIO := Color("#9fd4cf")
const CLARO := Color("#efe8da")
const FRACO := Color("#a59f92")
const LEVA := "leva-"
const PERTO := 1.25                          # distância da câmera com o objeto bem perto
const LONGE := 2.75
const FOLGA := 14.0                          # quanto o dedo anda e ainda é toque
const RATO := -1
const NADA := ["Um farelo, um fio solto e o celular. A minha bagagem inteira está no carro.",
	"Nada. A noite recomeça e, antes de mais nada, esvazia os meus bolsos."]
const SEM_NOME := "Peguei e não sei explicar. Se perguntarem, é lembrança de viagem."
## O que se aprende e a noite não leva: [nome, desenho, marcas que contam].
const HABILIDADES := [["Faísca", "faisca", ["faisca", "p-faisca", "p-gerador", "c-corrente"]], ["Lanterna", "lanterna", ["lanterna"]],
	["Sintonia", "sintonia", ["sintonia"]], ["Eco", "eco", ["eco"]]]

static var _itens := {}

var mundo: Mundo
var escolhido := ""

var _aberto := false
var _raiz := Control.new()
var _escuro := ColorRect.new()
var _botao: Control
var _painel: Control
var _corpo: Control                          # tudo que muda quando se abre de novo
var _celulas := []                           # [{id, no}]
var _lista: Control
var _rolou := 0.0
var _rola_max := 0.0
var _fechar_r := Rect2()
var _palco := Rect2()
var _nome: Label
var _texto: Label
var _achado: Label
var _dica: Label
var _tw: Tween

var _vista: SubViewport                      # o objeto escolhido
var _eixo: Node3D
var _camera: Camera3D
var _longe := LONGE
var _mexeu := false
var _giro_vel := Vector2.ZERO
var _na_cara := 0.0                          # há quanto tempo o detalhe está de frente
var _fotinhos := {}                          # id -> SubViewport

var _dedos := {}                             # dedo -> onde está; só os que começaram aqui
var _inicio := Vector2.ZERO
var _andou := false
var _onde := ""                              # "palco", "lista", "fechar", "fora", "painel"
var _alvo := ""
var _mouse_antes := Input.MOUSE_MODE_VISIBLE

var _tinha := {}
var _novos := {}
var _avisos := []
var _aviso: Control
var _tempo_aviso := 0.0
var _espera := 0.0
var _primeira := true
var _t := 0.0


func _init() -> void:
	layer = 19                               # por baixo dos avisos do celular


func _ready() -> void:
	_raiz.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_raiz)
	_escuro.color = Color(0.01, 0.015, 0.02, 0.62)
	_escuro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_escuro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_escuro.visible = false
	_raiz.add_child(_escuro)
	_botao = Base.desenho(Vector2(76, 76), _desenhar_botao)
	_botao.name = "botao_bolso"
	_botao.visible = false
	_raiz.add_child(_botao)
	_painel = Base.desenho(Vector2(100, 100), _desenhar_painel)
	_painel.visible = false
	_raiz.add_child(_painel)
	get_viewport().size_changed.connect(_arrumar)
	_arrumar()


# ---------------------------------------------------------------- catálogo e bolso

static func itens() -> Dictionary:
	if _itens.is_empty():
		_itens = JSON.parse_string(FileAccess.get_file_as_string("res://dados/itens.json"))
	return _itens


static func dado(id: String) -> Dictionary:
	return itens().get(id, {"nome": _frase(id.replace("-", " ").replace("_", " ")), "textos": [["", SEM_NOME]]})


static func _frase(t: String) -> String:
	return t.left(1).to_upper() + t.substr(1) if t != "" else "Alguma coisa"


static func leva(id: String) -> bool:
	return Estado.fatos.has(LEVA + id)


## O que está com você, na ordem do catálogo; o que ele não conhece vai para o fim.
static func no_bolso() -> Array:
	var l: Array = itens().keys().filter(leva)
	for f: String in Estado.fatos:
		if f.begins_with(LEVA) and not itens().has(f.substr(LEVA.length())):
			l.append(f.substr(LEVA.length()))
	return l


static func texto_de(id: String) -> String:
	for t: Array in dado(id).get("textos", []):
		if Estado.vale(t[0]):
			return str(t[1]).replace("{nome}", Estado.nome)
	return SEM_NOME


static func viu(id: String) -> bool:
	return Estado.tem("viu-" + id)


static func habilidades() -> Array:
	return HABILIDADES.filter(func(h): return h[2].any(func(m): return Estado.tem(m)))


## Confere o bolso com os fatos da noite, venham de onde vierem, e avisa o que entrou.
func conferir() -> void:
	for id: String in itens():
		var d: Dictionary = itens()[id]
		if leva(id):
			if d.has("vai") and Estado.vale(d["vai"]):
				mundo.deixar(id)
		elif d.has("vem") and Estado.vale(d["vem"]):
			mundo.pegar(id)
	var agora := {}
	for id: String in no_bolso():
		agora[id] = true
	if agora.keys() == _tinha.keys():
		_primeira = false
		return
	for id: String in agora:
		if not _tinha.has(id) and not _primeira and (mundo.jogando or mundo.cenas.ocupada()):
			_novos[id] = true
			if not _aberto:
				_avisos.append(id)
	for id: String in _novos.keys():
		if not agora.has(id):
			_novos.erase(id)
	_avisos = _avisos.filter(func(id): return agora.has(id))
	_tinha = agora
	_primeira = false
	_botao.queue_redraw()
	if _aberto:
		_montar()


# ---------------------------------------------------------------- abrir e fechar

func aberto() -> bool:
	return _aberto


## Só com o controle na mão: nem em cena, nem com texto na tela, nem com o celular ou uma foto abertos.
func pode_abrir() -> bool:
	return not _aberto and mundo.jogando and mundo.jogador.livre and not mundo.jogador.de_perto() and mundo.atento() and not get_tree().paused \
		and not (mundo.celular and mundo.celular.aberto()) and mundo.ui.foto_aberta == null \
		and not get_viewport().gui_get_focus_owner() is LineEdit


## Como o celular: você para, e a noite continua.
func abrir() -> void:
	if not pode_abrir():
		return
	conferir()
	_aberto = true
	_tirar_aviso()
	_avisos.clear()
	mundo.jogador.livre = false
	mundo.jogador.soltar_dedos()
	if mundo.celular:
		mundo.celular.mostrar_botao(false)
	_mouse_antes = Input.mouse_mode
	if _mouse_antes != Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_botao.visible = false
	_escuro.visible = true
	_painel.visible = true
	if not _novos.is_empty():
		escolhido = _novos.keys()[-1]
	_rolou = 0.0
	_montar()
	_mover(1.0, 0.0, 0.24)
	mundo.sons.toca("examinar")
	abriu.emit()


func fechar() -> void:
	if not _aberto:
		return
	_aberto = false
	_novos.clear()
	_dedos.clear()
	_onde = ""
	if _mouse_antes != Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = _mouse_antes
	mundo.jogador.livre = mundo.jogando
	if mundo.celular:
		mundo.celular.mostrar_botao(mundo.jogando)
	_mover(0.0, 1.0, 0.16).chain().tween_callback(_esvaziar)
	_botao.queue_redraw()
	if mundo.ui.falando():                   # alguém falou enquanto você mexia no bolso: agora dá para ler
		mundo.ui._proxima()
	fechou.emit()


func _mover(de: float, ate: float, seg: float) -> Tween:
	if _tw:
		_tw.kill()
	_tw = create_tween().set_parallel()
	_tw.tween_method(func(f: float):
		_painel.modulate.a = 1.0 - f
		_escuro.modulate.a = 1.0 - f
		_painel.position.y = _topo() + 46.0 * f, de, ate, seg).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return _tw


func _esvaziar() -> void:
	if _aberto:
		return
	_painel.visible = false
	_escuro.visible = false
	if _corpo:
		_corpo.queue_free()
		_corpo = null
	if _vista:
		_vista.queue_free()
		_vista = null
	for id in _fotinhos:
		_fotinhos[id].queue_free()
	_fotinhos = {}
	_celulas = []


# ---------------------------------------------------------------- medidas

func _livre() -> Rect2:
	return mundo.celular._livre() if mundo and mundo.celular else Rect2(Vector2.ZERO, _raiz.get_viewport_rect().size)


func _tamanho() -> Vector2:
	var l := _livre().size
	return Vector2(minf(1200, l.x - 32), minf(676, l.y - 24)).round()


func _topo() -> float:
	var l := _livre()
	return roundf(l.position.y + (l.size.y - _tamanho().y) / 2)


func _arrumar() -> void:
	var l := _livre()
	_botao.position = Vector2(l.end.x - _botao.size.x - 12, l.position.y + 96)      # logo abaixo do celular
	if _aberto:
		_montar()


# ---------------------------------------------------------------- montar a tela

func _montar() -> void:
	if _corpo:
		_corpo.queue_free()
	var s := _tamanho()
	_painel.size = s
	_painel.position = Vector2(roundf(_livre().get_center().x - s.x / 2), _topo())
	_corpo = Control.new()
	_corpo.size = s
	_corpo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_painel.add_child(_corpo)
	_celulas = []
	_fechar_r = Rect2(16, 14, 76, 76)
	_corpo.add_child(_por(Base.desenho(Vector2(76, 76), func(ci: Control):
		ci.draw_circle(Vector2(38, 38), 27, Color(1, 1, 1, 0.07), true, -1.0, true)
		Base.icone(ci, "fechar", Vector2(38, 38), 18, CLARO)), _fechar_r.position))
	_corpo.add_child(_por(Base.rotulo("No bolso", 34, CLARO, Base.FORTE_F), Vector2(100, 30)))
	var bolso := no_bolso()
	if not escolhido in bolso:
		escolhido = bolso[0] if not bolso.is_empty() else ""
	var hab := habilidades()
	if bolso.is_empty():
		_montar_vazio(s, hab)
	else:
		_montar_lista(bolso, Rect2(24, 104, s.x * 0.42 - 36, s.y - 104 - (96 if not hab.is_empty() else 22)))
		_montar_palco(Rect2(s.x * 0.42 + 8, 20, s.x * 0.58 - 28, s.y - 40))
	if not hab.is_empty():
		_montar_habilidades(hab, Rect2(24, s.y - 82, (s.x if bolso.is_empty() else s.x * 0.42) - 36, 66))
	_painel.queue_redraw()


static func _por(c: Control, p: Vector2) -> Control:
	c.position = p.round()
	return c


func _montar_vazio(s: Vector2, hab: Array) -> void:
	_palco = Rect2()
	_nome = null
	var meio := Vector2(s.x / 2, s.y / 2 - (40 if hab.is_empty() else 66))
	_corpo.add_child(_por(Base.desenho(Vector2(260, 220), _desenhar_bolso_vazio), meio - Vector2(130, 120)))
	var t := Base.paragrafo(NADA[0 if Estado.noites == 0 else 1], 640, 28, CLARO)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_corpo.add_child(_por(t, meio + Vector2(-320, 122)))


func _montar_lista(bolso: Array, r: Rect2) -> void:
	_lista = Control.new()
	_lista.position = r.position
	_lista.size = r.size
	_lista.clip_contents = true
	_lista.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_corpo.add_child(_lista)
	const VAO := 10.0
	var cel := Vector2(floorf((r.size.x - VAO * 2) / 3.0), 0)
	cel.y = clampf(floorf((r.size.y - VAO * 2) / 3.0), 132, 168)
	for i in bolso.size():
		var id: String = bolso[i]
		var c := Base.desenho(cel, _desenhar_celula.bind(id))
		c.set_meta("casa", Vector2((i % 3) * (cel.x + VAO), (i / 3) * (cel.y + VAO)))
		_lista.add_child(c)
		var f := TextureRect.new()
		f.texture = _fotinho(id)
		f.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		f.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		f.position = Vector2(6, 4)
		f.size = Vector2(cel.x - 12, cel.y - 62)
		c.add_child(f)
		var n := Base.paragrafo(dado(id)["nome"], cel.x - 14, 20, CLARO)      # duas linhas, no máximo
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		n.max_lines_visible = 2
		n.position = Vector2(7, cel.y - 58)
		n.size = Vector2(cel.x - 14, 50)
		c.add_child(n)
		_celulas.append({"id": id, "no": c})
	_rola_max = maxf(0.0, ceilf(bolso.size() / 3.0) * (cel.y + VAO) - VAO - r.size.y)
	_rolar(0.0)


func _rolar(d: float) -> void:
	_rolou = clampf(_rolou - d, 0.0, _rola_max)
	for c: Dictionary in _celulas:
		c["no"].position = c["no"].get_meta("casa") - Vector2(0, _rolou)
	if _rola_max > 0.0:
		_painel.queue_redraw()


func _montar_palco(r: Rect2) -> void:
	_palco = Rect2(r.position, Vector2(r.size.x, r.size.y - 222))
	if _vista == null:
		_vista = _estudio()
		add_child(_vista)
	var escala := maxf(1.0, get_viewport().get_screen_transform().get_scale().y)
	_vista.size = Vector2i(_palco.size * minf(escala, 1.6))
	_vista.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var tela := TextureRect.new()
	tela.texture = _vista.get_texture()
	tela.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tela.position = _palco.position
	tela.size = _palco.size
	tela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_corpo.add_child(tela)
	var x := _palco.position.x + 30
	var larg := _palco.size.x - 60
	var y := _palco.end.y
	_dica = Base.linha("", larg, 20, FRACO)
	_dica.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_corpo.add_child(_por(_dica, Vector2(x, y - 26)))
	_nome = Base.linha("", larg, 32, AMBAR, Base.FORTE_F)
	_corpo.add_child(_por(_nome, Vector2(x, y + 6)))
	_texto = Base.paragrafo("", larg, 24, CLARO)
	_corpo.add_child(_por(_texto, Vector2(x, y + 48)))
	_achado = Base.paragrafo("", larg, 27, FRIO, Base.MAO_F)
	_corpo.add_child(_por(_achado, Vector2(x, y + 122)))
	_mostrar(escolhido)


func _montar_habilidades(hab: Array, r: Rect2) -> void:
	_corpo.add_child(_por(Base.rotulo("Isto a noite não tira:", 20, FRACO), r.position))
	var x := r.position.x
	for h: Array in hab:
		var larg := Base.TEXTO_F.get_string_size(h[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 36
		_corpo.add_child(_por(Base.desenho(Vector2(larg, 34), func(ci: Control):
			_icone(ci, h[1], Vector2(15, 18), 12, FRIO)
			Base.escrever(ci, Base.TEXTO_F, Vector2(35, 25), h[0], 21, FRIO)), Vector2(x, r.position.y + 30)))
		x += larg + 16


# ---------------------------------------------------------------- o objeto em 3D

## Um cantinho com luz própria, fora do mundo.
func _estudio() -> SubViewport:
	var v := SubViewport.new()
	v.own_world_3d = true
	v.transparent_bg = true
	v.msaa_3d = Viewport.MSAA_DISABLED if OS.has_feature("mobile") else Viewport.MSAA_4X      # há celulares que fecham com ele
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	var amb := Environment.new()
	amb.background_mode = Environment.BG_CLEAR_COLOR
	amb.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.ambient_light_color = Color("#8d95ab")
	amb.ambient_light_energy = 0.55
	amb.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var ceu := Sky.new()                     # só para o metal e o vidro terem o que refletir
	var cor := ProceduralSkyMaterial.new()
	cor.sky_top_color = Color("#6f6a62")
	cor.sky_horizon_color = Color("#ffdca6")
	cor.ground_horizon_color = Color("#8a5a34")
	cor.ground_bottom_color = Color("#15161c")
	cor.sun_angle_max = 0.0
	ceu.sky_material = cor
	ceu.radiance_size = Sky.RADIANCE_SIZE_64
	amb.sky = ceu
	amb.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	var we := WorldEnvironment.new()
	we.environment = amb
	v.add_child(we)
	for l: Array in [[Vector3(-38, -32, 0), "#ffe0b4", 1.2], [Vector3(-12, 128, 0), "#8fb7d8", 0.7]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_color = Color(l[1])
		d.light_energy = l[2]
		d.light_specular = 0.45
		v.add_child(d)
	var cam := Camera3D.new()
	cam.name = "camera"
	cam.fov = 30
	cam.near = 0.05
	cam.far = 12.0
	cam.position.z = LONGE
	v.add_child(cam)
	var e := Node3D.new()
	e.name = "eixo"
	v.add_child(e)
	return v


func _mostrar(id: String) -> void:
	escolhido = id
	_novos.erase(id)
	_eixo = _vista.get_node("eixo")
	_camera = _vista.get_node("camera")
	for c in _eixo.get_children():
		_eixo.remove_child(c)
		c.queue_free()
	_eixo.add_child(modelo(id))
	_eixo.basis = _giro_inicial(id)
	_longe = LONGE
	_camera.position.z = LONGE
	_mexeu = false
	_giro_vel = Vector2.ZERO
	_na_cara = 0.0
	_nome.text = dado(id)["nome"]
	_texto.text = texto_de(id)
	_achado.text = str(dado(id)["detalhe"]["texto"]) if viu(id) and dado(id).has("detalhe") else ""
	_achado.modulate.a = 1.0
	_dica.text = "" if Estado.tem("sabe-girar") else ("Arraste para girar. A roda do mouse aproxima." if mundo.jogador.no_pc else "Arraste para girar. Dois dedos aproximam.")
	for c: Dictionary in _celulas:
		c["no"].queue_redraw()


static func _giro_inicial(id: String) -> Basis:
	var g: Array = dado(id).get("giro", [12, -24, 0])
	return Basis.from_euler(Vector3(deg_to_rad(g[0]), deg_to_rad(g[1]), deg_to_rad(g[2])))


## O modelo centrado na origem, com um metro na medida maior, e o que está escrito nele.
func modelo(id: String) -> Node3D:
	var d := dado(id)
	var no := _peca(d)
	if d.has("toco"):                        # chaveiro
		_bloco(no, _v(d["toco"]["em"]), _v(d["toco"]["tam"]), Color(d["toco"]["cor"]))
	for g: MeshInstance3D in _malhas(no):
		g.lod_bias = 64.0                    # de perto, sempre a malha inteira
		if d.get("vidro", false):
			g.material_override = _vidro()
	var cx := _caixa(no, Transform3D.IDENTITY)
	if d.has("papel"):
		var p: Dictionary = d["papel"]
		_folha(no, _v(p["em"]), _v(p["giro"]), Vector2(p["tam"][0], p["tam"][1]), Color(p["cor"]))
	for e: Dictionary in d.get("escritos", []):
		_escrever(no, e)
	var fora := Node3D.new()
	var k := 1.0 / maxf(cx.get_longest_axis_size(), 0.001)
	no.position = -cx.get_center() * k
	no.scale = Vector3.ONE * k
	fora.add_child(no)
	return fora


func _peca(d: Dictionary) -> Node3D:
	var nomes: Array = d["modelo"] if d.get("modelo") is Array else [d.get("modelo", "")]
	for n: String in nomes:
		if n == "polaroide":
			return _polaroide()
		if n == "" or not Pecas.existe(n):
			continue
		var no: Node3D = load(Pecas._caminho(n)).instantiate()
		no.transform = Transform3D.IDENTITY
		var raiz := Node3D.new()
		raiz.add_child(no)
		Pecas.vestir(raiz)
		return raiz
	return _embrulho()


static func _malhas(no: Node) -> Array:
	var l := no.find_children("*", "MeshInstance3D", true, false)
	if no is MeshInstance3D:
		l.append(no)
	return l


static func _caixa(no: Node3D, t: Transform3D) -> AABB:
	var c := AABB()
	if no is MeshInstance3D and no.mesh:
		c = t * no.get_aabb()
	for f in no.get_children():
		if f is Node3D and not f is CollisionObject3D:
			var x := _caixa(f, t * f.transform)
			if x.has_surface():
				c = c.merge(x) if c.has_surface() else x
	return c


static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


static func _folha(pai: Node3D, em: Vector3, giro: Vector3, tam: Vector2, cor: Color, imagem: Texture2D = null) -> MeshInstance3D:
	var q := QuadMesh.new()
	q.size = tam
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.albedo_texture = imagem
	m.roughness = 0.85
	q.material = m
	var f := MeshInstance3D.new()
	f.mesh = q
	f.position = em
	f.rotation_degrees = giro
	pai.add_child(f)
	return f


static func _bloco(pai: Node3D, em: Vector3, tam: Vector3, cor: Color) -> void:
	var b := BoxMesh.new()
	b.size = tam
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = 0.88
	b.material = m
	var g := MeshInstance3D.new()
	g.mesh = b
	g.position = em
	pai.add_child(g)


## Vidro que se enxerga no fundo escuro: quase nada de frente, claro na beirada.
static func _vidro() -> ShaderMaterial:
	var s := Shader.new()
	s.code = """shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never;
void fragment() {
	float beira = pow(1.0 - abs(dot(NORMAL, VIEW)), 1.7);
	ALBEDO = mix(vec3(0.66, 0.78, 0.84), vec3(1.0, 0.96, 0.88), beira);
	ROUGHNESS = 0.06;
	SPECULAR = 0.8;
	EMISSION = vec3(0.55, 0.62, 0.66) * (0.12 + beira * 0.5);
	ALPHA = clamp(0.16 + beira * 0.7, 0.0, 0.9);
}"""
	var m := ShaderMaterial.new()
	m.shader = s
	return m


static func _escrever(pai: Node3D, e: Dictionary) -> void:
	var l := Label3D.new()
	l.text = str(e["texto"]).replace("{nome}", Estado.nome)
	l.font = Base.MAO_F
	l.font_size = 64
	l.outline_size = 0
	l.line_spacing = -10
	l.pixel_size = float(e["tam"]) / 64.0
	if e.has("larg"):                        # um nome comprido encolhe até caber
		var larg := Base.MAO_F.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x * l.pixel_size
		l.pixel_size *= minf(1.0, float(e["larg"]) / maxf(larg, 0.0001))
	l.modulate = Color(e["cor"])
	l.double_sided = false
	l.shaded = false
	l.position = _v(e["em"])
	l.rotation_degrees = _v(e["giro"])
	pai.add_child(l)
	if e.has("curva"):                       # letra por letra em volta da louça
		pai.remove_child(l)
		var raio := float(e["curva"])
		var total := Base.MAO_F.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x
		for i in l.text.length():
			var u: Label3D = l.duplicate()
			u.text = l.text[i]
			var x := Base.MAO_F.get_string_size(l.text.left(i), HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x + Base.MAO_F.get_string_size(u.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x / 2
			var a := (x - total / 2) * l.pixel_size / raio
			u.position = Vector3(sin(a) * raio, l.position.y + a * 0.0018, cos(a) * raio)
			u.rotation = Vector3(0, a, l.rotation.z)
			pai.add_child(u)
		l.free()


## A foto que a Helena tirou nesta noite, com a margem de baixo mais larga.
func _polaroide() -> Node3D:
	var no := Node3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.105, 0.125, 0.0012)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#ece7da")
	m.roughness = 0.7
	b.material = m
	var p := MeshInstance3D.new()
	p.mesh = b
	no.add_child(p)
	var foto: Texture2D = mundo.comodos.foto if mundo else null
	_folha(no, Vector3(0, 0.0115, 0.0008), Vector3.ZERO, Vector2(0.092, 0.084), Color.WHITE if foto else Color("#20242a"), foto)
	return no


## O que ninguém descreveu ainda: um embrulho de papel com barbante.
static func _embrulho() -> Node3D:
	var no := Node3D.new()
	for x: Array in [[Vector3(0.11, 0.07, 0.08), "#a88457"], [Vector3(0.112, 0.072, 0.004), "#e9e0c8"], [Vector3(0.004, 0.072, 0.082), "#e9e0c8"]]:
		_bloco(no, Vector3.ZERO, x[0], Color(x[1]))
	return no


## Retrato pequeno do objeto, para a lista e para o aviso.
func _fotinho(id: String) -> Texture2D:
	if not _fotinhos.has(id):
		var v := _estudio()
		v.size = Vector2i(224, 160)
		(v.get_node("camera") as Camera3D).position.z = 2.35
		v.get_node("eixo").add_child(modelo(id))
		v.get_node("eixo").basis = _giro_inicial(id)
		add_child(v)
		_fotinhos[id] = v
	return _fotinhos[id].get_texture()


# ---------------------------------------------------------------- girar

func girar(d: Vector2) -> void:
	if _eixo == null or escolhido == "":
		return
	_eixo.basis = (Basis(Vector3.UP, d.x) * Basis(Vector3.RIGHT, d.y) * _eixo.basis).orthonormalized()
	_mexeu = true


func aproximar(k: float) -> void:
	_longe = clampf(_longe / k, PERTO, LONGE)


func _olhar_detalhe(delta: float) -> void:
	var d: Dictionary = dado(escolhido).get("detalhe", {})
	if d.is_empty() or viu(escolhido) or not _mexeu:
		return
	var de_frente := (_eixo.basis * _v(d["lado"])).z > 0.8
	_na_cara = _na_cara + delta if de_frente else 0.0
	if _na_cara < 0.35:
		return
	Estado.dar("viu-" + escolhido)
	var nova: bool = d.has("pista") and Estado.dar(d["pista"])
	mundo.sons.toca("ideia" if nova else "ligar_ok")
	_achado.text = d["texto"]
	_achado.modulate.a = 0.0
	_achado.create_tween().tween_property(_achado, "modulate:a", 1.0, 0.5)
	achou_detalhe.emit(escolhido)


func _process(delta: float) -> void:
	_t += delta
	_espera -= delta
	if _espera <= 0.0:
		_espera = 0.15
		conferir()
	var mostra: bool = mundo.jogando and mundo.jogador.livre and not _aberto and not mundo.cenas.ocupada() and not (mundo.celular and mundo.celular.aberto())
	if _botao.visible != mostra:
		_botao.visible = mostra
	_botao.modulate.a = 0.4 if mundo.ui.falando() else 1.0      # com texto na tela, o toque é da frase
	_passar_aviso(delta)
	if not _aberto or _vista == null or escolhido == "" or _eixo == null:
		return
	if not _mexeu:                           # balança de leve, sem mostrar as costas
		_eixo.basis = Basis(Vector3.UP, sin(_t * 0.9) * 0.16) * _giro_inicial(escolhido)
	elif _dedos.is_empty() and _giro_vel.length() > 0.02:
		girar(_giro_vel * delta)
		_giro_vel = _giro_vel.lerp(Vector2.ZERO, 1.0 - exp(-5.0 * delta))
	_camera.position.z = lerpf(_camera.position.z, _longe, 1.0 - exp(-14.0 * delta))
	_olhar_detalhe(delta)


# ---------------------------------------------------------------- dedos e teclas

func _notification(o: int) -> void:
	if o == NOTIFICATION_WM_GO_BACK_REQUEST or o == NOTIFICATION_APPLICATION_PAUSED:
		fechar.call_deferred()


func _input(ev: InputEvent) -> void:
	if get_tree().paused:
		return
	var meu := false
	if ev is InputEventMouse and ev.device == InputEvent.DEVICE_ID_EMULATION:
		meu = _aberto or not _dedos.is_empty()      # o clique falso de cada toque
	elif ev is InputEventKey:
		meu = _tecla(ev)
	elif ev is InputEventScreenTouch:
		meu = _toque(ev.index, ev.position, ev.pressed, ev.canceled)
	elif ev is InputEventScreenDrag:
		meu = _arrasto(ev.index, ev.position)
	elif ev is InputEventMouseMotion:
		meu = _arrasto(RATO, ev.position)
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			meu = _toque(RATO, ev.position, ev.pressed, ev.canceled)
		else:
			meu = _aberto
			if _aberto and ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
				var sobe: bool = ev.button_index == MOUSE_BUTTON_WHEEL_UP
				if _no_palco(ev.position):
					aproximar(1.12 if sobe else 1.0 / 1.12)
				else:
					_rolar(60.0 if sobe else -60.0)
	elif ev is InputEventGesture:
		meu = _aberto
	if meu:
		get_viewport().set_input_as_handled()


func _tecla(ev: InputEventKey) -> bool:
	if not ev.pressed or get_viewport().gui_get_focus_owner() is LineEdit:
		return false                         # soltar uma tecla nunca se esconde do jogo
	var k := Cenas.tecla_de(ev)
	if not _aberto:
		if k == KEY_I and not ev.echo and pode_abrir():
			abrir()
			return true
		return false
	if ev.echo:
		return true
	if k in [KEY_I, KEY_ESCAPE, KEY_TAB]:
		fechar()
	elif k in [KEY_LEFT, KEY_RIGHT, KEY_A, KEY_D] and not _celulas.is_empty():
		var l := _celulas.map(func(c): return c["id"])
		_escolher(l[posmod(l.find(escolhido) + (1 if k in [KEY_RIGHT, KEY_D] else -1), l.size())])
	return true


func _no_palco(p: Vector2) -> bool:
	return _palco.has_point(p - _painel.position)


func _toque(i: int, p: Vector2, desce: bool, cancelado := false) -> bool:
	if desce:
		if not _aberto:
			if i == RATO and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
				return false
			if not _botao.is_visible_in_tree() or not _botao.get_rect().grow(8).has_point(p) or not pode_abrir():
				return false
			_onde = "botao"
			_dedos = {i: p}
			_inicio = p
			_andou = false
			return true
		_dedos[i] = p
		if _dedos.size() > 1:
			_andou = true                    # dois dedos nunca são um toque
			return true
		_inicio = p
		_andou = false
		_giro_vel = Vector2.ZERO
		_onde = _lugar_de(p)
		return true
	if not _dedos.has(i):
		return _aberto
	_dedos.erase(i)
	if _dedos.is_empty() and not _andou and not cancelado:
		match _onde:
			"botao":
				if _botao.get_rect().grow(16).has_point(p):
					abrir()
			"fechar", "fora": fechar()
			"lista":
				if _alvo != "":
					_escolher(_alvo)
	return true


func _lugar_de(p: Vector2) -> String:
	var q := p - _painel.position
	_alvo = ""
	if not Rect2(Vector2.ZERO, _painel.size).grow(8).has_point(q):
		return "fora"
	if _fechar_r.grow(8).has_point(q):
		return "fechar"
	if _palco.has_point(q):
		return "palco"
	for c: Dictionary in _celulas:
		if _lista.get_global_rect().has_point(p) and c["no"].get_global_rect().has_point(p):
			_alvo = c["id"]
	return "lista" if not _celulas.is_empty() and _lista.get_global_rect().has_point(p) else "painel"


func _escolher(id: String) -> void:
	if id == escolhido:
		return
	mundo.sons.toca("examinar")
	_mostrar(id)


func _arrasto(i: int, p: Vector2) -> bool:
	if not _dedos.has(i):
		return _aberto
	var antes: Vector2 = _dedos[i]
	_dedos[i] = p
	if not _aberto:
		return true
	if p.distance_to(_inicio) > FOLGA:
		_andou = true
	if _dedos.size() == 2 and _onde == "palco":
		var outro: Vector2 = _dedos[_dedos.keys().filter(func(k): return k != i)[0]]
		aproximar(maxf(p.distance_to(outro), 20.0) / maxf(antes.distance_to(outro), 20.0))
	elif _onde == "palco":
		var d := (p - antes) * 0.0095
		girar(d)
		_giro_vel = _giro_vel.lerp(d / maxf(get_process_delta_time(), 0.008), 0.4).limit_length(9.0)
		if _dica.text != "" and p.distance_to(_inicio) > 60.0:
			Estado.dar("sabe-girar")
			_dica.text = ""
	elif _onde == "lista" and _andou:
		_rolar(p.y - antes.y)
	return true


# ---------------------------------------------------------------- aviso do que entrou

## Pequeno, na altura do botão do bolso: o canto de cima é dos avisos do celular.
func _passar_aviso(delta: float) -> void:
	if _aviso:
		_tempo_aviso -= delta
		_aviso.modulate.a = clampf(minf(_tempo_aviso / 0.3, (2.8 - _tempo_aviso) / 0.2), 0.0, 1.0)
		if _tempo_aviso <= 0.0:
			_tirar_aviso()
	elif not _avisos.is_empty() and _botao.visible and mundo.ui.foto_aberta == null:
		_por_aviso(_avisos.pop_front())


func _por_aviso(id: String) -> void:
	var nome: String = dado(id)["nome"]
	var larg := Base.FORTE_F.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x + 6
	_tempo_aviso = 2.8
	_aviso = Base.placa(Vector2(larg + 98, 60), Base.caixa(Color(0.05, 0.06, 0.08, 0.8), 22, 1, Color(AMBAR, 0.35)))
	_aviso.modulate.a = 0.0
	var f := TextureRect.new()
	f.texture = _fotinho(id)
	f.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	f.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.position = Vector2(8, 4)
	f.size = Vector2(72, 52)
	_aviso.add_child(f)
	var t := Base.linha(nome, larg, 22, CLARO, Base.FORTE_F)
	t.position = Vector2(84, (60 - t.size.y) / 2)
	_aviso.add_child(t)
	_raiz.add_child(_aviso)
	_aviso.position = Vector2(_botao.position.x - 6 - _aviso.size.x, _botao.position.y + 8)


func _tirar_aviso() -> void:
	if _aviso:
		_aviso.queue_free()
		_aviso = null
	if not _painel.visible and _avisos.is_empty():
		_esvaziar.call_deferred()


# ---------------------------------------------------------------- desenho

func _desenhar_botao(ci: Control) -> void:
	var c := ci.size / 2
	ci.draw_circle(c, 27, Color(0.04, 0.06, 0.08, 0.5), true, -1.0, true)
	ci.draw_circle(c, 27, Color(1, 1, 1, 0.16), false, 1.5, true)
	_icone(ci, "mochila", c, 18, Color(Base.TEXTO, 0.85))
	if not _novos.is_empty():
		var p := c + Vector2(19, -19)
		Base.luz(ci, p, Vector2(20, 20), Color(Base.AMBAR, 0.55))
		ci.draw_circle(p, 7, Base.AMBAR, true, -1.0, true)


static func _icone(ci: CanvasItem, nome: String, c: Vector2, r: float, cor: Color) -> void:
	var e := maxf(2.2, r * 0.13)
	var p := func(x: float, y: float) -> Vector2: return c + Vector2(x, y) * r
	match nome:
		"mochila":
			ci.draw_polyline([p.call(-0.66, 0.82), p.call(-0.72, 0.1), p.call(-0.6, -0.34), p.call(-0.3, -0.56), p.call(0.3, -0.56), p.call(0.6, -0.34), p.call(0.72, 0.1), p.call(0.66, 0.82), p.call(-0.66, 0.82)], cor, e, true)
			ci.draw_arc(p.call(0, -0.58), r * 0.26, PI, TAU, 14, cor, e, true)
			ci.draw_polyline([p.call(-0.4, 0.82), p.call(-0.4, 0.22), p.call(0.4, 0.22), p.call(0.4, 0.82)], cor, e * 0.8, true)
			ci.draw_line(p.call(-0.14, 0.4), p.call(0.14, 0.4), cor, e * 0.8, true)
		"faisca":
			Base.poligono(ci, PackedVector2Array([p.call(0.2, -1.0), p.call(-0.55, 0.16), p.call(-0.06, 0.16), p.call(-0.22, 1.0), p.call(0.55, -0.22), p.call(0.05, -0.22)]), cor)
		"sintonia":
			ci.draw_circle(c, r * 0.18, cor, true, -1.0, true)
			for k: float in [0.5, 0.92]:
				ci.draw_arc(c, r * k, -PI / 4, PI / 4, 12, cor, e, true)
				ci.draw_arc(c, r * k, PI * 0.75, PI * 1.25, 12, cor, e, true)
		"eco":
			for k: float in [0.28, 0.6, 0.94]:
				ci.draw_arc(c, r * k, 0, TAU, 28, Color(cor, cor.a * (1.15 - k * 0.7)), e * 0.8, true)
		_:
			Base.icone(ci, nome, c, r, cor)


func _desenhar_painel(ci: Control) -> void:
	var s := ci.size
	ci.draw_style_box(Base.caixa(Color(0.055, 0.062, 0.078, 0.95), 26, 2, Color(AMBAR, 0.38)), Rect2(Vector2.ZERO, s))
	if _celulas.is_empty():
		_costura(ci, Rect2(Vector2(10, 10), s - Vector2(20, 20)))
		return
	var r := Rect2(_palco.position, Vector2(_palco.size.x, s.y - 40))
	ci.draw_style_box(Base.caixa(Color(0.10, 0.092, 0.088, 0.75), 18), r)
	Base.luz(ci, _palco.get_center() + Vector2(0, 16), Vector2(_palco.size.x * 0.46, _palco.size.y * 0.56), Color(AMBAR, 0.15))
	_costura(ci, r.grow(-8))
	if _rola_max > 0.0:                      # tem mais para baixo
		var a := _lista.position + Vector2(_lista.size.x + 5, 0)
		var h := _lista.size.y
		var t := h * h / (h + _rola_max)
		ci.draw_line(a + Vector2(0, (h - t) * _rolou / _rola_max), a + Vector2(0, (h - t) * _rolou / _rola_max + t), Color(AMBAR, 0.5), 3.0, true)


## Pesponto de bolso.
static func _costura(ci: Control, r: Rect2) -> void:
	var cor := Color(AMBAR, 0.22)
	var q := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		var d: Vector2 = (q[(i + 1) % 4] - q[i]).normalized()
		ci.draw_dashed_line(q[i] + d * 14.0, q[(i + 1) % 4] - d * 14.0, cor, 1.5, 9.0, true, true)


func _desenhar_celula(ci: Control, id: String) -> void:
	var sim := id == escolhido
	ci.draw_style_box(Base.caixa(Color(AMBAR, 0.14) if sim else Color(1, 1, 1, 0.045), 16, 2, Color(AMBAR, 0.85) if sim else Color(1, 1, 1, 0.07)), Rect2(Vector2.ZERO, ci.size))
	if _novos.has(id):
		ci.draw_circle(Vector2(ci.size.x - 16, 16), 6, AMBAR, true, -1.0, true)


## O bolso do avesso, com um fio solto.
static func _desenhar_bolso_vazio(ci: Control) -> void:
	var cor := Color(CLARO, 0.5)
	var p := PackedVector2Array([Vector2(50, 30), Vector2(56, 128), Vector2(78, 166), Vector2(130, 184), Vector2(182, 166), Vector2(204, 128), Vector2(210, 30)])
	ci.draw_colored_polygon(p, Color(1, 1, 1, 0.04))
	ci.draw_polyline(p, cor, 3.0, true)
	ci.draw_line(Vector2(38, 30), Vector2(222, 30), Color(AMBAR, 0.8), 4.0, true)
	for i in p.size() - 1:
		var c := Vector2(130, 90)
		ci.draw_dashed_line(p[i].move_toward(c, 11), p[i + 1].move_toward(c, 11), Color(AMBAR, 0.35), 1.5, 7.0, true, true)
	ci.draw_polyline(Base.curva(Vector2(150, 180), Vector2(186, 206), 10.0), Color(FRIO, 0.8), 2.0, true)
	ci.draw_circle(Vector2(112, 206), 2.5, Color(CLARO, 0.6), true, -1.0, true)
