extends Control
## O desenho de uma pista: foto, bilhete ou conclusão. Quem aparece na mesa é
## carta.gd, que guarda este desenho pronto numa textura.
## Pista sem desenho próprio vira bilhete com o texto dela; não precisa mexer aqui
## para acrescentar pistas em mundo.json.

const Base := preload("base.gd")
const TAMANHO := Vector2(196, 232)

## Pistas com desenho próprio. "foto" tem margem branca e legenda; o resto é papel.
const FOTOS := ["p-relogio", "p-computador", "p-faisca", "p-sineta", "p-chaves", "p-etiqueta",
	"p-caneca", "p-pneus", "p-pinha", "p-taca"]
const PAPEIS := ["p-seis", "p-livro", "p-frequencias"]

var id := ""
var k := 1.0                                 # tamanho; redesenha o texto nítido
var info := {}
var _im: Control                             # a imagem da foto, com corte
var _e := 1.0                                # escala: a foto é desenhada em 100 x 80


func _init(pista: String, escala := 1.0) -> void:
	id = pista
	k = escala
	info = Estado.dados["pistas"][id]
	size = TAMANHO * k
	pivot_offset = size / 2.0
	mouse_filter = MOUSE_FILTER_IGNORE
	if id in FOTOS and not conclusao():
		_e = 1.72 * k
		_im = Base.desenho(Vector2(100, 80) * _e, func(_ci): _imagem())
		_im.position = Vector2(12, 14) * k
		_im.clip_contents = true
		add_child(_im)


func conclusao() -> bool:
	return info.get("conclusao", false)


## O cartão já traz o texto inteiro escrito nele.
func so_texto() -> bool:
	return conclusao() or not (id in FOTOS or id in PAPEIS)


## O título já está escrito no cartão.
func tem_titulo() -> bool:
	return conclusao() or id in FOTOS or id == "p-seis"


func _draw() -> void:
	if conclusao():
		_conclusao()
	elif id in FOTOS:
		_foto()
	else:
		_papel()


func _corpo(cor: Color, raio := 3.0) -> void:
	var s := Base.caixa(cor, raio * k)
	s.shadow_color = Color(0, 0, 0, 0.42)
	s.shadow_size = int(9 * k)
	s.shadow_offset = Vector2(3, 7) * k
	draw_style_box(s, Rect2(Vector2.ZERO, size))
	draw_texture_rect(Base.grao(), Rect2(Vector2(2, 2), size - Vector2(4, 4)), true, Color(0.35, 0.27, 0.16, 0.10))


func _texto(t: String, caixa: Rect2, tam: int, cor: Color, meio := true) -> void:
	var f := Base.MAO_F
	var h := f.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, caixa.size.x, tam).y
	var y := caixa.position.y + maxf(0.0, (caixa.size.y - h) / 2.0) + f.get_ascent(tam)
	var max_l := maxi(1, int(caixa.size.y / f.get_height(tam)))
	draw_multiline_string(f, Vector2(caixa.position.x, y), t,
		HORIZONTAL_ALIGNMENT_CENTER if meio else HORIZONTAL_ALIGNMENT_LEFT, caixa.size.x, tam, max_l, cor)


# ---------------------------------------------------------------- papéis

func _conclusao() -> void:
	var s := Base.caixa(Color("#12191f"), 4 * k, int(maxf(1, 1.5 * k)), Color(Base.AMBAR, 0.55))
	s.shadow_color = Color(0, 0, 0, 0.45)
	s.shadow_size = int(10 * k)
	s.shadow_offset = Vector2(3, 7) * k
	draw_style_box(s, Rect2(Vector2.ZERO, size))
	Base.luz(self, Vector2(size.x / 2, size.y * 0.42), size * 0.62, Color(Base.AMBAR, 0.13))
	_texto(info["titulo"], Rect2(Vector2(14, 24) * k, size - Vector2(28, 40) * k), int(30 * k), Color("#f0d9ae"))


