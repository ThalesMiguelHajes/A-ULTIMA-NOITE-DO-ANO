class_name Lanterna
extends CanvasLayer
## A luz do celular. Precisa da bateria nova (gaveta de perdidos da recepção). Um botão na tela, ou a tecla F.
## Quem quiser saber se está acesa: mundo.lanterna_acesa().

const Base := preload("res://scripts/celular/base.gd")
const TAM := 76.0

var mundo: Mundo
var botao: Control
var _luz: SpotLight3D
var _volta := OmniLight3D.new()       # o que rebate nas paredes: sem isto, fora do facho é tinta preta
var _bateria: Node3D
var _gaveta: Node3D
var _perdidos: Node3D
var _gaveta_quieta := Vector3.ZERO
var _mexendo := false


func _ready() -> void:
	layer = 19                           # por baixo do celular aberto
	_luz = mundo._lanterna
	_luz.light_color = Color("#f3f6ff")
	_luz.light_energy = 2.3
	_luz.spot_range = 15.0
	_luz.spot_angle = 31.0
	_luz.spot_angle_attenuation = 0.75
	_luz.spot_attenuation = 0.5
	_luz.position = Vector3(0.14, -0.16, 0.05)
	_luz.shadow_enabled = Comodos.SOMBRAS
	_luz.shadow_opacity = 0.9
	_volta.light_color = Color("#dfe6f2")
	_volta.light_energy = 0.16
	_volta.omni_range = 4.5
	_volta.position = Vector3(0, 0, -0.9)
	_volta.visible = false
	mundo.jogador.camera.add_child(_volta)
	botao = Base.desenho(Vector2(TAM, TAM), _desenhar)
	botao.name = "botao_lanterna"
	botao.visible = false
	add_child(botao)
	mundo.celular.lanterna_mudou.connect(func(_l): botao.queue_redraw())
	Estado.recomecou.connect(func(): if _bateria: _bateria.visible = false)
	var balcao: Node = mundo.recepcao.find_child("gaveta", true, false)
	if balcao is Node3D:
		_gaveta = balcao
		_gaveta_quieta = _gaveta.position
		_perdidos = Pecas.por(_gaveta, "arquitetura/perdidos_gaveta", Vector3(0, 0.020, 0))
		Comodos._sem_sombra(_perdidos)
		_perdidos.visible = false
		_bateria = Pecas.por(_gaveta, "arquitetura/bateria_celular", Vector3(0.14, 0.020, 0.25), 24)
		_bateria.visible = false


func pode() -> bool:
	return Estado.tem("lanterna") and mundo.jogando and mundo.celular._botao_ligado and not mundo.celular.aberto() and mundo.cenas.ativa == ""


func trocar() -> void:
	if pode():
		mundo.celular.lanterna(not mundo.celular.lanterna_ligada)
		mundo.sons.toca("lanterna" if ResourceLoader.exists("res://sons/lanterna.ogg") else "examinar")


## A gaveta de achados e perdidos: guarda-chuva, óculos e a bateria.
func abrir_gaveta() -> void:
	var m := mundo
	var nova := not Estado.fatos.has("leva-lanterna")
	var foto := false
	if Estado.dar("lanterna"):
		m.pensa("Guarda-chuva, óculos… e uma bateria que serve no meu celular. A lanterna voltou.")
	elif not Inventario.leva("foto-vale"):
		foto = true
		m.pensa(("A bateria, outra vez na gaveta. E embaixo" if nova else "Embaixo") + " dos óculos, uma foto velha do vale. Ninguém vem buscar. Então vim eu.")
	else:
		m.pensa("Guarda-chuva, óculos, um chaveiro velho. Ninguém volta por causa de um guarda-chuva.")
	m.pegar("lanterna")
	if foto:
		m.pegar("foto-vale")
	if _gaveta == null or _mexendo:
		return
	_mexendo = true
	m.sons.toca("gaveta")
	_bateria.visible = nova
	_perdidos.visible = true
	await _correr(-0.30).finished
	await m.ui.ate_passar(4.0)
	_bateria.visible = false
	await _correr(0.0).finished
	_perdidos.visible = false
	_mexendo = false


func _correr(quanto: float) -> Tween:
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(_gaveta, "position", _gaveta_quieta + Vector3(0, 0, quanto), 0.45)
	return tw


func _process(_delta: float) -> void:
	_volta.visible = mundo.lanterna_acesa()
	var ve := pode()
	if botao.visible != ve:
		botao.visible = ve
		botao.queue_redraw()
	if ve:                                   # na coluna do celular, deixando um lugar entre os dois
		botao.position = mundo.celular._botao.position + Vector2(0, (TAM + 8) * 2)


func _input(ev: InputEvent) -> void:
	if not pode():
		return
	if ev is InputEventKey:
		if ev.pressed and not ev.echo and (Cenas.tecla_de(ev) == KEY_F or ev.keycode == KEY_F):
			trocar()
			get_viewport().set_input_as_handled()
		return
	if not (ev is InputEventScreenTouch or ev is InputEventMouseButton) or not ev.pressed:
		return
	if ev is InputEventMouseButton and (ev.button_index != MOUSE_BUTTON_LEFT or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED):
		return
	if not botao.get_global_rect().has_point(ev.position):
		return
	if ev.device != InputEvent.DEVICE_ID_EMULATION:     # o mesmo dedo chega duas vezes: vale o de verdade
		trocar()
	get_viewport().set_input_as_handled()


func _desenhar(ci: Control) -> void:
	var c := ci.size / 2
	if mundo.celular.lanterna_ligada:
		Base.luz(ci, c, Vector2(92, 92), Color(Base.AMBAR, 0.35))
		ci.draw_circle(c, 27, Color(Base.AMBAR, 0.92), true, -1.0, true)
		Base.icone(ci, "lanterna", c, 18, Color("#2a1f0e"))
	else:
		ci.draw_circle(c, 27, Color(0.04, 0.06, 0.08, 0.5), true, -1.0, true)
		ci.draw_circle(c, 27, Color(1, 1, 1, 0.16), false, 1.5, true)
		Base.icone(ci, "lanterna", c, 18, Color(Base.TEXTO, 0.85))
	if mundo.jogador.no_pc:
		var f := ThemeDB.fallback_font
		ci.draw_string(f, c + Vector2(20, 30), "F", HORIZONTAL_ALIGNMENT_CENTER, 16, 15, Color(Base.TEXTO, 0.8))
