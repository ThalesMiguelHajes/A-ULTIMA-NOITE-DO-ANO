extends "assado.gd"
## Uma pista em cima da mesa.

const Desenho := preload("cartao.gd")

var desenho: Desenho


func _init(id: String, k := 1.0) -> void:
	desenho = Desenho.new(id, k)
	super(desenho, 22.0 * k)
	pivot_offset = size / 2.0


func pino() -> Vector2:
	return Vector2(size.x / 2, 9 * desenho.k)
