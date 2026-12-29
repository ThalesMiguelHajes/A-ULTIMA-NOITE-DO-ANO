extends Node
## A tela antes do mundo: que celular troca de modo de vídeo, e o que aparece depois de um fechamento.
## godot --headless --path . res://testes/inicio.tscn
var falhas := 0

func ok(c: bool, s: String) -> void:
	print(("ok    " if c else "FALHA ") + s)
	falhas += 0 if c else 1

func _ready() -> void:
	Estado.salvar_ligado = false
	var gl := "gl_compatibility"
	var g56 := "PowerVR B-Series BXM-8-256"
	ok(Inicio.decidir(true, gl, g56, "", "") == "trocar", "Moto G56 em OpenGL troca de modo")
	ok(Inicio.decidir(true, gl, g56, "", "desenhar o primeiro quadro") == "trocar", "mesmo que já tenha fechado antes")
	ok(Inicio.decidir(true, "mobile", g56, "mobile", "") == "jogar", "depois da troca, joga direto")
	ok(Inicio.decidir(true, gl, g56, "mobile", "") == "jogar", "se o celular recusar o Vulkan, não fica trocando para sempre")
	ok(Inicio.decidir(true, "mobile", g56, "mobile", "montar a pousada") == "avisar", "se fechar de novo, mostra o motivo")
	for placa in ["Adreno (TM) 619", "Mali-G57 MC2", "PowerVR Rogue GE8320"]:
		ok(Inicio.decidir(true, gl, placa, "", "") == "jogar", placa + ": segue como estava")
	ok(Inicio.decidir(false, gl, "NVIDIA", "", "x") == "jogar", "no computador, nunca aparece")
	# a troca grava o arquivo que o motor lê
	var havia := FileAccess.get_file_as_string(Inicio.VIDEO) if FileAccess.file_exists(Inicio.VIDEO) else ""
	ok(Inicio.escolher_metodo("mobile") and Inicio.metodo_escolhido() == "mobile", "a escolha fica gravada")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Inicio.VIDEO))
	if havia != "":
		FileAccess.open(Inicio.VIDEO, FileAccess.WRITE).store_string(havia)
	ok(ProjectSettings.get_setting("application/config/project_settings_override") == Inicio.VIDEO, "o projeto lê a escolha")
	ok(ProjectSettings.get_setting("application/run/main_scene") == "res://cenas/inicio.tscn", "o jogo abre por aqui")
	Estado.parou_em = "abertura, primeiros segundos"
	ok(Inicio.ficha().contains("abertura, primeiros segundos"), "a ficha diz onde parou")
	var arvore := get_tree()                              # a cena de verdade chega ao mundo
	await arvore.process_frame
	arvore.root.remove_child(self)
	var i: Node = load("res://cenas/inicio.tscn").instantiate()
	arvore.root.add_child(i)
	arvore.current_scene = i
	var t := 0.0
	while not arvore.current_scene is Mundo and t < 20.0:
		await arvore.process_frame
		t += 0.016
	ok(arvore.current_scene is Mundo, "e segue para a pousada")
	print("INÍCIO: %s" % ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	arvore.quit(falhas)
