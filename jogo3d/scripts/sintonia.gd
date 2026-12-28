class_name Sintonia
extends CanvasLayer
## O rádio de Mauro na mão: arraste o ponteiro devagar até a voz sair do chiado, e segure ali.

signal acabou(ouviu: bool)

const TEMPO := 32.0
var mundo: Mundo
var valor := 0.12                    # posição do ponteiro, 0 a 1 (88 a 108 MHz)
var certo := 0.8365                  # 104.73
var _tela := Control.new()
var _perto := 0.0
var _firme := 0.0
var _t := 0.0
var _dedo := -99
var _fim := false


func _ready() -> void:
	layer = 7
	_tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tela.draw.connect(_desenhar)
	add_child(_tela)
	mundo.cenas.pausar(true)
	mundo.sons.toca("telefone_chiado")


func _input(ev: InputEvent) -> void:
	if ev is InputEventMouse and ev.device == InputEvent.DEVICE_ID_EMULATION:
		get_viewport().set_input_as_handled()
		return
	if ev is InputEventScreenTouch or (ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT):
		_dedo = (ev.index if ev is InputEventScreenTouch else -1) if ev.pressed else -99
	elif (ev is InputEventScreenDrag and ev.index == _dedo) or (ev is InputEventMouseMotion and _dedo == -1):
		valor = clampf(valor + ev.relative.x / (_tela.size.x * 1.5), 0.0, 1.0)
	elif ev is InputEventKey and ev.pressed and ev.physical_keycode in [KEY_LEFT, KEY_A, KEY_RIGHT, KEY_D]:
		valor = clampf(valor + (0.004 if ev.physical_keycode in [KEY_RIGHT, KEY_D] else -0.004), 0.0, 1.0)
	else:
		return
	get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if _fim:
		return
	_t += delta
	var alvo := certo + sin(_t * 0.9) * 0.006          # o sinal foge um pouco
	_perto = clampf(1.0 - absf(valor - alvo) / 0.09, 0.0, 1.0)
	mundo.sons.volume("telefone_chiado", lerpf(2.0, -16.0, _perto))
	_firme = _firme + delta if _perto > 0.72 else maxf(_firme - delta * 0.6, 0.0)
	_tela.queue_redraw()
	if _firme > 1.8 or _t > TEMPO:
		_fim = true
		mundo.sons.para("telefone_chiado")
		mundo.sons.volume("telefone_chiado", 0.0)
		mundo.cenas.pausar(false)
		acabou.emit(_firme > 1.8)
		queue_free()


func _desenhar() -> void:
	var s := _tela.size
	var f := ThemeDB.fallback_font
	var r := Rect2(s.x * 0.16, s.y * 0.66, s.x * 0.68, 118)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#191410")
	sb.border_color = Color("#6d5636")
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(16)
	_tela.draw_style_box(sb, r)
	var x0 := r.position.x + 34
	var larg := r.size.x - 68
	for i in 41:
		var x := x0 + larg * i / 40.0
		_tela.draw_line(Vector2(x, r.position.y + 58), Vector2(x, r.position.y + (82 if i % 4 == 0 else 72)), Color("#e8d9b0", 0.75), 2)
		if i % 8 == 0:
			_tela.draw_string(f, Vector2(x - 13, r.position.y + 106), str(88 + i / 2), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color("#e8d9b0", 0.8))
	# a onda: ruído longe, voz limpa perto
	var v := PackedVector2Array()
	for i in 90:
		var k := i / 89.0
		var ruido := randf_range(-1, 1) * (1.0 - _perto) * 17.0
		v.append(Vector2(x0 + larg * k, r.position.y + 32 + ruido + sin(k * 46.0 + _t * 9.0) * sin(k * 9.0 + _t * 2.0) * 17.0 * _perto))
	_tela.draw_polyline(v, Color(Cenas.FRIO, 0.4 + 0.6 * _perto), 2.5, true)
	var px := x0 + larg * valor
	_tela.draw_line(Vector2(px, r.position.y + 48), Vector2(px, r.position.y + 90), Color("#e0503a"), 5, true)
	_tela.draw_rect(Rect2(r.position.x, r.position.y - 9, r.size.x * clampf(_firme / 1.8, 0, 1), 5), Cenas.FRIO)
	var t := "Arraste devagar até ouvir a voz" if _firme < 0.2 else "Segure aí…"
	var l := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
	_tela.draw_string_outline(f, Vector2((s.x - l) / 2, r.end.y + 40), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 9, Color(0, 0, 0, 0.85))
	_tela.draw_string(f, Vector2((s.x - l) / 2, r.end.y + 40), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Cenas.CLARO)
