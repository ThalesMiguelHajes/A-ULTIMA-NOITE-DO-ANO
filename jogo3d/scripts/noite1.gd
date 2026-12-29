class_name Noite1
extends Node
## A primeira noite: quando cada cena começa, onde as pessoas ficam e o que cada "@ ação" do roteiro faz.
## Só vale enquanto ainda veem você. Da segunda noite em diante, o mundo volta a ser o de quem ninguém enxerga.

const AMIGOS := ["kaio", "leroy", "caio", "agnes", "kim"]
const APRESENTA := {"livia": "Moça do crachá torto", "beatriz": "Moça do computador", "osvaldo": "Senhor de poncho", "mauro": "Homem do rádio", "helena": "Helena", "gustavo": "Gustavo"}
const NOMES := {"livia": "Lívia"}
## Quando a pessoa não tem conversa para aquela hora: [até que minuto, falas]. Festa, tempestade (21h30), escuro (22h43).
const DE_PASSAGEM := {
	"kim": [
		[1290, ["Se a Helena perguntar, eu tô me divertindo.", "Vai lá. Eu fico de olho na porta. Costume.", "Já comeu? O Caio tá de olho na sua parte."]],
		[1363, ["Daqui eu vejo quem entra e quem sai.", "Tô contando a chuva. Brincadeira. Tô contando a gente."]],
		[1440, ["Não some da minha vista, tá?", "Se você vir alguma coisa estranha, fala comigo primeiro."]]],
	"agnes": [
		[1290, ["{nome}! Volta aqui depois. Eu tenho fofoca.", "Se alguém falar de trabalho, me avisa que eu cobro multa.", "Eu tô ótima. Por quê? Tô com cara de quê?"]],
		[1363, ["Fica perto do fogo. Esse vento entra por tudo que é fresta.", "Não foi nada. Esta casa range, só isso."]],
		[1440, ["Fica onde eu te vejo, {nome}.", "Tá frio, né? Diz que é só frio."]]],
	"leroy": [
		[1290, ["Com esta umidade a guitarra não segura afinação.", "Tô bem. A minha cara é esta mesmo.", "Depois eu toco. Se pedirem sertanejo, eu volto a pé."]],
		[1363, ["Esse trovão foi em ré. Dá pra usar.", "A Agnes tá com frio e não vai admitir."]],
		[1440, ["Tô encharcado. A guitarra tá seca. Deu tudo certo.", "Fica perto da Agnes. Ela se faz de forte."]]],
	"caio": [
		[1290, ["Tá com fome? Eu tô. Eu sempre tô.", "Vem cá, me dá um abraço. Pronto. Pode ir.", "Achei um pinhão no bolso. Quer?"]],
		[1363, ["Tô com dó de quem tá na estrada agora.", "Trouxe casaco? Eu tenho dois. Eu sempre trago dois."]],
		[1440, ["Dá a mão aqui. Não é medo, é pra eu não pisar em você.", "Ninguém anda por aí sem companhia, combinado?"]]],
	"kaio": [
		[1290, ["Só um minuto. Tô contando uma coisa.", "Onze graus lá fora, vinte e três perto da lareira. Eu medi.", "O café daqui é bom. O meu é melhor, mas o daqui é bom."]],
		[1363, ["Quatro segundos entre o raio e o trovão. Um quilômetro e pouco.", "Tem goteira em três lugares. Por enquanto."]],
		[1440, ["Economiza a bateria do celular. Eu tô em quarenta por cento.", "Escuta. …Não. Era a chuva."]]],
	"livia": [
		[1290, ["Já falo com você! Deixa eu só não derrubar nada.", "Toalha? Cobertor? Chocolate quente? Eu trago os três.", "Vocês são os hóspedes mais legais do mês. Não conta pros outros."]],
		[1363, ["Eu gosto de chuva. Eu não gosto é de tro… ai.", "Se a luz cair, tem vela no salão. Muita vela."]],
		[1440, ["Fala baixinho, que eu quero ouvir se o Mauro responde.", "Não é medo. Eu falo muito assim mesmo."]]],
	"beatriz": [
		[1290, ["Agora não. Qualquer coisa, a Lívia resolve. Ou tenta.", "Toalha, segunda gaveta. Cobertor, em cima do armário. Mais alguma coisa?"]],
		[1363, ["A previsão era de chuva fraca.", "Que horas são no seu celular? …Tá. Era só pra conferir."]],
		[1440, ["Fica aqui dentro. Todo mundo. É só isso que eu peço.", "Não me diz que horas são."]]],
	"osvaldo": [
		[1290, ["Ô, tempo. Faz trinta anos que eu digo que amanhã abre.", "Se vir o Tico, não dá comida. Ele já jantou, e vai dizer que não."]],
		[1363, ["Já vi chuva pior. Teve um ano que o portão foi parar no lago.", "Araucária é bicho quieto. Só avisa que vai cair quando já caiu."]],
		[1440, ["Lampião eu tenho. O que eu não acho é o querosene.", "Vou dar mais cinco minutos pro Mauro. Ele não gosta que apressem."]]],
	"mauro": [                            # às 22h43 ele some
		[1290, ["Tô trabalhando. Alguém aqui tem que trabalhar.", "Se a luz piscar, não fui eu. Se voltar, fui."]],
		[1440, ["Agora não. Tô ouvindo uma coisa.", "Se a luz cair, espera. Eu sempre religo."]]],
	"helena": [
		[1290, ["Já viu a programação? Tá no quadro do salão. Eu fiz moldura.", "Se alguém abrir um notebook, me avisa. Eu confisco.", "Come, descansa e aparece nas fotos. São só três regras."]],
		[1363, ["Vim respirar um pouco. Já volto a mandar em todo mundo.", "Esta chuva não tava na programação."]],
		[1440, ["Cobertor, lareira, todo mundo na sala. Ainda é festa.", "Eu conto vocês de cinco em cinco minutos. Não estraga a minha conta."]]],
	"gustavo": [
		[1290, ["Fica aí. Tô juntando público pra próxima piada.", "Você ri das minhas piadas. Eu reparei. Continua."]],
		[1363, ["Bonita, a chuva. Eu ia falar outra coisa, mas olha que bonita.", "Vai entrando, tá frio. Eu já vou. Já, já."]],
		[1440, ["Quem apagou a luz perde ponto.", "Eu tinha uma piada pra esta hora. Esqueci."]]],
}

