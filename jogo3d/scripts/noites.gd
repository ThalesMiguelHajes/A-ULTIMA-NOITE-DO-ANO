class_name Noites
extends Node
## Da segunda noite em diante: ninguém lembra de você, e você lembra de tudo.
## As cenas estão em dados/noite2.txt; aqui fica quando cada uma começa, onde as pessoas ficam e as "@ ações" novas.
## Até alguém reparar em você (17h43 nas taças, 17h50 no balcão), o olhar de todo mundo passa reto.

const ROTEIRO := "res://dados/noite2.txt"
const REPARAM := 1070                # a partir daqui, quem você chama acaba te vendo

## O que você já sabe quando a noite começa: basta ter vivido uma destas coisas em outra noite.
const SABE := {
	"sabe-rodada": ["cena:jantar", "ouviu-rodada"],
	"sabe-presentes": ["cena:amigo"],
	"sabe-foto": ["cena:foto"],
	"sabe-amuleto": ["agnes-amuleto"],
	"sabe-lista": ["helena-branco"],
	"sabe-disco": ["cena:maquinas-mauro"],
	"sabe-viga": ["salvou-livia", "perdeu-livia"],
	"sabe-tacas": ["cena:tacas", "cena:tacas-outra"],
}
const SABE_POR_PISTA := {"sabe-amuleto": "p-amuleto", "sabe-lista": "p-lista", "sabe-viga": "p-ultimo"}

