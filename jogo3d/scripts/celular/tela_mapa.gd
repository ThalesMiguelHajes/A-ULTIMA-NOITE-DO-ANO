extends "tela.gd"
## Planta desenhada à mão, só do que já foi visitado. Norte para cima.
## Lugar novo se desenha na frente da pessoa na primeira vez que ela abre o mapa.

const NANQUIM := Color("#2c333b")
const LAPIS := Color("#6f6a5e")

var _folha: Control
var _marca: Control
var _escala := 14.0                          # px por metro
var _origem := Vector2.ZERO                  # onde (0,0) do mundo cai na tela
var _traco := 1.0                            # 0..1, quanto dos lugares novos já saiu
var _novos: Array = []
var _solto := false                          # a pessoa arrastou o mapa
var _t := 0.0


func _init() -> void:
	super()
	deitada = true


func montar() -> void:
	limpar()
	_novos = cel.lugares_por_desenhar()
	_solto = false
	_enquadrar()
	add_child(Base.desenho(size, _papel))
	_folha = Base.desenho(size, _desenhar)
	add_child(_folha)
	_marca = Base.desenho(size, _desenhar_marca)
	add_child(_marca)
	add_child(_botao_voltar(Vector2(8, 44), true))
	if not _novos.is_empty():
		_traco = 0.0
		var tw := anim()
		tw.tween_interval(0.15)
		tw.tween_method(func(v: float) -> void:
			_traco = v
			_folha.queue_redraw(), 0.0, 1.0, 1.1).set_trans(Tween.TRANS_SINE)
		tw.tween_callback(cel.mapa_desenhado)


func atualizar() -> void:
	montar()


func arrastar(d: Vector2) -> void:
	_solto = true
	_origem += d
	_segurar()
	_folha.queue_redraw()
	_marca.queue_redraw()


func soltar(_v: Vector2) -> void:
	pass


func roda(passo: float) -> void:
	arrastar(Vector2(0, -passo))


func _area(id: String) -> Rect2:
	var a: Array = Estado.dados["lugares"][id]["area"]
	return Rect2(a[0], a[1], a[2] - a[0], a[3] - a[1])


func _visitados() -> Array:
	return Estado.dados["lugares"].keys().filter(func(l): return Estado.lugares.has(l))


func _tudo() -> Rect2:
	var r := Rect2(Vector2(cel.posicao_jogador.x, cel.posicao_jogador.z), Vector2.ZERO)
	for l in _visitados():
		r = r.merge(_area(l))
	return r.grow(2.0)


func _enquadrar() -> void:
	var livre := Rect2(90, 48, size.x - 130, size.y - 74)
	var r := _tudo()
	_escala = clampf(minf(livre.size.x / r.size.x, livre.size.y / r.size.y), 17.0, 30.0)
	_origem = livre.get_center() - r.get_center() * _escala
	if r.size.x * _escala > livre.size.x or r.size.y * _escala > livre.size.y:
		_origem = livre.get_center() - Vector2(cel.posicao_jogador.x, cel.posicao_jogador.z) * _escala
		_segurar()


## Não deixa o desenho sair inteiro da folha.
func _segurar() -> void:
	var r := _tudo()
	for i in 2:
		var de := size[i] * 0.45 - r.end[i] * _escala
		var ate := size[i] * 0.55 - r.position[i] * _escala
		_origem[i] = clampf(_origem[i], de, ate)


func _m(x: float, z: float) -> Vector2:
	return _origem + Vector2(x, z) * _escala


# ---------------------------------------------------------------- desenho

