extends Node
## Cozinha e sala de jogos: portas, móveis que abrem, rádio branco, sinuca, alvo e o que muda nas outras noites.
## godot --headless --path . --fixed-fps 60 res://testes/cozinha_jogos.tscn
var mundo: Mundo
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

## Usa quando o jogador está livre (de perto, a câmera prende por uns segundos).
func usa(id: String) -> void:
	while not mundo.jogador.livre or not mundo.atento():      # uma coisa de cada vez: passa as frases até poder
		mundo.ui.adiantar()
		await get_tree().process_frame
	mundo.usar(id)

func hora(m: float, noite := 0) -> void:
	Estado.noites = noite
	Estado.minuto = m
	mundo.situar_tudo()

func por(p: Vector3) -> void:
	mundo.jogador.position = p
	await espera(0.3)

## Anda de verdade, com colisão, de um ponto ao outro.
func anda(a: Vector3, b: Vector3) -> bool:
	mundo.jogador.position = a
	for i in 60 * 5:
		var d := b - mundo.jogador.position
		d.y = 0
		if d.length() < 0.25:
			return true
		mundo.jogador.velocity = d.normalized() * 2.0
		mundo.jogador.move_and_slide()
		await get_tree().physics_frame
	return false

func _ready() -> void:
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await espera(0.5)
	for a in mundo.get_children():
		if a is Abertura:
			a.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	var c := mundo.comodos
	hora(1060)
	for x in [["porta_jogos", Vector3(-5.85, 0.02, -3.3), Vector3(-5.85, 0.02, -5.2), "jogos"], ["porta_cozinha", Vector3(5.65, 0.02, -3.3), Vector3(5.65, 0.02, -5.2), "cozinha"]]:
		await por(x[1])
		ok(not c._salas[x[3]].visible, x[3] + " não se desenha com a porta fechada")
		await usa(x[0])
		await espera(1.0)
		ok(c._salas[x[3]].visible, x[3] + " aparece com a porta aberta")
		ok(await anda(x[1], x[2]), "dá para entrar: " + x[0])
		ok(await anda(x[2], x[1]), "e sair: " + x[0])
		await por(x[2])
		ok(Estado.lugares.has(x[3]), x[3] + " entra no mapa")
	# de cada ponto dá para tocar em cada coisa
	for x in [["geladeira", Vector3(4.86, 0, -8.6)], ["torneira", Vector3(6.6, 0, -8.9)], ["limpeza", Vector3(6.6, 0, -8.7)], ["utensilios", Vector3(9.6, 0, -8.7)], ["radio_b", Vector3(10.3, 0, -8.8)],
		["escala", Vector3(5.4, 0, -7.3)], ["panela", Vector3(8.7, 0, -8.8)], ["porta_servico", Vector3(10.2, 0, -6.05)], ["tomada_cozinha", Vector3(9.75, 0, -8.8)],
		["sinuca", Vector3(-8.9, 0, -5.8)], ["placar", Vector3(-11.2, 0, -7.3)], ["alvo", Vector3(-11.2, 0, -5.4)], ["memoria", Vector3(-10.7, 0, -8.8)], ["armario_j", Vector3(-10.9, 0, -8.8)], ["caixa_som", Vector3(-6.3, 0, -8.2)], ["vitorias", Vector3(-8.3, 0, -8.8)], ["tomada_jogos", Vector3(-6, 0, -6.2)]]:
		mundo.jogador.position = x[1] + Vector3(0, 0.02, 0)
		var p := mundo.ponto_de(x[0])
		var d: Vector3 = p - x[1] - Vector3(0, 1.6, 0)
		mundo.jogador.virar_para(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
		await espera(0.2)
		ok(mundo._perto(x[0]) and not mundo._parede_no_meio(x[0], mundo.ponto_de(x[0])) and mundo.foco_id == x[0], "alcanço %s (foco %s)" % [x[0], mundo.foco_id])
	# geladeira abre, acende e fecha
	await usa("geladeira")
	await espera(1.0)
	ok(c._peca("cozinha", "interior").visible and c._luz_geladeira.light_energy > 0.0, "geladeira aberta e acesa")
	await espera(5.5)
	ok(not c._peca("cozinha", "interior").visible and c._luz_geladeira.light_energy == 0.0, "geladeira fecha sozinha")
	await usa("alvo")
	ok(Estado.tem("p-cabos") and not c._peca("jogos", "alvo").visible, "o alvo esconde os cabos")
	await usa("escala")
	ok(Estado.tem("p-escala") and not Estado.tem("p-turnos"), "escala normal na primeira noite")
	# rádio branco: música, 101.37 só para quem achou a frequência, e fala sem luz
	await usa("radio_b")
	ok(not Estado.tem("p-10137"), "sem a frequência, só música")
	Estado.dar("p-frequencias")
	await espera(1.0)
	await usa("radio_b")
	ok(Estado.tem("p-10137") and c._branco > 100.0, "com ela, 101.37")
	await espera(1.0)                             # o mesmo toque duas vezes seguidas não vale
	hora(1365)
	ok(not mundo.sons._tocadores["viola"].playing, "sem luz a música para")
	await usa("radio_b")
	ok(Estado.tem("p-radio-branco"), "e o rádio ainda fala")
	hora(1362.9)
	await por(Vector3(-6.3, 0.02, -5.4))
	await usa("caixa_som")
	ok(Estado.tem("p-gravacao"), "a caixa de som toca a gravação")
	# a partida
	hora(1111.9)
	for q in ["gustavo", "helena", "agnes"]:
		ok(Comodos.de(mundo.pessoas[q].position) == "jogos" and mundo.pessoas[q].visible, q + " está na sinuca às 18h30")
	var bola: Node3D = c._peca("jogos", "bola_8")
	var antes := bola.position
	await espera(4.0)
	ok(bola.position.distance_to(antes) > 0.7, "a bola 8 rolou")
	ok(not Estado.tem("p-bolas"), "na primeira noite ela fica")
	hora(1111.9, 2)
	ok(bola.position.distance_to(antes) < 0.001, "outra noite, mesa arrumada")
	await espera(10.0)
	ok(bola.position.distance_to(antes) < 0.01 and Estado.tem("p-bolas"), "na terceira, ela volta sozinha")
	ok(c._placar_novo.visible, "e o placar tem os nomes deles")
	await usa("placar")
	await usa("torneira")
	ok(Estado.tem("p-placar") and Estado.tem("p-gotas"), "placar e torneira mudaram")
	# quem ia sumir atrás da porta agora está lá
	hora(1165)
	ok(Comodos.de(mundo.pessoas["helena"].position) == "cozinha", "Helena na cozinha às 19h25")
	hora(1188)
	ok(["livia", "mauro"].all(func(q): return Comodos.de(mundo.pessoas[q].position) == "cozinha"), "Lívia e Mauro na cozinha no jantar")
	print("COZINHA E JOGOS: " + ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
