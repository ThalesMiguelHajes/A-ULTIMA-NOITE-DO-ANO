class_name Interface
extends CanvasLayer
## O pouco que aparece por cima do mundo: o que está ao alcance da mão, as falas,
## o nome de um lugar na primeira visita e, só até a pessoa usar, os controles.
## Nunca diz o que fazer nem para onde ir.

signal botao_usar
signal fala_comecou(quem: String)       # vazio quando ninguém fala

const AMBAR := Color("#e8b75c")
const FRIO := Color("#9fd4cf")
const CLARO := Color("#efe8da")

var jogador: Jogador
var mundo: Mundo
var foco := {}                       # {tela: Vector2, nome, verbo}
var pontos: Array = []               # [{tela, id}]

var _tela := Control.new()
var _lugar := Label.new()
var _legenda := Label.new()
var _quem := Label.new()
var _ajuda := Label.new()
var _botao := Button.new()
var _preto := ColorRect.new()
var _titulo := Label.new()
var _pular := Button.new()
var _pausa := Button.new()
var _menu: Control
var _salvando := 0.0
var _sem_andar := 0.0
var _t := 0.0
var _fila: Array = []
var _falando := false
var foto_aberta: Control


func _ready() -> void:
	_tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tela.draw.connect(_desenhar)
	add_child(_tela)

	_rotulo(_lugar, 46, CLARO)
	_faixa(_lugar, 0.0, 0.0, 120, 190)
	_lugar.modulate.a = 0.0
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
	_estilo(_botao)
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
	_rotulo(_titulo, 58, CLARO)
	_titulo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_titulo.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_titulo.modulate.a = 0.0

	_canto(_pular, "Pular", 170)
	_pular.anchor_left = 1.0
	_pular.anchor_right = 1.0
	_pular.offset_left = -390
	_pular.offset_right = -220
	_pular.visible = false
	_canto(_pausa, "II", 76)
	_pausa.pressed.connect(pausar)
	process_mode = Node.PROCESS_MODE_ALWAYS


## O dedo caiu em cima de um botão visível?
func em_botao(p: Vector2) -> bool:
	return _menu != null or [_botao, _pular, _pausa].any(func(b): return b.visible and b.get_global_rect().has_point(p))


func _canto(b: Button, texto: String, larg: float) -> void:
	b.text = texto
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	_estilo(b, 0.4)
	b.offset_left = 44
	b.offset_right = 44 + larg
	b.offset_top = 28
	b.offset_bottom = 104
	add_child(b)


func _estilo(b: Button, forca := 0.82) -> void:
	for e in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.05, 0.06, 0.08, forca) if e != "pressed" else Color(AMBAR, 0.35)
		sb.border_color = Color(AMBAR, forca)
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(44)
		b.add_theme_stylebox_override(e, sb)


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

## Nome do lugar, só na primeira vez que se chega nele.
func nome_do_lugar(t: String) -> void:
	_lugar.text = t
	var tw := create_tween()
	tw.tween_property(_lugar, "modulate:a", 1.0, 1.0)
	tw.tween_interval(2.0)
	tw.tween_property(_lugar, "modulate:a", 0.0, 1.5)


func titulo(t: String) -> void:
	_titulo.text = t
	var tw := create_tween()
	tw.tween_property(_titulo, "modulate:a", 1.0, 1.2)
	tw.tween_interval(2.2)
	tw.tween_property(_titulo, "modulate:a", 0.0, 1.0)
	await tw.finished


func salvou() -> void:
	_salvando = 2.2


func mostrar_pular(acao: Callable) -> void:
	for c in _pular.pressed.get_connections():
		_pular.pressed.disconnect(c["callable"])
	_pular.visible = acao.is_valid()
	if acao.is_valid():
		_pular.pressed.connect(acao)


## Numa cena, a legenda é dela: nada do mundo passa por cima.
var _cena := false

func em_cena(sim: bool) -> void:
	_cena = sim
	_fechada = false
	_fila.clear()
	_falando = false
	if _tw_fala:
		_tw_fala.kill()
	legenda("", "")
	legenda_no_alto(false)


