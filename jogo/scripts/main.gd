extends Control
## Tela do jogo (vertical). A cena ocupa a tela inteira; a interface flutua por cima:
##   topo     rádio-relógio âmbar + nome do local
##   rodapé   Planta · Rádio · Mural · Esperar
##   fichas   tocar num objeto/pessoa abre uma ficha com as ações
##   legendas o texto aparece em cartões, um por vez (toque para seguir)
##   cenas    eventos com horário escurecem a tela e mostram a hora grande
##   reinício efeito de fita rebobinando às 23h59

const AMBER := Color("#e0b056")
const TEAL := Color("#9fc7c0")
const INK := Color("#0a0c10")
const PAPER := Color("#e8e2d4")
const MUTED := Color("#8a93a6")

var view: Control
var clock_lbl: Label
var night_lbl: Label
var place_lbl: Label
var toast: PanelContainer
var toast_lbl: Label
var mural_btn: Control

var sheet: PanelContainer
var sheet_box: VBoxContainer
var caption: Control
var caption_title: Label
var caption_text: RichTextLabel
var cutscene: Control
var cut_hour: Label
var cut_title: Label
var cut_text: RichTextLabel
var vhs: Control

var radio: Control
var mapa: Control
var mural: Control
var closeup: Control

var _queue: Array = []
var _last_n := 0
var _busy := false
var _shown_minute := 0.0
var _night := 0
var _vhs_t := -1.0
var _new_regs := 0


func _ready() -> void:
	theme = _make_theme()
	_build()
	Game.changed.connect(_on_changed)
	_shown_minute = Game.minute
	_night = Game.night
	_on_changed()


# =================================================================== montagem

func _build() -> void:
	view = preload("res://scripts/scene_view.gd").new()
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	view.object_tapped.connect(_on_object)
	view.npc_tapped.connect(_on_npc)
	view.exit_tapped.connect(func(to): _close_sheet(); Game.travel(to))
	add_child(view)

	# topo
	var clock_panel := PanelContainer.new()
	clock_panel.add_theme_stylebox_override("panel", _box(Color("#050607", 0.92), AMBER.darkened(0.5), 12, 2))
	clock_panel.position = Vector2(20, 22)
	add_child(clock_panel)
	var cv := VBoxContainer.new()
	cv.add_theme_constant_override("separation", -6)
	clock_panel.add_child(cv)
	clock_lbl = Label.new()
	clock_lbl.add_theme_font_size_override("font_size", 64)
	clock_lbl.add_theme_color_override("font_color", AMBER)
	clock_lbl.add_theme_color_override("font_shadow_color", Color(AMBER, 0.35))
	clock_lbl.add_theme_constant_override("shadow_outline_size", 8)
	cv.add_child(clock_lbl)
	night_lbl = Label.new()
	night_lbl.add_theme_font_size_override("font_size", 17)
	night_lbl.add_theme_color_override("font_color", AMBER.darkened(0.35))
	cv.add_child(night_lbl)

	place_lbl = Label.new()
	place_lbl.add_theme_font_size_override("font_size", 22)
	place_lbl.add_theme_color_override("font_color", PAPER)
	place_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	place_lbl.anchor_left = 1.0
	place_lbl.anchor_right = 1.0
	place_lbl.offset_left = -360
	place_lbl.offset_right = -24
	place_lbl.offset_top = 40
	place_lbl.uppercase = true
	add_child(place_lbl)

	# rodapé
	var bar := HBoxContainer.new()
	bar.anchor_top = 1.0
	bar.anchor_bottom = 1.0
	bar.anchor_right = 1.0
	bar.offset_top = -150
	bar.offset_bottom = -20
	bar.offset_left = 16
	bar.offset_right = -16
	bar.alignment = BoxContainer.ALIGNMENT_CENTER
	bar.add_theme_constant_override("separation", 10)
	add_child(bar)
	bar.add_child(_icon_button("planta", "Planta", _open_mapa))
	bar.add_child(_icon_button("radio", "Rádio", _open_radio))
	mural_btn = _icon_button("mural", "Mural", _open_mural)
	bar.add_child(mural_btn)
	bar.add_child(_icon_button("espera", "Esperar", func(): _close_sheet(); Game.wait(15)))

	# aviso de registro novo
	toast = PanelContainer.new()
	toast.add_theme_stylebox_override("panel", _box(Color("#0b1513", 0.95), TEAL, 10, 2))
	toast.anchor_left = 0.5
	toast.anchor_right = 0.5
	toast.offset_left = -300
	toast.offset_right = 300
	toast.offset_top = 150
	toast.modulate.a = 0.0
	toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(toast)
	toast_lbl = Label.new()
	toast_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	toast_lbl.add_theme_color_override("font_color", TEAL)
	toast.add_child(toast_lbl)

	# ficha (objeto / pessoa)
	sheet = PanelContainer.new()
	sheet.add_theme_stylebox_override("panel", _box(Color("#101318", 0.97), AMBER.darkened(0.45), 18, 2, 26))
	sheet.anchor_top = 1.0
	sheet.anchor_bottom = 1.0
	sheet.anchor_right = 1.0
	sheet.offset_left = 12
	sheet.offset_right = -12
	sheet.offset_bottom = -12
	sheet.grow_vertical = Control.GROW_DIRECTION_BEGIN
	sheet.visible = false
	add_child(sheet)
	sheet_box = VBoxContainer.new()
	sheet_box.add_theme_constant_override("separation", 12)
	sheet.add_child(sheet_box)

	_build_overlays()
	_build_caption()
	_build_cutscene()
	_build_vhs()


