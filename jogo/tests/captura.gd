extends Node
## Só para desenvolvimento: tira prints da tela em alguns momentos da noite.
## Ativado por: godot --path jogo -- --captura=/pasta

func _ready() -> void:
	var dir := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--captura="):
			dir = a.substr(10)
	if dir == "":
		queue_free()
		return
	Game.setup(false)
	await _shot(dir + "/1-chegada.png")
	Game.travel("varanda")
	Game.wait(1)
	await _shot(dir + "/2-tacas.png")
	Game.travel("recepcao")
	Game.travel("area-servico")
	Game.travel("casa-maquinas")
	while Game.minute < 22 * 60 + 5:
		Game.wait(min(15, 22 * 60 + 5 - Game.minute))
	await _shot(dir + "/3-casa-maquinas.png")
	var main := get_tree().root.get_node("Main")
	main._show_registros(true)
	await _shot(dir + "/4-registros.png")
	main._show_registros(false)
	# rádio: sintonizado no registro científico
	main._open_radio()
	main.radio.tune_to(101.37, true)
	await _shot(dir + "/5-radio-10137.png")
	# rádio: fora de estação
	main.radio.tune_to(93.12)
	await _shot(dir + "/6-radio-estatica.png")
	# rádio: 96.45 com "Transmitir" (registros dados à mão)
	for r in ["r-caderno", "r-aviso"]:
		Game.registros.append(r)
	while Game.minute < 22 * 60 + 14:
		Game.wait(min(15, 22 * 60 + 14 - Game.minute))
	main.radio.tune_to(96.47, true)
	await _shot(dir + "/7-radio-transmitir.png")
	main.radio.close()
	main._open_mapa()
	await _shot(dir + "/8-mapa.png")
	main.mapa.go("area-servico")
	await _shot(dir + "/9-depois-do-mapa.png")
	get_tree().quit()


func _shot(path: String) -> void:
	for i in 12:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(path)
