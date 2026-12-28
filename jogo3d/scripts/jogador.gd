class_name Jogador
extends CharacterBody3D
## Primeira pessoa para celular (deitado) e PC, no mesmo script.
## Celular: polegar esquerdo anda, polegar direito olha; toque curto usa.
## PC: mouse olha, WASD anda, E ou clique usa.

signal tocou_na_tela(pos: Vector2)   # toque curto, para escolher um objeto
signal usar                          # E / clique: usa o que está em foco
signal passou                        # o toque que já largou o que estava de perto: só passa a frase

const ALTURA_OLHOS := 1.6
const VELOCIDADE := 2.1
const RAIO_DIRECIONAL := 95.0
const TOQUE_CURTO := 0.28
const TOQUE_PARADO := 22.0

var camera := Camera3D.new()
var livre := false                   # false durante cenas
var sentado := false                 # no carro: olha, mas não anda
var no_pc := false
var giro_total := 0.0                # quanto já olhou em volta (radianos)
var andou := 0.0

var direcional := Vector2.ZERO       # -1..1
var dir_origem := Vector2.INF        # para a interface desenhar
var dir_ponta := Vector2.ZERO

var em_botao := Callable()            # (Vector2) -> bool, dado pela interface
var ao_pousar := Callable()           # () -> bool: o dedo encostou; larga a foto ou a aproximação
var _dedos := {}                     # indice -> {papel, inicio, tempo, andou}
var _pitch := 0.0
var _balanco := 0.0
var _foco: Tween
var _perto := false                  # olhando um objeto de perto


func _ready() -> void:
	var forma := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.24
	cap.height = 1.7
	forma.shape = cap
	forma.position.y = 0.86
	add_child(forma)
	camera.position.y = ALTURA_OLHOS
	camera.near = 0.04
	camera.cull_mask = 1                     # a camada 2 é o que só uma foto mostra
	camera.far = 70.0
	floor_snap_length = 0.35
	floor_max_angle = deg_to_rad(50)
	add_child(camera)
	camera.make_current()
	no_pc = not DisplayServer.is_touchscreen_available()
	get_viewport().size_changed.connect(_ajustar_visao)
	_ajustar_visao()


func _ajustar_visao() -> void:
	camera.fov = campo_normal()


func campo_normal() -> float:
	# telas muito largas (20:9) já mostram bastante dos lados
	var s := get_viewport().get_visible_rect().size
	return 60.0 if s.x / s.y > 1.9 else 64.0


# ---------------------------------------------------------------- entrada

func _unhandled_input(ev: InputEvent) -> void:
	# o Godot cria um clique de mouse para cada toque, para os botões funcionarem no
	# celular; aqui o toque já é tratado, então esse clique falso não conta
	if ev is InputEventMouse and ev.device == InputEvent.DEVICE_ID_EMULATION:
		return
	if ev is InputEventScreenTouch:
		no_pc = false
		_dedo(ev)
	elif ev is InputEventScreenDrag:
		_arrasto(ev)
	elif no_pc and ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_girar(ev.relative * 0.0024)
	elif no_pc and ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			if ao_pousar.is_valid():
				ao_pousar.call()
		else:
			usar.emit()
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		var k := Cenas.tecla_de(ev)
		if k == KEY_E or ev.keycode == KEY_E:
			usar.emit()
		elif k in [KEY_W, KEY_A, KEY_S, KEY_D]:
			afastar()                        # quem sai andando já viu
		elif k == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _dedo(ev: InputEventScreenTouch) -> void:
	if ev.pressed and em_botao.is_valid() and em_botao.call(ev.position):
		return                               # o dedo está num botão da tela
	if ev.pressed:
		var s := get_viewport().get_visible_rect().size
		var papel := "olhar"
		var ja_anda := _dedos.values().any(func(d): return d["papel"] == "andar")
		if not sentado and not ja_anda and ev.position.x < s.x * 0.42 and ev.position.y > s.y * 0.25:
			papel = "andar"
			dir_origem = ev.position
			dir_ponta = ev.position
		var largou: bool = ao_pousar.is_valid() and ao_pousar.call()
		_dedos[ev.index] = {"papel": papel, "inicio": ev.position, "tempo": Time.get_ticks_msec(), "andou": 0.0, "largou": largou}
	elif _dedos.has(ev.index):
		var d: Dictionary = _dedos[ev.index]
		_dedos.erase(ev.index)
		if d["papel"] == "andar":
			direcional = Vector2.ZERO
			dir_origem = Vector2.INF
		var seg := (Time.get_ticks_msec() - int(d["tempo"])) / 1000.0
		if seg < TOQUE_CURTO and float(d["andou"]) < TOQUE_PARADO and not ev.canceled:
			if d["largou"]:
				passou.emit()
			else:
				tocou_na_tela.emit(ev.position)