func _build_overlays() -> void:
	radio = preload("res://scripts/radio.gd").new()
	add_child(radio)
	mapa = preload("res://scripts/mapa.gd").new()
	add_child(mapa)
	mural = preload("res://scripts/mural.gd").new()
	add_child(mural)
	closeup = preload("res://scripts/closeup.gd").new()
	closeup.action_requested.connect(func(a): closeup.close(); Game.do_action(a))
	add_child(closeup)


func _build_caption() -> void:
	caption = Control.new()
	caption.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	caption.visible = false
	caption.gui_input.connect(_on_overlay_tap)
	add_child(caption)
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", _box(Color("#0d1014", 0.94), Color(PAPER, 0.25), 14, 2, 26))
	card.anchor_top = 1.0
	card.anchor_bottom = 1.0
	card.anchor_right = 1.0
	card.offset_left = 16
	card.offset_right = -16
	card.offset_bottom = -170
	card.grow_vertical = Control.GROW_DIRECTION_BEGIN
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caption.add_child(card)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(v)
	caption_title = Label.new()
	caption_title.add_theme_color_override("font_color", AMBER)
	caption_title.add_theme_font_size_override("font_size", 22)
	caption_title.uppercase = true
	v.add_child(caption_title)
	caption_text = RichTextLabel.new()
	caption_text.bbcode_enabled = true
	caption_text.fit_content = true
	caption_text.scroll_active = false
	caption_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caption_text.add_theme_font_size_override("normal_font_size", 25)
	caption_text.add_theme_font_size_override("italics_font_size", 25)
	v.add_child(caption_text)
	var hint := Label.new()
	hint.text = "toque para seguir  ▸"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	hint.add_theme_font_size_override("font_size", 16)
	hint.add_theme_color_override("font_color", MUTED)
	v.add_child(hint)


func _build_cutscene() -> void:
	cutscene = ColorRect.new()
	(cutscene as ColorRect).color = Color(0.01, 0.01, 0.02, 0.9)
	cutscene.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cutscene.visible = false
	cutscene.gui_input.connect(_on_overlay_tap)
	add_child(cutscene)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 40
	v.offset_right = -40
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 14)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cutscene.add_child(v)
	cut_hour = Label.new()
	cut_hour.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cut_hour.add_theme_font_size_override("font_size", 120)
	cut_hour.add_theme_color_override("font_color", AMBER)
	cut_hour.add_theme_color_override("font_shadow_color", Color(AMBER, 0.4))
	cut_hour.add_theme_constant_override("shadow_outline_size", 16)
	v.add_child(cut_hour)
	cut_title = Label.new()
	cut_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cut_title.uppercase = true
	cut_title.add_theme_font_size_override("font_size", 28)
	cut_title.add_theme_color_override("font_color", PAPER)
	v.add_child(cut_title)
	cut_text = RichTextLabel.new()
	cut_text.bbcode_enabled = true
	cut_text.fit_content = true
	cut_text.scroll_active = false
	cut_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cut_text.add_theme_font_size_override("normal_font_size", 27)
	v.add_child(cut_text)
	var hint := Label.new()
	hint.text = "toque para seguir"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_font_size_override("font_size", 16)
	hint.add_theme_color_override("font_color", MUTED)
	v.add_child(hint)


func _build_vhs() -> void:
	vhs = Control.new()
	vhs.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vhs.visible = false
	vhs.mouse_filter = Control.MOUSE_FILTER_STOP
	vhs.draw.connect(_draw_vhs)
	add_child(vhs)


# =================================================================== estado

