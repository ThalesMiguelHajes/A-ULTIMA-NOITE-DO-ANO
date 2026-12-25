extends Control
## Sobreposição do RÁDIO: dial FM arrastável, ajuste fino, barra de sinal,
## o que se ouve e o botão "Transmitir" (quando há algo a transmitir ali).
## Girar o dial não custa tempo. Quando o dial para numa estação por um
## instante, o protagonista ESCUTA (Game.radio_tune), e a primeira escuta
## de cada estação na noite custa alguns minutos.

const AMBER := Color("#e0b056")
const INK := Color("#0c0f14")
const PANEL := Color("#151a22")
const MUTED := Color("#8a93a6")
const TEAL := Color("#9fc7c0")

const PX_PER_MHZ := 240.0     # 0.1 MHz = 24 px de arraste
const SETTLE := 0.6           # segundos parado numa estação para "escutar"
const FRICTION := 0.04        # fração da velocidade que sobra após 1 s

var cents: int = 8800         # frequência atual em centésimos de MHz
var _pos: float = 88.0        # posição contínua do dial (MHz) durante o arraste
var _dragging := false
var _vel := 0.0               # MHz/s (inércia depois de soltar)
var _settle_t := -1.0
var _last_motion_ms := 0
var _night := -1
var _t := 0.0
var _last: Dictionary = {}
var _transmitted_text := ""

var clock_lbl: Label
var freq_lbl: Label
var title_lbl: Label
var signal_bar: Control
var noise: Control
var text_box: RichTextLabel
var dial: Control
var transmit_btn: Button


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var band := Game.radio_band()
	var start := float(Game.data.get("radio", {}).get("inicio", band.x))
	_set_pos(start)
	_build()
	visible = false
	Game.changed.connect(_on_game_changed)


# ---------------------------------------------------------------- API

func open() -> void:
	_night = Game.night
	_transmitted_text = ""
	visible = true
	_update()


func close() -> void:
	visible = false
	_vel = 0.0
	_dragging = false
	_settle_t = -1.0


func freq() -> float:
	return cents / 100.0


## Põe o dial num valor e já escuta (usado pelos botões e pelos prints).
func tune_to(f: float, listen_now: bool = false) -> void:
	_vel = 0.0
	_set_pos(f)
	_transmitted_text = ""
	_update()
	if listen_now:
		_listen()
	else:
		_settle_t = SETTLE


# ---------------------------------------------------------------- montagem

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

	# topo: título + hora/local
	var top := HBoxContainer.new()
	col.add_child(top)
	var title := Label.new()
	title.text = "Rádio"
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

	# mostrador
	freq_lbl = Label.new()
	freq_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	freq_lbl.add_theme_font_size_override("font_size", 104)
	freq_lbl.add_theme_color_override("font_color", AMBER)
	col.add_child(freq_lbl)

	signal_bar = Control.new()
	signal_bar.custom_minimum_size = Vector2(0, 34)
	signal_bar.draw.connect(_draw_signal)
	col.add_child(signal_bar)

	# o que se ouve
	var panel := PanelContainer.new()
	panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var sb := StyleBoxFlat.new()
	sb.bg_color = PANEL
	sb.border_color = Color(TEAL, 0.25)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(10)
	sb.content_margin_left = 20
	sb.content_margin_right = 20
	sb.content_margin_top = 16
	sb.content_margin_bottom = 16
	panel.add_theme_stylebox_override("panel", sb)
	col.add_child(panel)
	noise = Control.new()
	noise.mouse_filter = Control.MOUSE_FILTER_IGNORE
	noise.draw.connect(_draw_noise)
	panel.add_child(noise)
	var inner := VBoxContainer.new()
	inner.add_theme_constant_override("separation", 10)
	panel.add_child(inner)
	title_lbl = Label.new()
	title_lbl.add_theme_color_override("font_color", TEAL)
	title_lbl.add_theme_font_size_override("font_size", 26)
	inner.add_child(title_lbl)
	text_box = RichTextLabel.new()
	text_box.bbcode_enabled = true
	text_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	text_box.add_theme_font_size_override("normal_font_size", 25)
	inner.add_child(text_box)

	# dial (fica embaixo, perto do polegar)
	dial = Control.new()
	dial.custom_minimum_size = Vector2(0, 190)
	dial.mouse_filter = Control.MOUSE_FILTER_STOP
	dial.draw.connect(_draw_dial)
	dial.gui_input.connect(_dial_input)
	col.add_child(dial)

	# ajuste fino
	var fine := HBoxContainer.new()
	fine.add_theme_constant_override("separation", 8)
	col.add_child(fine)
	for step in [-10, -1, 1, 10]:
		var label := ("−" if step < 0 else "+") + ("0.1" if absi(step) == 10 else "0.01")
		var b := _button(label, func(): _nudge(step))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if absi(step) == 1:
			b.add_theme_font_size_override("font_size", 30)
		fine.add_child(b)

	transmit_btn = _button("Transmitir nesta frequência", _transmit)
	transmit_btn.add_theme_color_override("font_color", TEAL)
	transmit_btn.add_theme_color_override("font_hover_color", TEAL)
	col.add_child(transmit_btn)

	col.add_child(_button("Voltar", close))


