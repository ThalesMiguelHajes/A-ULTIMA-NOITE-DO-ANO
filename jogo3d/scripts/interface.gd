class_name Interface
extends CanvasLayer
## Tudo que aparece por cima do 3D. De propósito, quase nada:
##  topo    a intenção atual do protagonista (sempre visível)
##  meio    um ponto nas coisas que dá para usar; anel e nome na que está em foco
##  baixo   legenda curta, ajuda e o direcional sob o polegar

signal botao_usar

const AMBAR := Color("#e8b75c")
const FRIO := Color("#9fd4cf")
const CLARO := Color("#efe8da")

var jogador: Jogador
var foco := {}                       # {tela: Vector2, nome, perto, eletrico}
var pontos: Array = []               # [{tela, eletrico}]
var seta := Vector2.INF              # alvo da última ajuda, em tela (ou direção)
var seta_fora := false
var ensina_andar := false             # mostra onde fica o direcional

var _tela := Control.new()
var _intencao := Label.new()
var _legenda := Label.new()
var _quem := Label.new()
var _ajuda := Label.new()
var _botao := Button.new()
var _preto := ColorRect.new()
var _final := VBoxContainer.new()
var _t := 0.0
var _fila: Array = []
var _falando := false


func _ready() -> void:
	_tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tela.draw.connect(_desenhar)
	add_child(_tela)

	_rotulo(_intencao, 31, CLARO)
	_faixa(_intencao, 0.0, 0.0, 30, 80)
	_intencao.offset_left = 100
	_intencao.offset_right = -100
	_rotulo(_quem, 20, AMBAR)
	_faixa(_quem, 0.76, 0.76, -34, 0)
	_rotulo(_legenda, 30, CLARO)
	_faixa(_legenda, 0.76, 0.76, 0, 100)
	_rotulo(_ajuda, 27, FRIO)
	_faixa(_ajuda, 0.0, 0.0, 84, 130)
	_ajuda.modulate.a = 0.0

	_botao.visible = false
	_botao.focus_mode = Control.FOCUS_NONE
	_botao.add_theme_font_size_override("font_size", 26)
	for e in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.05, 0.06, 0.08, 0.82) if e != "pressed" else Color(AMBAR, 0.35)
		sb.border_color = Color(AMBAR, 0.8)
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(44)
		_botao.add_theme_stylebox_override(e, sb)
	_botao.anchor_left = 1.0
	_botao.anchor_right = 1.0
	_botao.anchor_top = 1.0
	_botao.anchor_bottom = 1.0
	_botao.offset_left = -270
	_botao.offset_right = -60
	_botao.offset_top = -170
	_botao.offset_bottom = -82
	_botao.pressed.connect(func(): botao_usar.emit())
	add_child(_botao)

	_preto.color = Color.BLACK
	_preto.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_preto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_preto)
	move_child(_preto, 0)


func _rotulo(l: Label, tam: int, cor: Color) -> void:
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	l.add_theme_constant_override("outline_size", 9)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)


func _faixa(c: Control, a: float, b: float, topo: float, base: float) -> void:
	c.anchor_right = 1.0
	c.anchor_top = a
	c.anchor_bottom = b
	c.offset_left = 300
	c.offset_right = -300
	c.offset_top = topo
	c.offset_bottom = base


# ---------------------------------------------------------------- textos

func intencao(t: String) -> void:
	if _intencao.text == t:
		return
	var tw := create_tween()
	tw.tween_property(_intencao, "modulate:a", 0.0, 0.25)
	tw.tween_callback(func(): _intencao.text = t)
	tw.tween_property(_intencao, "modulate:a", 1.0, 0.5)


func falar(linhas: Array) -> void:
	# um toque novo troca o comentário antigo em vez de empilhar
	if linhas.size() == 1 and _fila.size() <= 1 and not _fila.any(func(l): return l.get("cena", false)):
		_fila.clear()
		_falando = false
	for l in linhas:
		var c: Dictionary = l.duplicate()
		c["cena"] = linhas.size() > 1
		_fila.append(c)
	_proxima()


var _tw_fala: Tween

func _proxima() -> void:
	if _falando:
		return
	if _fila.is_empty():
		_legenda.text = ""
		_quem.text = ""
		return
	_falando = true
	var l: Dictionary = _fila[0]
	_legenda.text = l["texto"]
	_quem.text = str(l["quem"]).to_upper()
	if _tw_fala:
		_tw_fala.kill()
	_tw_fala = create_tween()
	_legenda.modulate.a = 0.0
	_tw_fala.tween_property(_legenda, "modulate:a", 1.0, 0.2)
	_tw_fala.tween_interval(1.5 + 0.05 * str(l["texto"]).length())
	_tw_fala.tween_property(_legenda, "modulate:a", 0.0, 0.25)
	_tw_fala.tween_callback(func():
		_fila.pop_front()
		_falando = false
		_proxima())


