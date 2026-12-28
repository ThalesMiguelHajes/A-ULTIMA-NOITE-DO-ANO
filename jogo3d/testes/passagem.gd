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
	mundo.noite1.set_process(false)              # aqui só interessa quem anda
	# [quem, minuto antes de sair, porta, eixo e valor da parede]
	var casos := [["beatriz", 1099.6, "porta_escritorio", "z", -3.07], ["beatriz", 1289.6, "porta_escritorio", "z", -3.07],
		["kim", 1121.6, "porta_sala", "x", -4.0], ["osvaldo", 1177.6, "porta_salao", "x", 4.0], ["helena", 1125.6, "porta_jogos", "z", -4.07], ["mauro", 1214.6, "porta_cozinha", "z", -4.07], ["mauro", 1214.6, "porta_servico", "x", 11.07], ["mauro", 1229.6, "porta_maquinas", "z", -14.07], ["livia", 1385.6, "porta_maquinas", "z", -14.07],
		["mauro", 1240.6, "porta_maquinas", "z", -14.07, 0], ["agnes", 1365.6, "porta_sala", "x", -4.0, 0], ["caio", 1120.6, "porta_cozinha", "z", -4.07, 0], ["leroy", 1092.6, "porta_sala", "x", -4.0, 0]]
	for caso in casos:
		Estado.minuto = caso[1]
		Estado.noites = caso[5] if caso.size() > 5 else 1
		mundo.situar_tudo()
		var q: Pessoa = mundo.pessoas[caso[0]]
		var p: Dictionary = mundo.comodos.portas[caso[2]]
		var antes: float = q.position[caso[3]]
		var cruzou := false
		var aberta := 0.0
		for i in 60 * 45:
			await get_tree().process_frame
			var agora: float = q.position[caso[3]]
			if (antes > caso[4]) != (agora > caso[4]) and absf(agora - antes) < 0.5 and q.visible and q.position.z < 3.0:
				cruzou = true
				aberta = p["abertura"]
				break
			antes = agora
		ok(cruzou and aberta > 0.6, "%s às %d: cruzou=%s com a porta %.0f%% aberta (está em %s)" % [caso[0], caso[1], cruzou, aberta * 100, q.position])
	# ninguém pisa em móvel nem atravessa parede: todo trecho liga o mesmo cômodo ou passa por um vão
	for n: String in Comodos.CAMINHOS:
		for v: String in Comodos.CAMINHOS[n].slice(1):
			var a: Vector3 = Comodos.CAMINHOS[n][0]
			var b: Vector3 = Comodos.CAMINHOS[v][0]
			if Comodos.de(a) == Comodos.de(b):
				continue
			var vaos: Array = Comodos.PORTAS.values().map(func(c): return [c[4], c[3]]) + [[Vector3(-2.2, 0, 3.07), 1.0]]
			var passa: bool = vaos.any(func(c): return Geometry3D.get_closest_point_to_segment(c[0], a, b).distance_to(c[0]) < c[1] * 0.3)
			ok(passa, "o caminho %s–%s passa por uma porta" % [n, v])
	print("PASSAGEM: " + ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