func _papel() -> void:
	var receita := id == "p-seis"
	_corpo(Color("#dcd8cc") if receita else Base.PAPEL, 2)
	if receita:
		_reserva()
	elif id == "p-frequencias":
		_rasgo()
		_frequencias()
	elif id == "p-livro":
		_livro()
	else:                                    # folha de caderno
		for i in 7:
			var y := (52 + i * 26.0) * k
			draw_line(Vector2(8 * k, y), Vector2(size.x - 8 * k, y), Color(0.3, 0.42, 0.55, 0.28), 1.0)
		draw_line(Vector2(24, 0) * k, Vector2(24 * k, size.y), Color(0.65, 0.25, 0.2, 0.35), 1.0)
		var t: String = info["texto"]
		if t.length() > 95:
			t = info["titulo"]
		_texto(t, Rect2(Vector2(32, 26) * k, size - Vector2(42, 34) * k), int(22 * k), Base.TINTA, false)


func _rasgo() -> void:
	# borda de baixo rasgada: recorta com a cor da sombra
	var r := RandomNumberGenerator.new()
	r.seed = id.hash()
	var p := PackedVector2Array([Vector2(-1, size.y + 2)])
	var x := 0.0
	while x < size.x:
		p.append(Vector2(x, size.y - r.randf_range(4, 15) * k))
		x += r.randf_range(7, 16) * k
	p.append(Vector2(size.x + 1, size.y - 8 * k))
	p.append(Vector2(size.x + 1, size.y + 2))
	Base.poligono(self, p, Color("#191e20"))


func _reserva() -> void:
	var c := Base.TINTA
	Base.cedro(self, Vector2(98, 52) * k, 32 * k, Color("#4a5d50"))
	_texto("Reserva", Rect2(Vector2(10, 56) * k, Vector2(176, 30) * k), int(24 * k), c)
	for i in 6:                              # seis lugares, um só contorno
		var p := Vector2(28 + i * 28, 118) * k
		if i < 5:
			draw_circle(p, 7 * k, c, true, -1.0, true)
			draw_style_box(Base.caixa(c, 7 * k), Rect2(p + Vector2(-9, 10) * k, Vector2(18, 30) * k))
		else:
			for j in 7:
				draw_arc(p, 7 * k, j * TAU / 7, j * TAU / 7 + 0.5, 5, Base.LINHA, 2 * k, true)
			for j in 4:
				for l in [-9.0, 9.0]:
					draw_line(p + Vector2(l, 11 + j * 8) * k, p + Vector2(l, 15 + j * 8) * k, Base.LINHA, 2 * k, true)
	draw_dashed_line(Vector2(12, 172) * k, Vector2(184, 172) * k, Color(c, 0.4), 1.5 * k, 5 * k)
	_texto(info["titulo"], Rect2(Vector2(10, 180) * k, Vector2(176, 40) * k), int(26 * k), c)


func _livro() -> void:
	draw_rect(Rect2(0, 0, 13 * k, size.y), Color(0.25, 0.16, 0.1, 0.22))
	for i in 7:
		var y := (46 + i * 28.0) * k
		draw_line(Vector2(18 * k, y + 5 * k), Vector2(size.x - 10 * k, y + 5 * k), Color(0.3, 0.3, 0.4, 0.25), 1.0)
		Base.escrever(self, Base.MAO_F, Vector2(26, 0) * k + Vector2(0, y), "19 de dezembro", int(24 * k), Color(Base.TINTA, 0.95 - i * 0.06))


func _frequencias() -> void:
	draw_set_transform(Vector2.ZERO, -0.06)
	Base.escrever(self, Base.MAO_F, Vector2(28, 98) * k, "96.45", int(50 * k), Color("#4a4d52"))
	Base.escrever(self, Base.MAO_F, Vector2(28, 160) * k, "101.37", int(50 * k), Color("#4a4d52"))
	draw_polyline([Vector2(28, 174) * k, Vector2(90, 170) * k, Vector2(158, 173) * k], Color("#4a4d52", 0.7), 2.5 * k, true)
	draw_set_transform(Vector2.ZERO)


# ---------------------------------------------------------------- fotos

func _foto() -> void:
	_corpo(Color("#e4dfd2"))
	_texto(info["titulo"], Rect2(Vector2(8, 155) * k, Vector2(180, 73) * k), int(25 * k), Base.TINTA)


