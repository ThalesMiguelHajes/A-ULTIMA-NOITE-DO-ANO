extends SceneTree
## Só a sintaxe dos roteiros: godot --headless --path . -s res://testes/roteiro_ok.gd
func _init() -> void:
	var erros := 0
	var ids := {}
	for f in ["noite1", "noite2"]:
		var r: RefCounted = load("res://scripts/roteiro.gd").ler("res://dados/%s.txt" % f)
		for e in r.erros:
			print("ERRO ", f, " ", e)
		for id in r.cenas:
			if ids.has(id):
				print("ERRO ", f, " cena repetida nos dois arquivos: ", id)
				erros += 1
			ids[id] = true
		erros += r.erros.size()
		print("%s: %d cenas, %d erros" % [f, r.cenas.size(), r.erros.size()])
	quit(erros)
