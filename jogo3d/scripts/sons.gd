class_name Sons
extends Node3D
## Todos os sons do mundo, por nome de arquivo em res://sons.

var _tocadores := {}


## onde = Vector3.INF para som sem lugar (ambiente, interface).
func por(nome: String, onde := Vector3.INF, db := 0.0, laco := false, alcance := 3.0) -> void:
	var caminho := "res://sons/%s.ogg" % nome
	if not ResourceLoader.exists(caminho):
		return
	var st: AudioStreamOggVorbis = load(caminho)
	st.loop = laco
	var p: Node
	if onde == Vector3.INF:
		p = AudioStreamPlayer.new()
	else:
		p = AudioStreamPlayer3D.new()
		p.position = onde
		p.unit_size = alcance
		p.max_distance = alcance * 12.0
	p.stream = st
	p.volume_db = db
	p.max_polyphony = 3                      # uma batida não corta a cauda da anterior
	add_child(p)
	_tocadores[nome] = p


func toca(nome: String) -> void:
	if _tocadores.has(nome):
		_tocadores[nome].play()


func para(nome: String) -> void:
	if _tocadores.has(nome):
		_tocadores[nome].stop()


func volume(nome: String, db: float) -> void:
	if _tocadores.has(nome):
		_tocadores[nome].volume_db = db


func mover(nome: String, onde: Vector3) -> void:
	if _tocadores.has(nome) and _tocadores[nome] is Node3D:
		_tocadores[nome].global_position = onde