func _imagem() -> void:
	var q := Rect2(Vector2.ZERO, _im.size)
	_quatro(0, 80, Color("#22303a"), Color("#1b2730"), Color("#0f161b"), Color("#141d23"))
	match id:
		"p-relogio": _d_relogio()
		"p-computador": _d_computador()
		"p-faisca": _d_luminaria()
		"p-sineta": _d_sineta()
		"p-chaves": _d_chaves()
		"p-etiqueta": _d_mapa()
		"p-caneca": _d_caneca()
		"p-pneus": _d_pneus()
		"p-pinha": _d_pinhas()
		"p-taca": _d_taca()
	# clarão do flash, grão e cantos escuros
	Base.luz(_im, _p(44, 34), Vector2(44, 33) * _e, Color(1, 0.95, 0.85, 0.10))
	_im.draw_texture_rect(Base.grao(), q, true, Color(0.8, 0.9, 1.0, 0.07))
	var esc := Color(0, 0, 0, 0.42)
	var nada := Color(0, 0, 0, 0)
	_quatro(0, 24, esc, esc, nada, nada)
	_quatro(56, 80, nada, nada, esc, esc)
	_im.draw_rect(q, Color(0, 0, 0, 0.4), false, 2.0)


## Faixa de y0 a y1 com uma cor em cada canto (cima esq., cima dir., baixo dir., baixo esq.).
func _quatro(y0: float, y1: float, a: Color, b: Color, c: Color, d: Color) -> void:
	_im.draw_polygon([_p(0, y0), _p(100, y0), _p(100, y1), _p(0, y1)], [a, b, c, d])


func _p(x: float, y: float) -> Vector2:
	return Vector2(x, y) * _e


func _r(x: float, y: float, w: float, h: float, cor: Color, raio := 0.0) -> void:
	_im.draw_style_box(Base.caixa(cor, raio * _e), Rect2(_p(x, y), Vector2(w, h) * _e))


func _pol(pontos: Array, cor: Color) -> void:
	var v := PackedVector2Array()
	for q in pontos:
		v.append(_p(q[0], q[1]))
	Base.poligono(_im, v, cor)


func _l(pontos: Array, cor: Color, larg: float) -> void:
	var v := PackedVector2Array()
	for q in pontos:
		v.append(_p(q[0], q[1]))
	_im.draw_polyline(v, cor, larg * _e, true)


func _c(x: float, y: float, r: float, cor: Color) -> void:
	_im.draw_circle(_p(x, y), r * _e, cor, true, -1.0, true)


func _elipse(x: float, y: float, rx: float, ry: float, cor: Color) -> void:
	var v := PackedVector2Array()
	for i in 28:
		v.append(_p(x + cos(i * TAU / 28) * rx, y + sin(i * TAU / 28) * ry))
	Base.poligono(_im, v, cor)


func _escreve(f: Font, x: float, y: float, t: String, tam: float, cor: Color) -> void:
	Base.escrever(_im, f, _p(x, y), t, int(tam * _e), cor, true)


func _parede(cor := Color("#3a3a34")) -> void:
	_quatro(0, 80, cor.darkened(0.2), cor, cor.darkened(0.45), cor.darkened(0.55))


func _mesa(y: float, cor := Color("#4c3423")) -> void:
	_quatro(y, 80, cor.lightened(0.08), cor, cor.darkened(0.5), cor.darkened(0.4))
	for i in 3:
		_l([[0, y + 5 + i * 6], [100, y + 4 + i * 6.5]], Color(0, 0, 0, 0.18), 0.4)


