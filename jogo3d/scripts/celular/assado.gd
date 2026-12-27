extends Control
## Desenha um controle parado uma vez só, numa textura, e depois mostra a textura.
## Um desenho com centenas de traços passa a custar um desenho por quadro, é cortado
## no próprio limite e continua liso quando gira.

static var _material: ShaderMaterial

var conteudo: Control
var margem := 0.0                            # sobra em volta, para a sombra
var _vp := SubViewport.new()


func _init(c: Control, sobra := 0.0) -> void:
	conteudo = c
	margem = sobra
	size = c.size
	mouse_filter = MOUSE_FILTER_IGNORE
	_vp.transparent_bg = true
	_vp.disable_3d = true
	_vp.gui_disable_input = true
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	_vp.add_child(c)
	c.position = Vector2(sobra, sobra)
	add_child(_vp)
	if _material == null:                    # a textura vem multiplicada pelo alfa
		var s := Shader.new()
		s.code = "shader_type canvas_item; void fragment() { vec4 t = texture(TEXTURE, UV); COLOR = vec4(t.a > 0.001 ? t.rgb / t.a : vec3(0.0), t.a); }"
		_material = ShaderMaterial.new()
		_material.shader = s
	material = _material


func _enter_tree() -> void:
	# nítido também em telas com mais pontos que a base 1280x720
	var nitidez := clampf(get_viewport().get_final_transform().get_scale().x, 1.0, 2.5)
	var t := size + Vector2(margem, margem) * 2.0
	_vp.size = Vector2i((t * nitidez).ceil())
	_vp.size_2d_override = Vector2i(t.ceil())
	_vp.size_2d_override_stretch = true


func _draw() -> void:
	var t := Vector2(_vp.size_2d_override)
	draw_texture_rect(_vp.get_texture(), Rect2(-Vector2(margem, margem), t), false)