## Fora das cenas: [quem não te conhece, na 2ª noite], [da 3ª em diante], [quem acredita], [quem ficou com medo: pensamento].
const DE_PASSAGEM := {
	"kim": [
		["Você tá com quem mesmo?", "Se tá procurando a saída, é por onde você entrou.", "Eu esqueci alguma coisa. Não é com você. Eu acho."],
		["Boa noite. …Eu já te dei boa noite hoje?", "Engraçado. Eu ia abrir a porta pra você antes de você chegar.", "Tem gente que eu olho e já conto junto. Você, por exemplo."],
		["Tô contando a gente. Agora dá seis.", "Se eu esquecer o seu nome, me fala de novo. Quantas vezes precisar.", "Eu tô com você. Só não me pede pra explicar pra Helena."],
		["Kim me acompanha com o olhar até eu sair de perto. Ele ficou entre mim e os outros."]],
	"kaio": [
		["Você ouviu? Falhou de novo. …Não? Só eu?", "Tô contando os intervalos da chuva. Pode ficar, mas em silêncio.", "O relógio da recepção tá errado. Alguém tem que avisar."],
		["Quarta vez que alguém me pergunta isso. Ou primeira. Tô em dúvida.", "Eu ia anotar uma coisa e a caneta já tava aberta."],
		["Guardei o guardanapo. Se amanhã ele sumir, isso também é dado.", "Me dá outra hora. Uma difícil.", "Até agora você tem cem por cento de acerto. Isso me tira o sono."],
		["Kaio dobra o guardanapo, guarda e se afasta. Sem correr, mas contando os passos."]],
	"leroy": [
		["Opa. Cuidado com o case.", "Com esta umidade a guitarra não segura afinação.", "Se for pedir música, pede baixo."],
		["Tô com uma música na cabeça e ela não é minha.", "Você tava batucando comigo agora há pouco? …Não? Tá."],
		["Achei a quarta nota. Quando isso tudo passar, eu te mostro.", "Fica perto. Você tem cara de quem conhece o refrão."],
		["Leroy vira o case da guitarra para o outro lado. Entendi o recado."]],
	"caio": [
		["Oi! Tá com fome? Eu tô. Eu sempre tô.", "Você tá sem companhia? Fica com a gente!", "Achei um pinhão no bolso. Quer?"],
		["Oi! Nossa, parece que eu tava com saudade. Que doido.", "Eu separei um pinhão. Aí pensei: pra quem? Pega."],
		["{nome}! Eu lembrei o seu nome. Faz dez minutos, mas lembrei.", "Já falei pro bichinho de você. Ele apitou.", "Se der medo, me dá a mão. Eu também tô."],
		["Caio me vê e aperta o bichinho dentro do bolso. Eu devia pedir desculpa. Por qual noite, eu não sei."]],
	"agnes": [
		["Esse vento entra por tudo que é fresta. Sentiu?", "Se alguém falar de trabalho, me avisa que eu cobro multa.", "Você é da casa? Não? Então divide o fogo."],
		["Eu sonhei com você. Ou com alguém com o seu casaco.", "Tá frio, né? Diz que é só frio."],
		["Fica onde eu te vejo, {nome}.", "O amuleto esfriou um pouco quando você chegou. Não se acha.", "Se ela aparecer, você olha pra mim. Pra mim, não pra ela."],
		["Agnes passa por mim com a mão fechada no cordão. Está falando baixo, e não é comigo."]],
	"livia": [
		["Precisando, é só chamar. Eu sou a que tá sempre correndo.", "Já provou o pinhão? A receita é da minha avó.", "Desculpa, eu tava olhando pra você. Você me lembra alguém."],
		["Você de novo! Quer dizer… Oi. Primeira vez.", "Eu ia te oferecer uma toalha e já tava com a toalha na mão."],
		["Tô aqui. Viu? Não fui a lugar nenhum.", "Você me olha como se eu fosse quebrar. Eu não quebro. As taças é que quebram.", "Quando isto acabar, você me conta tudo. Com calma e com café."],
		["Lívia sorri para mim de longe. É um sorriso de balcão."]],
	"beatriz": [
		["O café é às sete.", "Precisa de alguma coisa?", "Se a chuva piorar, fica dentro de casa."],
		["Você já me perguntou isso. …Não. Não perguntou.", "O café é às sete. Você sabe."],
		["Eu tô de olho nela. Pode ir.", "A chave tá comigo. As duas.", "Não fala alto. A casa escuta. É modo de dizer."],
		["Beatriz atende o telefone quando eu chego. Ele não tocou."]],
	"osvaldo": [
		["Se ouvir latido, é o Tico. Se não ouvir, é ele dormindo.", "A estrada desse jeito é um sabão.", "Tem café na cozinha. É do Mauro. Não conta."],
		["Boa noite de novo! Ué. De novo por quê?", "Eu ia te contar uma, mas parece que eu já contei."],
		["Olha, eu não entendi nada. Mas a corda eu entendi.", "Se cair mais alguma árvore, me avisa antes do almoço."],
		["Seu Osvaldo acena de longe e continua longe."]],
	"mauro": [
		["Hum.", "Se a luz piscar, não mexe em nada.", "Agora não. Tô ouvindo."],
		["Hum. Você de novo. …Você de novo?", "Este rádio só presta quando você não tá perto. Repara."],
		["Tô parado. Olha que coisa difícil.", "Se fizer barulho lá atrás, você me segura.", "O rádio tá quieto desde que eu ouvi você. Ao vivo, quero dizer."],
		["Mauro vira o rádio de costas para mim. Como se o aparelho pudesse contar alguma coisa."]],
	"helena": [
		["Já viu a programação? Tá no quadro do salão. Eu fiz moldura.", "Come, descansa e aparece nas fotos. Vale pra hóspede também.", "Desculpa, eu tava contando. Dá seis. Tinha que dar cinco."],
		["Eu pus um prato a mais. Não sei por quê. Senta lá.", "Você tava na foto do ano passado? Não? Ah."],
		["{nome}. Eu escrevi na mão, ó. Desta vez não sai.", "Eu acredito em você. E tô morrendo de medo. Dá pra fazer os dois.", "Quem mais falta convencer? Eu faço uma lista."],
		["Helena me vê e começa a contar as pessoas. Ela pula a minha vez."]],
	"gustavo": [
		["Fica aí. Tô juntando público pra próxima piada.", "Tá perdendo? Eu tô invicto desde que cheguei.", "Eu ia contar uma. Mas você tá com cara de quem já ouviu."],
		["Não fala nada. Você vai estragar o final. Eu sinto.", "Essa piada é inédita. …Por que você tá mexendo a boca junto?"],
		["Se o mundo acaba às 23h59, eu ainda posso repetir a torta?", "Eu tinha uma piada pra esta hora. Essa você nunca ouviu, porque eu também não."],
		["Gustavo me conta uma piada de longe, sem parar de andar. Nem ele ri."]],
}

