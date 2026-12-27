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
var _t := randf() * 10.0
var _base_y := 0.0


static func nova(pai: Node, quem: String, modelo: String, cor := Color.WHITE) -> Pessoa:
	var p := Pessoa.new()
	p.id = quem
	pai.add_child(p)
	var no := Pecas.por(p, "personagens/" + modelo, Vector3.ZERO, 0, Vector3(0.45, 1.65, 0.35))
	p._cabeca = no.find_child("cabeca", true, false)
	if cor != Color.WHITE:
		for m: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var o := m.mesh.surface_get_material(i)
				if o and o.resource_name == "mat_cor_agente":
					var c: StandardMaterial3D = o.duplicate()
					c.albedo_color = cor
					m.set_surface_override_material(i, c)
	return p


func olhos() -> Vector3:
	return global_position + Vector3(0, 1.4, 0)


## Coloca a pessoa onde ela estaria nesta hora, sem andar.
func situar(minuto: int) -> void:
	_etapa = -1
	for i in rotina.size():
		if rotina[i]["as"] <= minuto:
			_etapa = i
	_caminho = []
	ocupada = false
	alvo_olhar = Vector3.INF
	visible = _etapa >= 0 and not rotina[_etapa].get("some", false)
	if _etapa >= 0:
		var por: Array = rotina[_etapa]["por"]
		position = por[-1]
		_virar_para(rotina[_etapa].get("olha", Vector3.INF), 1.0)


func no_minuto(minuto: int) -> void:
	if _etapa + 1 < rotina.size() and rotina[_etapa + 1]["as"] <= minuto:
		_etapa += 1
		visible = true
		_caminho = rotina[_etapa]["por"].duplicate()


func ir(pontos: Array) -> void:
	_caminho = pontos.duplicate()


func andando() -> bool:
	return not _caminho.is_empty()


func _process(delta: float) -> void:
	if not visible:
		return
	_t += delta
	if andando():
		var d: Vector3 = _caminho[0] - position
		var passo := PASSO * delta
		if d.length() <= passo:
			position = _caminho.pop_front()
			if _caminho.is_empty() and _etapa >= 0 and rotina[_etapa].get("some", false) and not ocupada:
				visible = false
		else:
			position += d.normalized() * passo
			_virar_para(position + d, 6.0 * delta)
	elif _etapa >= 0 and not ocupada:
		_virar_para(rotina[_etapa].get("olha", Vector3.INF), 3.0 * delta)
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