func _button(text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 76)
	b.pressed.connect(cb)
	return b


# ---------------------------------------------------------------- dial

func _set_pos(f: float) -> void:
	var band := Game.radio_band()
	_pos = clampf(f, band.x, band.y)
	cents = int(round(_pos * 100.0))


func _nudge(step: int) -> void:
	tune_to((cents + step) / 100.0)


func _dial_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		_dragging = ev.pressed
		if ev.pressed:
			_vel = 0.0
			_settle_t = -1.0
			_last_motion_ms = Time.get_ticks_msec()
		else:
			# dedo parado antes de soltar: sem inércia
			if Time.get_ticks_msec() - _last_motion_ms > 90:
				_vel = 0.0
			_settle_t = SETTLE
		dial.accept_event()
	elif ev is InputEventMouseMotion and _dragging:
		var dm: float = -ev.relative.x / PX_PER_MHZ
		_move(dm)
		# velocidade suavizada para a inércia ao soltar
		var now := Time.get_ticks_msec()
		var dt := maxf((now - _last_motion_ms) / 1000.0, 1.0 / 120.0)
		_last_motion_ms = now
		_vel = clampf(lerpf(_vel, dm / dt, 0.4), -25.0, 25.0)
		dial.accept_event()


func _move(dm: float) -> void:
	var before := cents
	_set_pos(_pos + dm)
	if cents != before:
		_transmitted_text = ""
		_update()


func _process(delta: float) -> void:
	if not visible:
		return
	_t += delta
	if not _dragging and absf(_vel) > 0.05:
		_move(_vel * delta)
		_vel *= pow(FRICTION, delta)
		var band := Game.radio_band()
		if _pos <= band.x or _pos >= band.y:
			_vel = 0.0
		_settle_t = SETTLE
	elif not _dragging:
		_vel = 0.0
	if _settle_t > 0.0 and not _dragging and _vel == 0.0:
		_settle_t -= delta
		if _settle_t <= 0.0:
			_settle_t = -1.0
			_listen()
	signal_bar.queue_redraw()
	noise.queue_redraw()


func _listen() -> void:
	var r := Game.radio_peek(freq())
	if r["sintonizado"] and not r["ouvida"]:
		Game.radio_tune(freq())   # custa tempo; Game.changed atualiza a tela


func _transmit() -> void:
	var a := Game.radio_transmit_action(freq())
	if a.is_empty():
		return
	_transmitted_text = a["texto"]
	Game.radio_transmit(freq())


func _on_game_changed() -> void:
	if not visible:
		return
	if Game.night != _night:
		# a noite acabou enquanto você ouvia
		close()
		return
	_update()


# ---------------------------------------------------------------- tela

func _update() -> void:
	_last = Game.radio_peek(freq())
	clock_lbl.text = "%s · %s" % [Game.fmt_time(Game.minute), Game.loc().get("nome", "")]
	freq_lbl.text = "%.2f" % freq()
	freq_lbl.add_theme_color_override("font_color", AMBER if _last["sintonizado"] else AMBER.darkened(0.35))
	if _transmitted_text != "":
		title_lbl.text = "Você transmite"
		text_box.text = "[i]%s[/i]" % _transmitted_text
	elif _last["sintonizado"]:
		title_lbl.text = _last["titulo"]
		text_box.text = _garble(_last["texto"], _clarity())
	else:
		title_lbl.text = "Estática"
		text_box.text = "[color=#8a93a6]%s[/color]" % _last["texto"]
	transmit_btn.visible = not _last["transmitir"].is_empty()
	dial.queue_redraw()
	signal_bar.queue_redraw()


