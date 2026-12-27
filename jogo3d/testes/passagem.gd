extends Node
## Quem passa por uma porta de dentro abre a porta antes.
## godot --headless --path . --fixed-fps 60 res://testes/passagem.tscn
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func _ready() -> void:
	Estado.salvar_ligado = false
	var mundo: Mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await get_tree().create_timer(0.3).timeout
	for a in mundo.get_children():
		if a is Abertura:
			a.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	mundo.jogador.position = Vector3(1.5, 0.02, 1.9)
	for caso in [["livia", 1071.5, 2, "x", -4.0], ["beatriz", 1174.5, 0, "z", -3.0], ["beatriz", 1259.5, 0, "z", -3.0], ["beatriz", 1364.5, 0, "z", -3.0]]:
		Estado.minuto = caso[1]
		mundo.situar_tudo()
		var q: Pessoa = mundo.pessoas[caso[0]]
		var p: Dictionary = mundo.recepcao._portas[caso[2]]
		var antes: float = q.position[caso[3]]
		var cruzou := false
		var aberta := 0.0
		for i in 60 * 30:
			await get_tree().process_frame
			var agora: float = q.position[caso[3]]
			if (antes > caso[4]) != (agora > caso[4]) and absf(agora - antes) < 0.5 and q.visible:
				cruzou = true
				aberta = p["abertura"]
				break
			antes = agora
		ok(cruzou and aberta > 0.6, "%s às %d: cruzou=%s com a porta %.0f%% aberta (está em %s, visível=%s)" % [caso[0], caso[1], cruzou, aberta * 100, q.position, q.visible])
		for i in 60 * 6:
			await get_tree().process_frame
		ok(p["abertura"] == 0.0, "a porta fechou depois")
	print("PASSAGEM: " + ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
