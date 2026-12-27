extends Node
## Botões com o dedo, como chega no Android: Input.parse_input_event com toque.
## godot --headless --path . --fixed-fps 60 res://testes/toque.tscn
var mundo: Mundo
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func dedo(p: Vector2) -> void:
	for desce in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = get_viewport().get_screen_transform() * p
		e.pressed = desce
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await get_tree().process_frame
		await get_tree().process_frame

func _ready() -> void:
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await get_tree().create_timer(1.0).timeout
	var a: Abertura = mundo.find_children("*", "Abertura", true, false)[0] if not mundo.find_children("*", "Abertura", true, false).is_empty() else null
	if a == null:
		for c in mundo.get_children():
			if c is Abertura:
				a = c
	a.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	var ui := mundo.ui
	mundo.jogador.position = Vector3(3.0, 0.05, -1.35)
	mundo.jogador.virar_para(-PI / 2, -0.9)
	await get_tree().create_timer(0.3).timeout
	mundo._achar_foco()
	var foco := mundo.foco_id
	await dedo(Vector2(640, 60))                 # primeiro toque: o jogo passa ao modo celular
	ok(foco != "", "tem algo ao alcance (%s)" % foco)
	var vezes := [0]
	var orig: Callable = mundo.itens[foco]["usar"]
	mundo.itens[foco]["usar"] = func(): vezes[0] += 1
	await get_tree().process_frame
	ok(ui._botao.visible, "o botão de usar aparece")
	await dedo(ui._botao.get_global_rect().get_center())
	ok(vezes[0] == 1, "botão de usar responde ao dedo uma vez só (%d)" % vezes[0])
	mundo.itens[foco]["usar"] = orig
	var yaw := mundo.jogador.rotation.y
	await dedo(ui._pausa.get_global_rect().get_center())
	ok(get_tree().paused and ui._menu != null, "pausa abre com o dedo")
	var minuto := Estado.minuto
	await get_tree().create_timer(1.0).timeout
	ok(Estado.minuto == minuto, "o tempo para na pausa")
	var bs := ui._menu.find_children("*", "Button", true, false)
	await dedo(bs[0].get_global_rect().get_center())
	ok(not get_tree().paused, "voltar funciona com o dedo")
	ok(is_equal_approx(yaw, mundo.jogador.rotation.y), "tocar em botão não mexe a câmera")
	mundo.celular.abrir()
	await get_tree().create_timer(1.0).timeout
	ok(mundo.celular.aberto() and not mundo.jogador.livre, "celular aberto trava o andar")
	minuto = Estado.minuto
	await get_tree().create_timer(1.0).timeout
	ok(Estado.minuto > minuto, "o tempo corre com o celular aberto")
	mundo.celular.fechar()
	await get_tree().create_timer(1.0).timeout
	ok(mundo.jogador.livre, "fechou, volta a andar")
	print("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas)
	get_tree().quit(falhas)