## O diagrama do fim: [hora, momento, [[condição, o que aconteceu]…]]. Vale a primeira condição verdadeira.
const FLUXO := [
	["17h40", "No carro", [["isqueiro-salvo !isqueiro-achado", "Você pegou o isqueiro do Kim"], ["isqueiro-achado", "Você voltou para buscar o isqueiro"], ["cena:carro", "O isqueiro ficou embaixo do banco"]]],
	["17h43", "A caixa de taças", [["tacas-salvas", "Você segurou a caixa"], ["cena:tacas", "As taças quebraram na sua frente"], ["", "A caixa caiu longe de você"]]],
	["17h50", "Check-in", [["disse-contabilidade", "Vocês viraram contadores"], ["disse-problemas", "Vocês viraram encanadores"], ["disse-segredo", "Vocês viraram um mistério"], ["cena:checkin", "Caio disse que eram eventos"], ["", "Ninguém perguntou"]]],
	["18h30", "Sinuca", [["venceu-sinuca", "Você ganhou do Gustavo"], ["largou-sinuca", "Você largou o taco no meio"], ["perdeu-sinuca", "Gustavo continua invicto"], ["", "Você não jogou"]]],
	["18h50", "A foto", [["foto-kim", "Do lado do Kim"], ["foto-meio", "No meio de todo mundo"], ["foto-tirou", "Atrás da câmera"], ["foto-ponta", "Na ponta da fila"], ["", "Tiraram sem você"]]],
	["19h15", "O rádio", [["radio-cinco", "Você ouviu até a última voz"], ["radio-ouviu", "O rádio repetiu a conversa do carro"], ["cena:radio", "A voz se perdeu no chiado"], ["", "Mauro ficou procurando sem você"]]],
	["19h40", "O jantar", [["lembranca-aqui", "A sua lembrança era esta viagem"], ["lembranca-isqueiro", "A sua lembrança era o isqueiro"], ["lembranca-nenhuma", "Você não achou lembrança nenhuma"], ["cena:jantar", "Você só levantou a taça"], ["", "O seu lugar ficou vazio"]]],
	["20h15", "O medidor", [["mauro-baixo", "Mauro desconfiou do chão"], ["cena:maquinas-mauro", "Você viu o disco girar à toa"], ["", "Mauro foi sem ninguém"]]],
	["20h30", "Amigo secreto", [["ganhou-caneca", "Uma caneca com o seu nome"], ["", "O seu presente ficou na caixa"]]],
	["21h07", "A ligação", [["atendeu", "\"Não deixa ela ir lá atrás\""], ["", "Você não atendeu"]]],
	["22h04", "Mauro lá atrás", [["cena:mauro-embaixo", "Você viu o que ele foi fazer"], ["tem-radio", "Ele te deu um rádio"], ["kaio-foi", "Kaio foi junto"], ["", "Ele foi sem ninguém"]]],
	["22h17", "A árvore", [["arvore-fora", "Vocês abriram a estrada"], ["foi-arvore", "O tronco não saiu do lugar"], ["", "A estrada ficou fechada"]]],
	["22h43", "Sem energia", [["contou-ligacao", "Você contou da ligação"], ["foi-com-livia", "Você foi com a Lívia"], ["foi-no-lugar", "Você foi no lugar da Lívia"], ["livia-fica", "Lívia ficou na recepção"], ["", "Lívia foi procurar o Mauro"]]],
	["23h10", "A decisão", [["plano-sair", "Ir embora"], ["plano-procurar", "Procurar o Mauro"], ["plano-junto", "Todo mundo na sala"], ["", "Ninguém decidiu"]]],
	["23h59", "O fim", [["final-estrada", "A estrada voltou para o portão"], ["salvou-livia", "Você tirou a Lívia de baixo da viga"], ["perdeu-livia", "A viga caiu na Lívia"], ["mao-kim", "Você segurou a mão do Kim"], ["final-juntos", "Todo mundo na sala"], ["final-so", "Ninguém por perto"]]],
]

var mundo: Mundo
var carro: Abertura                  # enquanto estamos nele
var _arvore: Node3D
var _seguindo: Pessoa
var _noite_dele := 0                 # ninguém segue você de uma noite para a outra
var _passou := {}                    # pessoa -> quantas falas de passagem ela já disse
var _desde := 0.0
var _folga := 0.0
var _coracao := AudioStreamPlayer.new()
var _sombra: Sprite3D
var _farol: SpotLight3D              # quem ilumina as cenas do portão