func _papel(ci: Control) -> void:
	ci.draw_rect(Rect2(Vector2.ZERO, ci.size), Color("#cfc4a9"))
	ci.draw_texture_rect(Base.grao(), Rect2(Vector2.ZERO, ci.size), true, Color(0.42, 0.32, 0.18, 0.14))
	# dobras do papel
	for x in [0.34, 0.67]:
		var px: float = ci.size.x * x
		ci.draw_line(Vector2(px, 0), Vector2(px + 4, ci.size.y), Color(0.3, 0.24, 0.15, 0.16), 2.0, true)
		ci.draw_line(Vector2(px + 2.5, 0), Vector2(px + 6.5, ci.size.y), Color(1, 0.97, 0.88, 0.28), 2.0, true)
	ci.draw_line(Vector2(0, ci.size.y * 0.52), Vector2(ci.size.x, ci.size.y * 0.515), Color(0.3, 0.24, 0.15, 0.16), 2.0, true)
	ci.draw_line(Vector2(0, ci.size.y * 0.52 + 2.5), Vector2(ci.size.x, ci.size.y * 0.515 + 2.5), Color(1, 0.97, 0.88, 0.28), 2.0, true)
	# uma mancha de xícara e bordas gastas
	ci.draw_arc(Vector2(ci.size.x * 0.86, ci.size.y * 0.83), 54, 0.4, 5.6, 48, Color(0.38, 0.24, 0.1, 0.13), 6.0, true)
	ci.draw_arc(Vector2(ci.size.x * 0.86, ci.size.y * 0.83), 50, 1.0, 4.4, 40, Color(0.38, 0.24, 0.1, 0.10), 3.0, true)
	var e := Color(0.16, 0.11, 0.05, 0.42)
	var n := Color(0.16, 0.11, 0.05, 0.0)
	var w := ci.size.x
	var h := ci.size.y
	ci.draw_polygon([Vector2.ZERO, Vector2(w, 0), Vector2(w, 90), Vector2(0, 90)], [e, e, n, n])
	ci.draw_polygon([Vector2(0, h - 70), Vector2(w, h - 70), Vector2(w, h), Vector2(0, h)], [n, n, e, e])
	ci.draw_polygon([Vector2.ZERO, Vector2(70, 0), Vector2(70, h), Vector2(0, h)], [e, n, n, e])
	ci.draw_polygon([Vector2(w - 70, 0), Vector2(w, 0), Vector2(w, h), Vector2(w - 70, h)], [n, e, e, n])


func _desenhar(ci: Control) -> void:
	for l in _visitados():
		var quanto := _traco if l in _novos else 1.0
		if quanto <= 0.0:
			continue
		var a := _area(l)
		var r := RandomNumberGenerator.new()
		r.seed = l.hash()
		var tela := Rect2(_m(a.position.x, a.position.y), a.size * _escala)
		match l:
			"estacionamento": _cascalho(ci, tela, r, quanto)
			"portao": _portao(ci, a, r, quanto)
			"varanda": _varanda(ci, a, r, quanto)
			"recepcao": _recepcao(ci, a, r, quanto)
			_: _parede(ci, tela, r, quanto, true)
		_nome(ci, l, tela, quanto)
	_rosa(ci, Vector2(size.x - 66, 106))


## Risco de mão: treme um pouco e passa da ponta.
func _risco(ci: Control, a: Vector2, b: Vector2, r: RandomNumberGenerator, ate: float, cor := NANQUIM, larg := 2.4) -> void:
	var d := b - a
	if d.length() < 1.0 or ate <= 0.0:
		return
	var n := d.normalized().orthogonal()
	var passos := maxi(2, int(d.length() / 26.0))
	var v := PackedVector2Array()
	var ini := a - d.normalized() * r.randf_range(0, 5)
	var fim := b + d.normalized() * r.randf_range(0, 5)
	for i in passos + 1:
		var t := float(i) / passos
		var q := ini.lerp(fim, t) + n * r.randf_range(-1.1, 1.1)
		if t <= ate + 0.001:
			v.append(q)
	if v.size() < 2:
		v.append(ini.lerp(fim, ate))
	ci.draw_polyline(v, cor, larg, true)


