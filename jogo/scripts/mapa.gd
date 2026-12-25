extends Control
## Sobreposição do MAPA: os locais como nós, as ligações como linhas.
## Tocar num local VIZINHO viaja até ele (Game.travel). Os outros ficam
## esmaecidos. Posições em noite.json → "mapa" (0..1 dentro do quadro).

const AMBER := Color("#e0b056")
const INK := Color("#0c0f14")
const PANEL := Color("#151a22")
const MUTED := Color("#8a93a6")
const TEAL := Color("#9fc7c0")
const NODE_R := 30.0
const HIT_R := 95.0
const PAD := Vector2(90, 70)

var canvas: Control
var clock_lbl: Label
var hint_lbl: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build()
	visible = false
	Game.changed.connect(func(): if visible: _update())


func open() -> void:
	visible = true
	_update()


func close() -> void:
	visible = false


func _build() -> void:
	var bg := ColorRect.new()
	bg.color = INK
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right"]:
		margin.add_theme_constant_override("margin_" + side, 24)
	margin.add_theme_constant_override("margin_top", 26)
	margin.add_theme_constant_override("margin_bottom", 20)
	add_child(margin)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 12)
	margin.add_child(col)

	var top := HBoxContainer.new()
	col.add_child(top)
	var title := Label.new()
	title.text = "Mapa da pousada"
	title.add_theme_font_size_override("font_size", 36)
	title.add_theme_color_override("font_color", AMBER)
	top.add_child(title)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(sp)
	clock_lbl = Label.new()
	clock_lbl.add_theme_color_override("font_color", MUTED)
	clock_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	top.add_child(clock_lbl)

	hint_lbl = Label.new()
	hint_lbl.text = "Toque num lugar ligado ao seu para ir até lá."
	hint_lbl.add_theme_color_override("font_color", MUTED)
	hint_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	col.add_child(hint_lbl)

	canvas = Control.new()
	canvas.size_flags_vertical = Control.SIZE_EXPAND_FILL
	canvas.mouse_filter = Control.MOUSE_FILTER_STOP
	canvas.draw.connect(_draw_map)
	canvas.gui_input.connect(_canvas_input)
	col.add_child(canvas)

	var back := Button.new()
	back.text = "Voltar"
	back.custom_minimum_size = Vector2(0, 76)
	back.pressed.connect(close)
	col.add_child(back)


func _update() -> void:
	clock_lbl.text = Game.fmt_time(Game.minute)
	canvas.queue_redraw()


# ---------------------------------------------------------------- geometria

func node_pos(id: String) -> Vector2:
	var p: Array = Game.data.get("mapa", {}).get(id, [0.5, 0.5])
	var area := canvas.size - PAD * 2.0
	return PAD + Vector2(float(p[0]) * area.x, float(p[1]) * area.y)


func _links() -> Array:
	# pares únicos [a, b, custo]
	var seen := {}
	var out: Array = []
	for a in Game.data["locais"].keys():
		var liga: Dictionary = Game.data["locais"][a].get("liga", {})
		for b in liga.keys():
			var key := "%s|%s" % ([a, b] if a < b else [b, a])
			if seen.has(key) or not Game.data["locais"].has(b):
				continue
			seen[key] = true
			out.append([a, b, int(liga[b])])
	return out


## Toque: devolve o id do local tocado ("" se nenhum).
func local_at(p: Vector2) -> String:
	var best := ""
	var best_d := HIT_R
	for id in Game.data["locais"].keys():
		var d := p.distance_to(node_pos(id))
		if d < best_d:
			best = id
			best_d = d
	return best


func _canvas_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and not ev.pressed:
		var id := local_at(ev.position)
		if id != "" and Game.exits().has(id):
			go(id)
		canvas.accept_event()


func go(id: String) -> void:
	close()
	Game.travel(id)


# ---------------------------------------------------------------- desenho

func _draw_map() -> void:
	var font := ThemeDB.fallback_font
	var here := Game.location
	var exits := Game.exits()
	canvas.draw_rect(Rect2(Vector2.ZERO, canvas.size), PANEL)
	canvas.draw_rect(Rect2(Vector2.ZERO, canvas.size), Color(AMBER, 0.25), false, 2.0)

	# ligações
	for l in _links():
		var a: String = l[0]
		var b: String = l[1]
		var active := a == here or b == here
		var pa := node_pos(a)
		var pb := node_pos(b)
		var col := Color(AMBER, 0.75) if active else Color(MUTED, 0.22)
		canvas.draw_line(pa, pb, col, 4.0 if active else 2.0, true)
		if active:
			var mid := (pa + pb) / 2.0
			var txt := "%d min" % int(l[2])
			canvas.draw_rect(Rect2(mid - Vector2(42, 18), Vector2(84, 34)), PANEL)
			canvas.draw_string(font, mid + Vector2(-42, 8), txt, HORIZONTAL_ALIGNMENT_CENTER, 84, 22, AMBER)

	# locais
	for id in Game.data["locais"].keys():
		var p := node_pos(id)
		var nome: String = Game.loc(id).get("nome", id)
		if id == here:
			canvas.draw_circle(p, NODE_R + 14.0, Color(AMBER, 0.18))
			canvas.draw_circle(p, NODE_R, AMBER)
			_label(font, p, nome, Color("#f3e6c8"), "você está aqui")
		elif exits.has(id):
			canvas.draw_circle(p, NODE_R, INK)
			canvas.draw_arc(p, NODE_R, 0, TAU, 40, TEAL, 4.0, true)
			_label(font, p, nome, Color("#e8e2d4"), "")
		else:
			canvas.draw_circle(p, NODE_R * 0.8, Color(MUTED, 0.18))
			canvas.draw_arc(p, NODE_R * 0.8, 0, TAU, 32, Color(MUTED, 0.35), 2.0, true)
			_label(font, p, nome, Color(MUTED, 0.5), "")


func _label(font: Font, p: Vector2, nome: String, col: Color, sub: String) -> void:
	var w := 240.0
	var x := clampf(p.x - w / 2.0, 0.0, canvas.size.x - w)
	# fundo atrás do texto, para as linhas não passarem por cima do nome
	var tw := font.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
	if sub != "":
		tw = maxf(tw, font.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x)
	var bh := 34.0 if sub == "" else 60.0
	var box := Rect2(x + w / 2.0 - tw / 2.0 - 8.0, p.y + NODE_R + 4, tw + 16.0, bh)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(PANEL, 0.92)
	sb.set_corner_radius_all(6)
	canvas.draw_style_box(sb, box)
	canvas.draw_string(font, Vector2(x, p.y + NODE_R + 30), nome, HORIZONTAL_ALIGNMENT_CENTER, w, 24, col)
	if sub != "":
		canvas.draw_string(font, Vector2(x, p.y + NODE_R + 56), sub, HORIZONTAL_ALIGNMENT_CENTER, w, 19, Color(AMBER, 0.8))
