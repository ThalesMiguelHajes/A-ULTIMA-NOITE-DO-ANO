extends "tela.gd"
## Mesa com as pistas espalhadas. Tocar levanta uma; "Ligar" deixa o fio preso
## nela, à espera de outra.

const Carta := preload("carta.gd")
const PASSO := Vector2(222, 252)
const INICIO := Vector2(112, 46)

var _rol: Rolagem
var _fios: Control
var _cartoes := {}                           # id -> Carta
var _aberta: Control                         # pista levantada
var _faixa: Control                          # "ligando" embaixo
var _de := ""                                # pista com o fio na mão
var _ponta := Vector2.ZERO                   # ponta solta do fio, na mesa
var _solta := 1.0                            # 1 pendurada, 0 esticada
var _fio_a := 1.0
var _cena := false                           # não aceita toque
var _t := 0.0


func _init() -> void:
	super()
	deitada = true


func montar() -> void:
	limpar()
	_aberta = null
	_faixa = null
	_de = ""
	_cena = false
	_cartoes = {}
	add_child(Base.desenho(size, func(ci: Control) -> void:
		ci.draw_rect(Rect2(Vector2.ZERO, ci.size), Color("#1f2422"))))
	_rol = Rolagem.new()
	_rol.deitada = true
	_rol.size = size
	add_child(_rol)
	_mesa()
	add_child(Base.desenho(size, func(ci: Control) -> void:
		Base.luz(ci, Vector2(ci.size.x * 0.52, ci.size.y * 0.3), Vector2(ci.size.x * 0.7, ci.size.y * 0.9), Color(1.0, 0.85, 0.62, 0.10))
		var p := Color(0, 0, 0, 0.55)
		var n := Color(0, 0, 0, 0)
		ci.draw_polygon([Vector2.ZERO, Vector2(ci.size.x, 0), Vector2(ci.size.x, 60), Vector2(0, 60)], [p, p, n, n])))
	add_child(_botao_voltar(Vector2(8, 44), true))
	_rol.ir_ao_fim(false)
	cel.pistas_vistas()


func atualizar() -> void:
	if _aberta == null and not _cena and _de == "":
		montar()


func voltar() -> bool:
	if _cena:
		return true
	if _aberta:
		_fechar_aberta()
		return true
	if _de != "":
		_largar()
		return true
	return false


func _mesa() -> void:
	var ids: Array = Estado.pistas()
	var colunas := ceili(ids.size() / 2.0)
	_rol.conteudo.size = Vector2(maxf(size.x, INICIO.x + colunas * PASSO.x + 24), size.y)
	var fundo := Base.desenho(_rol.conteudo.size, func(ci: Control) -> void:
		var r := Rect2(Vector2(-400, 0), ci.size + Vector2(800, 0))
		ci.draw_rect(r, Color("#2a2119"))
		for i in 6:                          # tábuas
			var y := i * ci.size.y / 5.0 - 40
			ci.draw_rect(Rect2(r.position.x, y, r.size.x, ci.size.y / 5.0 - 2), Color("#33281e").darkened(0.12 * (i % 3)))
			ci.draw_rect(Rect2(r.position.x, y - 2, r.size.x, 2.5), Color(0, 0, 0, 0.5)))
	_rol.conteudo.add_child(fundo)
	var veio := Base.desenho(Vector2(_rol.conteudo.size.x + 800, size.y) / Vector2(9, 1), func(ci: Control) -> void:
		ci.draw_texture_rect(Base.grao(), Rect2(Vector2.ZERO, ci.size), true, Color(0.85, 0.7, 0.5, 0.07)))
	veio.position.x = -400
	veio.scale = Vector2(9, 1)               # grão esticado vira veio de madeira
	_rol.conteudo.add_child(veio)
	# os fios já amarrados passam por baixo dos papéis, para não riscar o texto
	_rol.conteudo.add_child(Base.desenho(_rol.conteudo.size, _desenhar_amarrados))
	var i := 0
	for id in ids:
		var c := Carta.new(id)
		var h: int = absi(id.hash())
		c.position = INICIO + Vector2(i / 2, i % 2) * PASSO + Vector2(h % 19 - 9, (h / 19) % 13 - 6)
		c.rotation = deg_to_rad((h / 7) % 90 / 10.0 - 4.5)
		_rol.conteudo.add_child(Base.tocavel(c, "pista_" + id, _tocou.bind(id)))
		_cartoes[id] = c
		i += 1
	_fios = Base.desenho(_rol.conteudo.size, _desenhar_fios)
	_rol.conteudo.add_child(_fios)