func _parede(ci: Control, t: Rect2, r: RandomNumberGenerator, ate: float, dupla: bool, porta := Vector2.ZERO) -> void:
	var c: Array[Vector2] = [t.position, Vector2(t.end.x, t.position.y), t.end, Vector2(t.position.x, t.end.y)]
	ci.draw_colored_polygon(c, Color(0.98, 0.95, 0.86, 0.22 * ate))
	for i in 4:
		var q := clampf(ate * 4.0 - i, 0.0, 1.0)
		var trechos := [[c[i], c[(i + 1) % 4]]]
		if i == 2 and porta != Vector2.ZERO:  # parede de baixo com o vão da porta
			trechos = [[c[2], Vector2(porta.y, c[2].y)], [Vector2(porta.x, c[2].y), c[3]]]
		var dentro: Vector2 = (t.get_center() - (c[i] + c[(i + 1) % 4]) / 2).normalized() * 5.0
		for p in trechos:
			_risco(ci, p[0], p[1], r, q)
			if dupla:
				_risco(ci, p[0] + dentro, p[1] + dentro, r, q, NANQUIM, 1.4)


func _recepcao(ci: Control, a: Rect2, r: RandomNumberGenerator, q: float) -> void:
	var p := _m(-2.7, 3)                     # dobradiça da porta da varanda
	_parede(ci, Rect2(_m(a.position.x, a.position.y), a.size * _escala), r, q, true, Vector2(p.x, p.x + _escala))
	if q < 1.0:
		return
	ci.draw_arc(p, 1.0 * _escala, -PI / 2, 0, 12, LAPIS, 1.4, true)
	ci.draw_line(p, p - Vector2(0, _escala), NANQUIM, 2.0, true)
	var b := Rect2(_m(-1.4, -1.45), Vector2(3.6, 0.65) * _escala)
	_parede(ci, b, r, 1.0, false)


func _varanda(ci: Control, a: Rect2, r: RandomNumberGenerator, q: float) -> void:
	var fim := a.position.x + a.size.x
	var t := Rect2(_m(a.position.x, a.position.y), Vector2(a.size.x, 6.0 - a.position.y) * _escala)
	var x := t.position.x + 9
	var piso := PackedVector2Array()
	while x < t.position.x + t.size.x * q:   # tábuas do piso
		piso.append(Vector2(x, t.position.y + r.randf_range(3, 7)))
		piso.append(Vector2(x + r.randf_range(-1, 1), t.end.y - r.randf_range(3, 7)))
		x += 11
	if not piso.is_empty():
		ci.draw_multiline(piso, Color(LAPIS, 0.3), 1.0)
	_parede(ci, t, r, q, false)
	if q >= 1.0:
		var m := a.position.x + 0.6
		while m < fim:                       # pilares
			ci.draw_rect(Rect2(_m(m, 5.85) - Vector2(3.5, 3.5), Vector2(7, 7)), NANQUIM)
			m += 4.1
		for i in 3:                          # escada
			_risco(ci, _m(-3.2, 6.25 + i * 0.4), _m(-1.2, 6.25 + i * 0.4), r, 1.0, NANQUIM, 1.6)


func _cascalho(ci: Control, t: Rect2, r: RandomNumberGenerator, q: float) -> void:
	var grao := PackedVector2Array()
	for i in int(t.size.x * t.size.y / 420.0 * q):
		var p := t.position + Vector2(r.randf(), r.randf()) * t.size
		grao.append(p)
		grao.append(p + Vector2(r.randf_range(1.5, 3.0), r.randf_range(-1.0, 1.0)))
	if not grao.is_empty():
		ci.draw_multiline(grao, Color(LAPIS, 0.5), 2.0)
	# sem parede: cerca viva, em arquinhos
	var c: Array[Vector2] = [t.position, Vector2(t.end.x, t.position.y), t.end, Vector2(t.position.x, t.end.y)]
	for i in 4:
		var de: Vector2 = c[i]
		var ate: Vector2 = c[(i + 1) % 4]
		var n := int(de.distance_to(ate) / 15.0)
		var ang := (ate - de).angle()
		var v := PackedVector2Array()
		for j in int(n * q) + 1:
			var m := de.lerp(ate, (j + 0.5) / n)
			# aberto para a varanda e para o portão
			var vao := i == 0 or j >= n or (i == 2 and absf(m.x - _m(0, 0).x) < 2.4 * _escala)
			if not vao:
				var raio := r.randf_range(7, 9.5)
				for k in 7:
					v.append(m + Vector2.from_angle(ang + PI + k * PI / 6) * raio)
			elif v.size() > 1:
				ci.draw_polyline(v, Color(NANQUIM, 0.8), 1.7, true)
				v.clear()
		if v.size() > 1:
			ci.draw_polyline(v, Color(NANQUIM, 0.8), 1.7, true)


