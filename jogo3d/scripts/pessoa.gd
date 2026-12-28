class_name Pessoa
extends Node3D
## Alguém da pousada. Segue uma rotina por horário e anda por pontos.
## rotina: [{as: minuto, por: [Vector3…], olha: Vector3, some: bool}]

const PASSO := 1.15                  # metros por segundo real

var id := ""
var rotina: Array = []
var alvo_olhar := Vector3.INF        # algo que chamou atenção agora
var ocupada := false                 # em cena: a rotina espera
var _caminho: Array = []
var _etapa := -1
var _cabeca: Node3D
var _anim: AnimationPlayer            # modelos com esqueleto
var _osso: Skeleton3D
var _giro := Quaternion.IDENTITY
var parada := "parado"
var mundo: Mundo
var _corpo: Node3D
var _modelo := ""
var _cor := Color.WHITE
var _ritmo := 1.0
var conversando := false             # numa cena: parada, de frente para você
var _pressa := 1.0
var falando := false                 # dizendo a legenda que está na tela
var _t := randf() * 10.0
var _base_y := 0.0
var carga: Node3D                     # o que leva nas mãos
var _pega := Transform3D.IDENTITY     # onde a carga está, ou estava, em relação ao corpo
var _firmeza := 0.0                  # 1 = braços na carga; volta a 0 aos poucos quando larga
var balanco := 0.0                    # 0 = firme; 1 = vai cair


static func nova(pai: Node, quem: String, modelo: String, cor := Color.WHITE) -> Pessoa:
	var p := Pessoa.new()
	p.id = quem
	pai.add_child(p)
	p._cor = cor
	p._montar_corpo(modelo)
	return p


## Também serve para trocar de roupa: outro modelo, a mesma pessoa.
func _montar_corpo(modelo: String) -> void:
	if modelo == _modelo:
		return
	_modelo = modelo
	if _corpo:
		_corpo.queue_free()
	_corpo = Pecas.por(self, "personagens/" + modelo, Vector3.ZERO, 0, Vector3(0.45, 1.65, 0.35))
	_cabeca = _corpo.find_child("cabeca", true, false)
	_osso = _corpo.find_child("Skeleton3D", true, false)
	_anim = _corpo.find_child("AnimationPlayer", true, false)
	_ritmo = 1.0
	if _osso and not _anim and Elenco.PESSOAS.has(modelo):
		_anim = Elenco.animar(_corpo, modelo)    # os clipes são de todos, num arquivo só
		_ritmo = Elenco.ritmo(modelo, PASSO)
	if _anim:
		for c in ["parado", "andar", "falar", "digitar", "sentado", "dirigindo"]:
			if _anim.has_animation(c):
				_anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		_anim.play("parado")
		_anim.seek(randf() * _anim.current_animation_length)      # ninguém respira junto
		_anim.mixer_applied.connect(_olhar_osso)
	if _cor != Color.WHITE:
		for m: MeshInstance3D in _corpo.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var o := m.mesh.surface_get_material(i)
				if o and o.resource_name == "mat_cor_agente":
					var c: StandardMaterial3D = o.duplicate()
					c.albedo_color = _cor
					m.set_surface_override_material(i, c)


func olhos() -> Vector3:
	return global_position + Vector3(0, 1.4, 0)


## A etapa que vale agora: a mais tardia que já começou e cuja condição é verdadeira. No empate, a última da lista.
func _etapa_em(minuto: int) -> int:
	var e := -1
	for i in rotina.size():
		var r: Dictionary = rotina[i]
		if r["as"] <= minuto and (e < 0 or r["as"] >= rotina[e]["as"]) and Estado.vale(r.get("se", "")):
			e = i
	return e


## Coloca a pessoa onde ela estaria nesta hora, sem andar.
func situar(minuto: int) -> void:
	_etapa = _etapa_em(minuto)
	_caminho = []
	ocupada = false
	conversando = false
	apressar(false)
	alvo_olhar = Vector3.INF
	visible = _etapa >= 0 and not rotina[_etapa].get("some", false)
	if _etapa >= 0:
		_vestir_da_hora()
		position = _caminho_da(rotina[_etapa])[-1]
		_acomodar()
		_virar_para(rotina[_etapa].get("olha", Vector3.INF), 1.0)