func _d_relogio() -> void:
	_parede()
	_r(33, 3, 36, 82, Color(0, 0, 0, 0.35), 3)
	_r(31, 1, 36, 84, Color("#4a2e1c"), 3)
	_r(33.5, 3.5, 31, 38, Color("#5f3d25"), 2)
	_c(49, 23, 14.5, Color("#a07c3e"))
	_c(49, 23, 13, Color("#e6dcc2"))
	for i in 12:
		var a := i * TAU / 12
		_l([[49 + sin(a) * 10.4, 23 - cos(a) * 10.4], [49 + sin(a) * 12, 23 - cos(a) * 12]], Color("#3a2c20"), 0.8)
	var h := deg_to_rad(166.5)               # 17h33
	var m := deg_to_rad(198.0)
	_l([[49, 23], [49 + sin(h) * 6.4, 23 - cos(h) * 6.4]], Color("#1d1713"), 1.6)
	_l([[49, 23], [49 + sin(m) * 10, 23 - cos(m) * 10]], Color("#1d1713"), 1.0)
	_c(49, 23, 1.2, Color("#1d1713"))
	_r(37, 45, 24, 40, Color("#1c120c"), 1.5)
	_l([[49, 45], [54, 68]], Color("#c9a35a"), 0.9)
	_c(54.5, 70, 5, Color("#b98f45"))
	_c(53, 68.5, 1.8, Color("#ecd08c"))


func _d_computador() -> void:
	_parede(Color("#30353a"))
	_mesa(62)
	_r(22, 8, 54, 44, Color("#b5ac97"), 3)
	_r(26, 12, 46, 34, Color("#0c1a1c"), 2)
	Base.luz(_im, _p(49, 29), Vector2(38, 30) * _e, Color(0.35, 0.85, 0.75, 0.28))
	_escreve(Base.FORTE_F, 49, 32, "17:40", 14, Color("#9ff0dc"))
	_escreve(Base.TEXTO_F, 49, 41, "sex 19 dez", 6, Color("#6fb8aa"))
	_r(41, 52, 16, 7, Color("#91897a"))
	_r(32, 58, 34, 5, Color("#a59c89"), 1.5)
	_pol([[18, 68], [78, 68], [84, 77], [12, 77]], Color("#a39a87"))
	for i in 3:
		_l([[18 - i * 1.8, 70.4 + i * 2.4], [78 + i * 1.8, 70.4 + i * 2.4]], Color("#5e584c"), 1.0)


func _d_luminaria() -> void:
	_parede(Color("#2c2f30"))
	_mesa(60)
	Base.luz(_im, _p(50, 40), Vector2(52, 44) * _e, Color(1.0, 0.75, 0.35, 0.5))
	_elipse(50, 65, 17, 4.4, Color("#6b5128"))
	_r(48.4, 34, 3.2, 30, Color("#a8803d"))
	_pol([[38, 12], [62, 12], [74, 36], [26, 36]], Color("#e9bb66"))
	_pol([[44, 12], [54, 12], [60, 36], [40, 36]], Color("#fff0c0"))
	_l([[26, 36], [74, 36]], Color("#7a5a28"), 1.4)
	for s in [[[78, 16], [84, 21], [80, 24], [88, 31]], [[20, 18], [14, 22], [18, 26], [10, 32]], [[70, 6], [73, 9], [71, 11], [76, 15]]]:
		_l(s, Color("#bff3f0", 0.35), 2.6)
		_l(s, Color("#eaffff"), 0.9)


func _d_sineta() -> void:
	_parede(Color("#33342f"))
	_mesa(46)
	_elipse(48, 63, 25, 6, Color(0, 0, 0, 0.4))
	_elipse(48, 60, 23, 5.4, Color("#5a4420"))
	var p := []
	for i in 21:
		var a := PI + i * PI / 20
		p.append([48 + cos(a) * 19, 58 + sin(a) * 24])
	_pol(p, Color("#b98d42"))
	_pol([[36, 55], [37, 46], [42, 39], [45, 38], [40, 46], [39, 56]], Color("#f1d999"))
	_r(45.5, 29, 5, 6, Color("#8f6b30"), 1.5)
	# a mão desce de cima e passa por dentro da sineta, quase só um contorno frio
	var mao := [[37, -4], [35.5, 10], [31, 17]]
	for i in 7:                              # polegar
		mao.append([27.6 + cos(3.4 - i * 0.5) * 2.7, 30 + sin(3.4 - i * 0.5) * 2.7])
	mao.append([35.6, 24])
	for d in [[38.6, 42.0], [45.0, 50.0], [51.4, 49.0], [57.6, 42.0]]:
		mao.append([d[0] - 2.8, 25])
		for i in 7:
			mao.append([d[0] - cos(i * PI / 6) * 2.5, d[1] + sin(i * PI / 6) * 2.5])
		mao.append([d[0] + 2.8, 25])
	mao.append_array([[61.5, 16], [60, 8], [59, -4]])
	_pol(mao, Color(0.72, 0.92, 0.93, 0.34))
	_l(mao, Color(0.85, 1.0, 1.0, 0.4), 0.7)