func falando() -> bool:
	return not _fila.is_empty()


func ajudar(t: String) -> void:
	_ajuda.text = t
	create_tween().tween_property(_ajuda, "modulate:a", 1.0 if t != "" else 0.0, 0.5)


func escurecer(ate: float, seg: float) -> Tween:
	var tw := create_tween()
	tw.tween_property(_preto, "color:a", ate, seg)
	return tw


func tela_final(titulo: String, texto: String, de_novo: Callable) -> void:
	_intencao.text = ""
	ajudar("")
	_final.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_final.offset_left = 280
	_final.offset_right = -280
	_final.alignment = BoxContainer.ALIGNMENT_CENTER
	_final.add_theme_constant_override("separation", 26)
	add_child(_final)
	for p in [[titulo, 46, AMBAR], [texto, 27, CLARO]]:
		var l := Label.new()
		_rotulo(l, p[1], p[2])
		l.text = p[0]
		l.reparent(_final)
	var b := Button.new()
	b.text = "Jogar de novo"
	b.custom_minimum_size = Vector2(0, 92)
	b.add_theme_font_size_override("font_size", 28)
	b.pressed.connect(de_novo)
	_final.add_child(b)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


# ---------------------------------------------------------------- desenho

func _process(delta: float) -> void:
	_t += delta
	var perto: bool = not foco.is_empty() and foco["perto"]
	_botao.visible = perto and not falando() and jogador != null and jogador.livre and not jogador.no_pc
	if perto:
		_botao.text = foco["verbo"]
	_tela.queue_redraw()


func _desenhar() -> void:
	if jogador == null or not jogador.livre:
		return
	var fonte := ThemeDB.fallback_font
	for p in pontos:
		_tela.draw_circle(p["tela"], 5.0, Color(FRIO if p["eletrico"] else CLARO, 0.55))
	if not foco.is_empty() and not falando():
		var c: Vector2 = foco["tela"]
		var cor := FRIO if foco["eletrico"] else AMBAR
		_tela.draw_arc(c, 24.0 + sin(_t * 4.0) * 2.0, 0, TAU, 32, Color(cor, 0.95), 3.0, true)
		_tela.draw_circle(c, 5.0, cor)
		var nome: String = foco["nome"]
		if not foco["perto"]:
			nome += " · chegue mais perto"
		elif jogador.no_pc:
			nome = "[E]  " + nome
		var larg := fonte.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		var pos := Vector2(clampf(c.x - larg / 2, 16, _tela.size.x - larg - 16), c.y + 62)
		_tela.draw_string_outline(fonte, pos, nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 9, Color(0, 0, 0, 0.85))
		_tela.draw_string(fonte, pos, nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, CLARO)
	if seta != Vector2.INF:
		_desenhar_seta()
	if ensina_andar and jogador.dir_origem == Vector2.INF:
		var g := Vector2(210, _tela.size.y - 190)
		var p := 0.5 + 0.5 * sin(_t * 4.0)
		_tela.draw_arc(g, Jogador.RAIO_DIRECIONAL, 0, TAU, 48, Color(FRIO, 0.4 + 0.5 * p), 4.0, true)
		_tela.draw_circle(g + Vector2(0, -34.0 * p), 36.0, Color(FRIO, 0.5))
	if jogador.dir_origem != Vector2.INF:
		var o := jogador.dir_origem
		_tela.draw_arc(o, Jogador.RAIO_DIRECIONAL, 0, TAU, 48, Color(CLARO, 0.35), 3.0, true)
		_tela.draw_circle(o + (jogador.dir_ponta - o).limit_length(Jogador.RAIO_DIRECIONAL), 36.0, Color(CLARO, 0.35))


func _desenhar_seta() -> void:
	var c := _tela.size / 2
	var pulso := 0.6 + 0.4 * sin(_t * 5.0)
	if not seta_fora:
		_tela.draw_arc(seta, 44.0 + pulso * 10.0, 0, TAU, 40, Color(FRIO, 0.4 + 0.4 * pulso), 4.0, true)
		return
	var d := (seta - c).normalized()
	var borda := c + Vector2(d.x * (c.x - 56), d.y * (c.y - 150))
	var lado := d.orthogonal()
	_tela.draw_colored_polygon(PackedVector2Array([borda + d * 26, borda - d * 14 + lado * 22, borda - d * 14 - lado * 22]), Color(FRIO, 0.4 + 0.5 * pulso))
