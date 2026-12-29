extends Node
## A primeira noite de ponta a ponta, do banco do carro até o diagrama, por três caminhos diferentes.
## godot --headless --path . --fixed-fps 60 res://testes/noite1.tscn -- --caminho=estrada|viga|so|juntos|perde
var mundo: Mundo
var falhas := 0
var caminho := "estrada"
var preferidas := {}                 # trecho do texto da opção -> escolhe
var vistas := {}
var acerta := true
var parado := 0.0
var _ultima := ""

const PLANOS := {
	"estrada": {"acerta": true, "quer": ["pressentimento", "A Helena", "De quem era", "Eu levo", "resolve problema", "Combinado", "lado do Kim", "não me mexi", "já aconteceu", "Vir pra cá", "Vai você", "amei", "(Atender)", "Consigo", "não falei", "Vou com vocês", "Alguém me ligou", "Vamos embora", "mão de Kim"]},
	"viga": {"acerta": true, "quer": ["Me dá esse taco", "Guardar o celular", "Contabilidade", "paciência", "Ouvir até o fim", "Vamos.", "sétimo", "(Recusar)", "Eu vou com você", "Me mostra", "Vamos juntos", "fico do seu lado", "procurar o Mauro"]},
	"juntos": {"acerta": true, "quer": ["pressentimento", "mão"]},
	"perde": {"acerta": false, "quer": []},
	"so": {"acerta": false, "quer": ["(Ficar em silêncio)"]},
}

func ok(c: bool, t: String) -> void:
	print(("ok    " if c else "FALHA ") + t)
	falhas += 0 if c else 1

func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout

