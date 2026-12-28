class_name PedirNome
extends CanvasLayer
## A mensagem da Helena no carro: "como eu coloco o seu nome?". É aqui que a pessoa escolhe como se chama.
## O nome só aparece escrito. As falas que um dia forem gravadas usam "você".

signal respondeu(nome: String)

const LIMITE := 14
var campo := LineEdit.new()
var _enviar := Button.new()


func _ready() -> void:
	layer = 15
	var fundo := ColorRect.new()
	fundo.color = Color(0.01, 0.02, 0.03, 0.55)
	fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)
	# tudo no alto: o teclado do celular cobre a metade de baixo
	var cx := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#12181c")
	sb.set_corner_radius_all(26)
	sb.set_content_margin_all(24)
	cx.add_theme_stylebox_override("panel", sb)
	cx.set_anchors_preset(Control.PRESET_CENTER_TOP)
	cx.offset_left = -330
	cx.offset_right = 330
	cx.offset_top = 22
	fundo.add_child(cx)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 12)
	cx.add_child(col)
	_texto(col, "Helena", 20, Cenas.AMBAR)
	_texto(col, "Oi! Falta um nome na lista da reserva. Como eu coloco o seu?", 27, Cenas.CLARO)
	var linha := HBoxContainer.new()
	linha.add_theme_constant_override("separation", 12)
	col.add_child(linha)
	campo.max_length = LIMITE
	campo.placeholder_text = "Seu nome"
	campo.custom_minimum_size = Vector2(0, 76)
	campo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	campo.add_theme_font_size_override("font_size", 30)
	campo.context_menu_enabled = false
	campo.text_submitted.connect(func(_t): _responder())
	campo.text_changed.connect(func(_t): _enviar.disabled = limpo() == "")
	linha.add_child(campo)
	_enviar.text = "Enviar"
	_enviar.disabled = true
	_enviar.custom_minimum_size = Vector2(150, 76)
	_enviar.add_theme_font_size_override("font_size", 26)
	_enviar.pressed.connect(_responder)
	linha.add_child(_enviar)
	campo.grab_focus()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _texto(pai: Control, t: String, tam: int, cor: Color) -> void:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	pai.add_child(l)


## Sem chaves nem quebras, que têm sentido no roteiro.
func limpo() -> String:
	return campo.text.replace("{", "").replace("}", "").replace("\n", " ").strip_edges()


func _responder() -> void:
	if limpo() == "":
		return
	campo.release_focus()
	DisplayServer.virtual_keyboard_hide()
	respondeu.emit(limpo())
	queue_free()