func _pino(id: String) -> Vector2:
	var c: Control = _cartoes[id]
	return c.get_transform() * c.pino()


func _desenhar_amarrados(ci: Control) -> void:
	for l in Estado.dados["ligacoes"]:       # só o que a pessoa já concluiu
		if _cartoes.has(l["da"]) and _cartoes.has(l["a"]) and _cartoes.has(l["b"]):
			Base.fio(ci, _pino(l["a"]), _pino(l["da"]), 12, Color(Base.LINHA, 0.85))
			Base.fio(ci, _pino(l["b"]), _pino(l["da"]), 12, Color(Base.LINHA, 0.85))


func _desenhar_fios(ci: Control) -> void:
	if _de != "":
		Base.fio(ci, _pino(_de), _ponta, 8.0 + 26.0 * _solta, Color(Base.LINHA.lightened(0.15), _fio_a))
	for id in _cartoes:
		Base.alfinete(ci, _pino(id), Base.AMBAR if id == _de or _cartoes[id].desenho.conclusao() else Base.LINHA)


func _process(delta: float) -> void:
	_t += delta
	if _de != "" and not _cena:
		_ponta = _pino(_de) + _balanco()
		_fios.queue_redraw()


func _balanco() -> Vector2:
	return Vector2(66 + sin(_t * 1.7) * 14, 92 + cos(_t * 1.3) * 7)


# ---------------------------------------------------------------- abrir

func _tocou(id: String) -> void:
	if _cena:
		return
	if _de == "":
		_abrir(id)
	elif id == _de:
		_largar()
	else:
		_tentar(id)


func _abrir(id: String) -> void:
	_aberta = Base.desenho(size, func(ci: Control) -> void:
		ci.draw_rect(Rect2(Vector2.ZERO, ci.size).grow(2), Color(0.02, 0.03, 0.035, 0.91)))
	Base.tocavel(_aberta, "fundo_pista", _fechar_aberta)
	_aberta.modulate.a = 0.0
	add_child(_aberta)
	var info: Dictionary = Estado.dados["pistas"][id]
	var k := 1.72
	var c := Carta.new(id, k)
	var x := 104.0
	c.position = Vector2(x, (size.y - c.size.y) / 2 + 14)
	_aberta.add_child(c)
	var tx := x + c.size.x + 50
	var larg := size.x - tx - 54
	var grupo := Control.new()
	grupo.mouse_filter = MOUSE_FILTER_IGNORE
	_aberta.add_child(grupo)
	var y := 0.0
	var partes := []                         # só o que o cartão já não diz
	if not c.desenho.tem_titulo():
		partes.append([info["titulo"], 44, Color("#f1e6cd")])
	if c.desenho.conclusao() or not c.desenho.so_texto():
		partes.append([info["texto"], 34, Color("#e0d8c4")])
	for t in partes:
		var l := Base.paragrafo(t[0], larg, t[1], t[2], Base.MAO_F)
		l.position = Vector2(tx, y)
		grupo.add_child(l)
		y += l.size.y + 16
	var lugar: Dictionary = Estado.dados["lugares"].get(info.get("lugar", ""), {})
	if not lugar.is_empty():
		var l := Base.rotulo(lugar["nome"], 22, Base.FRACO)
		l.position = Vector2(tx, y + 2)
		grupo.add_child(l)
		y += 32
	if _cartoes.size() > 1:
		y += 34
		var b := Base.placa(Vector2(226, 76), Base.caixa(Color("#2a1c18"), 38, 2, Base.LINHA))
		b.position = Vector2(tx - 6, y)
		b.add_child(Base.desenho(Vector2(76, 76), func(ci): Base.icone(ci, "fio", Vector2(48, 40), 17, Color("#e58c78"))))
		var l := Base.rotulo("Ligar a…", 26, Color("#f3ddd2"), Base.FORTE_F)
		l.position = Vector2(84, 21)
		b.add_child(l)
		grupo.add_child(Base.tocavel(b, "ligar", _pegar_fio.bind(id)))
		y += 76
	grupo.position.y = (size.y - y) / 2 + 14
	_aberta.add_child(_botao_voltar(Vector2(8, 44), true))
	# sai de onde estava na mesa
	var de: Control = _cartoes[id]
	var destino := c.position
	var origem: Vector2 = _rol.conteudo.position + de.position + de.size / 2 - c.size / 2
	c.position = origem
	c.scale = Vector2.ONE / k
	c.rotation = de.rotation
	de.visible = false
	grupo.modulate.a = 0.0
	var tw := anim().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(_aberta, "modulate:a", 1.0, 0.14)
	tw.tween_property(c, "position", destino, 0.3)
	tw.tween_property(c, "scale", Vector2.ONE, 0.3)
	tw.tween_property(c, "rotation", deg_to_rad(-2.0), 0.3)
	tw.tween_property(grupo, "modulate:a", 1.0, 0.25).set_delay(0.15)


