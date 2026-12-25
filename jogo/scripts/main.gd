extends Control
## Tela única, vertical: relógio · cena 2D · narração · ações · barra inferior.
## A interface é montada em código para ser fácil de mexer sem o editor.

const AMBER := Color("#e0b056")
const INK := Color("#0c0f14")
const PANEL := Color("#151a22")
const MUTED := Color("#8a93a6")

var clock_lbl: Label
var night_lbl: Label
var place_lbl: Label
var view: Control
var feed: RichTextLabel
var actions_box: VBoxContainer
var reg_btn: Button
var overlay: PanelContainer
var reg_text: RichTextLabel
var radio: Control
var mapa: Control


func _ready() -> void:
	theme = _make_theme()
	_build()
	Game.changed.connect(_refresh)
	_refresh()


# ---------------------------------------------------------------- montagem

func _build() -> void:
	var bg := ColorRect.new()
	bg.color = INK
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 18)
	add_child(margin)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	margin.add_child(col)

	# topo: relógio + noite
	var top := HBoxContainer.new()
	col.add_child(top)
	clock_lbl = Label.new()
	clock_lbl.add_theme_font_size_override("font_size", 52)
	clock_lbl.add_theme_color_override("font_color", AMBER)
	top.add_child(clock_lbl)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(spacer)
	night_lbl = Label.new()
	night_lbl.add_theme_color_override("font_color", MUTED)
	night_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	top.add_child(night_lbl)

	place_lbl = Label.new()
	place_lbl.add_theme_font_size_override("font_size", 30)
	col.add_child(place_lbl)

	# cena
	view = preload("res://scripts/scene_view.gd").new()
	view.custom_minimum_size = Vector2(0, 340)
	view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	view.size_flags_stretch_ratio = 0.8
	col.add_child(view)

	# narração
	feed = RichTextLabel.new()
	feed.bbcode_enabled = true
	feed.scroll_following = true
	feed.size_flags_vertical = Control.SIZE_EXPAND_FILL
	feed.size_flags_stretch_ratio = 1.0
	feed.add_theme_constant_override("paragraph_separation", 14)
	col.add_child(feed)

	# ações
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0, 330)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	col.add_child(scroll)
	actions_box = VBoxContainer.new()
	actions_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	actions_box.add_theme_constant_override("separation", 8)
	scroll.add_child(actions_box)

	# barra inferior: ferramentas em cima, registros e espera embaixo
	var tools := HBoxContainer.new()
	tools.add_theme_constant_override("separation", 8)
	col.add_child(tools)
	var map_btn := _button("Mapa", _open_mapa)
	map_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tools.add_child(map_btn)
	var radio_btn := _button("Rádio", _open_radio)
	radio_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	radio_btn.add_theme_color_override("font_color", Color("#9fc7c0"))
	tools.add_child(radio_btn)
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 8)
	col.add_child(bar)
	reg_btn = _button("Registros", func(): _show_registros(true))
	reg_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(reg_btn)
	var wait_btn := _button("Esperar 15 min", func(): Game.wait(15))
	wait_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(wait_btn)

	_build_overlay()

	radio = preload("res://scripts/radio.gd").new()
	add_child(radio)
	mapa = preload("res://scripts/mapa.gd").new()
	add_child(mapa)


func _open_radio() -> void:
	mapa.close()
	radio.open()


func _open_mapa() -> void:
	radio.close()
	mapa.open()


func _build_overlay() -> void:
	overlay = PanelContainer.new()
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(INK, 0.97)
	sb.content_margin_left = 24
	sb.content_margin_right = 24
	sb.content_margin_top = 30
	sb.content_margin_bottom = 24
	overlay.add_theme_stylebox_override("panel", sb)
	overlay.visible = false
	add_child(overlay)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 12)
	overlay.add_child(col)
	var title := Label.new()
	title.text = "Registros magnéticos"
	title.add_theme_font_size_override("font_size", 36)
	title.add_theme_color_override("font_color", AMBER)
	col.add_child(title)
	var sub := Label.new()
	sub.text = "O que sobrevive às 23h59."
	sub.add_theme_color_override("font_color", MUTED)
	col.add_child(sub)
	reg_text = RichTextLabel.new()
	reg_text.bbcode_enabled = true
	reg_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	reg_text.add_theme_constant_override("paragraph_separation", 18)
	col.add_child(reg_text)
	col.add_child(_button("Voltar", func(): _show_registros(false)))
	var wipe := _button("Apagar tudo e recomeçar (teste)", func():
		Game.reset_all()
		_show_registros(false))
	wipe.add_theme_color_override("font_color", Color("#c25b4a"))
	col.add_child(wipe)


func _button(text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 68)
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.pressed.connect(cb)
	return b


# ---------------------------------------------------------------- atualização

func _refresh() -> void:
	clock_lbl.text = Game.fmt_time(Game.minute)
	night_lbl.text = Game.night_label()
	var l := Game.loc()
	place_lbl.text = l.get("nome", "")
	view.show_scene(l, _people_here(), Game.is_late())
	feed.text = "\n".join(Game.feed)
	reg_btn.text = "Registros (%d)" % Game.registros.size()

	for c in actions_box.get_children():
		c.queue_free()
	for a in Game.actions_here():
		var label: String = a["rotulo"] + "  ·  %d min" % int(a.get("custo", 5))
		var b := _button(label, func(): Game.do_action(a))
		if str(a["id"]).begins_with("rastro"):
			b.add_theme_color_override("font_color", Color("#9fc7c0"))
		actions_box.add_child(b)
	var exits: Dictionary = Game.exits()
	for to in exits.keys():
		var dest: String = Game.loc(to).get("nome", to)
		var b := _button("Ir para %s  ·  %d min" % [dest, int(exits[to])], func(): Game.travel(to))
		b.add_theme_color_override("font_color", MUTED.lightened(0.3))
		actions_box.add_child(b)


func _people_here() -> Array:
	var out: Array = []
	for id in Game.npcs_here():
		var npc: Dictionary = Game.data["npcs"][id]
		if npc.has("grupo"):
			for nome in npc["grupo"]:
				out.append({"nome": nome, "cor": npc["cor"]})
		else:
			out.append({"nome": npc["nome"], "cor": npc["cor"]})
	return out


func _show_registros(on: bool) -> void:
	overlay.visible = on
	if not on:
		return
	var parts: Array = []
	for i in range(Game.registros.size() - 1, -1, -1):
		var r: Dictionary = Game.registro(Game.registros[i])
		parts.append("[b][color=#9fc7c0]%s[/color][/b]\n%s" % [r["titulo"], r["texto"]])
	reg_text.text = "\n".join(parts)


# ---------------------------------------------------------------- tema

func _make_theme() -> Theme:
	var t := Theme.new()
	t.default_font_size = 24
	var normal := StyleBoxFlat.new()
	normal.bg_color = PANEL
	normal.border_color = Color(AMBER, 0.35)
	normal.set_border_width_all(2)
	normal.set_corner_radius_all(10)
	normal.content_margin_left = 16
	normal.content_margin_right = 16
	var hover := normal.duplicate()
	hover.bg_color = PANEL.lightened(0.08)
	var pressed := normal.duplicate()
	pressed.bg_color = Color(AMBER, 0.25)
	t.set_stylebox("normal", "Button", normal)
	t.set_stylebox("hover", "Button", hover)
	t.set_stylebox("pressed", "Button", pressed)
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_color("font_color", "Button", Color("#e8e2d4"))
	t.set_color("default_color", "RichTextLabel", Color("#d8d2c4"))
	t.set_color("font_color", "Label", Color("#e8e2d4"))
	return t