func _arrasto(ev: InputEventScreenDrag) -> void:
	if not _dedos.has(ev.index):
		return
	var d: Dictionary = _dedos[ev.index]
	d["andou"] = float(d["andou"]) + ev.relative.length()
	if d["papel"] == "andar":
		dir_ponta = ev.position
		var v := (ev.position - dir_origem) / RAIO_DIRECIONAL
		direcional = v.limit_length(1.0) if v.length() > 0.14 else Vector2.ZERO
		if direcional != Vector2.ZERO:
			d["andou"] = TOQUE_PARADO     # andou: soltar não conta como toque
	else:
		_girar(ev.relative * 0.0042)


func _girar(d: Vector2) -> void:
	if not livre:
		return
	giro_total += d.length()
	rotation.y -= d.x
	_pitch = clampf(_pitch - d.y, -1.25, 1.2)
	camera.rotation.x = _pitch


# ---------------------------------------------------------------- movimento

func _physics_process(delta: float) -> void:
	var v := direcional
	if v == Vector2.ZERO:
		v = Vector2(
			float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
			float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))).limit_length(1.0)
	if sentado:
		return
	if not livre:
		v = Vector2.ZERO
	var alvo := (global_basis * Vector3(v.x, 0, v.y)) * VELOCIDADE
	velocity.x = move_toward(velocity.x, alvo.x, 12.0 * delta)
	velocity.z = move_toward(velocity.z, alvo.z, 12.0 * delta)
	velocity.y = 0.0 if is_on_floor() else velocity.y - 9.8 * delta
	var antes := global_position
	move_and_slide()
	var passo := Vector2(antes.x - global_position.x, antes.z - global_position.z).length()
	andou += passo
	# balanço leve, quase flutuando
	_balanco += passo * 4.2
	camera.position.y = ALTURA_OLHOS + sin(_balanco) * 0.012


## Leva o olhar até um ponto (e aproxima), segura e devolve o controle. afastar() devolve antes.
func olhar_de_perto(ponto: Vector3, campo: float, segura: float) -> void:
	livre = false
	_perto = true
	soltar_dedos()
	var dir := ponto - camera.global_position
	var yaw := atan2(-dir.x, -dir.z)
	var pitch := atan2(dir.y, Vector2(dir.x, dir.z).length())
	if _foco:
		_foco.kill()
	_foco = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_foco.tween_property(self, "rotation:y", rotation.y + wrapf(yaw - rotation.y, -PI, PI), 0.45)
	_foco.parallel().tween_property(camera, "rotation:x", pitch, 0.45)
	_foco.parallel().tween_property(camera, "fov", campo, 0.5)
	_foco.tween_interval(segura)
	_foco.tween_callback(afastar.bind(true))


func de_perto() -> bool:
	return _perto


## Já viu: o controle volta na hora, de onde o olhar estiver. Os primeiros 0,2 s não contam (toque repetido).
func afastar(ja := false) -> bool:
	if not _perto or (not ja and _foco.get_total_elapsed_time() < 0.2):
		return false
	_perto = false
	_foco.kill()
	_foco = create_tween().set_trans(Tween.TRANS_SINE)
	_foco.tween_property(camera, "fov", campo_normal(), 0.3 if ja else 0.15)
	_pitch = camera.rotation.x
	livre = true
	return true


func virar_para(yaw: float, pitch := 0.0) -> void:
	rotation.y = yaw
	_pitch = pitch
	camera.rotation.x = pitch


func soltar_dedos() -> void:
	_dedos.clear()
	direcional = Vector2.ZERO
	dir_origem = Vector2.INF