## O diagrama do fim destas noites. A mesma forma de Noite1.FLUXO.
const FLUXO := [
	["17h43", "A caixa, de novo", [["tacas-antes tacas-salvas", "Você segurou antes de cair"], ["tacas-salvas", "A caixa chegou inteira"], ["cena:tacas-outra", "As taças quebraram do mesmo jeito"], ["", "Quebraram sem você"]]],
	["17h50", "Um hóspede a mais", [["hospede-carro", "Você disse que veio com eles"], ["hospede-celular", "Você mostrou a reserva"], ["cena:hospede", "Você era a linha em branco"], ["visto", "Demoraram para te ver"], ["", "Ninguém te viu a noite inteira"]]],
	["18h30", "A piada", [["disse-junto", "Você contou a piada junto"], ["cena:sinuca-outra", "Você perdeu a deixa"], ["", "Ele contou sem você"]]],
	["18h50", "O ar que treme", [["cena:eco-sala", "Você viu a foto de outra noite"], ["", "Na sala, o ar tremeu para ninguém"]]],
	["19h40", "O nono prato", [["mesa-errou", "Você tomou a lembrança do Caio"], ["mesa-contou", "Vocês contaram três segundos"], ["jantar-sentou", "Você sentou no lugar de ninguém"], ["jantar-de-pe", "Você ficou de pé, olhando"], ["", "O prato esfriou"]]],
	["21h07", "O telefone", [["recado-radio", "A voz pediu o rádio do Mauro"], ["atendeu", "Era você, do outro lado"], ["", "Tocou até cansar"]]],
	["22h04", "Mauro e a porta", [["mauro-fica", "Mauro ficou"], ["cena:mauro-porta", "Ele passou por você"], ["", "Ele foi, como sempre"]]],
	["22h17", "A árvore, na hora", [["arvore-fora", "Vocês abriram a estrada"], ["foi-arvore", "O nó certo, o braço de ontem"], ["osvaldo-aposta", "Osvaldo te deve uma cafeteira"], ["", "Caiu sem surpresa"]]],
	["22h43", "Lívia e a porta", [["livia-fica", "Lívia ficou"], ["foi-com-livia", "Você foi com ela"], ["cena:livia-escuro-outra", "Ela foi do mesmo jeito"], ["", "Ela foi sem ninguém"]]],
	["23h10", "Quem acredita", [["crentes>=6", "Quase a casa inteira"], ["crentes>=3", "Um grupo de verdade"], ["crentes>=1", "Alguém"], ["", "Ninguém"]]],
	["23h57", "Onde acabou", [["final-nome", "Na sala, com o seu nome"], ["final-balcao", "Lívia no balcão, inteira"], ["final-radio", "No rádio, falando com ontem"], ["final-portao", "No portão, vendo a casa"], ["final-viga", "Debaixo da viga"], ["final-sala", "Com quem não te conhece"], ["final-so", "Ninguém por perto"]]],
	["23h59", "O último segundo", [["segurou-kim", "Você segurou a mão de Kim"], ["olhou", "Você olhou de volta"], ["contou-fim", "Você contou em voz alta"], ["fechou-olhos", "Você escolheu o que ver"], ["", "Ela chegou primeiro"]]],
]
const ORDINAIS := ["primeira", "segunda", "terceira", "quarta", "quinta", "sexta", "sétima", "oitava", "nona", "décima"]