func _on_changed() -> void:
	if Game.night != _night:
		_night = Game.night
		_close_sheet()
		for o in [radio, mapa, mural, closeup]:
			o.visible = false
	for e in Game.feed:
		if int(e["n"]) > _last_n:
			_queue.append(e)
			_last_n = int(e["n"])
	_refresh_scene()
	_pump()


func _refresh_scene() -> void:
	place_lbl.text = Game.loc().get("nome", "")
	night_lbl.text = Game.night_label()
	var people: Array = []
	for id in Game.npcs_here():
		var npc: Dictionary = Game.npc_info(id)
		if npc.has("grupo"):
			var cores: Array = npc.get("cores", [])
			for i in npc["grupo"].size():
				people.append({"id": id, "nome": npc["grupo"][i], "cor": cores[i] if i < cores.size() else npc["cor"]})
		else:
			people.append({"id": id, "nome": npc["nome"], "cor": npc["cor"]})
	var objs: Array = []
	for o in Game.loc().get("cena", {}).get("objetos", []):
		var ativo: bool = not Game.actions_for(o["id"]).is_empty() or not Game.conversations_for(o["id"]).is_empty()
		objs.append({"obj": o, "ativo": ativo})
	for a in Game.loose_actions():
		objs.append({"obj": {"id": "__acao__" + a["id"], "nome": a["rotulo"], "texto": "", "_acao": a}, "ativo": true})
	var ex := {}
	for to in Game.exits().keys():
		ex[to] = {"nome": Game.loc(to).get("nome", to), "min": int(Game.exits()[to])}
	view.show_scene(Game.location, Game.loc(), people, objs, ex, Game.is_late(), Game.minute)


func _process(delta: float) -> void:
	if _vhs_t >= 0.0:
		_vhs_t += delta
		var k := clampf(_vhs_t / 1.6, 0.0, 1.0)
		_shown_minute = lerpf(Game.END, Game.START, k * k)
		vhs.queue_redraw()
		if _vhs_t > 1.9:
			_vhs_t = -1.0
			vhs.visible = false
			_shown_minute = Game.minute
	elif _shown_minute < Game.minute:
		_shown_minute = minf(Game.minute, _shown_minute + maxf(30.0, (Game.minute - _shown_minute) * 4.0) * delta)
	elif _shown_minute > Game.minute and _vhs_t < 0.0 and not _busy:
		_shown_minute = Game.minute
	clock_lbl.text = Game.fmt_time(int(_shown_minute))


# =================================================================== fila de textos

func _pump() -> void:
	if _busy:
		return
	while not _queue.is_empty():
		var e: Dictionary = _queue.pop_front()
		match e["tipo"]:
			"registro":
				_toast(e)
			"espera", "radio":
				pass
			"evento":
				_show_cutscene(e["hora"], e["titulo"], e["texto"])
				return
			"reinicio":
				_play_reset(e["texto"])
				return
			"longe":
				_show_caption(e.get("hora", ""), "[i]%s[/i]" % e["texto"])
				return
			_:
				_show_caption(e.get("titulo", ""), e.get("texto", ""))
				return


func _show_caption(title: String, text: String) -> void:
	_busy = true
	caption_title.text = title
	caption_title.visible = title != ""
	caption_text.text = text
	caption.visible = true


func _show_cutscene(hour: String, title: String, text: String) -> void:
	_busy = true
	_close_sheet()
	cut_hour.text = hour
	cut_title.text = title
	cut_text.text = "[center]%s[/center]" % text
	cutscene.visible = true
	cutscene.modulate.a = 0.0
	create_tween().tween_property(cutscene, "modulate:a", 1.0, 0.35)


func _play_reset(text: String) -> void:
	_busy = true
	_close_sheet()
	vhs.visible = true
	_vhs_t = 0.0
	await get_tree().create_timer(1.9).timeout
	_show_cutscene("23h59", "", text)


func _on_overlay_tap(event: InputEvent) -> void:
	var tapped: bool = (event is InputEventScreenTouch and event.pressed) or (event is InputEventMouseButton and event.pressed)
	if not tapped:
		return
	caption.visible = false
	cutscene.visible = false
	_busy = false
	_pump()


func _toast(e: Dictionary) -> void:
	var concl: bool = e.get("conclusao", false)
	toast_lbl.text = ("✦ Conclusão: " if concl else "▣ Novo registro: ") + str(e["titulo"])
	toast_lbl.add_theme_color_override("font_color", AMBER if concl else TEAL)
	_new_regs += 1
	mural_btn.set_meta("badge", _new_regs)
	mural_btn.queue_redraw()
	var tw := create_tween()
	tw.tween_property(toast, "modulate:a", 1.0, 0.25)
	tw.tween_interval(2.4)
	tw.tween_property(toast, "modulate:a", 0.0, 0.5)