func legenda(quem: String, texto: String) -> void:
	_quem.text = quem.to_upper()
	_legenda.text = texto
	_legenda.modulate.a = 1.0
	if texto != "":                              # entra de leve, para o olho perceber que trocou
		_legenda.modulate.a = 0.0
		if _tw_fala:
			_tw_fala.kill()
		_tw_fala = create_tween()
		_tw_fala.tween_property(_legenda, "modulate:a", 1.0, 0.18)
	fala_comecou.emit(quem)


func tem_legenda() -> bool:
	return _legenda.text != ""


## Com escolhas na tela, a última frase sobe para o meio.
func legenda_no_alto(sim: bool) -> void:
	_faixa(_quem, 0.5 if sim else 0.76, 0.5 if sim else 0.76, -34, 0)
	_faixa(_legenda, 0.5 if sim else 0.76, 0.5 if sim else 0.76, 0, 100)


## Quanto tempo uma frase fica: dá para ler com calma, uma vez e meia.
static func tempo_de(texto: String) -> float:
	return maxf(2.4, 1.6 + 0.075 * texto.length()) * float(RITMOS[Estado.ritmo][1])


## Uma frase nunca corta a outra: a nova espera a que está na tela terminar.
## Conversas entram inteiras na fila. Dos pensamentos soltos à espera, só o último fica.
func falar(linhas: Array) -> void:
	if _cena or _fechada:
		return
	if linhas.size() == 1 and _fila.any(func(l): return l["texto"] == linhas[0]["texto"]):
		return
	var conversa := linhas.size() > 1 or str(linhas[0]["quem"]) != ""
	if not conversa:
		for k in range(_fila.size() - 1, 0, -1):
			if _fila[k]["quem"] == "" and not _fila[k]["cena"]:
				_fila.remove_at(k)
	for l in linhas:
		var c: Dictionary = l.duplicate()
		c["cena"] = conversa
		_fila.append(c)
	_proxima()


var _tw_fala: Tween
var _fechada := false                # uma cena vai começar: termina o que está na tela e não aceita mais

func _proxima() -> void:
	if _falando or mundo and mundo.inventario and mundo.inventario.aberto():      # com o bolso aberto, a frase espera
		return
	if _fila.is_empty():
		_legenda.text = ""
		_quem.text = ""
		fala_comecou.emit("")
		return
	_falando = true
	_fala_desde = _t
	var l: Dictionary = _fila[0]
	_legenda.text = l["texto"]
	_quem.text = str(l["quem"]).to_upper()
	fala_comecou.emit(str(l["quem"]))
	if _tw_fala:
		_tw_fala.kill()
	_tw_fala = create_tween()
	_legenda.modulate.a = 0.0
	_tw_fala.tween_property(_legenda, "modulate:a", 1.0, 0.2)
	_tw_fala.tween_interval(tempo_de(str(l["texto"])) * (1.0 if l["cena"] else 0.85))      # pensamento solto fica um pouco menos
	_tw_fala.tween_property(_legenda, "modulate:a", 0.0, 0.25)
	_tw_fala.tween_interval(0.15)
	_tw_fala.tween_callback(func():
		_fila.pop_front()
		_falando = false
		_proxima())


var _fala_desde := 0.0

## Já leu: passa para a próxima frase.
func adiantar() -> void:
	if _cena or _fila.is_empty() or not _falando or _t - _fala_desde < 0.2:
		return
	_tw_fala.kill()
	_tw_fala = create_tween()
	_tw_fala.tween_property(_legenda, "modulate:a", 0.0, 0.08)
	_tw_fala.tween_callback(func():
		_fila.pop_front()
		_falando = false
		_proxima())
	_fala_desde = _t


## Com E apertado, as frases de objetos passam em sequência, dando para bater o olho em cada uma. Nas cenas, não.
func _passar_segurando() -> void:
	if _cena or not _falando or get_tree().paused or (mundo.celular != null and mundo.celular.aberto()) or not (Input.is_physical_key_pressed(KEY_E) or Input.is_key_pressed(KEY_E)):
		return
	if _t - _fala_desde > (0.7 + 0.022 * _legenda.text.length()) * float(RITMOS[Estado.ritmo][1]):
		mundo.largar()