var mundo: Mundo
var _folga := 0.0
var _desde := 0.0
var _passou := {}
var _janta_ouvida := false


func montar() -> void:
	var r := Roteiro.ler(ROTEIRO)
	for e in r.erros:
		push_error("noite2.txt: " + e)
	var todas := mundo.cenas.roteiro
	for id: String in r.ordem:
		if todas.cenas.has(id):
			push_error("noite2.txt: cena repetida: " + id)
		r.cenas[id]["outra"] = true
		todas.cenas[id] = r.cenas[id]
		todas.ordem.append(id)
	mundo.cenas.acabou.connect(func(_id): _folga = 5.0)
	_montar_rotinas()
	Estado.minuto_mudou.connect(_minuto)


static func titulo() -> String:
	return "A %s noite" % ORDINAIS[Estado.noites] if Estado.noites < ORDINAIS.size() else "Noite %d" % (Estado.noites + 1)


## Chamado sempre que o mundo é posto numa hora: no começo de cada noite, anota o que você já sabe.
func situar(_agora: int) -> void:
	if Noite1.vale() or Estado.fatos.has("lembrou"):
		return
	Estado.fatos["lembrou"] = true
	_janta_ouvida = false
	_passou = {}
	for s: String in SABE:
		if SABE[s].any(Estado.antes) or Estado.tem(SABE_POR_PISTA.get(s, "-")):
			Estado.fatos[s] = true


# ---------------------------------------------------------------- falar com alguém

## Devolve false enquanto ninguém enxerga você: aí vale o pensamento de sempre.
func conversar(id: String) -> bool:
	if not Estado.fatos.has("visto") and Estado.hora() < REPARAM:
		return false
	_conversar(id)
	return true


func _conversar(id: String) -> void:
	var noite := Estado.noites
	Estado.marcas.get_or_add("conhece-" + id, Estado.marcas.size())
	mundo.pessoas[id].olhar(mundo.jogador.camera.global_position, 3.0)
	if not Estado.fatos.has("visto"):
		await mundo.cenas.rodar("notam")
		if noite != Estado.noites or mundo.cenas.ocupada() or not mundo.jogando or not mundo.pessoas[id].visible:
			return
	if Estado.fatos.has("medo-" + id):
		mundo.pensa(_frase(id, 3))
		return
	var c := mundo.cenas.conversa_de(id)
	if c == "" and _tem_assunto(id):
		c = id + "-2-papo"
	if c != "":
		mundo.cenas.rodar(c)
		return
	var n := 2 if Estado.fatos.has("crente-" + id) else (0 if Estado.noites == 1 else 1)
	mundo.ui.falar([{"quem": Noite1.NOMES.get(id, id.capitalize()), "texto": _frase(id, n)}])


## Saiu da conversa cedo demais? Enquanto sobrar o que dizer, dá para voltar.
func _tem_assunto(id: String) -> bool:
	var cenas: Dictionary = mundo.cenas.roteiro.cenas
	var c: Dictionary = cenas.get(id + "-2", {})
	if c.is_empty() or not cenas.has(id + "-2-papo") or Estado.hora() < c["de"] or Estado.hora() >= c["ate"] or not Estado.vale(c["se"]):
		return false
	return cenas[id + "-2-papo"]["passos"][0]["opcoes"].any(func(o): return not o["calado"] and Estado.vale(o["se"]) and not (o["uma"] and Estado.fatos.has("dito:%d" % o.hash())))


func _frase(id: String, qual: int) -> String:
	var l: Array = DE_PASSAGEM[id][qual]
	var k := "%s%d" % [id, qual]
	_passou[k] = int(_passou.get(k, Estado.noites)) + 1      # cada noite começa numa frase diferente
	return str(l[_passou[k] % l.size()]).replace("{nome}", Estado.nome)


# ---------------------------------------------------------------- quando cada cena começa