func _draw_vhs() -> void:
	var s := vhs.size
	vhs.draw_rect(Rect2(Vector2.ZERO, s), Color(0.02, 0.02, 0.04, 0.8))
	for i in 70:
		var y := randf() * s.y
		vhs.draw_rect(Rect2(randf() * s.x * 0.3, y, s.x * (0.4 + randf() * 0.6), randf() * 5.0 + 1.0), Color(1, 1, 1, randf() * 0.18))
	for y in range(0, int(s.y), 6):
		vhs.draw_line(Vector2(0, y), Vector2(s.x, y), Color(0, 0, 0, 0.35), 2.0)
	var band := fmod(_vhs_t * 900.0, s.y)
	vhs.draw_rect(Rect2(0, band, s.x, 60), Color(1, 1, 1, 0.08))
	var font := ThemeDB.fallback_font
	vhs.draw_string(font, Vector2(40, 130), "◀◀  REBOBINANDO", HORIZONTAL_ALIGNMENT_LEFT, -1, 40, Color(1, 1, 1, 0.85))
	vhs.draw_string(font, Vector2(0, s.y / 2), Game.fmt_time(int(_shown_minute)), HORIZONTAL_ALIGNMENT_CENTER, s.x, 130, Color(AMBER, 0.95))


# =================================================================== fichas

func _on_object(obj: Dictionary) -> void:
	if _busy:
		return
	view.selected = ""
	_clear_sheet()
	_sheet_title(obj.get("nome", ""))
	if str(obj.get("texto", "")) != "":
		_sheet_text(obj["texto"])
	var acts: Array = [obj["_acao"]] if obj.has("_acao") else Game.actions_for(obj["id"])
	for a in acts:
		var rastro := str(a["id"]).begins_with("rastro")
		_sheet_button(("✦ " if rastro else "") + a["rotulo"], int(a.get("custo", 5)), func(): _close_sheet(); Game.do_action(a), TEAL if rastro else PAPER)
	for c in Game.conversations_for(obj.get("id", "")):
		_sheet_button("✎ " + c.get("rotulo", "Conversar"), int(c.get("custo", 5)), func(): _open_conversation(c), AMBER)
	if obj.has("zoom"):
		_sheet_button("Olhar de perto", -1, func(): _close_sheet(); closeup.open(obj, Game.actions_for(obj["id"])), PAPER)
	_sheet_button("Fechar", -1, _close_sheet, MUTED)
	sheet.visible = true


func _on_npc(id: String) -> void:
	if _busy:
		return
	var npc := Game.npc_info(id)
	view.selected = id
	_clear_sheet()
	_sheet_title(npc.get("nome", id))
	_sheet_text(npc.get("descricao", ""))
	_sheet_text("[color=#8a93a6][i]Não vê você. Ou quase.[/i][/color]")
	_sheet_button("Fechar", -1, _close_sheet, MUTED)
	sheet.visible = true


func _open_conversation(c: Dictionary) -> void:
	_clear_sheet()
	_sheet_title("Portal · Pousada Vale do Cedro")
	_sheet_text(c.get("abertura", ""))
	for o in c["opcoes"]:
		_sheet_button("“%s”" % o["texto"], -1, func():
			Game.choose(c, o)
			_clear_sheet()
			_sheet_title("Resposta")
			_sheet_text(o.get("resposta", ""))
			_sheet_button("Fechar", -1, _close_sheet, MUTED), AMBER)
	_sheet_button("Desistir", -1, _close_sheet, MUTED)
	sheet.visible = true


func _clear_sheet() -> void:
	for c in sheet_box.get_children():
		c.queue_free()


func _close_sheet() -> void:
	sheet.visible = false
	view.selected = ""


func _sheet_title(t: String) -> void:
	var l := Label.new()
	l.text = t
	l.uppercase = true
	l.add_theme_font_size_override("font_size", 26)
	l.add_theme_color_override("font_color", AMBER)
	sheet_box.add_child(l)


func _sheet_text(t: String) -> void:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.fit_content = true
	r.scroll_active = false
	r.text = t
	r.add_theme_font_size_override("normal_font_size", 23)
	sheet_box.add_child(r)


