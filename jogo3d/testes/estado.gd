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
	var ids := {"abertura": true}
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
	e.dar("beatriz")
	ok(e.assuntos("beatriz").map(func(m): return m["id"]) == ["b-oi"], "só um assunto no começo")
	ok(e.enviar("beatriz", "b-luz") == [], "não manda assunto que não conhece")
	e.enviar("beatriz", "b-oi"); e.dar("p-faisca")
	ok("b-luz" in e.assuntos("beatriz").map(func(m): return m["id"]), "pista nova vira assunto")
	ok(e.historico["beatriz"].size() == 4, "histórico guarda a conversa")
	print("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas)
	e.free()
	quit(falhas)
