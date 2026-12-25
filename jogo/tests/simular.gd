extends SceneTree
## Joga noites inteiras sem tela, para checar as regras do loop.
## Rode: godot --headless --path jogo -s res://tests/simular.gd

var G
var falhas := 0


func _init() -> void:
	G = load("res://scripts/game.gd").new()
	G.setup(false)

	# Noite 1: aprender
	_check(G.registros.has("r-olhar"), "17h40 no estacionamento dá 'Um deles olhou'")
	_act("obs-estacionamento")
	G.travel("area-servico")
	_act("obs-servico")
	G.travel("casa-maquinas")
	_act("obs-maquinas")
	_act("caderno")  # Mauro está no depósito depois das 18h10
	_check(G.registros.has("r-caderno"), "leu o caderno de Mauro")
	_wait_until(22 * 60 + 40)
	_check(G.registros.has("r-agentes-saem"), "viu os agentes saírem às 22h12")
	_check(G.registros.has("r-aviso"), "ouviu o aviso das 22h36")
	_wait_until(22 * 60 + 45)
	_check(G.registros.has("r-mauro-some"), "viu Mauro sumir às 22h44")
	_check(G.npc_location("mauro") == "", "Mauro sumiu do mapa")
	var n1: int = G.night
	_wait_until(23 * 60 + 59)
	_check(G.night == n1 + 1, "23h59 reinicia a noite")
	_check(G.minute == G.START and G.location == "estacionamento", "volta às 17h40 no estacionamento")
	_check(G.registros.has("r-caderno"), "registros sobrevivem ao reinício")
	_check(G.npc_location("mauro") == "casa-maquinas", "Mauro de volta na nova noite")

	# Noite 2: rota da luz
	G.travel("area-servico")
	_wait_until(22 * 60 + 1)
	_check(_has_action("rastro-luz"), "rastro da luz disponível às 22h01")
	_act("rastro-luz")
	G.travel("casa-maquinas")
	_wait_until(22 * 60 + 50)
	_check(G.flags.has("agente_fica"), "Kaio ficou com Mauro")
	_check(G.registros.has("r-mauro-ficou"), "ROTA LUZ: Mauro ficou")
	_check(G.npc_location("mauro") == "casa-maquinas", "Mauro continua no mapa")
	_check(not G.flags.has("estabilizador_quebrado"), "ROTA LUZ: estabilizador inteiro")
	_wait_until(23 * 60 + 59)

	# Noite 3: rota do rádio
	G.travel("area-servico")
	G.travel("casa-maquinas")
	_wait_until(22 * 60 + 14)
	_check(_has_action("rastro-radio"), "rastro do rádio disponível às 22h14")
	_act("rastro-radio")
	_wait_until(22 * 60 + 50)
	_check(G.flags.has("mauro_salvo"), "ROTA RÁDIO: Mauro salvo")
	_check(not G.flags.has("estabilizador_quebrado"), "ROTA RÁDIO: estabilizador inteiro")

	# Ir e vir no trajeto: evento no destino na hora exata da chegada
	G.setup(false)
	G.travel("varanda")  # chega 17h42
	G.wait(1)            # 17h43: taças
	_check(G.registros.has("r-tacas"), "vê as taças ao esperar na varanda")

	print("\n--- últimas linhas da narração ---")
	for line in G.feed.slice(max(0, G.feed.size() - 4)):
		print("  ", line.replace("\n", " / "))
	print("\n%s (%d falha(s))" % ["OK" if falhas == 0 else "FALHOU", falhas])
	G.free()
	quit(1 if falhas else 0)


func _act(id: String) -> void:
	for a in G.actions_here():
		if a["id"] == id:
			G.do_action(a)
			return
	_check(false, "ação '%s' disponível em %s às %s" % [id, G.location, G.fmt_time(G.minute)])


func _has_action(id: String) -> bool:
	for a in G.actions_here():
		if a["id"] == id:
			return true
	return false


func _wait_until(m: int) -> void:
	var n: int = G.night
	while G.minute < m and G.night == n:
		G.wait(min(15, m - G.minute))


func _check(ok: bool, what: String) -> void:
	print(("  ok   " if ok else "  FALHA ") + what)
	if not ok:
		falhas += 1