func _fechar_aberta() -> void:
	if _aberta == null:
		return
	var a := _aberta
	_aberta = null
	for id in _cartoes:
		_cartoes[id].visible = true
	a.remove_meta("toque")
	for c in a.find_children("*", "Control", true, false):
		c.remove_meta("toque")
	var tw := a.create_tween()
	tw.tween_property(a, "modulate:a", 0.0, 0.14)
	tw.tween_callback(a.queue_free)


# ---------------------------------------------------------------- ligar

func _pegar_fio(id: String) -> void:
	_fechar_aberta()
	_de = id
	_solta = 1.0
	_fio_a = 1.0
	_mostrar_ponta(id)
	var titulo: String = Estado.dados["pistas"][id]["titulo"]
	var larg := minf(380.0, Base.MAO_F.get_string_size(titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x + 4)
	_faixa = Base.placa(Vector2(larg + 144, 52), Base.caixa(Color(0.05, 0.06, 0.07, 0.94), 26, 1, Color(1, 1, 1, 0.14)))
	_faixa.position = Vector2((size.x - _faixa.size.x) / 2, size.y - 58)
	_faixa.add_child(Base.desenho(Vector2(70, 52), func(ci): Base.icone(ci, "fio", Vector2(38, 29), 16, Color("#e58c78"))))
	var l := Base.linha(titulo, larg, 27, Color("#f1e6cd"), Base.MAO_F)
	l.position = Vector2(68, 7)
	_faixa.add_child(l)
	var x := Base.desenho(Vector2(72, 52), func(ci): Base.icone(ci, "fechar", Vector2(36, 26), 14, Base.TEXTO))
	x.position.x = _faixa.size.x - 70
	_faixa.add_child(Base.tocavel(x, "largar", _largar))
	add_child(_faixa)


func _mostrar_ponta(id: String) -> void:
	var c: Control = _cartoes[id]
	if c.position.x < _rol.posicao() + 90 or c.position.x + c.size.x > _rol.posicao() + size.x - 20:
		_rol.ir_para(c.position.x - size.x * 0.4)


func _largar() -> void:
	_de = ""
	if _faixa:
		_faixa.queue_free()
		_faixa = null
	_fios.queue_redraw()


func _tentar(outra: String) -> void:
	_cena = true
	var de := _de
	var tw := anim()
	tw.tween_method(func(t: float) -> void:
		_ponta = (_pino(de) + _balanco()).lerp(_pino(outra), t)
		_solta = 1.0 - t
		_fios.queue_redraw(), 0.0, 1.0, 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(_prender.bind(de, outra))


func _prender(de: String, outra: String) -> void:
	var r: Dictionary = Estado.ligar(de, outra)
	if r["ok"]:
		cel.som("ligar_ok")
		_concluir(de, outra, r["id"])
	else:
		cel.som("ligar_erro")
		_escorregar(outra)


## Não prendeu: o fio solta e volta a pendurar. Só isso.
func _escorregar(outra: String) -> void:
	var de := _pino(outra)
	var tw := anim()
	tw.tween_interval(0.1)
	tw.tween_method(func(t: float) -> void:
		_ponta = de.lerp(_pino(_de) + _balanco(), t) + Vector2(0, sin(t * PI) * 70)
		_solta = t
		_fios.queue_redraw(), 0.0, 1.0, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func() -> void: _cena = false)


## As duas pistas saem da mesa, o fio entre elas acende e a frase se escreve.
func _concluir(a: String, b: String, da: String) -> void:
	if _faixa:
		_faixa.queue_free()
		_faixa = null
	var info: Dictionary = Estado.dados["pistas"][da]
	var fundo := Base.desenho(size, func(ci: Control) -> void:
		ci.draw_rect(Rect2(Vector2.ZERO, ci.size).grow(2), Color(0.015, 0.02, 0.025, 0.93)))
	fundo.set_meta("toque", func(): pass)
	fundo.name = "conclusao"
	fundo.modulate.a = 0.0
	add_child(fundo)
	var clarao := {"v": 0.0, "fio": 0.0}
	var pares := []
	var luz := Base.desenho(size, func(_ci): pass)
	fundo.add_child(luz)
	for i in 2:
		var id: String = [a, b][i]
		var c := Carta.new(id)
		var na_mesa: Control = _cartoes[id]
		c.position = _rol.conteudo.position + na_mesa.position
		c.rotation = na_mesa.rotation
		fundo.add_child(c)
		pares.append(c)
		var destino := Vector2(size.x / 2 + (-300 if i == 0 else 104), 50)
		var tw := c.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
		tw.tween_property(c, "position", destino, 0.7)
		tw.tween_property(c, "rotation", deg_to_rad(-3.0 if i == 0 else 3.0), 0.7)
	luz.draw.connect(func() -> void:
		var m := Vector2(size.x / 2, 170)
		Base.luz(luz, m, Vector2(430, 260) * (0.7 + 0.3 * clarao["v"]), Color(1.0, 0.78, 0.45, 0.42 * clarao["v"])))
	var fio := Base.desenho(size, func(ci: Control) -> void:
		var pa: Vector2 = pares[0].get_transform() * pares[0].pino()
		var pb: Vector2 = pares[1].get_transform() * pares[1].pino()
		var cor := Base.LINHA.lerp(Color("#ffdc9a"), clarao["v"])
		if clarao["v"] > 0.01:
			ci.draw_polyline(Base.curva(pa, pb, 14), Color(1.0, 0.75, 0.4, 0.25 * clarao["v"]), 12.0, true)
		Base.fio(ci, pa, pb, 14, cor)
		Base.alfinete(ci, pa, Base.AMBAR)
		Base.alfinete(ci, pb, Base.AMBAR))
	fundo.add_child(fio)
	var titulo := Base.paragrafo(info["titulo"], size.x - 120, 50, Color("#ffe6b4"), Base.MAO_F)
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titulo.position = Vector2(60, 326)
	titulo.visible_ratio = 0.0
	fundo.add_child(titulo)
	var texto := Base.paragrafo(info["texto"], size.x - 260, 31, Color("#cfc8b6"), Base.MAO_F)
	texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	texto.position = Vector2(130, 326 + titulo.size.y + 14)
	texto.modulate.a = 0.0
	fundo.add_child(texto)

	var tw := anim()
	tw.tween_property(fundo, "modulate:a", 1.0, 0.3)
	tw.parallel().tween_method(func(_x: float) -> void: fio.queue_redraw(), 0.0, 1.0, 0.75)
	tw.tween_method(func(v: float) -> void:
		clarao["v"] = v
		luz.queue_redraw()
		fio.queue_redraw(), 0.0, 1.0, 0.3).set_ease(Tween.EASE_OUT)
	tw.tween_property(titulo, "visible_ratio", 1.0, 0.035 * str(info["titulo"]).length())
	tw.parallel().tween_method(func(v: float) -> void:
		clarao["v"] = v
		luz.queue_redraw()
		fio.queue_redraw(), 1.0, 0.42, 1.3)
	tw.tween_property(texto, "modulate:a", 1.0, 0.7)
	tw.tween_callback(func() -> void: fundo.set_meta("toque", _sair_da_conclusao.bind(fundo)))


func _sair_da_conclusao(fundo: Control) -> void:
	fundo.remove_meta("toque")
	var some := anim()
	some.tween_property(fundo, "modulate:a", 0.0, 0.2)
	some.tween_callback(montar)
