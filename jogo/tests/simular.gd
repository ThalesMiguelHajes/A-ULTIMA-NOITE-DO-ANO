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

	# Rádio: girar não custa; ouvir uma estação custa na 1ª vez da noite
	var m0: int = G.minute
	var st: Dictionary = G.radio_peek(96.45)
	_check(st["sintonizado"] and G.minute == m0, "radio_peek não gasta tempo")
	st = G.radio_tune(90.00)
	_check(not st["sintonizado"] and st["texto"] != "" and G.minute == m0, "fora de estação: estática, sem custo")
	st = G.radio_tune(96.45)
	_check(st["titulo"] == "A voz de Mauro", "96.45 na casa de máquinas: a voz de Mauro")
	_check(G.registros.has("r-voz-mauro"), "ouvir a 96.45 dá 'A voz antes da voz'")
	_check(G.minute == m0 + 2, "ouvir a estação custa 2 min")
	G.radio_tune(96.46)
	_check(G.minute == m0 + 2, "ouvir de novo a mesma estação não custa")
	st = G.radio_tune(101.37)
	_check(str(st["texto"]).contains("Registro experimental número dezessete"), "101.37 devolve o registro experimental")
	_check(G.registros.has("r-registro-17"), "ouvir a 101.37 dá 'Registro dezessete'")
	_check(G.radio_tune(101.40)["sintonizado"], "tolerância de ~0.05 no dial")
	_check(not G.radio_tune(101.45)["sintonizado"], "fora da tolerância volta a ser chiado")
	_check(G.radio_peek(88.0)["frequencia"] == 88.0 and G.radio_peek(108.0)["frequencia"] == 108.0, "dial vai de 88.00 a 108.00")
	_wait_until(22 * 60 + 40)
	_check(G.registros.has("r-agentes-saem"), "viu os agentes saírem às 22h12")
	_check(G.registros.has("r-aviso"), "ouviu o aviso das 22h36")
	_check(G.radio_tune(96.45)["titulo"] == "Rádio da manutenção", "96.45 depois das 22h36 é só a manutenção")
	_wait_until(22 * 60 + 45)
	_check(G.registros.has("r-mauro-some"), "viu Mauro sumir às 22h44")
	_check(G.npc_location("mauro") == "", "Mauro sumiu do mapa")
	var n1: int = G.night
	_wait_until(23 * 60 + 59)
	_check(G.night == n1 + 1, "23h59 reinicia a noite")
	_check(G.minute == G.START and G.location == "estacionamento", "volta às 17h40 no estacionamento")
	_check(G.registros.has("r-caderno"), "registros sobrevivem ao reinício")
	_check(G.npc_location("mauro") == "casa-maquinas", "Mauro de volta na nova noite")

	# Mural: ligar pistas gera conclusões, que liberam os rastros
	_check(not G.link("r-caderno", "r-marcas")["ok"], "mural: pistas sem relação não se ligam")
	var lk: Dictionary = G.link("r-disjuntores", "r-agentes-saem")
	_check(lk["ok"] and lk["nova"] and G.registros.has("r-c-luz"), "mural: disjuntores + agentes saem = conclusão da luz")
	_check(not G.link("r-agentes-saem", "r-disjuntores")["nova"], "mural: ligar de novo não repete a conclusão")
	_check(G.link("r-aviso", "r-caderno")["ok"] and G.registros.has("r-c-voz"), "mural: caderno + aviso = conclusão da voz")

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
	_check(not _has_action("rastro-radio"), "rastro do rádio não é mais botão de ação")
	_check(not G.radio_transmit(96.30), "transmitir na 96.30 não funciona")
	_check(not G.radio_transmit(101.37), "transmitir na 101.37 não funciona")
	_check(not G.flags.has("aviso_trocado"), "frequência errada não troca o aviso")
	_check(not G.radio_peek(96.45)["transmitir"].is_empty(), "96.45 oferece 'Transmitir' às 22h14")
	_check(G.radio_transmit(96.45), "ROTA RÁDIO: transmitiu na 96.45")
	_check(not G.radio_transmit(96.45), "só se transmite uma vez por noite")
	_wait_until(22 * 60 + 50)
	_check(G.flags.has("mauro_salvo"), "ROTA RÁDIO: Mauro salvo")
	_check(not G.flags.has("estabilizador_quebrado"), "ROTA RÁDIO: estabilizador inteiro")

	# Frequência errada deixa Mauro sumir
	_wait_until(23 * 60 + 59)
	G.travel("area-servico")
	G.travel("casa-maquinas")
	_wait_until(22 * 60 + 14)
	G.radio_transmit(96.60)
	G.radio_transmit(95.45)
	_wait_until(22 * 60 + 50)
	_check(not G.flags.has("mauro_salvo") and G.npc_location("mauro") == "", "frequência errada não salva o Mauro")

	# Sem a conclusão do mural, a 96.45 não aceita transmissão
	for falta in ["r-c-voz"]:
		G.setup(false)
		G.registros = ["r-fora-de-fase", "r-caderno", "r-aviso", "r-c-voz"]
		G.registros.erase(falta)
		G.travel("area-servico")
		G.travel("casa-maquinas")
		_wait_until(22 * 60 + 14)
		_check(G.radio_peek(96.45)["transmitir"].is_empty(), "sem '%s': nada para transmitir" % falta)
		_check(not G.radio_transmit(96.45), "sem '%s': transmitir não funciona" % falta)
		_wait_until(22 * 60 + 50)
		_check(not G.flags.has("mauro_salvo"), "sem '%s': Mauro não é salvo" % falta)

	# Fora da casa de máquinas também não
	G.setup(false)
	G.registros = ["r-fora-de-fase", "r-caderno", "r-aviso", "r-c-voz"]
	G.travel("area-servico")
	_wait_until(22 * 60 + 14)
	_check(not G.radio_transmit(96.45), "transmitir longe do rádio de Mauro não funciona")

	# Ir e vir no trajeto: evento no destino na hora exata da chegada
	G.setup(false)
	G.travel("varanda")  # chega 17h42
	G.wait(1)            # 17h43: taças
	_check(G.registros.has("r-tacas"), "vê as taças ao esperar na varanda")

	# Sem a conclusão da luz, o rastro da luz não aparece
	G.setup(false)
	G.registros = ["r-fora-de-fase", "r-disjuntores", "r-agentes-saem"]
	G.travel("area-servico")
	_wait_until(22 * 60 + 1)
	_check(not _has_action("rastro-luz"), "sem a conclusão do mural, nada de rastro da luz")

	# Conversa pelo portal (liberada por conclusão)
	G.setup(false)
	G.travel("varanda")
	G.travel("recepcao")  # 17h43: Beatriz no balcão
	_check(G.conversations_for("computador").is_empty(), "sem conclusão: o portal é só um computador")
	G.registros.append("r-beatriz")
	_check(G.link("r-beatriz", "r-fora-de-fase")["ok"], "mural: Beatriz sente + fora de fase = escrever no portal")
	var conv: Array = G.conversations_for("computador")
	_check(conv.size() == 1, "conversa com Beatriz liberada no computador")
	var mm: int = G.minute
	G.choose(conv[0], conv[0]["opcoes"][0])
	_check(G.registros.has("r-beatriz-sabe") and G.minute == mm + 5, "escolher uma fala dá o registro e custa 5 min")
	_check(G.conversations_for("computador").is_empty(), "uma conversa por noite")
	_wait_until(18 * 60 + 15)
	G.registros.erase("r-beatriz-sabe")
	_check(G.npc_location("beatriz") != "recepcao", "Beatriz sai do balcão às 18h10")

	print("\n--- últimas linhas da narração ---")
	for line in G.feed.slice(max(0, G.feed.size() - 4)):
		print("  ", line.get("tipo"), " · ", str(line.get("texto", line.get("titulo", ""))).replace("\n", " / "))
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