func _d_chaves() -> void:
	_parede(Color("#3d3a33"))
	_r(10, 8, 82, 62, Color(0, 0, 0, 0.35), 2)
	_r(8, 6, 82, 62, Color("#5c3d26"), 2)
	_r(11, 9, 76, 56, Color("#6d4a2f"), 1)
	for i in 6:
		var x := 24.0 + (i % 3) * 25
		var y := 17.0 + (i / 3) * 27
		_escreve(Base.FORTE_F, x, y + 1.5, "0%d" % (i + 1), 7.5, Color("#ead9b4"))
		_c(x, y + 5, 1.5, Color("#c9a45c"))
		if i < 5:
			var d := Color("#d9b364")
			_im.draw_arc(_p(x, y + 8.5), 2.6 * _e, 0, TAU, 16, d, 1.1 * _e, true)
			_l([[x, y + 11], [x, y + 19]], d, 1.3)
			_l([[x, y + 18.4], [x + 3, y + 18.4]], d, 1.2)
			_l([[x, y + 15.6], [x + 2.2, y + 15.6]], d, 1.0)
		else:                                # só a sombra clara de onde a chave ficava
			_l([[x, y + 9], [x, y + 19]], Color(1.0, 0.88, 0.7, 0.10), 5.0)


func _d_mapa() -> void:
	_pol([[0, 0], [100, 0], [100, 80], [0, 80]], Color("#8d9472"))
	for i in 5:
		var v := []
		for j in 14:
			v.append([j * 8.0 - 2, 12 + i * 15 + sin(j * 0.7 + i) * (6 - i * 0.6)])
		_l(v, Color("#6d7455"), 0.6)
	_pol([[10, 50], [22, 40], [40, 42], [50, 52], [42, 66], [24, 70], [10, 62]], Color("#6d93a0"))
	_l([[100, 20], [74, 30], [62, 48], [58, 80]], Color("#d6c9a0"), 2.2)
	_pol([[51, 26], [80, 21], [84, 41], [55, 46]], Color(0, 0, 0, 0.3))
	_pol([[50, 24], [79, 19], [83, 39], [54, 44]], Color("#ece7da"))
	_pol([[79, 19], [83, 39], [76, 36.5]], Color("#c4bda9"))
	_l([[56, 31], [72, 28.2]], Color(0.4, 0.38, 0.33, 0.4), 0.8)
	_l([[57, 36], [70, 33.8]], Color(0.4, 0.38, 0.33, 0.4), 0.8)


func _d_caneca() -> void:
	_parede(Color("#37332d"))
	_mesa(54)
	_elipse(49, 68, 24, 5, Color(0, 0, 0, 0.38))
	_im.draw_arc(_p(68, 47), 9 * _e, -1.6, 1.7, 22, Color("#c99326"), 4 * _e, true)
	_r(28, 30, 38, 39, Color("#dca935"), 4)
	_r(31, 34, 6, 30, Color(1, 1, 1, 0.16), 3)
	_elipse(47, 31, 19, 4.6, Color("#f0c55b"))
	_elipse(47, 31.4, 16.4, 3.5, Color("#2f1c10"))
	_escreve(Base.MAO_F, 48, 47, "hoje vai ser", 7, Color("#4d3410"))
	_escreve(Base.MAO_F, 48, 56, "um bom dia", 7, Color("#4d3410"))
	for i in 3:
		var v := []
		for j in 9:
			v.append([38 + i * 9 + sin(j * 0.8 + i * 1.7) * 2.4, 27 - j * 2.7])
		_l(v, Color(1, 1, 1, 0.14), 2.2)