## Espera o texto da tela passar, no máximo seg: o que se abriu para mostrar algo fecha junto com ele.
func ate_passar(seg: float, minimo := 0.4) -> void:
	var t := 0.0
	while is_inside_tree() and t < seg and (t < minimo or falando()):
		await get_tree().process_frame
		t += 0.0 if get_tree().paused else get_process_delta_time()


## Espera a conversa que está no ar acabar. Enquanto espera, nada novo entra na fila.
## Com pressa (o fim da noite), só a frase da tela termina.
func calar(pressa := false) -> void:
	_fechada = true
	for k in range(_fila.size() - 1, 0, -1):
		if pressa or not _fila[k]["cena"]:
			_fila.remove_at(k)
	while not _fila.is_empty():
		await get_tree().process_frame
	_fechada = false


func falando() -> bool:
	return not _fila.is_empty()


func _dica(t: String) -> void:
	if _ajuda.text == t:
		return
	_ajuda.text = t
	_ajuda.modulate.a = 0.0
	create_tween().tween_property(_ajuda, "modulate:a", 1.0, 0.5)


func escurecer(ate: float, seg: float) -> Tween:
	var tw := create_tween()
	tw.tween_property(_preto, "color:a", ate, seg)
	return tw


## O flash da câmera.
func clarao() -> void:
	var c := ColorRect.new()
	c.color = Color(1, 0.98, 0.94, 0.95)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	var tw := create_tween()
	tw.tween_property(c, "color:a", 0.0, 0.9).set_ease(Tween.EASE_IN)
	tw.tween_callback(c.queue_free)


## Uma foto na mão, até apertar E, clicar ou tocar de novo.
func mostrar_foto(imagem: Texture2D) -> void:
	if imagem == null:
		return
	fechar_foto(true)
	jogador.livre = false
	jogador.soltar_dedos()
	var papel := ColorRect.new()
	papel.color = Color("#ece7da")
	papel.size = Vector2(500, 520)
	papel.pivot_offset = papel.size / 2
	papel.position = Vector2((_tela.size.x - papel.size.x) / 2, 12)
	papel.rotation = -0.035
	papel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var i := TextureRect.new()
	i.texture = imagem
	i.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	i.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	i.position = Vector2(22, 22)
	i.size = Vector2(456, 418)
	i.mouse_filter = Control.MOUSE_FILTER_IGNORE
	papel.add_child(i)
	var fora := Button.new()                 # quem fecha é mundo.largar(), ou Cenas durante uma cena
	fora.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fora.flat = true
	fora.focus_mode = Control.FOCUS_NONE
	fora.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fora.add_child(papel)
	add_child(fora)
	move_child(fora, _legenda.get_index())
	papel.modulate.a = 0.0
	create_tween().tween_property(papel, "modulate:a", 1.0, 0.25)
	foto_aberta = fora
	_foto_desde = _t
	fora.pressed.connect(fechar_foto.bind(true))


var _foto_desde := 0.0

func fechar_foto(ja := false) -> bool:
	if foto_aberta == null or (not ja and _t - _foto_desde < 0.2):
		return false
	foto_aberta.queue_free()
	foto_aberta = null
	jogador.livre = mundo.jogando and mundo.cenas.ativa == ""
	return true


# ---------------------------------------------------------------- menus

func menu_inicial(continuar: Callable, do_zero: Callable) -> void:
	_preto.color.a = 1.0
	_abrir_menu("A Última Noite do Ano", [["Continuar", continuar], ["Começar do zero", func(): _confirmar(do_zero, func(): menu_inicial(continuar, do_zero))]])
	if Estado.queda != "":
		var l := Label.new()
		_rotulo(l, 20, CLARO)
		l.text = "Da última vez o jogo fechou sozinho.\n%s" % Estado.queda
		l.reparent(_menu.get_child(0))


func pausar() -> void:
	if (_menu and not _menu.is_queued_for_deletion()) or mundo == null:
		return
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var voltar := func(): get_tree().paused = false
	mundo.guardar()
	_abrir_menu("Pausa", [["Voltar", voltar], ["Texto: %s" % RITMOS[Estado.ritmo][0], _trocar_ritmo], ["Salvar e sair", _sair], ["Créditos", _creditos], ["Começar do zero", func(): _confirmar(func():
		get_tree().paused = false
		Estado.recomecar_do_zero()
		get_tree().reload_current_scene(), pausar)]])


