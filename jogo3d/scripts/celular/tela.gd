extends Control
## O que toda tela do celular tem. `cel` é o Celular.

const Base := preload("base.gd")
const Rolagem := preload("rolagem.gd")
const BARRA := 42.0                          # altura da barra de status

var cel: Celular
var deitada := false                         # o aparelho vira de lado para esta tela
var _anims: Array[Tween] = []


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


## O tamanho já está certo quando isto roda.
func montar() -> void:
	pass


## Volta um passo dentro da tela. false: não tinha para onde, sai para o início.
func voltar() -> bool:
	return false


## Alguma coisa mudou no Estado.
func atualizar() -> void:
	pass


## Animação da tela: morre junto com o conteúdo.
func anim() -> Tween:
	var t := create_tween()
	_anims = _anims.filter(func(a): return a.is_valid())
	_anims.append(t)
	return t


func limpar() -> void:
	for t in _anims:
		t.kill()
	_anims.clear()
	for c in get_children():
		remove_child(c)
		c.queue_free()


func _botao_voltar(pos: Vector2, cheio := false) -> Control:
	var b := Base.desenho(Vector2(72, 72), func(ci: Control) -> void:
		if cheio:
			ci.draw_circle(ci.size / 2, 30.0, Color(Base.FUNDO, 0.88), true, -1.0, true)
			ci.draw_circle(ci.size / 2, 30.0, Color(1, 1, 1, 0.12), false, 1.5, true)
		Base.icone(ci, "voltar", ci.size / 2, 19.0, Base.TEXTO))
	b.position = pos
	return Base.tocavel(b, "voltar", cel.voltar)
