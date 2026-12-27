extends "tela.gd"
## Lista de contatos e conversa. O ritmo das respostas vem de Celular.

const LARG_BALAO := 286.0
const ALT_BANDEJA := 3.45 * 80.0             # a partir daí os assuntos rolam

var contato := ""                            # "" = lista
var _rol: Rolagem
var _bandeja: Rolagem
var _quem: Label
var _mostrados := 0                          # balões já montados
var _y := 0.0
var _ultimo_de := ""
var _pontos: Control
var _t := 0.0
var _tw_bandeja: Tween


func montar() -> void:
	limpar()
	_pontos = null
	add_child(Base.desenho(size, func(ci: Control) -> void:
		ci.draw_rect(Rect2(Vector2.ZERO, ci.size), Base.FUNDO)
		Base.luz(ci, Vector2(ci.size.x * 0.5, ci.size.y * 1.05), Vector2(ci.size.x, 300), Color(0.25, 0.42, 0.47, 0.22))))
	if contato == "":
		_lista()
	else:
		_conversa()


func voltar() -> bool:
	if contato == "":
		return false
	contato = ""
	montar()
	return true


func atualizar() -> void:
	if contato == "":
		montar()
	else:
		_por_novos(true)
		_assuntos()


# ---------------------------------------------------------------- lista

func _lista() -> void:
	add_child(_botao_voltar(Vector2(4, 40)))
	var t := Base.rotulo("Mensagens", 32, Base.TEXTO, Base.FORTE_F)
	t.position = Vector2(74, 56)
	add_child(t)
	_rol = Rolagem.new()
	_rol.position = Vector2(0, 118)
	_rol.size = Vector2(size.x, size.y - 118)
	add_child(_rol)
	var y := 0.0
	for c in cel.contatos_em_ordem():
		var nome: String = Estado.dados["contatos"][c]["nome"]
		var nova: bool = cel.nao_lida(c)
		var digitando: bool = cel.digitando(c)
		var l := Base.desenho(Vector2(size.x, 98), func(ci: Control) -> void:
			Base.avatar(ci, Vector2(50, 49), 30, c, nome)
			ci.draw_line(Vector2(94, 97), Vector2(ci.size.x - 20, 97), Color(1, 1, 1, 0.07), 1.0)
			if nova:
				ci.draw_circle(Vector2(ci.size.x - 30, 65), 8, Base.AMBAR, true, -1.0, true))
		l.position.y = y
		var larg := size.x - 116
		var n := Base.linha(nome, larg, 24, Base.TEXTO, Base.FORTE_F)
		n.position = Vector2(94, 19)
		l.add_child(n)
		var p := Base.linha("digitando…" if digitando else cel.ultimo_texto(c), larg - 26, 22,
			Base.FRIO if digitando else (Base.TEXTO if nova else Base.FRACO))
		p.position = Vector2(94, 51)
		l.add_child(p)
		_rol.conteudo.add_child(Base.tocavel(l, "contato_" + c, func(): cel.abrir_conversa(c)))
		y += 98
	_rol.conteudo.size = Vector2(size.x, y + 20)


# ------------------------------------------------------------- conversa

func _conversa() -> void:
	var info: Dictionary = Estado.dados["contatos"][contato]
	_rol = Rolagem.new()
	_rol.position = Vector2(0, 122)
	_rol.size = Vector2(size.x, size.y - 122)
	add_child(_rol)
	_bandeja = Rolagem.new()
	_bandeja.position = Vector2(0, size.y)
	_bandeja.size = Vector2(size.x, 0)
	add_child(_bandeja)
	var topo := Base.placa(Vector2(size.x, 122), Base.caixa(Base.PLACA, 0))
	add_child(topo)
	topo.add_child(Base.desenho(topo.size, func(ci: Control) -> void:
		Base.avatar(ci, Vector2(92, 82), 25, contato, info["nome"])
		ci.draw_line(Vector2(0, 121.5), Vector2(ci.size.x, 121.5), Color(1, 1, 1, 0.08), 1.0)))
	add_child(_botao_voltar(Vector2(-4, 46)))
	var n := Base.linha(info["nome"], size.x - 142, 24, Base.TEXTO, Base.FORTE_F)
	n.position = Vector2(128, 53)
	add_child(n)
	_quem = Base.linha("", size.x - 142, 22, Base.FRACO)
	_quem.position = Vector2(128, 81)
	add_child(_quem)
	_mostrados = 0
	_y = 16.0
	_ultimo_de = ""
	_por_novos(false)
	_assuntos(false)
	_rol.ir_ao_fim(false)