func montar() -> void:
	mundo.cenas.acoes = self
	mundo.cenas.acabou.connect(func(_id):
		_folga = 5.0
		for p: String in _postos:
			mundo.pessoas[p].situar(Estado.hora())
		_postos = {})
	if ResourceLoader.exists("res://sons/coracao.ogg"):
		_coracao.stream = load("res://sons/coracao.ogg")
	add_child(_coracao)
	mundo.sons.por("carro_chega")
	_montar_arvore()
	_montar_rotinas()
	mundo.registrar("banco", Mundo.CARRO + Vector3(1.0, 1.05, 1.0), "Banco de trás", "Procurar", _procurar_isqueiro, 2.2,
		func(): return Estado.vale("noite=0 cena:carro !isqueiro-salvo !isqueiro-achado"))
	mundo.registrar("ir_embora", Mundo.CARRO + Vector3(1.0, 1.05, -0.6), "Carro", "Entrar", func(): mundo.cenas.rodar("final-estrada"), 2.4,
		func(): return Estado.vale("noite=0 plano-sair hora>=1390"))
	Estado.minuto_mudou.connect(_minuto)


## Ainda enxergam você?
static func vale() -> bool:
	return Estado.noites == 0


func nome_de(id: String) -> String:
	if id in AMIGOS or Estado.tem("conhece-" + id):
		return NOMES.get(id, id.capitalize())
	return APRESENTA.get(id, id.capitalize())


func conversar(id: String) -> void:
	var c := mundo.cenas.conversa_de(id)
	Estado.marcas.get_or_add("conhece-" + id, Estado.marcas.size())
	if c != "":
		mundo.pessoas[id].olhar(mundo.jogador.camera.global_position, 3.0)
		mundo.cenas.rodar(c)
		return
	var l: Array = []
	for fase: Array in DE_PASSAGEM[id]:
		l = fase[1]
		if Estado.hora() < fase[0]:
			break
	var vez: int = _passou.get(id, -1) + 1       # uma fala de cada vez, sem repetir a última
	_passou[id] = vez
	mundo.pessoas[id].olhar(mundo.jogador.camera.global_position, 3.0)
	mundo.ui.falar([{"quem": NOMES.get(id, id.capitalize()), "texto": str(l[vez % l.size()]).replace("{nome}", Estado.nome)}])


# ---------------------------------------------------------------- quando cada cena começa

func _aqui() -> String:
	return Comodos.de(mundo.jogador.position)


func _perto(id: String, raio: float, parada := true) -> bool:
	var p: Pessoa = mundo.pessoas[id]
	return p.visible and not (parada and p.andando()) and p.position.distance_to(mundo.jogador.position) < raio and Comodos.de(p.position) == _aqui()


func _pode(id: String, de: int, ate: int) -> bool:
	return Estado.hora() >= de and Estado.hora() < ate and not Estado.fatos.has("cena:" + id)


func _process(delta: float) -> void:
	_seguir()
	if not vale() or not mundo.jogando or not mundo.jogador.livre or mundo.cenas.ocupada() or not Estado.correndo:
		return
	_folga -= delta                              # depois de uma conversa, um tempo só seu
	if _folga > 0.0 and Estado.hora() < 1437:
		return
	_desde += delta
	if _desde < 0.2:
		return
	_desde = 0.0
	var c := _a_comecar()
	if c != "":
		mundo.cenas.rodar(c)


func _a_comecar() -> String:
	var onde := _aqui()
	if _pode("tacas", 1060, 1064) and _perto("livia", 4.2, false) and mundo.pessoas["livia"].position.x < 4.0:
		return "tacas"
	if _pode("checkin", 1069, 1090) and onde == "recepcao" and _perto("livia", 7.0):
		return "checkin"
	if _pode("foto", 1129, 1137) and onde == "sala_estar" and _perto("helena", 9.0):
		return "foto"
	if _pode("jantar", 1178, 1206) and onde == "salao" and _perto("helena", 9.0):
		return "jantar" if Estado.hora() < 1188 else "jantar-tarde"
	if _pode("maquinas-mauro", 1216, 1240) and Estado.fatos.has("foi-mauro") and _perto("mauro", 6.0):
		return "maquinas-mauro"
	if _pode("amigo", 1231, 1264) and onde == "sala_estar" and _perto("helena", 8.0):
		return "amigo"
	if _pode("ligacao", 1267, 1290):
		return "ligacao"
	if _pode("mauro-desce", 1320, 1328) and onde == "recepcao" and _perto("mauro", 6.0, false):
		return "mauro-desce"
	if _pode("mauro-embaixo", 1329, 1361) and _perto("mauro", 7.0):
		return "mauro-embaixo"
	if _pode("arvore", 1337, 1342) and onde in ["recepcao", "salao", "sala_estar"]:
		return "arvore"
	if _pode("mauro-some", 1363, 1366) and onde == "maquinas":
		return "mauro-some"
	if _pode("livia-escuro", 1364, 1368) and _perto("livia", 7.0):
		return "livia-escuro"
	if _pode("impacto", 1386, 1390):
		return "impacto"
	if _pode("conselho", 1391, 1420) and onde == "recepcao" and _perto("kim", 7.0):
		return "conselho"
	if Estado.hora() >= 1437 and not Estado.fatos.has("cena:fim-noite"):
		if onde == "maquinas" and _perto("livia", 9.0, false):
			return "final-viga"
		if AMIGOS.filter(func(a): return _perto(a, 9.0, false)).size() > 1:
			return "final-juntos"
		return "final-so"
	return ""


