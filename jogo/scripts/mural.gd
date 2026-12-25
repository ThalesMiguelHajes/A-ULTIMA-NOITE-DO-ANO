extends Control
## Mural de pistas (ref.: Return of the Obra Dinn / quadro de cortiça).
## Cada registro é um cartão preso com alfinete. Toque em DOIS cartões para
## ligá-los com barbante: se fizer sentido, nasce uma CONCLUSÃO (alfinete
## dourado), que libera ações e conversas novas no jogo.

const CORK := Color("#6e4f33")
const PAPER := Color("#e9dfc7")
const PIN := Color("#c25b4a")
const GOLD := Color("#e0b056")

var grid: GridContainer
var banner: Label
var strings: Control
var _sel: Array = []          # ids selecionados
var _cards: Dictionary = {}   # id -> Control
var _flash_line := []         # [id_a, id_b, cor, tempo]


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	_build()
	Game.changed.connect(func(): if visible: _fill())


func open() -> void:
	_sel.clear()
	banner.text = "Toque em duas pistas para ligá-las."
	visible = true
	_fill()


func close() -> void:
	visible = false


func _build() -> void:
	draw.connect(_draw_cork)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 18
	v.offset_right = -18
	v.offset_top = 26
	v.offset_bottom = -20
	v.add_theme_constant_override("separation", 12)
	add_child(v)

	var head := HBoxContainer.new()
	v.add_child(head)
	var title := Label.new()
	title.text = "MURAL"
	title.add_theme_font_size_override("font_size", 44)
	title.add_theme_color_override("font_color", PAPER)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var back := Button.new()
	back.text = "Voltar"
	back.custom_minimum_size = Vector2(150, 64)
	back.pressed.connect(close)
	head.add_child(back)

	var sub := Label.new()
	sub.text = "Só o que é magnético sobrevive às 23h59."
	sub.add_theme_color_override("font_color", PAPER.darkened(0.3))
	sub.add_theme_font_size_override("font_size", 18)
	v.add_child(sub)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.get_v_scroll_bar().value_changed.connect(func(_v): strings.queue_redraw())
	v.add_child(scroll)
	grid = GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 18)
	scroll.add_child(grid)

	var bp := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.04, 0.03, 0.85)
	sb.set_corner_radius_all(10)
	sb.content_margin_left = 16
	sb.content_margin_right = 16
	sb.content_margin_top = 12
	sb.content_margin_bottom = 12
	bp.add_theme_stylebox_override("panel", sb)
	v.add_child(bp)
	banner = Label.new()
	banner.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	banner.add_theme_font_size_override("font_size", 21)
	banner.custom_minimum_size = Vector2(0, 90)
	bp.add_child(banner)

	strings = Control.new()
	strings.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	strings.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strings.draw.connect(_draw_strings)
	add_child(strings)


func _fill() -> void:
	for c in grid.get_children():
		c.queue_free()
	_cards.clear()
	var ids: Array = Game.registros.duplicate()
	# conclusões primeiro, depois do mais novo para o mais antigo
	ids.reverse()
	ids.sort_custom(func(a, b): return int(Game.registro(a).get("conclusao", false)) > int(Game.registro(b).get("conclusao", false)))
	var i := 0
	for id in ids:
		var card := _card(id, i)
		grid.add_child(card)
		_cards[id] = card
		i += 1
	strings.queue_redraw()


