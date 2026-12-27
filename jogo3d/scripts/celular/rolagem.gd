extends Control
## Área que rola com o dedo e continua andando um pouco ao soltar.
## Quem chama é Celular: arrastar(), soltar() e roda().

var conteudo := Control.new()
var deitada := false                         # rola de lado em vez de para baixo
var _pos := 0.0                              # quanto já rolou (>= 0)
var _vel := 0.0
var _segurando := false
var _indo: Tween


func _init() -> void:
	clip_contents = true
	mouse_filter = MOUSE_FILTER_IGNORE
	conteudo.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(conteudo)


func maximo() -> float:
	return maxf(0.0, conteudo.size.x - size.x if deitada else conteudo.size.y - size.y)


func posicao() -> float:
	return _pos


func arrastar(d: Vector2) -> void:
	_parar()
	_segurando = true
	var v := d.x if deitada else d.y
	var fora := _pos < 0.0 or _pos > maximo()
	_por(_pos - v * (0.35 if fora else 1.0))


func soltar(vel: Vector2) -> void:
	_segurando = false
	_vel = -clampf(vel.x if deitada else vel.y, -3200.0, 3200.0)


func roda(passo: float) -> void:
	_parar()
	_por(clampf(_pos + passo, 0.0, maximo()))


func ir_ao_fim(suave := true) -> void:
	ir_para(maximo(), suave)


func ir_para(p: float, suave := true) -> void:
	_parar()
	p = clampf(p, 0.0, maximo())
	if not suave or absf(p - _pos) < 1.0:
		_por(p)
		return
	_indo = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_indo.tween_method(_por, _pos, p, 0.28)


func _parar() -> void:
	_vel = 0.0
	if _indo:
		_indo.kill()


func _por(p: float) -> void:
	_pos = p
	var v := -roundf(p)
	conteudo.position = Vector2(v, 0) if deitada else Vector2(0, v)


func _process(delta: float) -> void:
	if _segurando or (_indo and _indo.is_running()):
		return
	var limite := clampf(_pos, 0.0, maximo())
	if _pos != limite:                       # passou da ponta: volta como mola
		_vel = 0.0
		var p := lerpf(_pos, limite, 1.0 - exp(-14.0 * delta))
		_por(limite if absf(p - limite) < 0.5 else p)
	elif absf(_vel) > 8.0:
		_por(_pos + _vel * delta)
		_vel *= exp(-3.6 * delta)