## 1.0 = limpo; cai perto da borda da tolerância.
func _clarity() -> float:
	var tol := Game.radio_tolerance()
	var d: float = _last.get("distancia", 0.0)
	return clampf(1.0 - (d - 0.02) / maxf(tol - 0.02, 0.001), 0.0, 1.0)


func _garble(text: String, clarity: float) -> String:
	if clarity >= 0.999:
		return text
	var frac := (1.0 - clarity) * 0.4
	var out := ""
	for i in text.length():
		var ch := text[i]
		var h := (i * 7919 + cents * 31) % 100
		var letter := ch.to_lower() != ch.to_upper() or ch.is_valid_int()
		if letter and h < frac * 100.0:
			out += "·"
		else:
			out += ch
	return out


## Chuvisco no painel: forte na estática, some quando a estação está limpa.
func _draw_noise() -> void:
	var amount := 1.0 - float(_last.get("sinal", 0.0))
	if _last.get("sintonizado", false):
		amount = (1.0 - _clarity()) * 0.4
	var n := int(220 * amount)
	var w := noise.size.x
	var h := noise.size.y
	for i in n:
		var c := randf()
		noise.draw_rect(Rect2(randf() * w, randf() * h, 2 + randf() * 5, 2), Color(c, c, c, 0.10))


func _draw_signal() -> void:
	var w := signal_bar.size.x
	var h := signal_bar.size.y
	var n := 16
	var gap := 6.0
	var bw := (w - gap * (n - 1)) / n
	var s: float = _last.get("sinal", 0.0)
	# ruído: a barra treme um pouco mesmo sem estação
	var noise := 0.05 + 0.05 * sin(_t * 23.0) + randf() * 0.04
	var level := clampf(maxf(s, noise) + (randf() - 0.5) * 0.04 * (1.0 - s), 0.0, 1.0)
	var lit := int(round(level * n))
	var on_col := TEAL if _last.get("sintonizado", false) else AMBER.darkened(0.2)
	for i in n:
		var bh := h * (0.35 + 0.65 * float(i + 1) / n)
		var r := Rect2(i * (bw + gap), h - bh, bw, bh)
		signal_bar.draw_rect(r, on_col if i < lit else Color(PANEL.lightened(0.12)))


func _draw_dial() -> void:
	var w := dial.size.x
	var h := dial.size.y
	var font := ThemeDB.fallback_font
	var cx := w / 2.0
	dial.draw_rect(Rect2(0, 0, w, h), PANEL)
	dial.draw_rect(Rect2(0, 0, w, h), Color(AMBER, 0.35), false, 2.0)
	var band := Game.radio_band()
	var f := _pos
	var half := cx / PX_PER_MHZ
	var first := int(floor((f - half) * 10.0))
	var last := int(ceil((f + half) * 10.0))
	var base_y := h * 0.62
	for t in range(first, last + 1):
		var mhz := t / 10.0
		if mhz < band.x - 0.001 or mhz > band.y + 0.001:
			continue
		var x := cx + (mhz - f) * PX_PER_MHZ
		var major := t % 10 == 0
		var mid := t % 5 == 0
		var th := 46.0 if major else (30.0 if mid else 16.0)
		var col := Color("#e8e2d4", 0.85 if major else 0.45)
		dial.draw_line(Vector2(x, base_y - th), Vector2(x, base_y), col, 3.0 if major else 2.0)
		if major:
			dial.draw_string(font, Vector2(x - 40, base_y - th - 12), str(t / 10), HORIZONTAL_ALIGNMENT_CENTER, 80, 26, col)
	# bordas esmaecidas
	for i in 6:
		var a := 0.16 * (6 - i) / 6.0
		dial.draw_rect(Rect2(i * 14, 2, 14, h - 4), Color(PANEL, a * 5.0))
		dial.draw_rect(Rect2(w - (i + 1) * 14, 2, 14, h - 4), Color(PANEL, a * 5.0))
	# agulha
	dial.draw_line(Vector2(cx, 10), Vector2(cx, h - 44), Color("#c25b4a"), 4.0)
	dial.draw_colored_polygon(PackedVector2Array([Vector2(cx - 10, 6), Vector2(cx + 10, 6), Vector2(cx, 20)]), Color("#c25b4a"))
	dial.draw_string(font, Vector2(0, h - 14), "◀  arraste para sintonizar  ▶", HORIZONTAL_ALIGNMENT_CENTER, w, 20, MUTED)