const RITMOS := [["normal", 1.0], ["devagar", 1.6], ["espera o meu toque", 1.6]]

func _trocar_ritmo() -> void:
	Estado.ritmo = (Estado.ritmo + 1) % RITMOS.size()
	Estado.guardar_opcoes()
	pausar()


func _creditos() -> void:
	_abrir_menu("Créditos", [["Voltar", pausar]])
	var r := ScrollContainer.new()
	r.custom_minimum_size = Vector2(0, 400)
	r.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var l := Label.new()
	l.text = FileAccess.get_file_as_string("res://dados/creditos.txt")
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("font_size", 18)
	r.add_child(l)
	var col: Control = _menu.get_child(0)
	col.offset_left = 240
	col.offset_right = -240
	col.add_child(r)
	col.move_child(r, 1)


func _sair() -> void:
	mundo.guardar()
	Estado.anotar_sessao(false)
	Estado.passo("")
	get_tree().quit()


func _confirmar(sim: Callable, nao: Callable) -> void:
	_abrir_menu("Apagar tudo que você descobriu?", [["Não", nao], ["Apagar e recomeçar", sim]])


func _abrir_menu(cabeca: String, opcoes: Array) -> void:
	_fechar_menu()
	_menu = ColorRect.new()
	_menu.color = Color(0, 0, 0, 0.7)
	_menu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_menu)
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 380
	col.offset_right = -380
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 22)
	_menu.add_child(col)
	var l := Label.new()
	_rotulo(l, 40, CLARO)
	l.text = cabeca
	l.reparent(col)
	for o in opcoes:
		var b := Button.new()
		b.text = o[0]
		b.custom_minimum_size = Vector2(0, 84)
		b.add_theme_font_size_override("font_size", 28)
		_estilo(b)
		b.pressed.connect(func():
			_fechar_menu()
			o[1].call())
		col.add_child(b)


func _fechar_menu() -> void:
	if _menu:
		_menu.queue_free()
		_menu = null


func _notification(o: int) -> void:
	# saiu do app: a noite espera
	if o == NOTIFICATION_APPLICATION_PAUSED and mundo:
		Estado.passo("")
		mundo.guardar()
		Estado.anotar_sessao(false)
		if mundo.jogando:
			pausar.call_deferred()               # durante o aviso a cena não aceita filhos novos
	elif o == NOTIFICATION_APPLICATION_RESUMED and mundo:
		Estado.anotar_sessao(true, "voltou de outro app")
	elif o == NOTIFICATION_WM_CLOSE_REQUEST and mundo:
		mundo.guardar()
		Estado.anotar_sessao(false)
	elif o == NOTIFICATION_WM_GO_BACK_REQUEST:
		# "voltar" do Android (também é deslizar da beirada): nunca fecha o jogo
		if foto_aberta:
			foto_aberta.pressed.emit()
		elif _menu == null and mundo and mundo.jogando and not (mundo.celular and mundo.celular.aberto()) and not mundo.inventario.aberto():
			pausar.call_deferred()               # durante o aviso a cena não aceita filhos novos


# ---------------------------------------------------------------- controles, uma vez só

func aprendeu(o: String) -> void:
	Estado.dar("sabe-" + o)


func _ensinar(delta: float) -> void:
	if jogador.sentado:
		if jogador.giro_total > 1.2:
			aprendeu("olhar")
		_dica("" if Estado.tem("sabe-olhar") or _preto.color.a > 0.3 else ("Mova o mouse para olhar" if jogador.no_pc else "Arraste na metade direita para olhar"))
		return
	if not mundo.jogando:
		_dica("")
		return
	if jogador.andou > 1.5:
		aprendeu("andar")
	if not Estado.tem("sabe-andar"):
		_sem_andar += delta
		_dica("W A S D para andar" if jogador.no_pc else "Polegar esquerdo para andar")
	else:
		_dica("")


# ---------------------------------------------------------------- desenho

