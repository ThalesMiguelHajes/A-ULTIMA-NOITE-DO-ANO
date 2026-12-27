extends RefCounted
## Cores, fontes e desenhos pequenos que todas as telas do celular dividem.

const FUNDO := Color("#0d141a")
const PLACA := Color("#18232c")
const PLACA_CLARA := Color("#22313c")
const TEXTO := Color("#e2e8e6")
const FRACO := Color("#93a5ac")
const AMBAR := Color("#e6b066")
const FRIO := Color("#8fc6c4")
const MEU := Color("#2b555c")
const PAPEL := Color("#d8cdb4")
const TINTA := Color("#2b3038")
const LINHA := Color("#a94a3c")

const MINIMO := 72.0                         # menor área de toque, na base 1280x720

const TEXTO_F: Font = preload("fontes/Barlow-Medium.ttf")
const FORTE_F: Font = preload("fontes/Barlow-SemiBold.ttf")
const MAO_F: Font = preload("fontes/PatrickHand-Regular.ttf")

static var _grao: Texture2D
static var _brilho: Texture2D


static func rotulo(texto: String, tam := 22, cor := TEXTO, fonte: Font = TEXTO_F) -> Label:
	var l := Label.new()
	l.text = texto
	l.add_theme_font_override("font", fonte)
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_constant_override("line_spacing", 0)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## Uma linha só; o que passa da largura vira reticências.
static func linha(texto: String, larg: float, tam := 22, cor := TEXTO, fonte: Font = TEXTO_F) -> Label:
	var l := rotulo(texto, tam, cor, fonte)
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.size = Vector2(larg, fonte.get_height(tam))
	return l


## Texto quebrado na largura dada, já com a altura certa.
static func paragrafo(texto: String, larg: float, tam := 22, cor := TEXTO, fonte: Font = TEXTO_F) -> Label:
	var l := rotulo(texto, tam, cor, fonte)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = larg
	l.size = Vector2(larg, altura(texto, larg, tam, fonte))
	return l


static func altura(texto: String, larg: float, tam := 22, fonte: Font = TEXTO_F) -> float:
	return fonte.get_multiline_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, larg, tam).y


static func caixa(cor: Color, raio := 16.0, borda := 0, cor_borda := Color.TRANSPARENT) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.set_corner_radius_all(int(raio))
	s.corner_detail = 10
	s.set_border_width_all(borda)
	s.border_color = cor_borda
	return s


static func placa(tam: Vector2, estilo: StyleBox) -> Panel:
	var p := Panel.new()
	p.size = tam
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override("panel", estilo)
	return p


## Marca um controle como tocável. O toque é resolvido por Celular, não pela GUI,
## para funcionar igual com ou sem emulate_mouse_from_touch.
static func tocavel(c: Control, nome: String, acao: Callable) -> Control:
	c.name = nome
	c.set_meta("toque", acao)
	return c


## Controle que só desenha.
static func desenho(tam: Vector2, funcao: Callable) -> Control:
	var c := Control.new()
	c.size = tam
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(funcao.bind(c))
	return c


static func grao() -> Texture2D:
	if _grao == null:
		var n := FastNoiseLite.new()
		n.noise_type = FastNoiseLite.TYPE_VALUE
		n.frequency = 0.35
		n.fractal_octaves = 3
		_grao = ImageTexture.create_from_image(n.get_seamless_image(256, 256))
	return _grao


## Mancha redonda e macia, branca no meio e transparente na borda.
static func brilho() -> Texture2D:
	if _brilho == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.35, 0.7, 1.0])
		g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.5), Color(1, 1, 1, 0.12), Color(1, 1, 1, 0)])
		var t := GradientTexture2D.new()
		t.gradient = g
		t.fill = GradientTexture2D.FILL_RADIAL
		t.fill_from = Vector2(0.5, 0.5)
		t.fill_to = Vector2(1.0, 0.5)
		t.width = 128
		t.height = 128
		_brilho = t
	return _brilho


static func luz(ci: CanvasItem, centro: Vector2, raio: Vector2, cor: Color) -> void:
	ci.draw_texture_rect(brilho(), Rect2(centro - raio, raio * 2.0), false, cor)


static func poligono(ci: CanvasItem, p: PackedVector2Array, cor: Color) -> void:
	ci.draw_colored_polygon(p, cor)
	var b := p.duplicate()
	b.append(p[0])
	ci.draw_polyline(b, cor, 1.0, true)


static func escrever(ci: CanvasItem, fonte: Font, pos: Vector2, texto: String, tam: int, cor: Color, meio := false) -> void:
	if meio:
		pos.x -= fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x / 2.0
	ci.draw_string(fonte, pos, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)


static func cor_de(id: String) -> Color:
	var cores := [Color("#5b7f86"), Color("#8a6a4f"), Color("#6d6a8c"), Color("#5f7d62"), Color("#8b5f63")]
	return cores[absi(id.hash()) % cores.size()]


static func avatar(ci: CanvasItem, c: Vector2, r: float, id: String, nome: String) -> void:
	if id == "pousada":
		ci.draw_circle(c, r, Color("#2c4038"), true, -1.0, true)
		cedro(ci, c + Vector2(0, r * 0.62), r * 1.3, Color("#a9c2a8"))
		return
	var cor := cor_de(id)
	ci.draw_circle(c, r, cor.darkened(0.35), true, -1.0, true)
	var tam := int(r * 1.05)
	escrever(ci, FORTE_F, c + Vector2(0, tam * 0.36), nome.left(1), tam, cor.lightened(0.6), true)


