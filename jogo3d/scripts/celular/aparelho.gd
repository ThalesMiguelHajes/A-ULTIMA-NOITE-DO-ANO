extends Control
## O aparelho: corpo, borda, vidro e barra de status. Cresce e gira em volta do
## próprio centro; o conteúdo da tela entra em `area`.

const Base := preload("base.gd")
const BORDA := 13.0
const RAIO := 42.0                          # até 44 os cantos retos da tela ficam cobertos

var area := Control.new()                    # onde a tela do app é colocada
var deitado := false
var bateria := 0.64
var sinal := 2
var hora := ""

var _tela := Control.new()
var _barra: Control
var _vidro: Control


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	_tela.clip_contents = true
	_tela.mouse_filter = MOUSE_FILTER_IGNORE
	area.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_tela)
	_tela.add_child(Base.desenho(Vector2.ZERO, func(ci: Control) -> void:
		ci.draw_rect(Rect2(Vector2.ZERO, _tela.size), Color("#0b1217"))))
	_tela.add_child(area)
	_barra = Base.desenho(Vector2.ZERO, _desenhar_barra)
	_tela.add_child(_barra)
	_vidro = Base.desenho(Vector2.ZERO, _desenhar_vidro)
	add_child(_vidro)
	resized.connect(_medir)


func _medir() -> void:
	pivot_offset = size / 2.0
	_tela.position = Vector2(BORDA, BORDA)
	_tela.size = size - Vector2(BORDA, BORDA) * 2.0
	area.size = _tela.size
	_barra.size = Vector2(_tela.size.x, 42)
	_vidro.size = size
	queue_redraw()
	_tela.get_child(0).queue_redraw()
	_barra.queue_redraw()
	_vidro.queue_redraw()


func tamanho_da_tela(corpo: Vector2) -> Vector2:
	return corpo - Vector2(BORDA, BORDA) * 2.0


func mostrar_barra(a: float) -> void:
	_barra.modulate.a = a


func hora_mudou(texto: String) -> void:
	if texto != hora:
		hora = texto
		_barra.queue_redraw()


func _draw() -> void:
	# a tela ilumina a noite em volta
	Base.luz(self, size / 2, size * Vector2(1.15, 0.95), Color(0.42, 0.62, 0.68, 0.17))
	var sombra := Base.caixa(Color("#07090b"), RAIO)
	sombra.shadow_color = Color(0, 0, 0, 0.5)
	sombra.shadow_size = 34
	sombra.shadow_offset = Vector2(0, 16)
	draw_style_box(sombra, Rect2(Vector2.ZERO, size))
	# botões de lado (no comprimento do aparelho)
	var b := Base.caixa(Color("#20262b"), 2)
	if deitado:
		draw_style_box(b, Rect2(size.x * 0.26, -4, 74, 7))
		draw_style_box(b, Rect2(size.x * 0.2, size.y - 3, 52, 7))
	else:
		draw_style_box(b, Rect2(size.x - 3, size.y * 0.26, 7, 74))
		draw_style_box(b, Rect2(-4, size.y * 0.2, 7, 52))
	draw_style_box(Base.caixa(Color.BLACK, RAIO - 2), Rect2(Vector2(3, 3), size - Vector2(6, 6)))


func _desenhar_vidro(ci: Control) -> void:
	# moldura por cima: arredonda os cantos do conteúdo
	var m := Base.caixa(Color.TRANSPARENT, RAIO, int(BORDA), Color("#0a0d10"))
	m.draw_center = false
	ci.draw_style_box(m, Rect2(Vector2.ZERO, size))
	var metal := Base.caixa(Color.TRANSPARENT, RAIO, 3, Color("#3b464d"))
	metal.draw_center = false
	ci.draw_style_box(metal, Rect2(Vector2.ZERO, size))
	var fio := Base.caixa(Color.TRANSPARENT, RAIO - 2, 1, Color(0.75, 0.88, 0.92, 0.28))
	fio.draw_center = false
	ci.draw_style_box(fio, Rect2(Vector2(1, 1), size - Vector2(2, 2)))
	# câmera
	var c := Vector2(BORDA + 21, size.y / 2) if deitado else Vector2(size.x / 2, BORDA + 21)
	ci.draw_circle(c, 9.0, Color("#040506"), true, -1.0, true)
	ci.draw_circle(c, 4.0, Color("#16232c"), true, -1.0, true)
	ci.draw_circle(c - Vector2(1.5, 1.5), 1.4, Color("#5c7d8c"), true, -1.0, true)
	# reflexo da noite no vidro, bem fraco
	var x := size.x * 0.52
	ci.draw_polygon([Vector2(x, BORDA), Vector2(x + size.x * 0.2, BORDA), Vector2(x - size.x * 0.12, size.y - BORDA), Vector2(x - size.x * 0.44, size.y - BORDA)],
		[Color(0.8, 0.95, 1.0, 0.02), Color(0.8, 0.95, 1.0, 0.012), Color(0.8, 0.95, 1.0, 0.0), Color(0.8, 0.95, 1.0, 0.0)])


func _desenhar_barra(ci: Control) -> void:
	var y := 31.0
	var x := 74.0 if deitado else 30.0       # deitado, desvia do canto redondo
	Base.escrever(ci, Base.FORTE_F, Vector2(x, y), hora, 22, Base.TEXTO)
	var d := ci.size.x - (74.0 if deitado else 30.0)
	var cor := Color(Base.TEXTO, 0.9)
	# bateria
	var casco := Base.caixa(Color.TRANSPARENT, 4, 2, Color(cor, 0.7))
	casco.draw_center = false
	ci.draw_style_box(casco, Rect2(d - 33, y - 15, 30, 16))
	ci.draw_rect(Rect2(d - 2, y - 10, 3, 6), Color(cor, 0.7))
	ci.draw_rect(Rect2(d - 29, y - 11, 22.0 * clampf(bateria, 0.04, 1.0), 8), Color("#d0664f") if bateria < 0.16 else cor)
	# sinal
	for i in 4:
		var h := 5.0 + i * 3.6
		ci.draw_rect(Rect2(d - 66 + i * 7, y + 1 - h, 4.5, h), Color(cor, 0.95 if i < sinal else 0.25))