func _portao(ci: Control, a: Rect2, r: RandomNumberGenerator, q: float) -> void:
	for lado in [-1.0, 1.0]:                 # beira da estrada
		_risco(ci, _m(lado * 2.4, a.position.y), _m(lado * 2.6, a.end.y), r, q, Color(NANQUIM, 0.75), 1.8)
		if q >= 1.0:
			var p := _m(lado * 2.3, 34)
			ci.draw_rect(Rect2(p - Vector2(6, 6), Vector2(12, 12)), NANQUIM)
			_risco(ci, p, _m(lado * 6.0, 34), r, 1.0, NANQUIM, 2.0)
			for i in 8:                      # raios da lanterna
				var d := Vector2.from_angle(i * TAU / 8)
				ci.draw_line(p + d * 10, p + d * 15, Color("#a4672a"), 1.6, true)


func _nome(ci: Control, id: String, t: Rect2, q: float) -> void:
	var nome: String = Estado.dados["lugares"][id]["nome"]
	var a := clampf(q * 3.0 - 2.0, 0.0, 1.0)
	var c := t.get_center() + Vector2(0, 8)
	if id == "recepcao":
		c = _m(0.7, 1.3)
	elif id == "varanda":
		c = Vector2(_m(5, 0).x, _m(0, 4.6).y + 8)
	elif id == "portao":
		c = Vector2(_m(7.0, 0).x + 24, _m(0, 34).y + 8)
	else:                                    # mapa arrastado: o nome fica na parte à vista
		var vista := t.intersection(Rect2(80, 50, size.x - 130, size.y - 80))
		if vista.size.y > 40 and vista.size.x > 60:
			c.y = vista.get_center().y + 8
	var larg := Base.MAO_F.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
	var estreito := t.size.x < larg and t.size.y > larg      # corredor: o nome vai de lado
	if estreito:
		ci.draw_set_transform(t.get_center(), -PI / 2)
		c = Vector2(0, 8)
	Base.luz(ci, c - Vector2(0, 8), Vector2(larg * 0.85, 27), Color("#d6ccb2", 0.95 * a))
	Base.luz(ci, c - Vector2(0, 8), Vector2(larg * 0.75, 22), Color("#d6ccb2", 0.95 * a))
	Base.escrever(ci, Base.MAO_F, c, nome, 26, Color(NANQUIM, a), true)
	if estreito:
		ci.draw_set_transform(Vector2.ZERO)


func _rosa(ci: Control, c: Vector2) -> void:
	Base.poligono(ci, [c + Vector2(0, -30), c + Vector2(8, 0), c + Vector2(-8, 0)], NANQUIM)
	ci.draw_polyline([c + Vector2(-8, 0), c + Vector2(0, 30), c + Vector2(8, 0)], NANQUIM, 1.8, true)
	ci.draw_line(c - Vector2(17, 0), c + Vector2(17, 0), NANQUIM, 1.6, true)
	Base.escrever(ci, Base.MAO_F, c - Vector2(0, 36), "N", 24, NANQUIM, true)


func _desenhar_marca(ci: Control) -> void:
	var p := _m(cel.posicao_jogador.x, cel.posicao_jogador.z)
	var d := Vector2(-sin(cel.rumo), -cos(cel.rumo))
	var l := d.orthogonal()
	var cor := Color("#b23c2b")
	var pulso := 0.5 + 0.5 * sin(_t * 2.6)
	ci.draw_circle(p, 17 + pulso * 5, Color(cor, 0.10 + 0.07 * pulso), true, -1.0, true)
	var seta := PackedVector2Array([p + d * 15, p - d * 9 + l * 9.5, p - d * 4.5, p - d * 9 - l * 9.5])
	Base.poligono(ci, seta, cor)
	seta.append(seta[0])
	ci.draw_polyline(seta, Color("#6d1d12"), 1.8, true)


func _process(delta: float) -> void:
	_t += delta
	if _marca:
		_marca.queue_redraw()
