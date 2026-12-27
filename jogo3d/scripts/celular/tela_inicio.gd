extends "tela.gd"
## Papel de parede, hora grande, o que chegou e os apps.

const Assado := preload("assado.gd")

var _fundo: Assado                           # o papel de parede, desenhado uma vez
var _chuva: Control
var _t := 0.0
var _hora: Label
var _pingos: Array = []


func montar() -> void:
	if _fundo == null or _fundo.size != size:
		if _fundo:
			_fundo.free()
		_fundo = Assado.new(Base.desenho(size, _papel))
	if _fundo.get_parent():
		remove_child(_fundo)
	limpar()
	add_child(_fundo)
	_pingos = []
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for i in 34:
		_pingos.append([r.randf(), r.randf(), r.randf_range(0.7, 1.3)])
	_chuva = Base.desenho(size, _desenhar_chuva)
	add_child(_chuva)

	_hora = Base.rotulo(Estado.hora_texto(), 92, Base.TEXTO, Base.TEXTO_F)
	_hora.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hora.position = Vector2(0, 66)
	_hora.size = Vector2(size.x, 100)
	add_child(_hora)
	var data := Base.rotulo("sexta, 19 de dezembro", 24, Color(Base.TEXTO, 0.78))
	data.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	data.position = Vector2(0, 170)
	data.size = Vector2(size.x, 30)
	add_child(data)

	var c := cel.ultima_nao_lida()
	if c != "":
		_aviso(c)
	_apps()
	if Estado.tem("lanterna"):
		_lanterna()


## O papel de parede sobrevive à limpeza; o resto se refaz.
func limpar() -> void:
	if _fundo and _fundo.get_parent():
		remove_child(_fundo)
	_chuva = null
	super()


func _exit_tree() -> void:
	limpar()


func _notification(o_que: int) -> void:
	if o_que == NOTIFICATION_PREDELETE and is_instance_valid(_fundo) and _fundo.get_parent() == null:
		_fundo.free()


func atualizar() -> void:
	montar()


func _aviso(c: String) -> void:
	var larg := size.x - 36
	var p := Base.placa(Vector2(larg, 92), Base.caixa(Color(0.07, 0.11, 0.14, 0.8), 22, 1, Color(1, 1, 1, 0.08)))
	p.position = Vector2(18, 230)
	add_child(Base.tocavel(p, "aviso_" + c, func(): cel.abrir_conversa(c)))
	var nome: String = Estado.dados["contatos"][c]["nome"]
	p.add_child(Base.desenho(Vector2(76, 92), func(ci): Base.avatar(ci, Vector2(44, 46), 24, c, nome)))
	var n := Base.linha(nome, larg - 98, 22, Base.TEXTO, Base.FORTE_F)
	n.position = Vector2(82, 17)
	p.add_child(n)
	var t := Base.linha(cel.ultimo_texto(c), larg - 98, 22, Base.FRACO)
	t.position = Vector2(82, 46)
	p.add_child(t)


func _apps() -> void:
	var y := size.y - (258 if Estado.tem("lanterna") else 176)
	var passo := (size.x - 16) / 3.0
	var i := 0
	for a in [["mensagens", "Mensagens", Color("#244a50")], ["pistas", "Pistas", Color("#4d3a2c")], ["mapa", "Mapa", Color("#3c4433")]]:
		var b := Base.desenho(Vector2(passo, 130), func(ci: Control) -> void:
			var q := Rect2(ci.size.x / 2 - 43, 0, 86, 86)
			var s := Base.caixa(a[2], 25, 1, Color(1, 1, 1, 0.14))
			s.shadow_color = Color(0, 0, 0, 0.3)
			s.shadow_size = 8
			ci.draw_style_box(s, q)
			Base.icone(ci, a[0], q.get_center(), 25, Color("#eee6d6"))
			if cel.tem_novidade(a[0]):
				ci.draw_circle(q.position + Vector2(80, 7), 11, Color(0.05, 0.08, 0.1), true, -1.0, true)
				ci.draw_circle(q.position + Vector2(80, 7), 8, Base.AMBAR, true, -1.0, true)
			Base.escrever(ci, Base.TEXTO_F, Vector2(ci.size.x / 2, 114), a[1], 22, Base.TEXTO, true))
		b.position = Vector2(8 + passo * i, y)
		add_child(Base.tocavel(b, "app_" + str(a[0]), func(): cel.abrir_em(a[0])))
		i += 1


func _lanterna() -> void:
	var b := Base.desenho(Vector2(92, 92), func(ci: Control) -> void:
		var c := ci.size / 2
		if cel.lanterna_ligada:
			Base.luz(ci, c, Vector2(130, 130), Color(1.0, 0.86, 0.6, 0.55))
			ci.draw_circle(c, 38, Color("#f3dfb4"), true, -1.0, true)
			Base.icone(ci, "lanterna", c, 20, Color("#3a2c14"))
		else:
			ci.draw_circle(c, 38, Color(0.05, 0.08, 0.1, 0.72), true, -1.0, true)
			ci.draw_circle(c, 38, Color(1, 1, 1, 0.16), false, 1.5, true)
			Base.icone(ci, "lanterna", c, 20, Base.TEXTO))
	b.position = Vector2(size.x / 2 - 46, size.y - 108)
	add_child(Base.tocavel(b, "app_lanterna", func():
		cel.lanterna(not cel.lanterna_ligada)
		b.queue_redraw()))