## O celular chama; ninguém é obrigado a ir.
func _minuto(m: int) -> void:
	if not vale():
		return
	match m:
		1105: _recado("Helena: SINUCA!! Sala de jogos! O Gustavo tá insuportável, alguém vem ganhar dele por favor")
		1126: _recado("Helena: Foto na sala de estar em 3 min. TODO MUNDO. Kim, eu sei que você leu")
		1136:
			if not Estado.fatos.has("cena:foto"):
				Estado.fato("foto-sem")
				mundo.comodos._tirar_foto()
				mundo.comodos._polaroide.visible = true
				_recado("Helena: %s, tiramos a foto sem você!! A gente esperou, juro. Deixei na mesinha da sala" % Estado.nome)
		1148: _recado("Kaio: Tô na varanda com o Mauro. O rádio dele tá falando. Não é modo de dizer. Vem ouvir.")
		1174: _recado("Helena: Jantar na mesa!! Quem chegar depois do Caio não come")
		1228: _recado("Helena: Amigo secreto na sala de estar! Vai ter discurso, já aviso")
		1291: _recado("Caio: gente que chuva é essa?? alguém fechou o vidro do carro")
		1390:
			if not Estado.fatos.has("cena:conselho"):
				_recado("Kim: Onde você tá? Todo mundo na recepção. Vem.")


func _recado(t: String) -> void:
	Estado.receber("grupo", [t])


# ---------------------------------------------------------------- onde cada um fica nesta noite

func _montar_rotinas() -> void:
	var fogo := Vector3(-8.2, 0, -3.6)
	var P := func(quem: String, etapas: Array) -> void:
		for e: Array in etapas:
			var d := {"as": e[0], "ate": e[1], "se": "noite=0" + (" " + str(e[4]) if e.size() > 4 else "")}
			if e[2] != null:
				d["em"] = e[2]
			if e[3] != null:
				d["olha"] = e[3]
			d.merge(e[5] if e.size() > 5 else {})
			mundo.pessoas[quem].rotina.append(d)
	var some := {"some": true}
	var senta := {"parada": "sentado"}
	# em volta do balcão, sem ninguém na frente de Lívia para quem vem da porta
	var balcao := Vector3(2.7, 0, -0.5)
	var roda := {"kaio": [1061, -1.4, 0.15], "leroy": [1061, -0.75, 0.5], "caio": [1062, -0.15, 0.0], "agnes": [1062, 0.5, 0.35], "kim": [1063, 1.1, 0.0]}
	for q: String in roda:
		P.call(q, [[roda[q][0], "r_frente", Vector3(roda[q][1], 0, roda[q][2]), balcao]])
	P.call("helena", [[1070, "r_frente", Vector3(2.3, 0, 1.8), Vector3(0, 0, 0.6)]])
	P.call("gustavo", [[1070, "r_frente", Vector3(1.4, 0, 2.3), Vector3(0, 0, 0.6)]])
	# depois do check-in ninguém some: cada um acha um canto da casa
	P.call("kim", [[1091, "v_porta", Vector3(-6.0, 0, 5.2), Vector3(-6, 0, 14)], [1122, "s_lareira", Vector3(-6.28, 0, -2.55), Vector3(-8.2, 1, 1.7)],
		[1290, "r_frente", Vector3(-0.9, 0, 1.2), Vector3(-2.2, 0, 3)], [1291, "r_frente", Vector3(-0.9, 0, 1.2), Vector3(-2.2, 0, 3)],
		[1388, "r_frente", Vector3(-0.2, 0, 0.4), Vector3(0.6, 0, 2.4)], [1398, "f_carro", Vector3(-3.6, -0.45, 14.4), Vector3(-2.2, 0, 3), "plano-sair"]])
	P.call("agnes", [[1091, "s_lareira", Vector3(-7.0, 0, -2.6), fogo], [1103, "j_leste", Vector3(-7.0, 0, -7.0), Vector3(-9, 0, -7.3)],
		[1290, "s_leste", Vector3(-5.5, 0, -0.6), fogo], [1292, "s_leste", Vector3(-5.5, 0, -0.6), fogo],
		[1366, "r_frente", Vector3(0.9, 0, 0.9), Vector3(0, 0, 2.4)], [1398, "f_carro", Vector3(-4.0, -0.45, 16.2), Vector3(-2.2, 0, 3), "plano-sair"]])
	P.call("caio", [[1092, "k_norte", Vector3(7.6, 0, -8.5), Vector3(8.7, 0, -9.6)], [1121, "s_lareira", Vector3(-7.24, 0, -2.55), Vector3(-8.2, 1, 1.7)],
		[1291, "v_porta", Vector3(-3.9, 0, 5.3), Vector3(-4.8, 0, 5.2)], [1334, "r_frente", Vector3(-1.0, 0, 0.0), Vector3(0, 0, 2)], [1342, "f_portao", null, null, "", some],
		[1364, "r_frente", Vector3(-1.4, 0, 0.7), Vector3(0.6, 0, 1.6)], [1398, "f_carro", Vector3(-3.9, -0.45, 15.4), Vector3(-2.2, 0, 3), "plano-sair"]])
	P.call("leroy", [[1093, "s_sul", Vector3(-8.9, 0, 0.35), fogo, "", senta], [1120, "s_lareira", Vector3(-7.72, 0, -2.8), Vector3(-8.2, 1, 1.7)],
		[1290, "s_sul", Vector3(-7.5, 0, 0.35), fogo, "", senta], [1334, "r_frente", Vector3(0.4, 0, 1.6), Vector3(0, 0, 0)], [1342, "f_portao", null, null, "", some],
		[1364, "r_frente", Vector3(0.3, 0, 1.7), Vector3(-0.2, 0, 0.4)], [1398, "f_carro", Vector3(-8.2, -0.45, 14.4), Vector3(-2.2, 0, 3), "plano-sair"]])
	P.call("kaio", [[1091, "v_leste", Vector3(7.3, 0, 4.7), Vector3(8.6, 0, 4.4)], [1120, "s_lareira", Vector3(-8.2, 0, -2.55), Vector3(-8.2, 1, 1.7)],
		[1142, "v_leste", Vector3(7.3, 0, 4.7), Vector3(8.6, 0, 4.4)], [1290, "r_leste", Vector3(2.0, 0, 1.6), Vector3(0, 0, 1)],
		[1328, "w_norte", Vector3(12.2, 0, -9.0), Vector3(12.2, 0, -14), "kaio-foi"], [1364, "r_leste", Vector3(1.5, 0, 1.9), Vector3(-0.2, 0, 0.4)],
		[1398, "f_carro", Vector3(-7.8, -0.45, 13.4), Vector3(-2.2, 0, 3), "plano-sair"]])
	P.call("osvaldo", [[1337, "r_leste", Vector3(2.5, 0, 0.8), Vector3(0, 0, 0)], [1342, "f_portao", null, null, "", some]])
	P.call("mauro", [[1207, "l_cozinha", Vector3(7.3, 0, -3.1), Vector3(8.7, 0, -0.6)], [1230, "m_oeste", Vector3(8.6, 0, -17.2), Vector3(7.7, 0, -17.4)], [1241, "w_norte", Vector3(12.2, 0, -9.0), Vector3(12.2, 0, -5)]])
	P.call("livia", [[1368, "r_frente", Vector3(2.7, 0, -0.5), Vector3(-2.2, 0, 3), "livia-fica"], [1386, "r_frente", Vector3(2.7, 0, -0.5), Vector3(-2.2, 0, 3), "livia-fica"]])
	P.call("beatriz", [[1386, "r_balcao", Vector3(1.53, 0, -1.61), Vector3(-2.2, 0, 3), "livia-fica"]])


