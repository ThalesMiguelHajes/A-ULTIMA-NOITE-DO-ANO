extends SceneTree
## Só a sintaxe do roteiro: godot --headless --path . -s res://testes/roteiro_ok.gd
func _init() -> void:
	var r: RefCounted = load("res://scripts/roteiro.gd").ler("res://dados/noite1.txt")
	for e in r.erros:
		print("ERRO ", e)
	print("%d cenas, %d erros" % [r.cenas.size(), r.erros.size()])
	quit(r.erros.size())