func no_minuto(minuto: int) -> void:
	var e := _etapa_em(minuto)
	if e == _etapa or ocupada and conversando:
		return
	_etapa = e
	if e < 0:
		return
	if rotina[e].get("ja", false):               # some no lugar, sem andar
		_caminho = []
		visible = false
		return
	visible = true
	_vestir_da_hora()
	_caminho = _caminho_da(rotina[e])
	_corpo.position.y = 0.0


## "por": os pontos, um a um. "ate": um lugar de Comodos.CAMINHOS, e "em": o ponto exato no fim.
func _caminho_da(e: Dictionary) -> Array:
	var c: Array = e["por"].duplicate() if e.has("por") else mundo.comodos.rota(position, e["ate"])
	if e.has("em"):
		c.append(e["em"])
	return c


func roupa() -> String:
	return _modelo


## A roupa é a da última etapa que falou nela.
func _vestir_da_hora() -> void:
	var m := -1
	for i in rotina.size():
		if rotina[i].has("modelo") and rotina[i]["as"] <= rotina[_etapa]["as"]:
			m = i
	if m >= 0:
		_montar_corpo(rotina[m]["modelo"])


## Como fica quando chega: sentado, digitando ou só parado.
func _pose() -> String:
	return rotina[_etapa].get("parada", parada) if _etapa >= 0 and not ocupada else (parada if rotina.is_empty() else "parado")


func _acomodar() -> void:
	var sem_clipe := _pose() == "sentado" and not (_anim and _anim.has_animation("sentado"))
	_corpo.position.y = -0.36 if sem_clipe else 0.0


## Escondida atrás de uma parede ela continua vivendo, só não é desenhada.
func desenhar(sim: bool) -> void:
	_corpo.visible = sim
	if carga:
		carga.visible = sim


# ---------------------------------------------------------------- com as mãos ocupadas

const COLO := Vector3(0, 0.93, 0.36)   # o fundo da caixa, em relação aos pés

## Leva um objeto nos braços. Ele passa a ser filho da pessoa até largar().
func carregar(no: Node3D) -> void:
	carga = no
	no.reparent(self, false)
	_firmar()


## Solta o objeto onde ele está e o devolve a outro pai.
func largar(pai: Node) -> void:
	if carga:
		carga.reparent(pai, true)
	carga = null
	balanco = 0.0


func _firmar() -> void:
	var anda := 1.0 if andando() else 0.25
	carga.position = COLO + Vector3(sin(_t * 4.5) * 0.008, absf(sin(_t * 4.5)) * 0.012, 0) * anda
	carga.rotation = Vector3(sin(_t * 5.0) * 0.10, 0, sin(_t * 6.3) * 0.3) * balanco + Vector3(0, 0, sin(_t * 4.5) * 0.02) * anda
	_pega = carga.transform
	_firmeza = 1.0


## Cada braço dobra no cotovelo para a mão chegar no lado da caixa.
func _segurar_carga() -> void:
	for l in [["_d", -1.0], ["_e", 1.0]]:
		var o := [_osso.find_bone("braco" + l[0]), _osso.find_bone("antebraco" + l[0]), _osso.find_bone("mao" + l[0])]
		if -1 in o:
			return
		var para_osso := _osso.global_transform.affine_inverse()
		var mao: Vector3 = para_osso * (global_transform * _pega * Vector3(l[1] * 0.2, 0.05, -0.02))
		var fora := (para_osso.basis * (global_basis * Vector3(l[1] * 0.7, -1.0, -0.5))).normalized()
		var ombro := _osso.get_bone_global_pose(o[0]).origin
		var a := _osso.get_bone_rest(o[1]).origin.length()
		var b := _osso.get_bone_rest(o[2]).origin.length()
		var d := clampf(ombro.distance_to(mao), 0.05, a + b - 0.005)
		var dir := (mao - ombro).normalized()
		var ao_longo := (a * a - b * b + d * d) / (2.0 * d)
		var cotovelo := ombro + dir * ao_longo + (fora - dir * fora.dot(dir)).normalized() * sqrt(maxf(a * a - ao_longo * ao_longo, 0.0))
		_apontar(o[0], o[1], cotovelo)
		_apontar(o[1], o[2], ombro + dir * d)


func _apontar(osso: int, ponta: int, alvo: Vector3) -> void:
	var g := _osso.get_bone_global_pose(osso)
	var de := (_osso.get_bone_global_pose(ponta).origin - g.origin).normalized()
	var q := Quaternion.IDENTITY.slerp(Quaternion(de, (alvo - g.origin).normalized()), _firmeza) * g.basis.get_rotation_quaternion()
	var pai := _osso.get_bone_global_pose(_osso.get_bone_parent(osso)).basis.get_rotation_quaternion()
	_osso.set_bone_pose_rotation(osso, pai.inverse() * q)


