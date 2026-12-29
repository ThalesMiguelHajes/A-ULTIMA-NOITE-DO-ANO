class_name Fluxo
extends CanvasLayer
## O diagrama no fim da noite: o caminho que você fez, e quantos outros existiam em cada momento.
## O que nunca aconteceu em noite nenhuma aparece fechado, sem dizer o que é.

signal acabou

const COL := 268.0
var lista: Array = Noite1.FLUXO if Noite1.vale() else Noites.FLUXO
var _tela := Control.new()
var _x := 0.0
var _vel := 0.0
var _t := 0.0
var _dedo := -99
var _botao := Rect2()
var _tocou := false                  # mexeu: o passeio automático para


func _ready() -> void:
	for m in lista:
		var q := saida(m)
		if q >= 0:
			Estado.feitos["fluxo:%s:%d" % [m[1], q]] = true
	layer = 18
	_tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tela.draw.connect(_desenhar)
	add_child(_tela)
	_tela.modulate.a = 0.0
	create_tween().tween_property(_tela, "modulate:a", 1.0, 0.8)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


## Qual saída aconteceu nesta noite.
static func saida(m: Array) -> int:
	for i in m[2].size():
		if Estado.vale(m[2][i][0]):
			return i
	return -1


## Já aconteceu em alguma noite?
static func conhecida(m: Array, qual: int) -> bool:
	return Estado.feitos.has("fluxo:%s:%d" % [m[1], qual])


func _limite() -> float:
	return maxf(0.0, lista.size() * COL + 120.0 - _tela.size.x)


func _input(ev: InputEvent) -> void:
	if ev is InputEventMouse and ev.device == InputEvent.DEVICE_ID_EMULATION:
		get_viewport().set_input_as_handled()
		return
	if ev is InputEventScreenTouch or (ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT):
		if ev.pressed:
			_dedo = ev.index if ev is InputEventScreenTouch else -1
			_vel = 0.0
		else:
			_dedo = -99
			if _botao.grow(12).has_point(ev.position) and _t > 1.2:
				_sair()
	elif (ev is InputEventScreenDrag and ev.index == _dedo) or (ev is InputEventMouseMotion and _dedo == -1):
		_tocou = true
		_x = clampf(_x - ev.relative.x, 0.0, _limite())
		_vel = -ev.relative.x * 40.0
	elif ev is InputEventKey and ev.pressed and Cenas.tecla_de(ev) in [KEY_ENTER, KEY_SPACE, KEY_E] and _t > 1.2:
		_sair()
	else:
		return
	get_viewport().set_input_as_handled()


func _sair() -> void:
	set_process_input(false)
	await create_tween().tween_property(_tela, "modulate:a", 0.0, 0.6).finished
	acabou.emit()
	queue_free()


func _process(delta: float) -> void:
	_t += delta
	if not _tocou:
		_x = _limite() * smoothstep(1.5, 13.0, _t)
	elif _dedo == -99:
		_x = clampf(_x + _vel * delta, 0.0, _limite())
		_vel *= exp(-4.0 * delta)
	_tela.queue_redraw()


func _desenhar() -> void:
	var f := ThemeDB.fallback_font
	var s := _tela.size
	_tela.draw_rect(Rect2(Vector2.ZERO, s), Color("#0a0d11"))
	var antes := Vector2.INF
	var feitas := 0
	var total := 0
	for i in lista.size():
		var m: Array = lista[i]
		var x := 70.0 + COL * i - _x
		var qual := saida(m)
		var aparece := clampf((_t - 0.6 - i * 0.28) * 3.0, 0.0, 1.0) if not _tocou else 1.0
		_tela.draw_string(f, Vector2(x, 122), m[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(Cenas.AMBAR, 0.9 * aparece))
		_tela.draw_string(f, Vector2(x, 148), m[1], HORIZONTAL_ALIGNMENT_LEFT, COL - 40, 23, Color(Cenas.CLARO, aparece))
		var y := 172.0
		var passo: float = (s.y - 118.0 - y) / m[2].size() if m[2].size() > 6 else 76.0      # muitas saídas: mais juntas
		var letra := 18 if passo == 76.0 else 16
		for k in m[2].size():
			var eu: bool = k == qual
			var sabe: bool = eu or conhecida(m, k)
			total += 1
			feitas += 1 if sabe else 0
			var r := Rect2(x, y, COL - 46, passo - 10)
			var sb := StyleBoxFlat.new()
			sb.set_corner_radius_all(9)
			sb.bg_color = Color("#3a2d17") if eu else Color("#141a20")
			sb.set_border_width_all(2)
			sb.border_color = Cenas.AMBAR if eu else Color(Cenas.CLARO, 0.16)
			sb.bg_color.a *= aparece
			sb.border_color.a *= aparece
			_tela.draw_style_box(sb, r)
			if sabe:
				var t: String = m[2][k][1]
				var alt := f.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 24, letra).y
				_tela.draw_multiline_string(f, Vector2(x + 12, r.get_center().y - alt / 2 + f.get_ascent(letra)), t, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 24, letra, 2, Color(Cenas.CLARO, (1.0 if eu else 0.5) * aparece))
			else:                                    # um cadeado
				var c := r.get_center()
				_tela.draw_arc(c + Vector2(0, -5), 7, PI, TAU, 14, Color(Cenas.CLARO, 0.28 * aparece), 3, true)
				_tela.draw_rect(Rect2(c + Vector2(-10, -5), Vector2(20, 15)), Color(Cenas.CLARO, 0.28 * aparece))
			if eu:
				var entra := Vector2(x, r.get_center().y)
				if antes != Vector2.INF:
					var meio := (antes.x + entra.x) / 2
					_tela.draw_polyline([antes, Vector2(meio, antes.y), Vector2(meio, entra.y), entra], Color(Cenas.AMBAR, 0.8 * aparece), 3, true)
				antes = Vector2(r.end.x, r.get_center().y)
			y += passo
	_tela.draw_rect(Rect2(0, 0, s.x, 84), Color("#0a0d11"))
	_tela.draw_string(f, Vector2(70, 56), Noites.titulo(), HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Cenas.CLARO)
	var conta := "%d de %d caminhos" % [feitas, total]
	_tela.draw_string(f, Vector2(s.x - 110 - f.get_string_size(conta, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x, 54), conta, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(Cenas.CLARO, 0.65))
	_tela.draw_rect(Rect2(0, s.y - 118, s.x, 118), Color(0.04, 0.05, 0.067, 0.94))
	if _t > 1.2:
		_botao = Rect2(s.x - 70 - 230, s.y - 98, 230, 76)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color("#3a2d17")
		sb.border_color = Cenas.AMBAR
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(38)
		_tela.draw_style_box(sb, _botao)
		var l := f.get_string_size("Continuar", HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
		_tela.draw_string(f, _botao.get_center() + Vector2(-l / 2, 9), "Continuar", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Cenas.CLARO)
	_tela.draw_string(f, Vector2(70, s.y - 52), "Arraste para ver a noite inteira", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(Cenas.CLARO, 0.5))