func _por_novos(anima: bool) -> void:
	var h: Array = Estado.historico.get(contato, [])
	var ate: int = cel.visiveis(contato)
	if _pontos:
		_y -= _pontos.size.y + 10
		_pontos.free()
		_pontos = null
	while _mostrados < ate:
		var m: Dictionary = h[_mostrados]
		_mostrados += 1
		var no := _data(m["texto"]) if m["de"] == "data" else _balao(m["texto"], m["de"] == "eu")
		if anima:
			no.modulate.a = 0.0
			no.pivot_offset = Vector2(no.size.x if m["de"] == "eu" else 0.0, no.size.y)
			no.scale = Vector2(0.88, 0.88)
			var tw := no.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.tween_property(no, "modulate:a", 1.0, 0.16)
			tw.tween_property(no, "scale", Vector2.ONE, 0.2)
	var digitando: bool = cel.digitando(contato)
	_quem.text = "digitando…" if digitando else cel.sobre(contato, 0)
	_quem.add_theme_color_override("font_color", Base.FRIO if digitando else Base.FRACO)
	if digitando:
		if _ultimo_de != "outro":
			_y += 8
			_ultimo_de = "outro"
		_pontos = Base.desenho(Vector2(84, 46), _desenhar_pontos)
		_pontos.position = Vector2(16, _y)
		_rol.conteudo.add_child(_pontos)
		_y += 56
	_rol.conteudo.size = Vector2(size.x, _y + 8)
	_rol.ir_ao_fim(anima)


func _balao(texto: String, eu: bool) -> Control:
	var de := "eu" if eu else "outro"
	if _ultimo_de != "" and _ultimo_de != de:
		_y += 8
	var solto := _ultimo_de != de             # primeiro de um grupo: canto marcado
	_ultimo_de = de
	var larg := minf(LARG_BALAO, ceilf(Base.TEXTO_F.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x) + 2)
	var t := Base.paragrafo(texto, larg, 23, Color("#eaf2f1") if eu else Base.TEXTO)
	t.position = Vector2(16, 8)
	var s := Base.caixa(Base.MEU if eu else Base.PLACA_CLARA, 21)
	if solto:
		if eu:
			s.corner_radius_top_right = 5
		else:
			s.corner_radius_top_left = 5
	var p := Base.placa(t.size + Vector2(32, 18), s)
	p.add_child(t)
	p.position = Vector2(size.x - 16 - p.size.x if eu else 16.0, _y)
	_rol.conteudo.add_child(p)
	_y += p.size.y + 6
	return p


func _data(texto: String) -> Control:
	_y += 14
	var l := Base.rotulo(texto, 22, Base.FRACO)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.position = Vector2(0, _y)
	l.size = Vector2(size.x, 28)
	var larg := Base.TEXTO_F.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
	l.draw.connect(func():
		for lado in [-1.0, 1.0]:
			var x: float = l.size.x / 2 + lado * (larg / 2 + 12)
			l.draw_line(Vector2(x, 14), Vector2(x + lado * 200, 14), Color(1, 1, 1, 0.1), 1.0))
	_rol.conteudo.add_child(l)
	_y += 44
	_ultimo_de = ""
	return l


func _desenhar_pontos(ci: Control) -> void:
	var s := Base.caixa(Base.PLACA_CLARA, 21)
	ci.draw_style_box(s, Rect2(Vector2.ZERO, ci.size))
	for i in 3:
		var a := 0.5 + 0.5 * sin(_t * 6.0 - i * 0.9)
		ci.draw_circle(Vector2(26 + i * 16, 23 - a * 3.0), 4.6, Color(Base.TEXTO, 0.3 + 0.6 * a), true, -1.0, true)


func _process(delta: float) -> void:
	_t += delta
	if _pontos:
		_pontos.queue_redraw()


# ------------------------------------------------------------- assuntos

func _assuntos(anima := true) -> void:
	for c in _bandeja.conteudo.get_children():
		_bandeja.conteudo.remove_child(c)
		c.queue_free()
	var lista: Array = [] if cel.respondendo(contato) else Estado.assuntos(contato)
	var y := 14.0
	var larg := size.x - 32
	for m in lista:
		var alt := maxf(Base.MINIMO, Base.altura(m["eu"], larg - 40, 23) + 16)
		var b := Base.placa(Vector2(larg, alt), Base.caixa(Color("#16282d"), 24, 2, Color("#4b8088")))
		b.position = Vector2(16, y)
		var t := Base.paragrafo(m["eu"], larg - 40, 23, Color("#d5ebe9"))
		t.position = Vector2(20, (alt - t.size.y) / 2)
		b.add_child(t)
		_bandeja.conteudo.add_child(Base.tocavel(b, "assunto_" + str(m["id"]), func(): cel.enviar(contato, m["id"])))
		y += alt + 8
	y = 0.0 if lista.is_empty() else y + 14
	_bandeja.conteudo.size = Vector2(size.x, y)
	_bandeja.ir_para(0, false)
	var alvo := minf(y, ALT_BANDEJA)
	if _tw_bandeja:
		_tw_bandeja.kill()
	if anima and not is_equal_approx(alvo, _bandeja.size.y):
		_tw_bandeja = anim().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_tw_bandeja.tween_method(_altura_bandeja, _bandeja.size.y, alvo, 0.24)
	else:
		_altura_bandeja(alvo)


func _altura_bandeja(a: float) -> void:
	_bandeja.size.y = a
	_bandeja.position.y = size.y - a
	_rol.size.y = size.y - a - 122
	_rol.ir_ao_fim(false)