func _process(delta: float) -> void:
	_t += delta
	_salvando -= delta
	if jogador == null or mundo == null:
		return
	_ensinar(delta)
	_passar_segurando()
	# com o celular na mão, a fala vai para o lado livre da tela
	var na_mao: bool = mundo.celular != null and mundo.celular.aberto()
	for l: Label in [_legenda, _quem]:
		l.offset_left = 60 if na_mao else 300
		l.offset_right = -(_tela.size.x * 0.42) if na_mao else -300.0
	_pausa.visible = mundo.jogando and (jogador.livre or _cena)
	_botao.visible = not _cena and not foco.is_empty() and jogador.livre and not jogador.no_pc
	if not foco.is_empty():
		_botao.text = foco["verbo"]
	_tela.queue_redraw()


## O sinal de que dá para passar: a frase, a aproximação ou a foto.
func _desenhar_passar() -> void:
	var de_perto := jogador.de_perto() or foto_aberta != null
	if not (jogador.livre or de_perto) or not (falando() and not _cena and _t - _fala_desde > 0.6 or foto_aberta != null and _t - _foto_desde > 0.6 and not falando()):
		return
	var fonte := ThemeDB.fallback_font
	var o := Vector2(_tela.size.x / 2, _tela.size.y * 0.76 + 112 + sin(_t * 4.0) * 2.5)
	if jogador.no_pc:
		_tela.draw_string_outline(fonte, o + Vector2(-13, 8), "[E]", HORIZONTAL_ALIGNMENT_LEFT, -1, 19, 7, Color(0, 0, 0, 0.8))
		_tela.draw_string(fonte, o + Vector2(-13, 8), "[E]", HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Color(AMBAR, 0.9))
	else:
		_tela.draw_colored_polygon([o + Vector2(-11, -6), o + Vector2(11, -6), o + Vector2(0, 7)], Color(AMBAR, 0.85))


func _desenhar() -> void:
	if jogador == null:
		return
	_desenhar_passar()
	if not jogador.livre:
		return
	var fonte := ThemeDB.fallback_font
	for p in pontos:
		_tela.draw_circle(p["tela"], 4.0, Color(CLARO, 0.45))
	if not foco.is_empty():
		var c: Vector2 = foco["tela"]
		_tela.draw_arc(c, 22.0 + sin(_t * 4.0) * 2.0, 0, TAU, 32, Color(AMBAR, 0.9), 2.5, true)
		_tela.draw_circle(c, 4.0, AMBAR)
		if not falando():
			var nome: String = ("[E]  " if jogador.no_pc else "") + str(foco["nome"])
			var larg := fonte.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
			var pos := Vector2(clampf(c.x - larg / 2, 16, _tela.size.x - larg - 16), c.y + 58)
			_tela.draw_string_outline(fonte, pos, nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 9, Color(0, 0, 0, 0.85))
			_tela.draw_string(fonte, pos, nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, CLARO)
	if _salvando > 0.0:                          # bateria enchendo
		var o := Vector2(_tela.size.x / 2 - 40, 60)
		var a := minf(_salvando, 1.0)
		_tela.draw_rect(Rect2(o, Vector2(74, 34)), Color(CLARO, a), false, 3.0)
		_tela.draw_rect(Rect2(o + Vector2(76, 10), Vector2(6, 14)), Color(CLARO, a))
		_tela.draw_rect(Rect2(o + Vector2(5, 5), Vector2(64 * clampf((2.2 - _salvando) / 1.2, 0, 1), 24)), Color(FRIO, a))
	if mundo.jogando and not Estado.tem("sabe-andar") and not jogador.no_pc and jogador.dir_origem == Vector2.INF:
		var g := Vector2(210, _tela.size.y - 190)
		var p := 0.5 + 0.5 * sin(_t * 4.0)
		_tela.draw_arc(g, Jogador.RAIO_DIRECIONAL, 0, TAU, 48, Color(FRIO, 0.3 + 0.4 * p), 3.0, true)
		_tela.draw_circle(g + Vector2(0, -34.0 * p), 36.0, Color(FRIO, 0.4))
	if jogador.dir_origem != Vector2.INF:
		var o := jogador.dir_origem
		_tela.draw_arc(o, Jogador.RAIO_DIRECIONAL, 0, TAU, 48, Color(CLARO, 0.35), 3.0, true)
		_tela.draw_circle(o + (jogador.dir_ponta - o).limit_length(Jogador.RAIO_DIRECIONAL), 36.0, Color(CLARO, 0.35))