func dedo(p: Vector2, desce: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.position = p
	e.pressed = desce
	get_viewport().push_input(e, true)

func arrasta(p: Vector2, r: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.position = p
	e.relative = r
	get_viewport().push_input(e, true)

## Joga a cena que estiver aberta, com o dedo.
func _robo() -> void:
	while true:
		await get_tree().process_frame
		var c := mundo.cenas
		for n in mundo.get_children():
			if n is PedirNome and n.campo.text == "":
				await espera(0.3)
				n.campo.text = "Téo {x}"
				n.campo.text_submitted.emit(n.campo.text)
			elif n is Sintonia and acerta:
				var falta: float = n.certo - n.valor
				dedo(Vector2(600, 500), true)
				arrasta(Vector2(600, 500), Vector2(clampf(falta, -0.01, 0.01) * n._tela.size.x * 1.5, 0))
			elif n.get_script() and n.get_script().get_global_name() == "Sinuca":
				await espera(1.0)
				if is_instance_valid(n):
					n.desistir()
				await espera(1.0)
		if c.ativa == "":
			parado = 0.0
			continue
		vistas[c.ativa] = true
		if not c._opcoes.is_empty() and c._escolhida < 0:
			await espera(0.15)
			var qual := -1
			for i in c._opcoes.size():
				if PLANOS[caminho]["quer"].any(func(q): return q in c._opcoes[i]["texto"]):
					qual = i
			if qual < 0:
				qual = c._opcoes.size() - 1
			if c._opcoes.is_empty():
				continue
			var p: Vector2 = c._opcoes[qual]["ret"].get_center()
			dedo(p, true)
			await get_tree().process_frame
			dedo(p, false)
			await get_tree().process_frame
		elif not c._acao.is_empty() and not c._acao["ok"] and acerta:
			var onde: Vector2 = c._acao["onde"]
			dedo(onde, true)
			if Cenas.RUMO.has(c._acao["tipo"]):
				for k in 4:
					arrasta(onde + Cenas.RUMO[c._acao["tipo"]] * 30.0 * (k + 1), Vector2.ZERO)
			if c._acao["tipo"] == "segura":
				await espera(c._acao["total"])
			await get_tree().process_frame
			dedo(onde, false)
		else:
			if not c.olha_livre and c._acao.is_empty():
				dedo(Vector2(640, 200), true)           # adianta a fala
				dedo(Vector2(640, 200), false)
			parado = parado + get_process_delta_time() if mundo.ui._legenda.text == _ultima else 0.0
			_ultima = mundo.ui._legenda.text
			if parado > 60.0:
				ok(false, "a cena %s travou" % c.ativa)
				get_tree().quit(1)
				return

## Espera a cena passar (ou não existir).
func passou(id: String, seg := 70.0) -> bool:
	var t := 0.0
	while t < seg and not (Estado.fatos.has("cena:" + id) and not mundo.cenas.ocupada()):
		await get_tree().process_frame
		t += get_process_delta_time()
	return Estado.fatos.has("cena:" + id) and not mundo.cenas.ocupada()

func hora(m: float) -> void:
	while mundo.cenas.ocupada():
		await get_tree().process_frame
	while Estado.hora() < int(m):
		Estado.minuto = float(Estado.hora() + 1)
		Estado.minuto_mudou.emit(Estado.hora())
	mundo.situar_tudo()

func por(p: Vector3) -> void:
	mundo.jogador.position = p
	mundo.jogador.velocity = Vector3.ZERO

func fala(quem: String) -> void:
	var p: Pessoa = mundo.pessoas[quem]
	por(p.position + Vector3(0.9, 0.05, 0.6))
	await espera(0.1)
	mundo.noite1.conversar(quem)
	await get_tree().process_frame
	while mundo.cenas.ocupada():
		await get_tree().process_frame

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--caminho="):
			caminho = a.get_slice("=", 1)
	acerta = PLANOS[caminho]["acerta"]
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await get_tree().process_frame
	_integridade()
	mundo.cenas.falou.connect(func(quem: String, texto: String, perto: bool):       # quem fala está ali, e ninguém mais está falando
		if mundo.ui.falando():
			ok(false, "%s: duas conversas ao mesmo tempo (%s)" % [mundo.cenas.ativa, texto])
		if perto and mundo.cenas.ativa != "carro":
			var t := mundo.cenas.tapando(mundo.cenas.corpo(quem))
			if not t.is_empty():
				print("TAPADO %s: %s atrás de %s (%s)" % [mundo.cenas.ativa, quem, ", ".join(t.map(func(q): return q.id)), texto.left(40)])
		if quem in ["", "Rádio", "Voz", "Todos"] or perto or mundo.cenas.ativa in ["carro", "carro-de-novo", "ligacao", "final-estrada", "fim-noite"]:
			return
		if not mundo.cenas.corpos.has(quem.to_lower().replace("í", "i")):
			ok(false, "%s: %s fala sem estar ali (%s)" % [mundo.cenas.ativa, quem, texto]))
	_robo()
	while not mundo.jogando:
		await get_tree().process_frame
	print("A viagem levou %.0f s de jogo, %.0f s de relógio" % [Time.get_ticks_msec() * 0.0 + mundo.cenas._t, Time.get_ticks_msec() / 1000.0])
	ok(Estado.nome == "Téo x", "o nome digitado vale, sem chaves (%s)" % Estado.nome)
	ok(Estado.historico["grupo"].size() == 3, "a conversa do nome ficou no celular")
	ok(Estado.fatos.has("isqueiro-salvo") == acerta, "isqueiro: %s" % Estado.fatos.has("isqueiro-salvo"))
	ok(Estado.hora() == 1060 and Estado.correndo and mundo.jogador.livre, "17h40, o controle é seu")
	if caminho in ["juntos", "perde"]:           # direto para o último minuto
		await hora(1436)
		por(Vector3(11.2, 0.05, -15.4) if caminho == "perde" else Vector3(-6.6, 0.05, 0.8))
		await hora(1437)
	elif caminho == "so":
		await _sozinho()
	else:
		await _acompanhado()
	await _fim()
	print("NOITE 1 (%s): %s  cenas: %d" % [caminho, "OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas, vistas.size()])
	get_tree().quit(falhas)

func _integridade() -> void:
	var r := mundo.cenas.roteiro
	ok(r.erros.is_empty(), "roteiro sem erro: %s" % ", ".join(r.erros))
	var dados := {}
	var usados := {}
	var nomes := ["Rádio", "Voz", "Todos"]
	var ver := func(lista: Array, onde: String, eu: Callable) -> void:
		for p: Dictionary in lista:
			match p["t"]:
				"fato": dados[p["id"]] = true
				"pista": ok(Estado.dados["pistas"].has(p["id"]), "%s: pista %s existe" % [onde, p["id"]])
				"vai": ok(r.cenas.has(p["id"]), "%s vai para %s" % [onde, p["id"]])
				"faz": ok(mundo.noite1.has_method("faz_" + p["nome"]) or mundo.noites.has_method("faz_" + p["nome"]), "%s: @ %s existe" % [onde, p["nome"]])
				"laco": ok(mundo.pessoas.has(p["quem"]) and p["n"] != 0, "%s: laço com %s" % [onde, p["quem"]])
				"fala": ok(p["quem"] == "" or p["quem"] in nomes or mundo.pessoas.has(p["quem"].to_lower().replace("í", "i")), "%s: %s existe" % [onde, p["quem"]])
				"escolha":
					for o in p["opcoes"]:
						usados[o["se"]] = onde
						eu.call(o["passos"], onde, eu)
			for k in ["sim", "nao"]:
				if p.has(k):
					eu.call(p[k], onde, eu)
			if p.has("se"):
				usados[p["se"]] = onde
	var antes := falhas
	for id in r.cenas:
		ver.call(r.cenas[id]["passos"], id, ver)
		usados[r.cenas[id]["se"]] = id
	for m in Noite1.FLUXO + Noites.FLUXO:
		for s in m[2]:
			usados[s[0]] = "fluxo"
	for q in mundo.pessoas:                      # o que as ações das outras noites anotam
		dados["crente-" + q] = true
		dados["medo-" + q] = true
	for q in Noites.SABE.keys() + ["recado-ela", "recado-mauro", "recado-kim", "recado-mudo", "eco"]:
		dados[q] = true
	for x in ["venceu-sinuca", "perdeu-sinuca", "largou-sinuca", "radio-ouviu", "isqueiro-achado", "foto-sem"]:
		dados[x] = true
	for u: String in usados:
		for c in u.split(" ", false):
			if not (">=" in c or "<" in c or "=" in c):
				var n := c.trim_prefix("!").trim_prefix("antes:")
				ok(dados.has(n) or n.begins_with("perto-") and mundo.pessoas.has(n.substr(6)) or n.begins_with("cena:") and r.cenas.has(n.substr(5)) or Estado.dados["pistas"].has(n), "%s: condição %s vem de algum lugar" % [usados[u], n])
	ok(falhas == antes, "tudo que o roteiro cita existe")

func _acompanhado() -> void:
	por(Vector3(-2.2, 0.05, 6.5))
	await espera(9.0)
	por(Vector3(-3.4, 0.05, 5.0))
	ok(await passou("tacas"), "Lívia e as taças")
	ok(Estado.fatos.has("tacas-salvas"), "salvei as taças")
	ok(mundo.pessoas["livia"].carga != null, "e a caixa continua nos braços dela")
	await hora(1072)
	por(Vector3(-0.5, 0.05, 1.6))
	ok(await passou("checkin"), "check-in")
	await hora(1094)
	for q in ["kim", "agnes", "caio", "leroy", "kaio"]:
		await hora(1096)
		ok(mundo.pessoas[q].visible, "%s ficou na pousada" % q)
		await fala(q)
	ok(vistas.has("kim-varanda") and vistas.has("agnes-lareira") and vistas.has("caio-cozinha") and vistas.has("leroy-sofa") and vistas.has("kaio-varanda"), "cada amigo tem o que dizer às 18h16")
	await hora(1112)
	for q in ["livia", "mauro", "helena"]:
		await fala(q)
	await fala("gustavo")
	ok(Estado.fatos.has("largou-sinuca") == (caminho == "viga"), "Gustavo chama para a sinuca")
	await hora(1129)
	por(Vector3(-8.2, 0.05, 0.9))
	ok(await passou("foto"), "a foto")
	ok(mundo.comodos._polaroide.visible, "a fotografia está na sala")
	await hora(1156)
	await fala("mauro")
	ok(Estado.fatos.has("radio-ouviu") and Estado.tem("p-voz"), "o rádio repetiu o carro")
	await hora(1180)
	por(Vector3(11.0, 0.05, 1.2))
	ok(await passou("jantar"), "o jantar")
	ok(not mundo.jogador.sentado and Estado.hora() >= 1212 and absf(mundo.jogador.camera.position.y - Jogador.ALTURA_OLHOS) < 0.03, "levantei da mesa às %s" % Estado.hora_texto())
	if caminho == "viga":
		await hora(1221)
		por(Vector3(11.4, 0.05, -15.4))
		ok(await passou("maquinas-mauro"), "o medidor, com Mauro")
	await hora(1234)
	por(Vector3(-6.6, 0.05, 1.0))
	ok(await passou("amigo"), "amigo secreto")
	ok(Estado.fatos.has("ganhou-caneca"), "a caneca")
	await hora(1268)
	ok(await passou("ligacao"), "a ligação")
	await hora(1293)
	await fala("kim")
	ok(vistas.has("kim-recepcao"), "Kim na recepção de noite")
	await hora(1324)
	por(Vector3(-1.0, 0.05, 1.9))
	ok(await passou("mauro-desce"), "Mauro desce")
	if caminho == "viga":
		await hora(1332)
		por(Vector3(11.4, 0.05, -15.4))
		ok(await passou("mauro-embaixo"), "embaixo com ele")
		await hora(1362)
		por(Vector3(11.4, 0.05, -15.4))
		await espera(5.0)
		ok(await passou("mauro-some") and not mundo.pessoas["mauro"].visible, "Mauro some")
		await hora(1366)
	else:
		await hora(1337)
		por(Vector3(-1.0, 0.05, 1.9))
		ok(await passou("arvore") and Estado.fatos.has("arvore-fora"), "a árvore saiu da estrada")
		ok(Estado.hora() == 1363 and not mundo.recepcao.energia, "22h43, sem luz")
		await hora(1365)
	por(Vector3(1.2, 0.05, 1.2))
	ok(await passou("livia-escuro"), "Lívia quer descer")
	if caminho == "estrada":
		ok(Estado.fatos.has("livia-fica"), "ela me ouviu")
	else:
		await hora(1378)
		await fala("livia")
		ok(Comodos.de(mundo.pessoas["livia"].position) == "servico", "ela foi para o corredor")
	await hora(1386)
	ok(await passou("impacto"), "23h06")
	await hora(1392)
	por(Vector3(-0.8, 0.05, 1.6))
	ok(await passou("conselho"), "a decisão")
	if caminho == "estrada":
		await hora(1402)
		ok(Comodos.de(mundo.pessoas["livia"].position) == "recepcao", "Lívia continua na recepção")
		ok(mundo.pessoas["kim"].position.distance_to(Mundo.CARRO) < 5.0, "Kim está no carro")
		por(Vector3(-3.6, -0.4, 14.9))
		await espera(0.2)
		ok(mundo._vale("ir_embora"), "dá para entrar no carro")
		mundo.usar("ir_embora")
	else:
		await hora(1410)
		await fala("livia")
		await hora(1437)
		por(Vector3(11.2, 0.05, -15.4))

func _sozinho() -> void:
	await hora(1096)
	await por(Vector3(-4.0, -0.4, 14.0))
	ok(mundo._vale("banco"), "o isqueiro está no carro")
	mundo.usar("banco")
	await fala("kim")
	ok(Estado.fatos.has("isqueiro-achado"), "achei o isqueiro")
	await hora(1136)
	ok(Estado.fatos.has("foto-sem"), "tiraram a foto sem mim")
	await hora(1267)
	ok(await passou("ligacao"), "a ligação chega onde eu estiver")
	por(Vector3(-4.0, -0.4, 20.0))
	await hora(1386)
	ok(await passou("impacto"), "23h06")
	await hora(1437)

func _fim() -> void:
	var t := 0.0
	var f: Fluxo
	while f == null and t < 60.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		for n in mundo.get_children():
			if n is Fluxo:
				f = n
	ok(f != null, "o diagrama aparece")
	if f == null:
		return
	ok(Estado.fatos.has({"estrada": "final-estrada", "viga": "salvou-livia", "so": "final-so", "juntos": "final-juntos", "perde": "perdeu-livia"}[caminho]), "o final certo: %s" % ", ".join(Estado.fatos.keys().filter(func(k): return "final" in k or "livia" in k)))
	await espera(2.0)
	var linhas := []
	for m in Noite1.FLUXO:
		var s := Fluxo.saida(m)
		linhas.append("%s %s" % [m[0], m[2][s][1] if s >= 0 else "—"])
		ok(s >= 0, "%s tem saída" % m[1])
	print("CAMINHO: " + " | ".join(linhas))
	dedo(f._botao.get_center(), true)
	dedo(f._botao.get_center(), false)
	await espera(3.0)
	ok(Estado.noites == 1 and mundo.jogador.sentado, "de volta ao carro")
	ok(Estado.lacos.is_empty() and not Estado.fatos.has("cena:checkin") and Estado.nome != "", "ninguém lembra; eu lembro")
	while not mundo.jogando:
		await get_tree().process_frame
	mundo.jogador.position = mundo.pessoas["kim"].position + Vector3(1, 0, 0)
	mundo.usar("pessoa-kim")
	ok(mundo.cenas.ativa == "" and mundo.ui._legenda.text != "", "Kim não me vê mais: %s" % mundo.ui._legenda.text)
	await espera(3.0)
	ok(mundo.cenas.ativa == "", "nenhuma cena da primeira noite volta")