## Quem disse "não sem mim" anda atrás de você.
func _seguir() -> void:
	if not _seguindo or not mundo.jogando or mundo.cenas.ativa != "":
		return
	var j := mundo.jogador.position
	if _noite_dele != Estado.noites or Estado.hora() >= 1438:
		_seguindo.ocupada = false
		_seguindo = null
		return
	_seguindo.ocupada = true
	var d := _seguindo.position.distance_to(j)
	if d < 1.5:
		_seguindo.ir([])
	elif d > 2.4 and not _seguindo.andando():
		_seguindo.ir(mundo.comodos.rota_ate(_seguindo.position, j))
	_seguindo.apressar(d > 4.0)


# ---------------------------------------------------------------- "@ ações" do roteiro

func _numero(a: Array, i: int) -> float:
	return float(a[i]) if a.size() > i else 0.0


func faz_espera(a: Array) -> void:
	await get_tree().create_timer(_numero(a, 0)).timeout


func faz_som(a: Array) -> void:
	mundo.sons.toca(a[0])


func faz_para(a: Array) -> void:
	mundo.sons.para(a[0])


func faz_grupo(a: Array) -> void:
	_recado(" ".join(a))


func faz_celular(_a: Array) -> void:
	mundo.sons.toca("mensagem")
	if OS.has_feature("mobile"):
		Input.vibrate_handheld(400)
	await get_tree().create_timer(0.7).timeout


func faz_nome(_a: Array) -> void:
	var n := PedirNome.new()
	mundo.jogador.livre = false
	mundo.jogador.soltar_dedos()
	mundo.add_child(n)
	Estado.nome = await n.respondeu
	Estado.dar("grupo")
	Estado._anotar("grupo", "outro", "Helena: Oi! Falta um nome na lista da reserva. Como eu coloco o seu?")
	Estado._anotar("grupo", "eu", Estado.nome)
	Estado._anotar("grupo", "outro", "Helena: Anotado! Até daqui a pouco, %s" % Estado.nome)
	mundo.jogador.livre = mundo.jogando or mundo.jogador.sentado
	Estado.dar("abertura")                       # só agora chegam as mensagens da pousada


## "olha kim" ou "olha 9.0 1.6 -19.7"
func faz_olha(a: Array) -> void:
	if a.size() == 3:
		mundo.cenas.olhar(Vector3(_numero(a, 0), _numero(a, 1), _numero(a, 2)))
	else:
		var p := mundo.cenas.corpo(a[0])
		if p and p.global_position.distance_to(mundo.jogador.position) < 12.0:
			mundo.cenas.prender(p)
			mundo.cenas.olhar(p)


func faz_escurece(a: Array) -> void:
	await mundo.ui.escurecer(1.0, _numero(a, 0)).finished


func faz_clareia(a: Array) -> void:
	mundo.ui.escurecer(0.0, _numero(a, 0))