const SEM_ESPERA := ["tacas-outra", "sinuca-outra", "jantar-outra", "mauro-porta", "arvore-outra", "livia-escuro-outra", "livia-ficou"]

func _process(delta: float) -> void:
	if Noite1.vale() or not mundo.jogando or not mundo.jogador.livre or mundo.cenas.ocupada() or not Estado.correndo:
		return
	_folga -= delta
	_desde += delta
	if _desde < 0.2:
		return
	_desde = 0.0
	var c := _a_comecar()
	if c != "" and (_folga <= 0.0 or c in SEM_ESPERA or c.begins_with("final")):
		mundo.cenas.rodar(c)


func _a_comecar() -> String:
	var n := mundo.noite1
	var onde := n._aqui()
	var f := Estado.fatos
	if n._pode("tacas-outra", 1060, 1064) and n._perto("livia", 4.2, false) and mundo.pessoas["livia"].position.x < 4.0:
		return "tacas-outra"
	if n._pode("hospede", 1069, 1090) and onde == "recepcao" and n._perto("livia", 7.0):
		return "hospede"
	if n._pode("sinuca-outra", 1108, 1111) and onde == "jogos" and n._perto("gustavo", 7.0):
		return "sinuca-outra"
	if n._pode("jantar-outra", 1178, 1206) and onde == "salao" and n._perto("helena", 9.0) and not _janta_ouvida:
		return "jantar-outra"
	if n._pode("ligacao-outra", 1267, 1290):
		return "ligacao-outra"
	if n._pode("gustavo-fala", 1291, 1362) and f.has("gustavo-conta") and n._perto("gustavo", 9.0) and n._perto("helena", 9.0):
		return "gustavo-fala"
	if n._pode("mauro-porta", 1320, 1327) and not f.has("mauro-fica") and onde == "recepcao" and n._perto("mauro", 6.0, false):
		return "mauro-porta"
	if n._pode("arvore-outra", 1337, 1342) and onde in ["recepcao", "salao", "sala_estar"]:
		return "arvore-outra"
	if f.has("livia-fica"):
		if n._pode("livia-ficou", 1364, 1376) and not f.has("cena:livia-escuro-outra") and n._perto("livia", 7.0):
			return "livia-ficou"
	elif n._pode("livia-escuro-outra", 1364, 1368) and n._perto("livia", 7.0):
		return "livia-escuro-outra"
	if n._pode("impacto-outra", 1386, 1390):
		return "impacto-outra"
	if n._pode("conselho-outra", 1391, 1416) and f.has("crente-kim") and onde == "recepcao" and n._perto("kim", 7.0):
		return "conselho-outra"
	if Estado.hora() >= 1437 and not f.has("cena:fim-outra"):
		return _final(onde)
	return ""


## Como a noite acaba depende de onde você está, com quem e de quem acreditou.
func _final(onde: String) -> String:
	var n := mundo.noite1
	if onde == "fora" and mundo.jogador.position.z > 22.0:
		return "final-portao"
	if onde == "maquinas":
		return "final-viga-outra" if n._perto("livia", 9.0, false) else "final-radio"
	if n._perto("mauro", 5.0, false) and Estado.fatos.has("mauro-fica") and (Estado.fatos.has("plano-radio") or not n._perto("livia", 9.0, false)):
		return "final-radio"
	if onde == "recepcao" and n._perto("livia", 9.0, false):
		return "final-balcao"
	if Noite1.AMIGOS.filter(func(a): return n._perto(a, 9.0, false)).size() > 1:
		var juntou: bool = ["plano-nome", "kim-sala", "helena-junta"].any(func(x): return Estado.fatos.has(x))
		return "final-nome" if juntou and Estado.vale("crentes>=3") and n._perto("helena", 9.0, false) else "final-sala"
	return "final-so-outra"