func _d_pneus() -> void:
	_quatro(0, 80, Color("#2a3033"), Color("#30373a"), Color("#5a5a55"), Color("#4b4c49"))
	var r := RandomNumberGenerator.new()
	r.seed = 40
	for i in 170:
		var y := pow(r.randf(), 0.7) * 80
		_c(r.randf() * 100, y, 0.4 + y * 0.013, Color(0.72, 0.72, 0.68, 0.10 + r.randf() * 0.22))
	for i in 7:                              # a mesma curva, repetida
		var d := (i - 3) * 3.3
		for lado in [0.0, 1.0]:
			var v := []
			for j in 13:
				var t := j / 12.0
				v.append([47 + lado * (4 + t * 24) + d * (0.2 + t) - sin(t * 2.4) * 11, 5 + t * 80])
			_l(v, Color(0.05, 0.06, 0.07, 0.25), 2.6)


func _d_pinhas() -> void:
	_quatro(0, 80, Color("#20282a"), Color("#252e30"), Color("#3d4140"), Color("#353a39"))
	var r := RandomNumberGenerator.new()
	r.seed = 12
	for i in 26:
		var y := 6 + i * 2.1
		_pinha(r.randf_range(2, 98), y, 5.0 + y * 0.09, r.randf() * TAU, Color("#4a3524").darkened(0.35 - y * 0.004))
	_pinha(49, 54, 19, 0.35, Color("#7d5836"))


func _pinha(x: float, y: float, r: float, a: float, cor: Color) -> void:
	var eixo := Vector2.from_angle(a)
	var lado := eixo.orthogonal()
	_c(x + r * 0.12, y + r * 0.2, r * 0.9, Color(0, 0, 0, 0.28))
	for f in 6:
		var t := f / 5.0
		var larg := r * sin(0.5 + t * 2.3) * 0.85
		var n := 2 if f == 0 or f == 5 else 3
		for j in n:
			var q := Vector2(x, y) + eixo * (t - 0.5) * r * 1.7 + lado * larg * (float(j) / (n - 1) - 0.5) * 1.5
			_c(q.x, q.y, r * 0.3, cor.darkened(0.4))
			_c(q.x - r * 0.05, q.y - r * 0.07, r * 0.21, cor.lightened(0.08 * (j % 2)))


func _d_taca() -> void:
	_quatro(0, 80, Color("#33271d"), Color("#3a2c20"), Color("#5a4330"), Color("#4a3727"))
	for i in 6:
		_l([[0, 8 + i * 13], [100, 5 + i * 14]], Color(0, 0, 0, 0.35), 0.7)
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for i in 24:
		var x := r.randf_range(2, 98)
		var y := r.randf_range(6, 46)
		var t := r.randf_range(1.5, 4.5)
		_pol([[x, y], [x + t, y + t * 0.5], [x + t * 0.2, y + t]], Color(0.8, 0.93, 0.96, r.randf_range(0.2, 0.55)))
	# a taça deitada, inteira
	var v := Color(0.86, 0.95, 0.97)
	_elipse(52, 66, 34, 4, Color(0, 0, 0, 0.35))
	_pol([[18, 44], [22, 41], [48, 46], [53, 52], [48, 58], [22, 65], [18, 61]], Color(v, 0.24))
	_l([[20, 42], [48, 46], [53, 52], [48, 58], [20, 64]], Color(v, 0.85), 1.0)
	_elipse(20, 53, 3.4, 11.4, Color(v, 0.2))
	_im.draw_set_transform(_p(20, 53), 0, Vector2(0.3, 1))
	_im.draw_arc(Vector2.ZERO, 11.4 * _e, 0, TAU, 30, Color(v, 0.9), 1.1 * _e, true)
	_im.draw_set_transform(Vector2.ZERO)
	_l([[53, 52], [76, 54]], Color(v, 0.9), 1.5)
	_l([[77, 44], [79, 64]], Color(v, 0.9), 1.8)
	_l([[26, 46.5], [44, 49]], Color(1, 1, 1, 0.7), 1.4)