func faz_vai(a: Array) -> void:
	mundo.cenas.olhar(null)
	mundo.jogador.position = Vector3(_numero(a, 0), 0.03, _numero(a, 1))
	mundo.jogador.velocity = Vector3.ZERO
	mundo.jogador.virar_para(deg_to_rad(_numero(a, 2)))


func faz_senta(a: Array) -> void:
	var j := mundo.jogador
	await mundo.ui.escurecer(1.0, 0.35).finished
	j.sentado = true
	j.position = Vector3(_numero(a, 0), 0.0, _numero(a, 1))
	j.camera.position.y = 1.2
	j.virar_para(deg_to_rad(_numero(a, 2)))
	mundo.ui.escurecer(0.0, 0.5)


func faz_levanta(a: Array) -> void:
	var j := mundo.jogador
	await mundo.ui.escurecer(1.0, 0.35).finished
	j.sentado = false
	j.camera.position.y = Jogador.ALTURA_OLHOS
	j.position = Vector3(_numero(a, 0), 0.03, _numero(a, 1))
	mundo.ui.escurecer(0.0, 0.5)


## Adianta o relógio até "22h43", com tudo o que acontece no caminho.
func faz_hora(a: Array) -> void:
	var alvo := Roteiro._minuto(a[0])
	mundo.cenas.largar()
	while Estado.hora() < alvo:
		Estado.minuto = float(Estado.hora() + 1)
		Estado.minuto_mudou.emit(Estado.hora())
	mundo.situar_tudo()
	_por_pessoas(_postos)                        # a hora pulou, mas a cena ainda é a mesma


func faz_apagao3(_a: Array) -> void:
	mundo.sons.toca("luminaria_falha")
	for l: OmniLight3D in mundo.comodos._luzes:
		l.light_energy = l.get_meta("base") * 0.1
	await get_tree().create_timer(3.0).timeout
	mundo.comodos._energia(true)


func faz_segue(a: Array) -> void:
	if a[0] == "kim":
		_seguindo = mundo.pessoas["kim"]
		_noite_dele = Estado.noites


func faz_carro_espera(_a: Array) -> void:
	_recado("Kim: No carro. Motor ligado. Só falta você.")


# ---- no carro

## Com nome: a pessoa roda no banco e o seu olhar vai até ela. Sem nome: todos olham a estrada, e você também.
func faz_vira(a: Array) -> void:
	if not carro:
		return
	for p: Pessoa in mundo.cenas.corpos.values():
		p.alvo_olhar = Vector3.INF
	var j := mundo.jogador
	var alvo := j.camera.global_position + carro.frente() * 5.0
	carro.virar_banco(a[0] if a.size() > 0 else "")
	if a.size() > 0:
		alvo = carro.rosto(a[0])
	carro.aproximar(48.0 if a.size() > 0 else 0.0)
	var d := alvo - j.camera.global_position
	var yaw := j.rotation.y + wrapf(atan2(-d.x, -d.z) - j.rotation.y, -PI, PI)
	var ini := Vector2(j.rotation.y, j.camera.rotation.x)
	var fim := Vector2(yaw, clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.25, 0.1))
	var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	var antes := [ini]
	tw.tween_method(func(f: float):                 # soma ao giro do carro e ao do dedo, sem brigar
		var v := ini.lerp(fim, f)
		j.virar_para(j.rotation.y + v.x - antes[0].x, j.camera.rotation.x + v.y - antes[0].y)
		antes[0] = v, 0.0, 1.0, 0.8)
	await get_tree().create_timer(0.8).timeout


func faz_radio_falha(_a: Array) -> void:
	if carro:
		await carro.radio_falha()


func faz_pinha(_a: Array) -> void:
	if carro:
		await carro.pinha()


## Põe o isqueiro na mão de Kim. "@ vira kim" mostra.
func faz_isqueiro(_a: Array) -> void:
	if carro:
		carro.isqueiro()


## Volta quando o bicho já está na luz dos faróis.
func faz_cachorro(_a: Array) -> void:
	if carro:
		await carro.cachorro()


## "freada fica": o cachorro não foge; olha para dentro do carro.
func faz_freada(a: Array) -> void:
	if carro:
		await carro.frear(a.has("fica"))


func faz_voa_isqueiro(_a: Array) -> void:
	if carro:
		mundo.ui.legenda("", "O isqueiro!")
		await carro.voa_isqueiro()


func faz_isqueiro_pego(_a: Array) -> void:
	if carro:
		await carro.fim_do_voo(true)


func faz_isqueiro_cai(_a: Array) -> void:
	if carro:
		await carro.fim_do_voo(false)


func faz_volta(_a: Array) -> void:
	if carro:
		await carro.voltar()


func faz_arranca(_a: Array) -> void:
	if carro:
		await carro.arrancar()


## A placa da pousada entra na luz dos faróis.
func faz_portao(_a: Array) -> void:
	if carro:
		if OS.has_feature("editor"):
			print("carro: a conversa chegou ao portão com a viagem em %.0f s" % carro.t)
		await carro.ate(Abertura.PORTAO - 7.0)


func faz_avista(_a: Array) -> void:
	if carro:
		await carro.avistar()


func faz_osvaldo_acena(_a: Array) -> void:
	if carro:
		await carro.aceno()


func faz_parou(_a: Array) -> void:
	if carro:
		await carro.ate(Abertura.PARADA + 1.0)
		if carro:
			await carro.descer()


func faz_sai_do_carro(_a: Array) -> void:
	if carro:
		carro.saiu = true