func _card(id: String, i: int) -> Control:
	var r: Dictionary = Game.registro(id)
	var concl: bool = r.get("conclusao", false)
	var card := PanelContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.custom_minimum_size = Vector2(0, 220)
	card.pivot_offset = Vector2(160, 110)
	card.rotation = deg_to_rad([-1.6, 1.2, -0.6, 1.8, -1.1, 0.7][i % 6])
	var sb := StyleBoxFlat.new()
	sb.bg_color = PAPER if not concl else Color("#f3e6b8")
	sb.shadow_color = Color(0, 0, 0, 0.45)
	sb.shadow_size = 8
	sb.shadow_offset = Vector2(3, 5)
	sb.content_margin_left = 16
	sb.content_margin_right = 14
	sb.content_margin_top = 30
	sb.content_margin_bottom = 14
	if _sel.has(id):
		sb.border_color = GOLD
		sb.set_border_width_all(5)
	card.add_theme_stylebox_override("panel", sb)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(v)
	var t := Label.new()
	t.text = r["titulo"]
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.add_theme_font_size_override("font_size", 21)
	t.add_theme_color_override("font_color", Color("#2a2018") if not concl else Color("#5a3a08"))
	v.add_child(t)
	var b := Label.new()
	b.text = r["texto"]
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.add_theme_font_size_override("font_size", 16)
	b.add_theme_color_override("font_color", Color("#4a3e32"))
	v.add_child(b)
	card.draw.connect(func():
		var pc := Vector2(card.size.x / 2, 12)
		card.draw_circle(pc + Vector2(2, 3), 9, Color(0, 0, 0, 0.35))
		card.draw_circle(pc, 9, GOLD if concl else PIN)
		card.draw_circle(pc - Vector2(3, 3), 3, Color(1, 1, 1, 0.5)))
	card.gui_input.connect(func(ev): _card_input(ev, id))
	return card


func _card_input(ev: InputEvent, id: String) -> void:
	var tapped: bool = (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT) or (ev is InputEventScreenTouch and ev.pressed)
	if not tapped:
		return
	if _sel.has(id):
		_sel.erase(id)
	else:
		_sel.append(id)
	if _sel.size() == 2:
		var a: String = _sel[0]
		var b: String = _sel[1]
		var res := Game.link(a, b)
		if res["ok"]:
			var r := Game.registro(res["id"])
			banner.text = ("✦ " + r["titulo"] + "\n" + r["texto"]) if res["nova"] else ("Você já tinha chegado nisso: " + r["titulo"])
			banner.add_theme_color_override("font_color", GOLD)
			_flash_line = [a, b, GOLD, 1.6]
		else:
			banner.text = "Essas duas não se ligam. Ainda."
			banner.add_theme_color_override("font_color", PAPER.darkened(0.2))
			_flash_line = [a, b, Color(PIN, 0.8), 0.9]
		_sel.clear()
		_fill()
		var tw := create_tween()
		tw.tween_method(func(v): _flash_line[3] = v; strings.queue_redraw(), _flash_line[3], 0.0, _flash_line[3])
	else:
		banner.text = "Agora escolha outra pista." if _sel.size() == 1 else "Toque em duas pistas para ligá-las."
		banner.add_theme_color_override("font_color", PAPER)
		_fill()


func _draw_cork() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), CORK)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in 900:
		var p := Vector2(rng.randf() * size.x, rng.randf() * size.y)
		draw_circle(p, rng.randf_range(1.0, 3.0), CORK.darkened(rng.randf_range(0.1, 0.35)))
	for i in 300:
		var p := Vector2(rng.randf() * size.x, rng.randf() * size.y)
		draw_circle(p, rng.randf_range(0.8, 2.0), CORK.lightened(0.15))
	draw_rect(Rect2(Vector2.ZERO, size), Color("#3a281a"), false, 14.0)


func _draw_strings() -> void:
	if _flash_line.is_empty() or float(_flash_line[3]) <= 0.0:
		return
	var a: Control = _cards.get(_flash_line[0])
	var b: Control = _cards.get(_flash_line[1])
	if a == null or b == null or not is_instance_valid(a) or not is_instance_valid(b):
		return
	var pa := a.get_global_rect().position + Vector2(a.size.x / 2, 12) - global_position
	var pb := b.get_global_rect().position + Vector2(b.size.x / 2, 12) - global_position
	var col: Color = _flash_line[2]
	col.a = clampf(float(_flash_line[3]), 0.0, 1.0)
	var mid := (pa + pb) / 2 + Vector2(0, 40)
	var pts := PackedVector2Array()
	for k in 21:
		var t := k / 20.0
		pts.append(pa.lerp(mid, t).lerp(mid.lerp(pb, t), t))
	strings.draw_polyline(pts, col, 4.0, true)