func ir(pontos: Array) -> void:
	_caminho = pontos.duplicate()


## Para onde está e espera a conversa acabar. Devolve o caminho que faltava.
func segurar() -> Array:
	var c := _caminho
	_caminho = []
	conversando = true
	return c


func soltar(c: Array) -> void:
	alvo_olhar = Vector3.INF
	conversando = false
	if _caminho.is_empty():
		_caminho = c


## Para alcançar quem anda mais rápido.
func apressar(sim: bool) -> void:
	_pressa = 1.7 if sim else 1.0


func sentada() -> bool:
	return "sentado" in str(_anim.current_animation) if _anim else false


func andando() -> bool:
	return not _caminho.is_empty()


func _process(delta: float) -> void:
	if not visible:
		return
	_t += delta
	if carga:
		_firmar()
	else:
		_firmeza = move_toward(_firmeza, 0.0, delta * 2.0)
	if andando():
		var d: Vector3 = _caminho[0] - position
		var passo := PASSO * _pressa * delta
		if d.length() <= passo:
			position = _caminho.pop_front()
			if _caminho.is_empty() and _etapa >= 0 and rotina[_etapa].get("some", false) and not ocupada:
				visible = false
			elif _caminho.is_empty():
				_acomodar()
		else:
			position += d.normalized() * passo
			_virar_para(position + d, 6.0 * delta)
	elif conversando:
		if not sentada():
			_virar_para(alvo_olhar, 4.0 * delta)
	elif _etapa >= 0 and not ocupada:
		_virar_para(rotina[_etapa].get("olha", Vector3.INF), 3.0 * delta)
	if _anim:
		var c := "andar" if andando() else _pose()
		if falando and c == "parado":
			c = "falar"
		if not _anim.has_animation(c):
			c = "parado"
		if _anim.current_animation != c and _anim.current_animation != "acenar":
			_anim.play(c, 0.25, _ritmo * _pressa if c == "andar" else 1.0)
		return
	# respira parada, balança andando
	scale.y = 1.0 + sin(_t * (9.0 if andando() else 1.6)) * (0.012 if andando() else 0.005)
	if _cabeca:
		var alvo := Vector3.ZERO
		if alvo_olhar != Vector3.INF:
			var l := to_local(alvo_olhar) - _cabeca.position
			alvo = Vector3(clampf(-atan2(l.y, Vector2(l.x, l.z).length()), -0.6, 0.6), clampf(atan2(l.x, l.z), -1.3, 1.3), 0)
		_cabeca.rotation = _cabeca.rotation.lerp(alvo, minf(5.0 * delta, 1.0))


func _virar_para(p: Vector3, peso: float) -> void:
	if p == Vector3.INF:
		return
	var d := p - position
	if Vector2(d.x, d.z).length() > 0.05:
		rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), minf(peso, 1.0))


func olhar(p: Vector3, seg: float) -> void:
	alvo_olhar = p
	await get_tree().create_timer(seg).timeout
	if alvo_olhar == p:
		alvo_olhar = Vector3.INF


## Vira a cabeça depois que o clipe foi aplicado (o osso "cabeca" gira em torno do eixo vertical do corpo).
func _olhar_osso() -> void:
	if _firmeza > 0.0:
		_segurar_carga()
	var i := _osso.find_bone("cabeca")
	var g := Quaternion.IDENTITY
	if alvo_olhar != Vector3.INF:
		var l := to_local(alvo_olhar) - _osso.get_bone_global_pose(i).origin
		g = Quaternion(Vector3.UP, clampf(atan2(l.x, l.z), -1.1, 1.1)) * Quaternion(Vector3.RIGHT, clampf(-atan2(l.y, Vector2(l.x, l.z).length()), -0.5, 0.5))
	_giro = _giro.slerp(g, 0.12)
	var pai := _osso.get_bone_global_pose(_osso.get_bone_parent(i)).basis.get_rotation_quaternion()
	_osso.set_bone_pose_rotation(i, pai.inverse() * _giro * pai * _osso.get_bone_pose_rotation(i))


func acenar() -> void:
	if _anim and _anim.has_animation("acenar"):
		_anim.play("acenar", 0.2)