func _sheet_button(text: String, cost: int, cb: Callable, col: Color) -> void:
	var b := Button.new()
	b.text = text + ("    %d min" % cost if cost >= 0 else "")
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.custom_minimum_size = Vector2(0, 66)
	b.add_theme_color_override("font_color", col)
	b.pressed.connect(cb)
	sheet_box.add_child(b)


# =================================================================== ferramentas

func _open_radio() -> void:
	_close_sheet()
	radio.open()


func _open_mapa() -> void:
	_close_sheet()
	mapa.open()


func _open_mural() -> void:
	_close_sheet()
	_new_regs = 0
	mural_btn.set_meta("badge", 0)
	mural_btn.queue_redraw()
	mural.open()


## Compatibilidade com tests/captura.gd
func _show_registros(on: bool) -> void:
	if on:
		_open_mural()
	else:
		mural.visible = false


# =================================================================== visual

func _icon_button(kind: String, label: String, cb: Callable) -> Control:
	var b := Control.new()
	b.custom_minimum_size = Vector2(150, 126)
	b.mouse_filter = Control.MOUSE_FILTER_STOP
	b.set_meta("badge", 0)
	b.gui_input.connect(func(ev):
		if (ev is InputEventMouseButton and ev.pressed) or (ev is InputEventScreenTouch and ev.pressed):
			cb.call())
	b.draw.connect(func(): _draw_icon(b, kind, label))
	return b


func _draw_icon(b: Control, kind: String, label: String) -> void:
	var c := Vector2(b.size.x / 2, 50)
	b.draw_circle(c, 46, Color("#050607", 0.9))
	b.draw_arc(c, 46, 0, TAU, 40, AMBER.darkened(0.4), 2.5)
	var col := AMBER
	match kind:
		"planta":
			b.draw_rect(Rect2(c - Vector2(22, 18), Vector2(44, 36)), col, false, 3.0)
			b.draw_line(c + Vector2(-4, -18), c + Vector2(-4, 4), col, 3.0)
			b.draw_line(c + Vector2(-22, 4), c + Vector2(8, 4), col, 3.0)
		"radio":
			b.draw_rect(Rect2(c - Vector2(24, 12), Vector2(48, 30)), col, false, 3.0)
			b.draw_line(c + Vector2(-14, -12), c + Vector2(10, -26), col, 3.0)
			b.draw_circle(c + Vector2(-9, 3), 7, col)
			for k in 3:
				b.draw_line(c + Vector2(6, -2 + k * 6), c + Vector2(18, -2 + k * 6), col, 2.0)
		"mural":
			b.draw_rect(Rect2(c - Vector2(24, 18), Vector2(48, 36)), col, false, 3.0)
			b.draw_circle(c + Vector2(-12, -6), 4, Color("#c25b4a"))
			b.draw_circle(c + Vector2(12, 6), 4, Color("#c25b4a"))
			b.draw_line(c + Vector2(-12, -6), c + Vector2(12, 6), Color("#c25b4a"), 2.0)
		"espera":
			b.draw_arc(c, 22, 0, TAU, 32, col, 3.0)
			b.draw_line(c, c + Vector2(0, -15), col, 3.0)
			b.draw_line(c, c + Vector2(11, 6), col, 3.0)
	var font := ThemeDB.fallback_font
	b.draw_string(font, Vector2(0, 120), label, HORIZONTAL_ALIGNMENT_CENTER, b.size.x, 19, PAPER)
	var badge: int = b.get_meta("badge", 0)
	if badge > 0:
		b.draw_circle(c + Vector2(32, -32), 14, Color("#c25b4a"))
		b.draw_string(font, c + Vector2(18, -26), str(badge), HORIZONTAL_ALIGNMENT_CENTER, 28, 17, Color.WHITE)


func _box(bg: Color, border: Color, radius: int, bw: int, margin: int = 14) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(bw)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = margin
	sb.content_margin_right = margin
	sb.content_margin_top = margin * 0.7
	sb.content_margin_bottom = margin * 0.7
	return sb


func _make_theme() -> Theme:
	var t := Theme.new()
	t.default_font_size = 24
	var normal := _box(Color("#181c23"), Color(AMBER, 0.28), 12, 2, 18)
	var hover := normal.duplicate()
	hover.bg_color = Color("#20252e")
	var pressed := normal.duplicate()
	pressed.bg_color = Color(AMBER, 0.22)
	t.set_stylebox("normal", "Button", normal)
	t.set_stylebox("hover", "Button", hover)
	t.set_stylebox("pressed", "Button", pressed)
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_color("font_color", "Button", PAPER)
	t.set_color("default_color", "RichTextLabel", Color("#ddd6c8"))
	t.set_color("font_color", "Label", PAPER)
	return t