func _minuto(m: int) -> void:
	if Noite1.vale():
		return
	var f := Estado.fatos
	match m:
		1133:
			if mundo.noite1._aqui() == "sala_estar" and not Estado.tem("eco") and mundo.jogando and mundo.atento():
				mundo.pensa("O clarão já passou, mas o ar na frente da lareira continua tremendo.")
		1184:
			_janta_ouvida = mundo.noite1._aqui() == "salao" and not f.has("cena:jantar-outra") and mundo.atento()
		1337:
			mundo.noite1.situar(m)               # a árvore, para quem estiver olhando a estrada
		1348:
			if f.has("osvaldo-corda") and not f.has("arvore-fora"):
				Estado.fato("arvore-fora")       # com a corda pronta eles resolvem até sem você
				mundo.noite1.situar(m)
		1363:
			if ["mauro-fica", "beatriz-tranca", "livia-prometeu", "kim-livia"].any(func(x): return f.has(x)):
				Estado.fato("livia-fica")


# ---------------------------------------------------------------- onde cada um fica

## Os mesmos cantos da primeira noite: ninguém some antes de a chuva baixar. O que muda é o que você mudou.
func _montar_rotinas() -> void:
	for p: Pessoa in mundo.pessoas.values():
		for e: Dictionary in p.rotina.duplicate():
			var se := str(e.get("se", ""))
			if se == "noite>=1" and e.get("some", false):
				p.rotina.erase(e)                # antes de existir esta parte, os amigos sumiam nos chalés
			elif "noite=0" in se and not "plano-sair" in se and p.id != "mauro":      # Mauro só muda de horário se você o convencer
				var d := e.duplicate()
				d["se"] = se.replace("noite=0", "noite>=1")
				p.rotina.append(d)
	var aqui := {"ate": "r_frente", "em": Vector3(-2.6, 0, 0.9), "olha": Vector3(0.6, 0, 0.6), "se": "noite>=1 mauro-fica"}
	for m in [1320, 1327, 1363]:
		mundo.pessoas["mauro"].rotina.append(aqui.merged({"as": m}))


# ---------------------------------------------------------------- "@ ações" do roteiro

func faz_convence(a: Array) -> void:
	if Estado.fatos.has("crente-" + a[0]):
		return
	Estado.fatos.erase("medo-" + a[0])
	Estado.fato("crente-" + a[0])
	Estado.lacos["crentes"] = int(Estado.lacos.get("crentes", 0)) + 1


func faz_espanta(a: Array) -> void:
	Estado.fato("medo-" + a[0])
	Estado.laco(a[0], -2)


## Escurece e passam alguns minutos. Quem está na conversa espera no mesmo lugar.
func faz_passa(a: Array) -> void:
	await mundo.ui.escurecer(1.0, 0.6).finished
	for i in int(a[0]):
		Estado.minuto = float(mini(Estado.hora() + 1, Estado.FIM - 3))
		for p: Pessoa in mundo.cenas._presos:
			p.ocupada = true
			mundo.noite1._postos[p.id] = true    # quando a cena acabar, cada um volta para a hora certa
		Estado.minuto_mudou.emit(Estado.hora())
	await get_tree().create_timer(0.5).timeout
	mundo.ui.escurecer(0.0, 0.9)


## O que você disse no rádio às 23h58 é o que o telefone vai dizer amanhã, às 21h07.
func faz_recado(a: Array) -> void:
	for r in ["ela", "mauro", "kim", "mudo"]:
		Estado.marcas.erase("recado-" + r)
	Estado.dar("recado-" + a[0])


func faz_eco(a: Array) -> void:
	if a[0] == "fim":
		await mundo.eco.desfazer()
	else:
		await mundo.eco.mostrar(a[0])


func faz_eco_anda(a: Array) -> void:
	mundo.eco.andar(a[0], Vector3(float(a[1]), 0, float(a[2])))


func faz_eco_some(a: Array) -> void:
	await mundo.eco.sumir(a[0])


func faz_ganha_eco(_a: Array) -> void:
	Estado.dar("eco")