func _procurar_isqueiro() -> void:
	Estado.fato("isqueiro-achado")
	mundo.pensa("Embaixo do banco, encostado no trilho. O isqueiro de Kim.")


# ---- taças, foto, rádio, sinuca

func faz_tacas(a: Array) -> void:
	if a[0] == "quebram":
		await mundo.exterior.quebrar_tacas(false)
		await get_tree().create_timer(0.5).timeout


## Osvaldo vem do outro lado da varanda para juntar os cacos.
func faz_osvaldo_ajuda(_a: Array) -> void:
	var o: Pessoa = mundo.pessoas["osvaldo"]
	var c := mundo.exterior._caixa.position
	mundo.cenas.prender(o)
	mundo.cenas._presos[o] = []
	if o.position.distance_to(c) > 3.2:
		o.position = c + Vector3(3.0, 0, 0.6)
	o.ir([c + Vector3(0.72, 0, 0.22)])
	mundo.cenas.olhar(o)
	await get_tree().create_timer(1.6).timeout


## Todos se ajeitam lado a lado, com você (ou a Helena) no lugar escolhido.
func faz_pose(a: Array) -> void:
	await mundo.ui.escurecer(1.0, 0.3).finished
	var h: Pessoa = mundo.pessoas["helena"]
	if a[0] == "camera":
		h._guardar_ja(true)                      # a máquina está com você
		mundo.comodos.alinhar("kaio", true)
		faz_vai([-8.2, 1.05, 0.0])
		mundo.cenas.olhar(Vector3(-8.2, 1.2, -2.6))
	else:
		var p := mundo.comodos.alinhar({"kim": "agnes", "meio": "leroy", "ponta": ""}[a[0]])
		h.ir([])
		h.position = Vector3(-8.2, 0, 1.75)
		faz_vai([p.x, p.z, 180.0])
		faz_olha(["helena"])
	mundo.pessoas["gustavo"].alvo_olhar = Vector3(-12.0, 1.7, -0.6)      # distraído com a janela
	mundo.ui.escurecer(0.0, 0.4)
	await get_tree().create_timer(0.4).timeout


## Todo mundo para a lente, e o Gustavo também.
func faz_atencao(_a: Array) -> void:
	for id: String in Comodos.NA_FOTO + ["helena"]:
		if mundo.pessoas[id].posando != Vector3.INF:
			mundo.pessoas[id].alvo_olhar = Comodos.LENTE
	await get_tree().create_timer(0.5).timeout


## A Helena e a máquina: "peito" mostra, "rosto" mira, "guarda" devolve ao peito.
func faz_maquina(a: Array) -> void:
	var h: Pessoa = mundo.pessoas["helena"]
	match a[0]:
		"peito": h.erguer_maquina(0.45)          # sem esperar: ela fala enquanto pega
		"rosto":
			mundo.cenas.olhar(h)
			h.alvo_olhar = Vector3(-8.2, 1.4, -2.5)
			await h.erguer_maquina(1.0)
		"guarda": h.guardar_maquina() if h.carga else h._guardar_ja()


func faz_visor(_a: Array) -> void:
	mundo.cenas.olhar(Vector3(-8.2, 1.2, -2.6))
	mundo.cenas.visor = true


func faz_foto(_a: Array) -> void:
	mundo.comodos._tirar_foto()
	await get_tree().create_timer(1.6).timeout
	mundo.cenas.visor = false
	for p: Pessoa in mundo.pessoas.values():
		p.posando = Vector3.INF                  # a fila se desfaz
	faz_maquina(["guarda"])
	mundo.comodos._polaroide.visible = true
	if mundo.comodos.foto:
		mundo.ui.mostrar_foto(mundo.comodos.foto)
		var ate := mundo._t + 3.4                # ou até quem joga fechar
		while mundo.ui.foto_aberta and mundo._t < ate:
			await get_tree().process_frame
		mundo.ui.fechar_foto(true)
		mundo.jogador.livre = false


func faz_radio(_a: Array) -> void:
	var r := Sintonia.new()
	r.mundo = mundo
	mundo.add_child(r)
	if await r.acabou:
		Estado.fato("radio-ouviu")


func faz_sinuca(_a: Array) -> void:
	if not ResourceLoader.exists("res://scripts/sinuca.gd"):
		Estado.fato("perdeu-sinuca")
		return
	mundo.cenas.pausar(true)
	var s: Node3D = load("res://scripts/sinuca.gd").new()
	s.set("mundo", mundo)
	mundo.add_child(s)
	var saiu := [false]
	s.connect("momento", func(n: String):
		saiu[0] = saiu[0] or n == "desistiu"
		var f: String = {"gustavo_errou": "Eu quis errar essa.", "gustavo_encacapou": "Olha só. Arte.", "jogador_encacapou": "Sorte.", "branca_caiu": "Essa não conta. Quer dizer, conta pra mim."}.get(n, "")
		if f != "" and randf() < 0.6:
			mundo.ui.legenda("Gustavo", f)
			await get_tree().create_timer(2.2).timeout
			mundo.ui.legenda("", ""))
	var venceu: bool = await s.call("jogar")
	Estado.fato("largou-sinuca" if saiu[0] else ("venceu-sinuca" if venceu else "perdeu-sinuca"))
	s.queue_free()
	mundo.jogador.livre = false
	mundo.cenas.pausar(false)


# ---- a árvore no portão

