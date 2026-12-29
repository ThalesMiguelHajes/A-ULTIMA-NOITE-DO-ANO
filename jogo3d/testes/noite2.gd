extends Node
## Da segunda noite em diante, com o dedo: de 17h40 até o diagrama, por caminhos diferentes, e os ecos.
## godot --headless --path . --fixed-fps 60 res://testes/noite2.tscn -- --caminho=nome|balcao|radio|portao|medo|ecos [--noite=1]
var mundo: Mundo
var falhas := 0
var caminho := "nome"
var noite := 1
var vistas := {}
var parado := 0.0
var _ultima := ""

## O que aconteceu na primeira noite de quem está jogando.
const ANTES := ["cena:carro", "cena:tacas", "cena:jantar", "cena:amigo", "cena:foto", "cena:maquinas-mauro", "cena:beatriz-balcao", "kim-parceiro", "kim-contou", "kim-decorou", "combinado-kim", "leroy-mae",
	"caio-bichinho", "agnes-amuleto", "helena-branco", "mauro-vozes", "osvaldo-aceno", "osvaldo-tico", "livia-seis", "salvou-livia", "segurou-kim", "atendeu"]
const PISTAS := ["p-ligacao", "p-setimo", "p-gravacao", "p-caneca-nome", "p-relogio", "p-meninas", "p-chale-livia", "p-sumiu", "p-morte"]
const PLANOS := {
	"nome": {"acerta": true, "quer": ["Estender", "Porque você confia", "linha em branco", "embaixo do banco", "todo mundo na sala", "lista tem seis", "pacote sem etiqueta", "fraquejar às 20h13", "Junta todo mundo", "(Entrar no compasso", "É um disco", "Quando a luz acabar, toca", "amuleto tá quente",
		"bichinho", "Com você ele nunca", "Conta pra todo mundo", "sei o que vai acontecer", "20h13", "três vezes", "(Sentar)", "Cantar no carro", "Um ônibus", "Passar a polenta", "Daqui a pouco", "(Atender)", "vão dizer o meu nome", "Segurar a mão de Kim"]},
	"balcao": {"acerta": true, "quer": ["Meu Deus", "sétimo não liga", "disco continuou", "fala o seu nome", "Contou pra mim", "não deixa ela ir", "Hoje, não vai", "aposta", "puxei você", "sonha com o chalé", "Isso você não me disse", "luz vai acabar", "Quando a luz acabar, a Lívia", "O bastante", "(Atender)", "corda amarrada", "Às 22h17", "- Conto", "Conto.", "Olhar de volta"]},
	"radio": {"acerta": true, "quer": ["cheguei com eles", "embaixo do banco", "Fica com eles", "Toda noite uma voz", "(Atender)", "rádio do Mauro", "não deixa ela ir", "Contar em voz alta"]},
	"portao": {"acerta": false, "quer": ["embaixo do banco", "Vem comigo", "Vou até o portão", "Gritar", "Vou junto", "Vai. Eu vou com você"]},
	"medo": {"acerta": false, "quer": ["era de um cara", "saíram em dois", "presente da sua mãe", "foi um chute", "chamavam o frio", "bichinho", "da sua irmã", "não saber", "chamavam o frio", "eu conto pra ela", "gravações", "Todo mundo morre", "sei o que vai", "eu sei que ela morre", "Eu sei que ela morre", "a Lívia vai lá", "abriu o olho", "(Sentar)"]},
	"ecos": {"acerta": true, "quer": []},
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

func _robo() -> void:
	while true:
		await get_tree().process_frame
		var c := mundo.cenas
		for n in mundo.get_children():
			if n is Sinuca:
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
				if qual < 0 and PLANOS[caminho]["quer"].any(func(q): return q in c._opcoes[i]["texto"]):
					qual = i
			if c._opcoes.is_empty():
				continue
			var p: Vector2 = c._opcoes[qual if qual >= 0 else c._opcoes.size() - 1]["ret"].get_center()
			dedo(p, true)
			await get_tree().process_frame
			dedo(p, false)
			await get_tree().process_frame
		elif not c._acao.is_empty() and not c._acao["ok"] and PLANOS[caminho]["acerta"]:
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
			if c._acao.is_empty():
				dedo(Vector2(640, 200), true)
				dedo(Vector2(640, 200), false)
			parado = parado + get_process_delta_time() if mundo.ui._legenda.text == _ultima else 0.0
			_ultima = mundo.ui._legenda.text
			if parado > 60.0:
				ok(false, "a cena %s travou" % c.ativa)
				get_tree().quit(1)
				return

func passou(id: String, seg := 80.0) -> bool:
	var t := 0.0
	while t < seg and not (Estado.fatos.has("cena:" + id) and not mundo.cenas.ocupada()):
		await get_tree().process_frame
		t += get_process_delta_time()
	return Estado.fatos.has("cena:" + id) and not mundo.cenas.ocupada()

func livre() -> void:
	while mundo.cenas.ocupada() or mundo.ui.falando():
		await get_tree().process_frame

func hora(m: float) -> void:
	await livre()
	while Estado.hora() < int(m):
		Estado.minuto = float(Estado.hora() + 1)
		Estado.minuto_mudou.emit(Estado.hora())
	mundo.situar_tudo()

func por(p: Vector3) -> void:
	mundo.jogador.position = p
	mundo.jogador.velocity = Vector3.ZERO

func fala(quem: String) -> void:
	await livre()
	var p: Pessoa = mundo.pessoas[quem]
	ok(p.visible, "%s está por aqui às %s" % [quem, Estado.hora_texto()])
	por(p.position + (Vector3(-0.6, 0.05, 0.9) if quem == "beatriz" else Vector3(0.9, 0.05, 0.6)))
	await espera(0.1)
	mundo.usar("beatriz" if quem == "beatriz" else "pessoa-" + quem)
	await espera(0.1)
	await livre()
	await espera(0.1)
	await livre()

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--caminho="):
			caminho = a.get_slice("=", 1)
		elif a.begins_with("--noite="):
			noite = int(a.get_slice("=", 1))
	Estado.salvar_ligado = false
	mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(mundo)
	await espera(0.5)
	for a in mundo.get_children():
		if a is Abertura:
			a.t = Abertura.FIM
	while not mundo.jogando:
		await get_tree().process_frame
	Estado.recomecar_do_zero()
	Estado.nome = "Téo"
	for f in ANTES:
		Estado.fato(f)
	for p in PISTAS:
		Estado.dar(p)
	Estado.noites = noite - 1
	Estado.recomecar_noite()
	mundo.situar_tudo()
	mundo.cenas.falou.connect(func(quem: String, texto: String, perto: bool):
		if mundo.ui.falando():
			ok(false, "%s: duas conversas ao mesmo tempo (%s)" % [mundo.cenas.ativa, texto])
		if quem in ["", "Rádio", "Voz", "Todos"]:
			return
		if perto:
			var corpo := mundo.cenas.corpo(quem)
			var t := mundo.cenas.tapando(corpo) if corpo in mundo.pessoas.values() else []
			if not t.is_empty():
				print("TAPADO %s: %s atrás de %s (%s)" % [mundo.cenas.ativa, quem, ", ".join(t.map(func(q): return q.id)), texto.left(40)])
			ok(corpo.visible, "%s aparece" % quem) if not corpo.visible else null
		else:
			ok(false, "%s: %s fala sem estar ali (%s)" % [mundo.cenas.ativa, quem, texto]))
	_robo()
	ok(Estado.vale("sabe-rodada sabe-tacas sabe-viga antes:kim-parceiro !antes:final-nome"), "eu lembro")
	por(mundo.pessoas["kim"].position + Vector3(1, 0, 0))
	mundo.usar("pessoa-kim")
	ok(mundo.cenas.ativa == "" and mundo.ui.falando(), "17h40: ninguém me vê (%s)" % mundo.ui._legenda.text)
	await livre()
	await call("_" + caminho)
	if caminho != "ecos":
		await _fim()
	print("NOITE 2 (%s): %s  cenas: %d" % [caminho, "OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas, vistas.size()])
	get_tree().quit(falhas)

func _comeco() -> void:
	por(Vector3(-2.2, 0.05, 6.5))
	await espera(9.0)
	por(Vector3(-3.4, 0.05, 5.0))
	ok(await passou("tacas-outra"), "Lívia e as taças, de novo")
	ok(Estado.fatos.has("visto"), "ela me viu")
	await hora(1072)
	por(Vector3(-0.5, 0.05, 1.6))
	ok(await passou("hospede"), "um hóspede a mais")

func _nome() -> void:
	await _comeco()
	ok(Estado.fatos.has("tacas-salvas"), "segurei a caixa")
	await hora(1096)
	for q in ["kim", "agnes", "caio", "leroy", "kaio"]:
		await fala(q)
	for q in ["kim", "agnes", "caio", "leroy"]:
		ok(Estado.fatos.has("crente-" + q), "%s acredita" % q)
	ok(Estado.fatos.has("kaio-2013") and not Estado.fatos.has("crente-kaio"), "Kaio quer medir antes")
	await hora(1106)
	await fala("helena")
	ok(Estado.fatos.has("helena-testou"), "Helena quer prova")
	await hora(1108)
	por(Vector3(-7.6, 0.05, -5.4))
	ok(await passou("sinuca-outra") and Estado.fatos.has("disse-junto"), "disse a piada junto")
	await hora(1130)
	por(Vector3(-6.4, 0.05, 0.6))
	await espera(3.0)
	await _eco("sala")
	ok(Estado.tem("eco") and Estado.tem("p-eco-foto"), "aprendi o eco")
	await hora(1179)
	por(Vector3(11.0, 0.05, 1.2))
	ok(await passou("jantar-outra"), "o nono prato")
	ok(Estado.fatos.has("mesa-contou") and Estado.fatos.has("crente-helena") and Estado.hora() == 1213, "a mesa contou três segundos (%s)" % Estado.hora_texto())
	ok(not mundo.jogador.sentado and absf(mundo.jogador.camera.position.y - Jogador.ALTURA_OLHOS) < 0.03, "levantei da mesa")
	await hora(1268)
	ok(await passou("ligacao-outra"), "a ligação")
	await hora(1338)
	por(Vector3(-1.0, 0.05, 1.9))
	ok(await passou("arvore-outra"), "a árvore")
	await hora(1365)
	await espera(1.0)
	await hora(1387)
	ok(await passou("impacto-outra"), "três batidas")
	await hora(1392)
	por(Vector3(-0.8, 0.05, 1.6))
	ok(await passou("conselho-outra") and Estado.fatos.has("plano-nome"), "a decisão")
	await hora(1437)
	por(Vector3(-6.3, 0.05, 0.5))

func _balcao() -> void:
	await _comeco()
	await hora(1085)
	await fala("beatriz")
	ok(Estado.fatos.has("crente-beatriz"), "Beatriz vai trancar a porta")
	await fala("osvaldo")
	await hora(1107)
	await fala("livia")
	ok(Estado.fatos.has("livia-prometeu"), "Lívia prometeu")
	await hora(1156)
	await fala("mauro")
	ok(Estado.fatos.has("mauro-fica"), "Mauro fica")
	await hora(1324)
	por(Vector3(1.6, 0.05, 2.2))
	await espera(2.0)
	ok(not Estado.fatos.has("cena:mauro-porta"), "não preciso segurar Mauro na porta")
	await hora(1349)
	ok(Estado.fatos.has("arvore-fora") or not Estado.fatos.has("osvaldo-corda"), "a corda resolveu a estrada")
	await hora(1365)
	ok(Estado.fatos.has("livia-fica") and mundo.pessoas["mauro"].visible, "ninguém foi lá atrás")
	por(Vector3(1.6, 0.05, 1.6))
	ok(await passou("livia-ficou"), "Lívia ficou")
	await hora(1400)
	await fala("livia")
	await hora(1437)
	por(Vector3(1.9, 0.05, 1.7))

func _radio() -> void:
	await _comeco()
	await hora(1096)
	await fala("kim")
	await hora(1101)
	await fala("mauro")                          # sem argumento nenhum ele não muda de ideia
	await hora(1150)
	Estado.dar("eco")
	await _eco("servico")
	await hora(1268)
	ok(await passou("ligacao-outra"), "a ligação")
	await hora(1321)
	por(Vector3(1.0, 0.05, 1.9))
	ok(await passou("mauro-porta") and Estado.fatos.has("mauro-fica"), "o meu nome segurou Mauro na porta")
	await hora(1392)
	por(Vector3(-0.8, 0.05, 1.6))
	ok(await passou("conselho-outra") and Estado.fatos.has("plano-radio"), "a decisão")
	await hora(1437)
	por(Vector3(-1.4, 0.05, 1.9))

func _portao() -> void:
	await hora(1096)                             # ninguém me viu chegar: falo com Kim mesmo assim
	await fala("kim")
	ok(vistas.has("notam") and Estado.fatos.has("kim-comigo"), "Kim vem comigo")
	por(Vector3(-1.0, 0.05, 1.9))
	await espera(12.0)
	ok(mundo.pessoas["kim"].position.distance_to(mundo.jogador.position) < 3.2, "e veio mesmo (%.1f m)" % mundo.pessoas["kim"].position.distance_to(mundo.jogador.position))
	await hora(1338)
	por(Vector3(-1.0, 0.05, 1.9))
	ok(await passou("arvore-outra") and Estado.fatos.has("foi-arvore") and Estado.hora() >= 1363, "fui até a árvore")
	await hora(1365)
	por(Vector3(1.2, 0.05, 1.2))
	ok(await passou("livia-escuro-outra") and not Estado.fatos.has("livia-fica"), "Lívia foi")
	await hora(1394)
	por(Vector3(-0.8, 0.05, 1.6))
	mundo.pessoas["kim"].position = Vector3(-0.2, 0, 0.4)
	ok(await passou("conselho-outra") and Estado.fatos.has("plano-portao"), "a decisão")
	por(Vector3(0.5, Exterior.chao(30.0) + 0.05, 30.0))
	await hora(1437)

func _medo() -> void:
	await _comeco()
	await hora(1096)
	for q in ["kim", "agnes", "caio", "leroy", "kaio"]:
		await fala(q)
		ok(Estado.fatos.has("medo-" + q), "%s ficou com medo" % q)
		await fala(q)
	await hora(1099)
	await fala("beatriz")
	ok(Estado.fatos.has("medo-beatriz"), "Beatriz também")
	await hora(1106)
	await fala("gustavo")
	ok(Estado.fatos.has("medo-gustavo"), "e Gustavo")
	await hora(1179)
	por(Vector3(11.0, 0.05, 1.2))
	ok(await passou("jantar-outra") and Estado.fatos.has("mesa-errou"), "falei o que não devia na mesa")
	await hora(1437)
	por(Vector3(-6.3, 0.05, 0.5))

func _ecos() -> void:
	Estado.dar("eco")
	await hora(1140)
	var antes := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	for l: String in Eco.LUGARES:
		await _eco(l)
	await espera(1.0)
	ok(Performance.get_monitor(Performance.OBJECT_NODE_COUNT) <= antes + 4, "as figuras não ficam (%d -> %d nós)" % [antes, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
	for p in ["foto", "recepcao", "salao", "jogos", "servico", "maquinas", "varanda"]:
		ok(Estado.tem("p-eco-" + p), "soube de uma coisa nova: %s" % p)

func _eco(l: String) -> void:
	await livre()
	var p: Vector3 = Eco.LUGARES[l]["ponto"]
	por(Vector3(p.x + 0.7, 0.05, p.z + 0.7))
	await espera(0.3)
	var gente := mundo.pessoas.values().filter(func(q): return q.visible).size()
	ok(mundo._vale("eco-" + l) and mundo.eco._ar[l].visible, "o ar treme: %s" % l)
	mundo.usar("eco-" + l)
	await espera(3.0)
	ok(mundo.eco.ativo == l and not mundo.eco._gente.is_empty() and AudioServer.is_bus_effect_enabled(0, mundo.eco._canal), "as figuras estão ali: %s" % l)
	ok(await passou("eco-" + l), "o eco: %s" % l)
	ok(mundo.eco.ativo == "" and not mundo._vale("eco-" + l) and not AudioServer.is_bus_effect_enabled(0, mundo.eco._canal), "e acabou: %s" % l)
	ok(mundo.pessoas.values().filter(func(q): return q.visible).size() == gente and mundo.jogador.livre, "todo mundo voltou")

func _fim() -> void:
	var t := 0.0
	var f: Fluxo
	while f == null and t < 90.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		for n in mundo.get_children():
			if n is Fluxo:
				f = n
	ok(f != null, "o diagrama aparece")
	if f == null:
		return
	var certo: String = {"nome": "final-nome", "balcao": "final-balcao", "radio": "final-radio", "portao": "final-portao", "medo": "final-sala"}[caminho]
	ok(Estado.fatos.has(certo) and Estado.fatos.has("cena:fim-outra"), "o final certo: %s" % ", ".join(Estado.fatos.keys().filter(func(k): return "final" in k)))
	await espera(2.0)
	var linhas := []
	for m in Noites.FLUXO:
		var s := Fluxo.saida(m)
		linhas.append("%s %s" % [m[0], m[2][s][1] if s >= 0 else "—"])
		ok(s >= 0, "%s tem saída" % m[1])
	print("CAMINHO: " + " | ".join(linhas))
	ok(f.lista == Noites.FLUXO, "o diagrama é o destas noites: %s" % Noites.titulo())
	dedo(f._botao.get_center(), true)
	dedo(f._botao.get_center(), false)
	await espera(4.0)
	ok(Estado.noites == noite + 1 and mundo.jogador.sentado, "de volta ao carro")
	for a in mundo.get_children():
		if a is Abertura:
			a.t = Abertura.FIM - 1.0
			a.saiu = true
	while not mundo.jogando:
		await get_tree().process_frame
	ok(not Estado.fatos.has("visto") and not Estado.fatos.has("crente-kim") and Estado.antes(certo), "ninguém lembra; eu lembro")
	if caminho == "radio":                       # o que eu disse no rádio chega pelo telefone na noite seguinte
		ok(Estado.tem("recado-ela"), "o recado ficou")
		await hora(1268)
		ok(await passou("ligacao-outra"), "a ligação sou eu")
