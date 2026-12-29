class_name Taco
extends MeshInstance3D
## O taco na mão do Gustavo: em pé enquanto ele espera ou anda, deitado sobre a mesa quando ele mira, e a tacada.
## Às 18h32 e 18h39 ele joga sozinho; numa partida, quem manda é a Sinuca (mirar / descansar).

const MEIO := 0.71                   # do meio à ponta
const ALTO := 0.0078                 # a ponta, acima da origem do modelo
const NA_SALA := [1102, 1125]        # quando ele está com a mesa só para ele
const TACADAS := [1112, 1119]        # as mesmas de Comodos._tacada
const MESA := Vector3(-8.9, 0.798, -7.3)
const BRANCA := Vector3(-0.62, 0, 0.17)
const RUMO := Vector3(0.72, 0, -0.07)

var mundo: Mundo
var quem: Pessoa
var da_partida := false              # a Sinuca está usando
var mira := 0.0                      # 0 = em pé; 1 = deitado na mira
var _quer := 0.0
var _ponta := Vector3.ZERO           # onde a ponta está, quando mira
var _eixo := Vector3.RIGHT           # para onde ela aponta
var _anda := 0.0
var _desde_tacada := 9.0


func montar() -> void:
	quem = mundo.pessoas["gustavo"]
	var sala: Node3D = mundo.comodos._salas["jogos"]
	var modelo := sala.find_child("taco", true, false)
	var m: Array = modelo.find_children("*", "MeshInstance3D", true, false) if modelo else []
	if m.is_empty():
		set_process(false)
		return
	mesh = m[0].mesh
	material_override = m[0].get_active_material(0)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visible = false
	Estado.minuto_mudou.connect(func(n: int):
		if n in TACADAS and _joga_so() and mira > 0.5:
			_desde_tacada = 0.0)


## Aponta para a bola: a ponta e o rumo, no mundo.
func mirar(ponta: Vector3, eixo: Vector3) -> void:
	_ponta = ponta
	_eixo = eixo.normalized()
	_quer = 1.0


func descansar() -> void:
	_quer = 0.0


func pronto() -> bool:
	return mira >= 1.0


func _joga_so() -> bool:
	return not da_partida and mundo.jogando and quem.visible and not quem.andando() and Estado.hora() >= NA_SALA[0] and Estado.hora() < NA_SALA[1] and Comodos.de(quem.position) == "jogos"


func _process(delta: float) -> void:
	var so := _joga_so()
	if not da_partida and not so:
		if visible:
			visible = false
			mira = 0.0
			_quer = 0.0
			quem.maos_em = {}
			quem.curvado = 0.0
		return
	if so:
		_sozinho(delta)
	visible = quem._corpo.visible and mundo.comodos._salas["jogos"].visible
	mira = move_toward(mira, _quer if not quem.andando() else 0.0, delta * 1.5)
	var f := smoothstep(0.0, 1.0, mira)
	_anda += delta * (7.0 if quem.andando() else 1.3)
	quem.curvado = 1.3 * f
	# em pé: o cabo no chão, do lado direito; andando, um palmo acima dele
	var corpo := quem.global_transform
	var pe := Transform3D(_base(Vector3(0.03, 1.0, 0.06 + 0.02 * sin(_anda)).normalized()), Vector3(-0.34, MEIO + (0.1 + 0.02 * sin(_anda) if quem.andando() else 0.01), 0.2))
	var em_pe := corpo * pe
	var deitado := Transform3D(_base(_eixo), _ponta - _eixo * MEIO)
	deitado.origin -= deitado.basis.y * ALTO
	global_transform = Transform3D(em_pe.basis.slerp(deitado.basis, f), em_pe.origin.lerp(deitado.origin, f) + Vector3(0, 0.16 * sin(f * PI), 0))
	# a direita segura o cabo; a esquerda faz a ponte sobre o pano
	var frente := Vector2(_eixo.x, _eixo.z).normalized()
	var ate := Vector2(_ponta.x - quem.global_position.x, _ponta.z - quem.global_position.z).dot(frente)
	var cabo := clampf(ate - 0.12, 0.62, 1.3)
	var ponte := clampf(ate - 0.62, 0.2, cabo - 0.3)
	var maos := {"_d": to_global(Vector3(lerpf(0.36, MEIO - cabo, f), 0.02, 0.0))}
	if f > 0.02:
		var solta := corpo * Vector3(0.3, 0.86, 0.12)
		maos["_e"] = solta.lerp(to_global(Vector3(MEIO - ponte, 0.03, 0.0)), f)
	quem.maos_em = maos


## O modelo deita no eixo x.
func _base(eixo: Vector3) -> Basis:
	var lado := eixo.cross(Vector3.UP if absf(eixo.y) < 0.9 else Vector3.BACK).normalized()
	return Basis(eixo, lado.cross(eixo), lado)


## Mira a branca um pouco antes da hora, balança o taco e bate.
func _sozinho(delta: float) -> void:
	_desde_tacada += delta
	var falta: float = TACADAS.map(func(m): return m - Estado.minuto).filter(func(x): return x > 0.0).reduce(func(a, b): return minf(a, b), 99.0)
	if not (falta < 0.85 or _desde_tacada < 1.1) or quem.conversando:
		descansar()
		return
	var d := RUMO.normalized()
	var eixo := Vector3(d.x * cos(0.1), -sin(0.1), d.z * cos(0.1))
	var recuo := 0.05 + 0.045 * sin(mundo._t * 4.2)
	if _desde_tacada < 1.1:
		recuo = lerpf(0.09, -0.16, minf(_desde_tacada / 0.09, 1.0))
	mirar(MESA + BRANCA - eixo * (0.03 + recuo), eixo)
