extends Node
## A noite pelo computador: teclas de verdade, do nome no carro até a caixa das taças.
## godot --headless --path . --fixed-fps 60 res://testes/teclado.tscn
var mundo: Mundo
var falhas := 0

func ok(c: bool, s: String) -> void:
	print(("ok    " if c else "FALHA ") + s)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

## so_letra: o sistema manda só o texto, sem dizer qual tecla foi
func tecla(k: Key, desce: bool, so_letra := false) -> void:
	var e := InputEventKey.new()
	e.keycode = KEY_NONE if so_letra else k
	e.physical_keycode = KEY_NONE if so_letra else k
	e.unicode = OS.get_keycode_string(k).to_lower().unicode_at(0) if k >= KEY_A and k <= KEY_Z else (32 if k == KEY_SPACE else 0)
	e.pressed = desce
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func aperta(k: Key, so_letra := false) -> void:
	tecla(k, true, so_letra)
	await get_tree().process_frame
	tecla(k, false, so_letra)
	await get_tree().process_frame

func acao(so_letra: bool) -> void:
	var c := mundo.cenas
	while not c._acao.is_empty() and not c._acao["ok"]:
		var k: Key = Cenas.TECLAS[c._acao["tipo"]]
		if c._acao["tipo"] == "segura":
			tecla(k, true, so_letra)
			await espera(c._acao["total"] + 0.1)
			tecla(k, false, so_letra)
			return
		await aperta(k, so_letra)

func _ready() -> void:
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await get_tree().process_frame
	mundo.jogador.no_pc = true
	var nome: PedirNome
	var t := 0.0
	while not mundo.jogando and t < 230.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		for n in mundo.get_children():
			if n is PedirNome and nome == null:
				nome = n
				await espera(0.8)
				for k in [KEY_E, KEY_L, KEY_E, KEY_SPACE, KEY_E]:
					await aperta(k)
				ok(nome.campo.text.to_lower() == "ele e", "o campo aceita E e espaço (\"%s\")" % nome.campo.text)
				await aperta(KEY_ENTER)
				await espera(0.2)
				ok(Estado.nome.to_lower() == "ele e", "Enter envia o nome (\"%s\")" % Estado.nome)
		if not mundo.cenas._opcoes.is_empty() and mundo.cenas._escolhida < 0:
			await espera(0.3)
			await aperta(KEY_1, true)
		if not mundo.cenas._acao.is_empty():
			await acao(false)
	ok(Estado.fatos.has("isqueiro-salvo"), "E pega o isqueiro no ar")
	ok(mundo.jogando, "cheguei")
	mundo.cenas.rodar("tacas")
	t = 0.0
	while t < 40.0 and not Estado.fatos.has("tacas-salvas") and not Estado.fatos.has("tacas-quebradas"):
		await acao(true)
		await get_tree().process_frame
		t += get_process_delta_time()
	ok(Estado.fatos.has("tacas-salvas"), "E e segurar E salvam as taças, mesmo chegando só o texto")
	print("TECLADO: %s" % ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
