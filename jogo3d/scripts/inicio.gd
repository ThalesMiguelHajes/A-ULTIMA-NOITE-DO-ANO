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

const PASTAS := ["arquitetura", "exterior", "objetos", "personagens"]

var _col := VBoxContainer.new()
static var _prontos := []                    # segura o que já foi preparado até a pousada estar de pé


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
	if OS.has_feature("mobile") or "--preparar" in OS.get_cmdline_user_args():
		var conta := _tela("Preparando a pousada", "Na primeira vez pode levar alguns minutos. Não feche o jogo: nas próximas ele abre bem mais rápido.", [], true)
		await _desenhar()                    # o aviso aparece antes de o trabalho pesado começar
		if RenderingServer.get_current_rendering_method() == "mobile":
			await _preparar(conta)
		conta.text = "Quase lá…"
		await _desenhar()
	Estado.passo("montar a pousada")
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://cenas/mundo.tscn")


func _desenhar() -> void:
	for i in 2:
		await RenderingServer.frame_post_draw


## Em Vulkan, cada tipo de material é preparado na primeira vez que aparece, e no PowerVR um de cada vez.
## Tudo junto no primeiro quadro, a tela fica parada por minutos: aqui aparece um por quadro, atrás do aviso.
func _preparar(conta: Label) -> void:
	var fundo := ColorRect.new()              # tapa o 3D, por baixo do aviso
	fundo.color = FUNDO
	add_child(fundo)
	move_child(fundo, 0)
	fundo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var palco := Node3D.new()
	add_child(palco)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled = true
	var we := WorldEnvironment.new()
	we.environment = env
	var olho := Camera3D.new()
	var lampada := OmniLight3D.new()
	lampada.omni_range = 20.0
	for n: Node in [we, olho, lampada, DirectionalLight3D.new()]:
		palco.add_child(n)
	var modelos := []
	for p: String in PASTAS:
		for m in ResourceLoader.list_directory("res://modelos/" + p):
			if m.ends_with(".glb"):
				modelos.append("res://modelos/%s/%s" % [p, m])
	for m in ResourceLoader.list_directory("res://externos"):
		modelos.append("res://externos/%s/%s.glb" % [m.trim_suffix("/"), m.trim_suffix("/")])
	var vistos := {}
	for i in modelos.size():
		conta.text = "%d%%" % (100 * i / modelos.size())
		if not ResourceLoader.exists(modelos[i]):
			continue
		Estado.passo("preparar %d de %d, %s" % [i + 1, modelos.size(), modelos[i].get_file()])
		var cena: PackedScene = load(modelos[i])
		_prontos.append(cena)
		var no: Node3D = cena.instantiate()
		Pecas.vestir(no)
		var novo := false
		for g: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
			for s in g.mesh.get_surface_count():
				var tipo := _tipo(g, s)
				if not vistos.has(tipo):
					vistos[tipo] = true
					novo = true
		if not novo:
			no.free()
			continue
		palco.add_child(no)
		no.position = Vector3(0, 0, -6)
		for g: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
			g.extra_cull_margin = 50.0            # conta como à vista, esteja onde estiver
		await _desenhar()
		no.queue_free()
	palco.queue_free()


## Dois pedaços do mesmo tipo usam o mesmo preparo: formato da malha e recursos ligados no material.
static func _tipo(g: MeshInstance3D, s: int) -> String:
	var m := g.get_active_material(s)
	var t := str(g.mesh.surface_get_format(s)) if g.mesh is ArrayMesh else g.mesh.get_class()
	if m is ShaderMaterial:
		return t + (m.shader.resource_path if m.shader else "")
	if m is BaseMaterial3D:
		for p in ["shading_mode", "transparency", "cull_mode", "blend_mode", "depth_draw_mode", "vertex_color_use_as_albedo", "normal_enabled", "emission_enabled", "billboard_mode", "uv1_triplanar", "texture_filter"]:
			t += " %s" % m.get(p)
		for p in ["albedo_texture", "roughness_texture", "metallic_texture", "emission_texture", "normal_texture"]:
			t += " 1" if m.get(p) else " 0"
	return t


## Devolve o último texto da tela.
func _tela(titulo: String, texto: String, botoes: Array, porcento := false) -> Label:
	var ultimo: Label
	if _col.is_inside_tree():
		_col.queue_free()
		_col = VBoxContainer.new()
	add_child(_col)
	_col.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_col.offset_left = 150
	_col.offset_right = -150
	_col.alignment = BoxContainer.ALIGNMENT_CENTER
	_col.add_theme_constant_override("separation", 22)
	for x in [[titulo, 36, AMBAR], [texto, 23, CLARO]] + ([["", 30, AMBAR]] if porcento else []):
		var l := Label.new()
		l.text = x[0]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size", x[1])
		l.add_theme_color_override("font_color", x[2])
		_col.add_child(l)
		ultimo = l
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
	return ultimo