static func cedro(ci: CanvasItem, pe: Vector2, alt: float, cor: Color) -> void:
	ci.draw_rect(Rect2(pe - Vector2(alt * 0.04, alt * 0.2), Vector2(alt * 0.08, alt * 0.2)), cor)
	for i in 3:
		var y := pe.y - alt * (0.14 + i * 0.25)
		var l := alt * (0.34 - i * 0.08)
		poligono(ci, PackedVector2Array([Vector2(pe.x - l, y), Vector2(pe.x + l, y), Vector2(pe.x, y - alt * 0.36)]), cor)


## Ícones de traço, num quadrado de lado 2r em volta de c.
static func icone(ci: CanvasItem, nome: String, c: Vector2, r: float, cor: Color) -> void:
	var e := maxf(2.5, r * 0.13)
	var p := func(x: float, y: float) -> Vector2: return c + Vector2(x, y) * r
	match nome:
		"mensagens":
			var s := caixa(Color.TRANSPARENT, r * 0.34, int(e), cor)
			s.draw_center = false
			ci.draw_style_box(s, Rect2(c - Vector2(0.86, 0.74) * r, Vector2(1.72, 1.22) * r))
			ci.draw_polyline([p.call(-0.42, 0.42), p.call(-0.5, 0.88), p.call(0.02, 0.42)], cor, e, true)
			ci.draw_line(p.call(-0.42, -0.3), p.call(0.42, -0.3), cor, e, true)
			ci.draw_line(p.call(-0.42, 0.06), p.call(0.12, 0.06), cor, e, true)
		"pistas":
			ci.draw_polyline([p.call(-0.7, -0.5), p.call(0.36, -0.72), p.call(0.62, 0.56), p.call(-0.44, 0.78), p.call(-0.7, -0.5)], cor, e, true)
			ci.draw_polyline([p.call(-0.46, -0.3), p.call(0.2, -0.44), p.call(0.35, 0.24), p.call(-0.31, 0.38), p.call(-0.46, -0.3)], cor, e * 0.7, true)
			ci.draw_circle(p.call(-0.16, -0.68), r * 0.17, LINHA.lightened(0.25), true, -1.0, true)
		"mapa":
			ci.draw_polyline([p.call(-0.8, -0.5), p.call(-0.27, -0.72), p.call(0.27, -0.5), p.call(0.8, -0.72), p.call(0.8, 0.52), p.call(0.27, 0.74), p.call(-0.27, 0.52), p.call(-0.8, 0.74), p.call(-0.8, -0.5)], cor, e, true)
			ci.draw_line(p.call(-0.27, -0.7), p.call(-0.27, 0.5), cor, e * 0.7, true)
			ci.draw_line(p.call(0.27, -0.48), p.call(0.27, 0.72), cor, e * 0.7, true)
		"lanterna":
			ci.draw_polyline([p.call(-0.42, -0.8), p.call(0.42, -0.8), p.call(0.42, -0.48), p.call(0.22, -0.16), p.call(0.22, 0.8), p.call(-0.22, 0.8), p.call(-0.22, -0.16), p.call(-0.42, -0.48), p.call(-0.42, -0.8)], cor, e, true)
			ci.draw_line(p.call(-0.42, -0.5), p.call(0.42, -0.5), cor, e * 0.8, true)
			ci.draw_line(p.call(0, 0.08), p.call(0, 0.34), cor, e, true)
		"voltar":
			ci.draw_polyline([p.call(0.28, -0.6), p.call(-0.34, 0), p.call(0.28, 0.6)], cor, e * 1.3, true)
		"fechar":
			ci.draw_line(p.call(-0.5, -0.5), p.call(0.5, 0.5), cor, e * 1.2, true)
			ci.draw_line(p.call(0.5, -0.5), p.call(-0.5, 0.5), cor, e * 1.2, true)
		"fio":
			ci.draw_polyline(curva(p.call(-0.75, -0.35), p.call(0.75, -0.35), r * 0.7), cor, e, true)
			ci.draw_circle(p.call(-0.75, -0.35), r * 0.2, cor, true, -1.0, true)
			ci.draw_circle(p.call(0.75, -0.35), r * 0.2, cor, true, -1.0, true)
		"celular":
			var s := caixa(Color.TRANSPARENT, r * 0.28, int(e), cor)
			s.draw_center = false
			ci.draw_style_box(s, Rect2(c - Vector2(0.52, 0.86) * r, Vector2(1.04, 1.72) * r))
			ci.draw_line(p.call(-0.14, 0.56), p.call(0.14, 0.56), cor, e * 0.8, true)


## Fio pendurado entre dois pontos.
static func curva(a: Vector2, b: Vector2, folga: float) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in 19:
		var t := i / 18.0
		p.append(a.lerp(b, t) + Vector2(0, folga * 4.0 * t * (1.0 - t)))
	return p


static func fio(ci: CanvasItem, a: Vector2, b: Vector2, folga: float, cor := LINHA) -> void:
	var p := curva(a, b, folga)
	var s := PackedVector2Array()
	for q in p:
		s.append(q + Vector2(3, 6))
	ci.draw_polyline(s, Color(0, 0, 0, 0.35 * cor.a), 4.0, true)
	ci.draw_polyline(p, cor, 3.0, true)


static func alfinete(ci: CanvasItem, c: Vector2, cor := LINHA) -> void:
	ci.draw_circle(c + Vector2(3, 5), 8.0, Color(0, 0, 0, 0.35), true, -1.0, true)
	ci.draw_circle(c, 8.5, cor.darkened(0.25), true, -1.0, true)
	ci.draw_circle(c - Vector2(1, 1), 6.5, cor, true, -1.0, true)
	ci.draw_circle(c - Vector2(2.5, 3), 2.2, cor.lightened(0.55), true, -1.0, true)
