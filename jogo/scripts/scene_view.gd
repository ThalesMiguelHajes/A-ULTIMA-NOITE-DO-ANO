extends Control
## Cena 2D PROVISÓRIA: tudo é desenhado em código.
## Personagem = bola (cabeça) + elipse (corpo), na cor do NPC, com o nome embaixo.
## Quando houver arte de verdade, troque _draw_person() por sprites.

var loc: Dictionary = {}
var people: Array = []      # [{nome, cor}]
var late := false
var _t := 0.0
var _rain: Array = []


func _ready() -> void:
	clip_contents = true
	for i in 90:
		_rain.append(Vector2(randf(), randf()))


func show_scene(l: Dictionary, p: Array, is_late: bool) -> void:
	loc = l
	people = p
	late = is_late
	queue_redraw()


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if loc.is_empty():
		return
	var w := size.x
	var h := size.y
	var sky := Color(loc.get("ceu", "#202020"))
	var ground := Color(loc.get("chao", "#101010"))
	var light := Color(loc.get("luz", "#e0b056"))
	if late:
		sky = sky.darkened(0.35)
		ground = ground.darkened(0.3)
	var horizon := h * 0.62

	# fundo em degradê
	draw_polygon(
		PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, horizon), Vector2(0, horizon)]),
		PackedColorArray([sky.darkened(0.4), sky.darkened(0.4), sky, sky]))
	draw_rect(Rect2(0, horizon, w, h - horizon), ground)

	var interior: bool = loc.get("tipo", "") == "interior"
	if interior:
		# janela com chuva e uma luminária
		var win := Rect2(w * 0.68, h * 0.14, w * 0.22, h * 0.3)
		draw_rect(win, Color("#0d1420"))
		_draw_rain(win, 0.5)
		draw_rect(win, light.darkened(0.5), false, 4.0)
		draw_line(Vector2(win.position.x + win.size.x / 2, win.position.y), Vector2(win.position.x + win.size.x / 2, win.end.y), light.darkened(0.5), 3.0)
		var lamp := Vector2(w * 0.25, h * 0.12)
		draw_circle(lamp, 70.0, Color(light, 0.08 + 0.02 * sin(_t * 3.0)))
		draw_circle(lamp, 12.0, light)
	else:
		# araucárias ao fundo + luminárias
		for i in 6:
			var x := w * (0.08 + i * 0.17)
			var th := h * (0.22 + 0.05 * (i % 3))
			draw_rect(Rect2(x - 3, horizon - th, 6, th), sky.darkened(0.6))
			draw_rect(Rect2(x - 26, horizon - th, 52, 10), sky.darkened(0.6))
		for i in 3:
			var p := Vector2(w * (0.2 + i * 0.3), horizon + 8)
			draw_circle(p, 40.0, Color(light, 0.10))
			draw_circle(p, 6.0, light)
		_draw_rain(Rect2(0, 0, w, h), 1.0)

	# NPCs presentes
	# com muita gente, todos encolhem e os nomes alternam de altura
	var n := people.size()
	var sc := clampf(5.0 / float(max(n, 1)), 0.62, 1.0)
	for i in n:
		var cx := w * (0.08 + 0.7 * (float(i) + 0.5) / float(max(n, 1)))
		var label_dy := 24.0 if (n > 4 and i % 2 == 1) else 0.0
		_draw_person(Vector2(cx, horizon + h * 0.2), people[i]["nome"], Color(people[i]["cor"]), sc, label_dy)

	# o protagonista: quase invisível, tremendo, perto da borda
	var a := 0.18 + 0.08 * sin(_t * 1.7) + (0.06 if randf() < 0.03 else 0.0)
	_draw_person(Vector2(w * 0.9 + sin(_t * 0.9) * 3.0, horizon + h * 0.22), "", Color(0.85, 0.9, 1.0, a), 0.9)

	# vinheta e grão de fita
	for i in 40:
		draw_rect(Rect2(randf() * w, randf() * h, 2, 2), Color(1, 1, 1, 0.04))
	draw_rect(Rect2(0, 0, w, h), Color(0, 0, 0, 0.0 if not late else 0.15))


func _draw_person(feet: Vector2, nome: String, cor: Color, scale_f: float, label_dy: float = 0.0) -> void:
	var body_h := 120.0 * scale_f
	var body_w := 64.0 * scale_f
	var head_r := 24.0 * scale_f
	# sombra
	_draw_ellipse(feet + Vector2(0, 4), Vector2(body_w * 0.6, 8), Color(0, 0, 0, 0.35 * cor.a / max(cor.a, 0.01)))
	# corpo (elipse) e cabeça (bola)
	var body_c := feet - Vector2(0, body_h / 2)
	_draw_ellipse(body_c, Vector2(body_w / 2, body_h / 2), cor)
	draw_circle(body_c - Vector2(0, body_h / 2 + head_r * 0.9), head_r, cor.lightened(0.1))
	if nome != "":
		var font := ThemeDB.fallback_font
		draw_string(font, feet + Vector2(-80, 28 + label_dy), nome, HORIZONTAL_ALIGNMENT_CENTER, 160, 19, Color(1, 1, 1, 0.85))


func _draw_ellipse(c: Vector2, r: Vector2, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 28:
		var ang := TAU * i / 28.0
		pts.append(c + Vector2(cos(ang) * r.x, sin(ang) * r.y))
	draw_colored_polygon(pts, col)


func _draw_rain(area: Rect2, strength: float) -> void:
	var col := Color(0.7, 0.8, 1.0, 0.25 * strength)
	for d in _rain:
		var x: float = area.position.x + fmod(d.x * area.size.x + _t * 30.0, area.size.x)
		var y: float = area.position.y + fmod(d.y * area.size.y + _t * 420.0 * (0.7 + d.x * 0.6), area.size.y)
		draw_line(Vector2(x, y), Vector2(x - 2, y + 14), col, 1.5)
