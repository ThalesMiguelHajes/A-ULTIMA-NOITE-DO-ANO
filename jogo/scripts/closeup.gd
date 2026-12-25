extends Control
## "Olhar de perto" (ref.: Rusty Lake): o objeto ocupa a tela, desenhado grande.
## Por enquanto: o relógio da recepção. Outros objetos usam um quadro genérico.

signal action_requested(action: Dictionary)

const AMBER := Color("#e0b056")
const PAPER := Color("#e8e2d4")

var obj: Dictionary = {}
var actions: Array = []
var _t := 0.0
var box: VBoxContainer
var caption: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	box = VBoxContainer.new()
	box.anchor_top = 1.0
	box.anchor_bottom = 1.0
	box.anchor_right = 1.0
	box.offset_left = 24
	box.offset_right = -24
	box.offset_bottom = -30
	box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	box.add_theme_constant_override("separation", 10)
	add_child(box)


func open(o: Dictionary, acts: Array) -> void:
	obj = o
	actions = acts
	for c in box.get_children():
		c.queue_free()
	caption = Label.new()
	caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_font_size_override("font_size", 24)
	caption.add_theme_color_override("font_color", PAPER)
	caption.text = _caption_for(o)
	box.add_child(caption)
	for a in acts:
		var b := Button.new()
		b.text = "%s    %d min" % [a["rotulo"], int(a.get("custo", 5))]
		b.custom_minimum_size = Vector2(0, 66)
		b.pressed.connect(func(): action_requested.emit(a))
		box.add_child(b)
	var back := Button.new()
	back.text = "Voltar"
	back.custom_minimum_size = Vector2(0, 66)
	back.pressed.connect(close)
	box.add_child(back)
	visible = true


func close() -> void:
	visible = false


func _caption_for(o: Dictionary) -> String:
	if o.get("zoom", "") == "relogio":
		var real := Game.fmt_time(Game.minute)
		var shown := Game.fmt_time(Game.minute - 7)
		return "Agora são %s. O relógio marca %s.\nTique. Taque. No seu ritmo." % [real, shown]
	return o.get("texto", "")


func _process(delta: float) -> void:
	if visible:
		_t += delta
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.03, 0.96))
	if obj.get("zoom", "") == "relogio":
		_draw_clock()


func _draw_clock() -> void:
	var c := Vector2(size.x / 2, size.y * 0.3)
	var wood := Color("#5a3a22")
	# caixa
	var case_r := Rect2(c - Vector2(170, 210), Vector2(340, 640))
	draw_rect(case_r.grow(10), wood.darkened(0.5))
	draw_rect(case_r, wood)
	for k in 6:
		draw_line(case_r.position + Vector2(20 + k * 60, 0), case_r.position + Vector2(20 + k * 60, case_r.size.y), wood.darkened(0.15), 2.0)
	# mostrador
	draw_circle(c, 150, wood.darkened(0.45))
	draw_circle(c, 138, Color("#efe4c8"))
	var font := ThemeDB.fallback_font
	for h in 12:
		var ang := TAU * h / 12.0 - PI / 2
		var p := c + Vector2(cos(ang), sin(ang)) * 112
		var n := 12 if h == 0 else h
		draw_string(font, p + Vector2(-20, 10), str(n), HORIZONTAL_ALIGNMENT_CENTER, 40, 28, Color("#2a2018"))
	for m in 60:
		var ang := TAU * m / 60.0
		var a := c + Vector2(cos(ang), sin(ang)) * 132
		var b := c + Vector2(cos(ang), sin(ang)) * (124 if m % 5 else 118)
		draw_line(a, b, Color("#2a2018"), 2.0 if m % 5 else 3.0)
	# ponteiros: sete minutos atrás
	var mm := Game.minute - 7
	var ang_m := TAU * float(mm % 60) / 60.0 - PI / 2
	var ang_h := TAU * (float((mm / 60) % 12) + float(mm % 60) / 60.0) / 12.0 - PI / 2
	draw_line(c, c + Vector2(cos(ang_h), sin(ang_h)) * 70, Color("#1a1410"), 8.0)
	draw_line(c, c + Vector2(cos(ang_m), sin(ang_m)) * 108, Color("#1a1410"), 5.0)
	var ang_s := TAU * fmod(_t, 60.0) / 60.0 - PI / 2
	draw_line(c, c + Vector2(cos(ang_s), sin(ang_s)) * 118, Color("#a8402e"), 2.0)
	draw_circle(c, 9, Color("#1a1410"))
	# janela do pêndulo
	var win := Rect2(c + Vector2(-110, 170), Vector2(220, 230))
	draw_rect(win, Color("#1c120a"))
	var pivot := Vector2(c.x, win.position.y + 10)
	var sw := sin(_t * PI) * 0.32
	var bob := pivot + Vector2(sin(sw), cos(sw)) * 180
	draw_line(pivot, bob, Color("#c9a36a"), 4.0)
	draw_circle(bob, 26, Color("#c9a36a"))
	draw_circle(bob - Vector2(7, 7), 8, Color(1, 1, 1, 0.35))
	draw_rect(win, wood.darkened(0.5), false, 6.0)
