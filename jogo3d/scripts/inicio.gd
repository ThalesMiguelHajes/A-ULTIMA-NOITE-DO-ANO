class_name Inicio
extends Control
## Antes do mundo: só texto, nada em 3D. Se este celular fecha o jogo com OpenGL, troca para Vulkan;
## se da última vez o jogo fechou logo no começo, mostra o que houve em vez de fechar de novo.
##
## O chip PowerVR BXM (Moto G54, G56, G73…) fecha em OpenGL assim que um objeto 3D com luz aparece:
## godotengine/godot#91916 e #104640. Em Vulkan, o conserto dele veio no Godot 4.8 (#123614).

const VIDEO := "user://video.cfg"            # lido pelo motor antes de abrir a tela (config/project_settings_override)
const FUNDO := Color("#0b0d12")
const CLARO := Color("#ece7da")
const AMBAR := Color("#e0b05a")

var _col := VBoxContainer.new()


static func quebra_em_opengl(placa: String) -> bool:
	return placa.contains("BXM-")


static func metodo_escolhido() -> String:
	var c := ConfigFile.new()
	return str(c.get_value("rendering", "renderer/rendering_method", "")) if c.load(VIDEO) == OK else ""


## Vale a partir da próxima vez que o jogo abrir.
static func escolher_metodo(m: String) -> bool:
	var c := ConfigFile.new()
	c.set_value("rendering", "renderer/rendering_method", m)
	c.set_value("rendering", "renderer/rendering_method.mobile", m)
	return c.save(VIDEO) == OK


## O que fazer ao abrir: "trocar", "avisar" ou "jogar".
static func decidir(celular: bool, metodo: String, placa: String, escolhido: String, parou_em: String) -> String:
	if celular and metodo == "gl_compatibility" and quebra_em_opengl(placa) and escolhido == "":
		return "trocar"
	return "avisar" if celular and parou_em != "" else "jogar"


func _ready() -> void:
	RenderingServer.set_default_clear_color(FUNDO)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var metodo := RenderingServer.get_current_rendering_method()
	var o_que := decidir(OS.has_feature("mobile"), metodo, RenderingServer.get_video_adapter_name(), metodo_escolhido(), Estado.parou_em)
	if o_que == "trocar" and escolher_metodo("mobile"):
		_tela("Ajuste feito para este celular", "O chip de vídeo dele não se dá bem com o modo comum do jogo, então troquei por outro.\n\nFeche aqui e abra o jogo de novo. É só desta vez.",
			[["Fechar", get_tree().quit]])
	elif o_que == "avisar":
		var outro := "gl_compatibility" if metodo == "mobile" else "mobile"
		_tela("Da última vez o jogo fechou sozinho", "Mande uma foto desta tela para quem te passou o jogo:\n\n%s\n\nPode tentar no modo leve, com menos chuva e metade dos quadros por segundo. Se fechar de novo, troque o modo de vídeo." % ficha(),
			[["Jogar no modo leve", _leve], ["Trocar o modo de vídeo", _trocar.bind(outro)], ["Tentar igual", _jogar], ["Copiar", func(): DisplayServer.clipboard_set(ficha())]])
	else:
		_jogar()


static func ficha() -> String:
	return "Versão %s · %s · Android %s\n%s · %s · %s\nParou em: %s" % [ProjectSettings.get_setting("application/config/version", "?"), OS.get_model_name(), OS.get_version(),
		RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_api_version(), RenderingServer.get_current_rendering_method(), Estado.parou_em]


func _leve() -> void:
	Estado.leve = true
	Engine.max_fps = 30
	Estado.guardar_opcoes()
	_jogar()


func _trocar(m: String) -> void:
	escolher_metodo(m)
	Estado.passo("")
	_tela("Modo de vídeo trocado", "Feche aqui e abra o jogo de novo.", [["Fechar", get_tree().quit]])


func _jogar() -> void:
	Estado.passo("montar a pousada")
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://cenas/mundo.tscn")


func _tela(titulo: String, texto: String, botoes: Array) -> void:
	if _col.is_inside_tree():
		_col.queue_free()
		_col = VBoxContainer.new()
	add_child(_col)
	_col.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_col.offset_left = 150
	_col.offset_right = -150
	_col.alignment = BoxContainer.ALIGNMENT_CENTER
	_col.add_theme_constant_override("separation", 22)
	for x in [[titulo, 36, AMBAR], [texto, 23, CLARO]]:
		var l := Label.new()
		l.text = x[0]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size", x[1])
		l.add_theme_color_override("font_color", x[2])
		_col.add_child(l)
	var linha := HFlowContainer.new()
	linha.alignment = FlowContainer.ALIGNMENT_CENTER
	linha.add_theme_constant_override("h_separation", 16)
	linha.add_theme_constant_override("v_separation", 14)
	_col.add_child(linha)
	for b in botoes:
		var n := Button.new()
		n.text = b[0]
		n.custom_minimum_size = Vector2(230, 72)
		n.add_theme_font_size_override("font_size", 22)
		n.pressed.connect(b[1])
		linha.add_child(n)
