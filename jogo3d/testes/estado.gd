extends SceneTree
## godot --headless --path . -s res://testes/estado.gd
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func _init() -> void:
	var e: Node = load("res://scripts/estado.gd").new()
	e._ready()
	e.set("salvar_ligado", false)
	var d: Dictionary = e.dados
	# integridade dos dados: todo id citado existe em algum lugar
	var ids := {"abertura": true, "noite-2": true}
	for g in ["pistas", "contatos"]:
		for k in d[g]:
			ids[k] = true
	for c in d["conversas"]:
		ok(d["contatos"].has(c), "contato existe: " + c)
		for m in d["conversas"][c]:
			ids[m["id"]] = true
			for x in m.get("da", []):
				ids[x] = true
	for c in d["conversas"]:
		for m in d["conversas"][c]:
			for x in m.get("requer", []):
				ok(ids.has(x), "%s requer %s" % [m["id"], x])
	for l in d["ligacoes"]:
		ok(ids.has(l["a"]) and ids.has(l["b"]) and d["pistas"][l["da"]].get("conclusao", false), "ligação → " + l["da"])
	for r in d["recebidas"]:
		ok(d["contatos"].has(r["contato"]) and r["quando"].all(func(x): return ids.has(x)), "recebida " + r["id"])
	# comportamento
	e.dar("abertura")
	ok(e.contatos() == ["pousada"] and e.nao_lidas["pousada"] == 3, "reserva chega na abertura")
	ok(not e.ligar("p-relogio", "p-computador")["ok"], "não liga pista que não tem")
	e.dar("p-relogio"); e.dar("p-computador")
	ok(e.ligar("p-computador", "p-relogio")["nova"] and e.tem("c-sete"), "liga em qualquer ordem")
	ok(not e.ligar("p-computador", "p-relogio")["nova"], "conclusão não repete")
	e.dar("beatriz"); e.dar("noite-2")
	ok(e.assuntos("beatriz").map(func(m): return m["id"]) == ["b-oi"], "só um assunto no começo")
	ok(e.enviar("beatriz", "b-luz") == [], "não manda assunto que não conhece")
	e.enviar("beatriz", "b-oi"); e.dar("p-faisca")
	ok("b-luz" in e.assuntos("beatriz").map(func(m): return m["id"]), "pista nova vira assunto")
	ok(e.historico["beatriz"].size() == 4, "histórico guarda a conversa")
	# tempo: 28 min reais do começo ao fim, e o que sobrevive
	var fim := [0]
	var minutos := []
	e.recomecou.connect(func(): fim[0] += 1)
	e.minuto_mudou.connect(func(m): minutos.append(m))
	for i in 28 * 60 - 1:
		e.avancar(1.0)
	ok(fim[0] == 0 and e.hora() == 23 * 60 + 58, "a noite ainda não acabou aos 27min59")
	e.avancar(1.1)
	ok(fim[0] == 1 and minutos.size() == 379, "23h59 aos 28 min, sem pular nenhum minuto")
	e.recomecar_noite()
	ok(e.hora_texto() == "17:40" and e.hora_texto(7) == "17:33", "volta às 17h40")
	ok(e.tem("c-sete") and e.tem("beatriz") and not e.tem("b-falou"), "pistas ficam, pessoas esquecem")
	ok(e.assuntos("beatriz").map(func(m): return m["id"]) == ["b-oi"] and e.historico["beatriz"].size() == 5, "conversa recomeça, histórico fica")
	print("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas)
	e.free()
	quit(falhas)