# ------------------------------------------------------- papel de parede

func _papel(ci: Control) -> void:
	var w := ci.size.x
	var h := ci.size.y
	ci.draw_polygon([Vector2.ZERO, Vector2(w, 0), Vector2(w, h * 0.62), Vector2(0, h * 0.62)],
		[Color("#0d161f"), Color("#0f1922"), Color("#3d535b"), Color("#33474f")])
	ci.draw_polygon([Vector2(0, h * 0.62), Vector2(w, h * 0.62), Vector2(w, h), Vector2(0, h)],
		[Color("#33474f"), Color("#3d535b"), Color("#11191e"), Color("#0d1418")])
	var r := RandomNumberGenerator.new()
	r.seed = 23
	# três fileiras de cedros, cada uma mais perto e mais escura
	for f in 3:
		var base: float = h * [0.60, 0.67, 0.78][f]
		var cor: Color = [Color("#30444b"), Color("#1f2f36"), Color("#111b20")][f]
		var x := -30.0
		while x < w + 40:
			var alt: float = r.randf_range(0.8, 1.25) * [90.0, 150.0, 250.0][f]
			if f < 2 or absf(x - w * 0.5) > w * 0.2:
				_cedro(ci, Vector2(x, base + 30), alt, cor, r)
			x += r.randf_range(0.6, 1.0) * [28.0, 52.0, 84.0][f]
		ci.draw_polygon([Vector2(0, base - 6), Vector2(w, base - 6), Vector2(w, base + 34), Vector2(0, base + 34)],
			[Color(cor, 0), Color(cor, 0), cor, cor])
		ci.draw_rect(Rect2(0, base + 34, w, h - base), cor)
		Base.luz(ci, Vector2(w * 0.5, base + 30), Vector2(w * 0.95, 70), Color(0.55, 0.68, 0.72, 0.13))
	# as duas lanternas do portão, longe, e o reflexo no caminho molhado
	for lado in [-1.0, 1.0]:
		var p := Vector2(w * 0.5 + lado * 34, h * 0.655)
		Base.luz(ci, p, Vector2(58, 58), Color(0.95, 0.66, 0.32, 0.5))
		ci.draw_rect(Rect2(p + Vector2(-4, 4), Vector2(8, 46)), Color("#0c1215"))
		ci.draw_circle(p, 4.0, Color("#ffdf9f"), true, -1.0, true)
		Base.luz(ci, p + Vector2(lado * 8, 92), Vector2(13, 52), Color(0.95, 0.66, 0.32, 0.26))
	ci.draw_polygon([Vector2(0, h * 0.7), Vector2(w, h * 0.7), Vector2(w, h), Vector2(0, h)],
		[Color(0.03, 0.05, 0.06, 0), Color(0.03, 0.05, 0.06, 0), Color(0.03, 0.05, 0.06, 0.85), Color(0.03, 0.05, 0.06, 0.85)])


func _cedro(ci: Control, pe: Vector2, alt: float, cor: Color, r: RandomNumberGenerator) -> void:
	var esq := PackedVector2Array()
	var dir := PackedVector2Array()
	var n := 7
	for i in n:
		var t := float(i) / n
		var y := pe.y - alt * (0.1 + t * 0.86)
		var l := alt * 0.2 * (1.0 - t) * r.randf_range(0.85, 1.1)
		esq.append_array([Vector2(pe.x - l, y), Vector2(pe.x - l * 0.45, y - alt * 0.045)])
		dir.append_array([Vector2(pe.x + l * r.randf_range(0.85, 1.1), y), Vector2(pe.x + l * 0.45, y - alt * 0.045)])
	dir.reverse()
	var p := esq
	p.append(Vector2(pe.x, pe.y - alt))
	p.append_array(dir)
	Base.poligono(ci, p, cor)
	ci.draw_rect(Rect2(pe.x - alt * 0.012, pe.y - alt * 0.12, alt * 0.024, alt * 0.12), cor)


func _desenhar_chuva(ci: Control) -> void:
	var v := PackedVector2Array()
	for p in _pingos:
		var y: float = fposmod(p[1] + _t * 0.9 * p[2], 1.1) * ci.size.y
		var x: float = p[0] * ci.size.x * 1.1 - y * 0.05
		v.append(Vector2(x, y))
		v.append(Vector2(x - 1.6, y + 24 * p[2]))
	ci.draw_multiline(v, Color(0.75, 0.87, 0.92, 0.13), 1.2)


func _process(delta: float) -> void:
	_t += delta
	if _chuva:
		_chuva.queue_redraw()
		_hora.text = Estado.hora_texto()
