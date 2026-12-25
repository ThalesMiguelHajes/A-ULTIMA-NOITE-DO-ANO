extends Node
## Só para desenvolvimento: tira prints de vários momentos do jogo.
## Ativado por: godot --path jogo -- --captura=/pasta

var main: Node
var dir := ""


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--captura="):
			dir = a.substr(10)
	if dir == "":
		queue_free()
		return
	await get_tree().process_frame
	main = get_tree().root.get_node("Main")
	Game.setup(false)

	_clean()
	await _shot("01-estacionamento")

	Game.travel("varanda")
	Game.travel("recepcao")
	while Game.minute < 17 * 60 + 52:
		Game.wait(1)
	_clean()
	await _shot("02-recepcao-checkin")

	var relogio := _obj("relogio")
	main._on_object(relogio)
	await _shot("03-ficha-relogio")

	main._close_sheet()
	main.closeup.open(relogio, Game.actions_for("relogio"))
	await _shot("04-zoom-relogio")
	main.closeup.close()

	_clean()
	main._show_caption("Ouvir o relógio", "Tique. Taque. O relógio está sete minutos atrasado e, mesmo assim, é a única coisa no mundo que anda junto com você.")
	await _shot("05-legenda")

	_clean()
	main._show_cutscene("18h50", "A fotografia", "Helena junta todo mundo perto da lareira. O flash estoura e, por um instante, você sente o próprio contorno, inteiro.")
	await _shot("06-evento")

	_clean()
	for r in ["r-beatriz", "r-disjuntores", "r-agentes-saem", "r-caderno", "r-aviso", "r-espelho"]:
		if not Game.registros.has(r):
			Game.registros.append(r)
	Game.link("r-beatriz", "r-fora-de-fase")
	main._open_mural()
	await _shot("07-mural")
	main.mural._card_input(_tap(), "r-disjuntores")
	main.mural._card_input(_tap(), "r-agentes-saem")
	await _shot("08-mural-conclusao")
	main.mural.close()

	_clean()
	main._open_conversation(Game.conversations_for("computador")[0])
	await _shot("09-portal-beatriz")
	main._close_sheet()

	_clean()
	main._play_reset("Um grito. Uma coisa grande demais no canto do olho. E então chuva fina, cascalho molhado, faróis na neblina.")
	await get_tree().create_timer(0.8).timeout
	await _shot("10-rebobinando")
	get_tree().quit()


func _clean() -> void:
	main._queue.clear()
	main._last_n = Game.feed_seq
	main.caption.visible = false
	main.cutscene.visible = false
	main._busy = false
	main._refresh_scene()


func _obj(id: String) -> Dictionary:
	for o in Game.loc().get("cena", {}).get("objetos", []):
		if o["id"] == id:
			return o
	return {}


func _tap() -> InputEventMouseButton:
	var e := InputEventMouseButton.new()
	e.pressed = true
	e.button_index = MOUSE_BUTTON_LEFT
	return e


func _shot(name: String) -> void:
	for i in 14:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, name])
