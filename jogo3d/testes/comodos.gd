extends Node
## Sala de estar, salão e escritório: trancas, atalho, chave, gaveta, pistas, foto e apagão.
## godot --headless --path . --fixed-fps 60 res://testes/comodos.tscn
const CARTAO := preload("res://scripts/celular/cartao.gd")
var mundo: Mundo
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

## Passa as frases na tela até poder tocar na próxima coisa.
func usa(id: String) -> void:
	while not mundo.atento():      # uma coisa de cada vez: passa as frases até poder
		mundo.ui.adiantar()
		await get_tree().process_frame
	mundo.usar(id)

func hora(m: float) -> void:
	Estado.minuto = m
	mundo.situar_tudo()

func por(p: Vector3) -> void:
	mundo.jogador.position = p
	await espera(0.3)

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
	Estado.noites = 1                            # a primeira noite tem o seu próprio teste
	Estado.dar("noite-2")
	var c := mundo.comodos
	# toda pista e toda ligação dos dados existe, e toda pista tem quem a dê
	var codigo := ""
	for f in DirAccess.get_files_at("res://scripts"):
		if f.ends_with(".gd"):
			codigo += FileAccess.get_file_as_string("res://scripts/" + f)
	var dados := FileAccess.get_file_as_string("res://dados/mundo.json")
	for l in (FileAccess.get_file_as_string("res://dados/noite1.txt") + FileAccess.get_file_as_string("res://dados/chales.txt")).split("\n"):
		if l.strip_edges().begins_with("!! "):
			codigo += '"%s"' % l.strip_edges().substr(3)
	for p: String in Estado.dados["pistas"]:
		ok(codigo.contains('"%s"' % p) or dados.contains('"da": "%s"' % p) or dados.contains('"da": ["%s"' % p), "alguém dá %s" % p)
	for l in Estado.dados["ligacoes"]:
		ok([l["a"], l["b"], l["da"]].all(func(x): return Estado.dados["pistas"].has(x)), "ligação %s + %s" % [l["a"], l["b"]])
	for k in Estado.dados["conversas"]:
		for m in Estado.dados["conversas"][k]:
			for r: String in m.get("requer", []):
				ok(Estado.dados["pistas"].has(r) or Estado.dados["contatos"].has(r) or dados.count('"%s"' % r) > 1, "conversa %s pede %s" % [m["id"], r])
	# escritório: trancado por fora, abre por dentro e fica aberto para sempre
	hora(1170)                                   # sem Beatriz lá
	await por(Vector3(-3.1, 0.02, -2.2))
	await usa("porta_escritorio")
	await espera(1.0)
	ok(c.portas["porta_escritorio"]["abertura"] == 0.0, "por fora, trancado")
	await por(Vector3(-3.1, 0.02, -4.2))
	await usa("porta_escritorio")
	await espera(1.0)
	ok(c.portas["porta_escritorio"]["abertura"] > 0.9, "por dentro, abre")
	await por(Vector3(1.0, 0.02, 1.5))
	await espera(5.0)
	ok(c.portas["porta_escritorio"]["abertura"] == 0.0, "longe, fecha sozinha")
	await por(Vector3(-3.1, 0.02, -2.2))
	await usa("porta_escritorio")
	await espera(1.0)
	ok(c.portas["porta_escritorio"]["abertura"] > 0.9, "agora abre por fora")
	# parado no vão, a porta não fecha em cima
	await por(Vector3(-3.1, 0.02, -3.07))
	await espera(6.0)
	ok(c.portas["porta_escritorio"]["abertura"] > 0.9, "não fecha em cima de mim")
	# a gaveta pede a chave do sofá
	await por(Vector3(-0.7, 0.02, -6.2))
	await usa("gaveta_e")
	ok(not Estado.tem("p-pendulo"), "gaveta trancada sem a chave")
	await usa("sofa")
	ok(Estado.tem("p-chave") and not c._chave.visible, "peguei a chave")
	await espera(1.0)
	await usa("gaveta_e")
	ok(Estado.tem("p-pendulo"), "a chave abre a gaveta")
	# só se desenha o cômodo onde se está
	await por(Vector3(8.7, 0.02, 1.3))
	await espera(1.0)
	ok(c._salas["salao"].visible and not c._salas["sala_estar"].visible and not mundo.recepcao.visible, "no salão, só o salão")
	await por(Vector3(0, -0.4, 12))
	ok(mundo.recepcao.visible and not c._salas["salao"].visible, "lá fora, só a recepção pela janela")
	# atrás da parede ninguém alcança
	mundo.jogador.position = Vector3(-4.6, 0.02, -2.6)
	await espera(0.2)
	ok(mundo._parede_no_meio("porta_escritorio", mundo.ponto_de("porta_escritorio")), "da sala não se toca na porta do escritório")
	# a foto
	hora(1129.5)
	ok(not c._polaroide.visible, "antes das 18h50 não há foto")
	await espera(12.0)
	ok(c._polaroide.visible, "depois, a foto está na mesa")
	await usa("fotografia")
	ok(Estado.tem("p-foto"), "a foto dá a pista")
	hora(1125)
	ok(not c._polaroide.visible, "na outra noite ela ainda não existe")
	# TV e rádio são elétricos
	await usa("tv")
	ok(c._telas[0].get_shader_parameter("ligada") > 0.5 and Estado.tem("p-tv"), "a TV liga")
	hora(1362.8)
	await usa("tv")
	await espera(2.0)
	ok(c._telas[0].get_shader_parameter("ligada") < 0.5, "o apagão desliga a TV")
	ok(c._luzes.all(func(l): return l.light_energy == 0.0) and c._fogo.light_energy > 1.0, "só a lareira continua")
	# segunda noite: o nono prato
	hora(1100)
	ok(c._taca_extra.visible, "na segunda noite há um lugar a mais")
	# quem fala numa conversa ambiente está ali, à vista
	for f: Dictionary in Estado.dados["cenas"]:
		for n in range(int(f.get("desde", 0)), 3):
			Estado.noites = n
			hora(f["as"])
			for l: Dictionary in f["falas"]:
				var id := str(l["quem"]).to_lower().replace("í", "i")
				if id in ["", "rádio"]:
					continue
				var p: Pessoa = mundo.pessoas[id]
				if not p.visible or Comodos.de(p.position) != f["onde"]:
					ok(false, "%s fala em %s às %s, noite %d" % [l["quem"], f["onde"], Estado.hora_texto(), n + 1])
	# todos têm o que dizer de passagem, na festa, na tempestade e no escuro
	for id: String in mundo.pessoas:
		var fases: Array = Noite1.DE_PASSAGEM[id]
		ok(fases[-1][0] == 1440 and fases.all(func(f): return f[1].size() > 1), "%s fala de passagem" % id)
	# o bilhete só mostra o texto se ele couber (celular/cartao.gd)
	for k: String in Estado.dados["pistas"]:
		var q: Dictionary = Estado.dados["pistas"][k]
		if not q.get("conclusao", false) and not k in CARTAO.FOTOS and not k in CARTAO.PAPEIS and q["texto"].length() > 95:
			ok(false, "o texto de %s não cabe no bilhete" % k)
	print("COMODOS: " + ("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas))
	get_tree().quit(falhas)