func _montar_arvore() -> void:
	_arvore = Node3D.new()
	mundo.exterior.add_child(_arvore)
	var t: Node3D = load("res://modelos/exterior/araucaria_2.glb").instantiate()
	Pecas.vestir(t)
	_arvore.add_child(t)
	t.rotation = Vector3(0, 0, PI / 2)
	t.position = Vector3(6.5, 0.35, 0)
	for g in _arvore.find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_arvore.position = Vector3(0, 0, 33.2)
	_arvore.visible = false


func situar(minuto: int) -> void:
	_arvore.visible = minuto >= 1337
	_arvore.rotation.y = 1.1 if Estado.fatos.has("arvore-fora") else 0.12
	_arvore.position.x = 5.0 if Estado.fatos.has("arvore-fora") else 0.0
	if _seguindo and _noite_dele != Estado.noites:
		_seguindo = null
	if _farol and mundo.cenas.ativa == "":
		_farol.queue_free()
		_farol = null
	if minuto < 1430:
		_coracao.stop()
		if _sombra:
			_sombra.queue_free()
			_sombra = null


var _postos := {}                    # quem foi posto num lugar só para esta cena

func _por_pessoas(l: Dictionary) -> void:
	_postos = l
	for id: String in l:
		var p: Pessoa = mundo.pessoas[id]
		p.visible = true
		p.ir([])
		p.ocupada = true
		p.position = Vector3(l[id][0], Exterior.chao(l[id][1]) if l[id][1] > 6.0 else 0.0, l[id][1])
		p.rotation.y = deg_to_rad(l[id][2])


## Os faróis de quem está atrás de você (a caminhonete, ou o carro).
func _acender_farol(de: Vector3, para: Vector3) -> void:
	if _farol:
		_farol.queue_free()
	_farol = SpotLight3D.new()
	mundo.add_child(_farol)
	_farol.look_at_from_position(de, para)
	_farol.light_color = Color("#ffe3b0")
	_farol.light_energy = 5.0
	_farol.spot_range = 34.0
	_farol.spot_angle = 34.0
	_farol.spot_attenuation = 0.7


func faz_cena_arvore(_a: Array) -> void:
	faz_vai([0.3, 28.6, 180])
	mundo.jogador.position.y = Exterior.chao(28.6) + 0.05
	_por_pessoas({"osvaldo": [2.4, 31.2, 200], "caio": [-1.2, 31.6, 20], "leroy": [-2.4, 31.4, 10]})
	_acender_farol(Vector3(3.6, 1.0, 22.0), Vector3(0, 0.8, 32))


func faz_arvore(_a: Array) -> void:
	mundo.sons.toca("viga_range")
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	tw.tween_property(_arvore, "rotation:y", 1.1, 2.2)
	tw.tween_property(_arvore, "position:x", 5.0, 2.2)
	await tw.finished


# ---- o fim

func faz_cena_estrada(_a: Array) -> void:
	faz_vai([0.6, 32.4, 0])
	mundo.jogador.position.y = Exterior.chao(32.4) + 0.05
	_por_pessoas({"kim": [2.0, 30.8, 190], "agnes": [-1.4, 30.6, 170], "leroy": [-2.2, 30.2, 160], "kaio": [3.2, 30.0, 185], "caio": [-0.4, 29.4, 180]})
	mundo.cenas.olhar(Vector3(0, 2.4, 3))
	_acender_farol(Vector3(-1.0, 1.1, 38.0), Vector3(0, 0.9, 24))


func faz_silencio(_a: Array) -> void:
	for s in ["chuva_interior", "gerador", "lareira", "ambiente_sala"]:
		mundo.sons.para(s)
	mundo.parar_chuva(true)
	await get_tree().create_timer(1.2).timeout


func faz_puxa(_a: Array) -> void:
	var l: Pessoa = mundo.pessoas["livia"]
	var j := mundo.jogador
	var p := j.position - j.global_basis.z * 0.9
	l.ir([])
	create_tween().tween_property(l, "position", Vector3(p.x, 0, p.z), 0.35)
	await get_tree().create_timer(0.5).timeout


func faz_sombra(_a: Array) -> void:
	var j := mundo.jogador
	_sombra = Sprite3D.new()
	_sombra.texture = load("res://texturas/silhueta.png")
	_sombra.pixel_size = 2.7 / 512.0
	_sombra.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	_sombra.modulate = Color(0, 0, 0, 0)
	mundo.add_child(_sombra)
	var q := PhysicsRayQueryParameters3D.create(j.camera.global_position, j.camera.global_position - j.global_basis.z * 5.0)
	q.exclude = [j.get_rid()]
	var bateu := mundo.get_world_3d().direct_space_state.intersect_ray(q)
	var longe: float = 5.0 if bateu.is_empty() else maxf(j.camera.global_position.distance_to(bateu["position"]) - 0.35, 1.2)
	_sombra.position = j.position - j.global_basis.z * longe + Vector3(0, 1.35, 0)
	create_tween().tween_property(_sombra, "modulate:a", 0.96, 2.5)
	mundo.cenas.olhar(_sombra.position + Vector3(0, 0.7, 0))
	await get_tree().create_timer(1.8).timeout


func faz_coracao(_a: Array) -> void:
	_coracao.play()


func faz_fim_da_noite(_a: Array) -> void:
	_coracao.stop()
	Estado.minuto = Estado.FIM
	Estado.correndo = false
	mundo.cenas.cancelar()
	Estado.recomecou.emit()
