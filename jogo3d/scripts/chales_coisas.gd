class_name ChalesCoisas
extends RefCounted
## O que se examina nos chalés. Quem dorme em cada um aparece pelo que trouxe e por onde largou.
## Vale o primeiro texto cuja condição é verdadeira: [condição, texto, fato, pista].

const COISAS := {
	# ------------------------------------------------------------ 01, Kaio e Leroy
	"ch1-radio": [1, Vector3(-1.32, 0.76, -0.5), "Rádio aberto", "Olhar", 34, [
		["noite>=1", "Os mesmos parafusos, na mesma fila. Contei: vai sobrar um, e ele ainda não sabe."],
		["", "O Kaio abriu um rádio que funcionava, só para conferir. Os parafusos estão em fila, do menor para o maior."]]],
	"ch1-contagem": [1, Vector3(-1.08, 0.75, -0.62), "Folha riscada", "Ler", 26, [
		["", "Três riscos, um traço, três riscos. A folha inteira é assim. No alto, a hora em que ele começou: 18h16.", "ch-contagem", "p-contagem"]]],
	"ch1-laudo": [1, Vector3(-0.72, 0.75, -0.55), "Papel dobrado", "Ler", 26, [
		["", "Um laudo antigo, com uma linha riscada de vermelho duas vezes. A dobra já virou furo de tanto abrir e fechar.", "ch-laudo"]]],
	"ch1-ouvido": [1, Vector3(-1.16, 0.57, -4.38), "Caixinha", "Olhar", 34, [
		["", "Protetor de ouvido, laranja. O Kaio divide o quarto com uma guitarra e não quis discutir."]]],
	"ch1-guitarra": [1, Vector3(0.05, 0.22, -2.25), "Estojo", "Olhar", 0, [
		["noite=0 hora<1228", "A guitarra do Leroy. Não encostei. Ele ia saber.", "ch-guitarra"],
		["noite=0", "Estojo vazio, com o formato dela no veludo. A guitarra desceu para a sala.", "ch-guitarra"],
		["", "Encostei numa corda. O som saiu inteiro, e ninguém veio ver quem foi."]]],
	"ch1-bilhete": [1, Vector3(0.47, 0.32, -2.45), "Bilhete na tampa", "Ler", 26, [
		["", "\"Toca alto. Depois das dez, toca baixo. Mas toca. Mãe.\" A fita adesiva já foi trocada muitas vezes; o papel, nenhuma.", "ch-guitarra"]]],
	"ch1-letra": [1, Vector3(-0.02, 0.53, -3.33), "Folha na cama", "Ler", 26, [
		["", "\"Ela ri antes da piada e eu perco o tempo da música inteira.\" No alto, com força: A., NÃO MOSTRAR.", "ch-letra"]]],
	"ch1-aquecedor": [1, Vector3(2.38, 0.45, -2.75), "Aquecedor", "Olhar", 0, [
		["hora>=1363", "Frio. Parou de estalar, e só agora eu notei que ele estalava."],
		["", "Ele estala a cada vinte segundos. O Kaio já deve ter contado."]]],
	# ------------------------------------------------------------ 02, Caio e Agnes
	"ch2-relogio": [2, Vector3(-1.13, 0.58, -4.4), "Rádio-relógio", "Olhar", 26, [
		["hora>=1363", "A pousada inteira no escuro, e ele aceso, bem fraco. Virei para ver a pilha. Não tem pilha.", "", "p-relogio-02"],
		["noite>=1", "Ontem ele piscava 17:40. Hoje já está certo, e ninguém entrou aqui para acertar."],
		["", "Piscando 17:40, como todo relógio depois de faltar luz. Eu acertei. Ele esperou um pouco e voltou para 17:40."]]],
	"ch2-roupas": [2, Vector3(-1.99, 1.4, -4.55), "Roupas penduradas", "Olhar", 40, [
		["", "Três roupas, três etiquetas: FOTO, JANTAR e SE ESFRIAR. A Agnes se veste como quem planeja um assalto."]]],
	"ch2-sal": [2, Vector3(-2.5, 0.98, -2.3), "Linha branca", "Olhar", 30, [
		["noite>=1", "A linha de sal no peitoril tem uma falha no meio, da largura de um dedo. O sal caiu para o lado de dentro."],
		["", "Sal no peitoril, de uma ponta à outra. Não é bagunça: ela mediu.", "ch-sal"]]],
	"ch2-mala": [2, Vector3(-1.98, 0.68, -3.3), "Mala da Agnes", "Olhar", 0, [
		["", "Tudo dobrado por cor. No fundo, um casaco que não é dela. O tamanho é o do Leroy."]]],
	"ch2-lanches": [2, Vector3(0.2, 0.3, -2.3), "Mala do Caio", "Olhar", 40, [
		["", "Uma muda de roupa e o resto é comida. Dá para oito pessoas, quatro dias. A gente veio por uma noite.", "ch-lanches"]]],
	"ch2-pilhas": [2, Vector3(-1.36, 0.75, -0.52), "Cartela de pilhas", "Olhar", 26, [
		["", "Pilha miúda, de relógio. Já foram duas. O bichinho virtual da irmã dele come melhor que muita gente."]]],
	"ch2-cartao": [2, Vector3(-0.98, 0.85, -0.4), "Cartão de hospital", "Ler", 24, [
		["", "Cartão de visitante, quarto andar. Vinte e cinco dias riscados com caneta. No último: \"abriu o olho!!!\"", "ch-cartao"]]],
	"ch2-urso": [2, Vector3(-1.56, 0.84, -0.4), "Urso", "Olhar", 32, [
		["", "Um urso daquelas máquinas de garra. O Caio diz que foi de primeira. A Agnes diz que foram nove fichas.", "ch-urso"]]],
	# ------------------------------------------------------------ 03, Kim e você
	"ch3-gaveta": [3, Vector3(-0.12, 0.66, -0.78), "Gaveta", "Abrir", 0, [
		["", "Papel de carta da pousada, sem uso. O de cima está branco. O de baixo é o mesmo papel, já amarelo."]]],
	"ch3-espelho": [3, Vector3(-1.42, 1.05, -0.22), "Espelho", "Olhar", 0, [
		["noite>=2", "Levantei a mão. No espelho a mão subiu também, só que depois.", "", "p-espelho"],
		["noite>=1", "O quarto está inteiro no espelho: as camas, a porta, o abajur. Procurei o resto."],
		["", "Espelho velho, com uma mancha bem na altura do meu rosto. Limpei com a manga. É do lado de dentro."]]],
	"ch3-mochila": [3, Vector3(2.12, 0.4, -0.32), "Mochila do Kim", "Olhar", 0, [
		["", "Fechada, do lado da porta, com as alças para fora. Nem vi quando ele veio trazer. Dá para ir embora em dez segundos.", "ch-mochila"]]],
	"ch3-botas": [3, Vector3(0.6, 0.15, -2.44), "Botas", "Olhar", 0, [
		["", "Botas do Kim, bico para a porta, cadarço já frouxo na medida. Isso não é mania, é treino."]]],
	"ch3-postal": [3, Vector3(-0.27, 1.12, -4.6), "Cartão-postal", "Ler", 24, [
		["", "Um rio e uma cidade acesa. No verso, em letra de adolescente: \"Você disse que vinha no Natal. Qual Natal?\"", "ch-postal"]]],
	"ch3-travesseiro": [3, Vector3(-0.12, 0.57, -2.95), "Travesseiro", "Olhar", 0, [
		["", "Kim passou o travesseiro para os pés da cama. Deitei para ver o que se vê dali. A porta.", "ch-travesseiro"]]],
	"ch3-mala": [3, Vector3(-1.95, 0.66, -3.3), "A minha mala", "Olhar", 34, [
		["noite>=1", "A minha mala continua aqui. Ninguém perguntou de quem é."],
		["", "A minha mala. A etiqueta do nome está em branco. Eu podia jurar que tinha escrito."]]],
	"ch3-galho": [3, Vector3(-2.5, 1.45, -2.3), "Janela", "Escutar", 0, [
		["hora>=1363", "O galho parou de bater. O vento, não."],
		["", "Um galho de araucária raspa no vidro. Três vezes, para, três vezes. Vento não conta."]]],
	# ------------------------------------------------------------ 04, Helena
	"ch4-presentes": [4, Vector3(-1.0, 0.62, -3.3), "Pacotes", "Olhar", 0, [
		["hora<1231", "Cinco pacotes, cinco laços. Balancei um. Tem o peso e o barulho de uma caneca. Pus de volta no mesmo ângulo."],
		["", "Cinco pacotes que ninguém ganhou. A Helena tem presente de reserva, para o caso de aparecer mais alguém."]]],
	"ch4-fotos": [4, Vector3(-2.3, 1.15, -1.15), "Fotos no espelho", "Olhar", 32, [
		["", "\"Chegamos!\", \"eles dois\", \"todos\", \"Gu dormindo\". A última é uma porta acesa no escuro. A legenda é só um ponto de interrogação.", "ch-fotos"]]],
	"ch4-lista": [4, Vector3(-1.42, 0.75, -0.55), "Lista", "Ler", 24, [
		["", "\"Quem vem\": sete nomes, sete vistos. O oitavo foi riscado até virar um novelo. O meu não está entre os sete.", "ch-lista", "p-lista-helena"]]],
	"ch4-reserva": [4, Vector3(-1.14, 0.75, -0.6), "Reserva", "Ler", 24, [
		["", "\"Recomendação de um hóspede: tenho certeza de que esse é exatamente o lugar onde vocês precisam estar.\" Sem assinatura. Do lado, a Helena escreveu: quem??", "ch-reserva", "p-recomendacao"]]],
	"ch4-vela": [4, Vector3(-0.6, 0.82, -0.44), "Vela", "Olhar", 30, [
		["chama hora>=1363", "Canela. É a única luz da serra inteira, e quem acendeu foi a pessoa que proibiu vela no quarto."],
		["chama", "Vela de canela, acesa, sem ninguém no quarto. Foi a Helena que pediu cuidado com vela."],
		["", "Vela de canela, ainda sem uso. O fósforo está do lado, na medida para uma emergência."]]],
	"ch4-mochila": [4, Vector3(0.62, 0.35, -2.3), "Mochila", "Olhar", 0, [
		["", "Corda, mapa da serra, duas lanternas e um caderno de capa dura. A Helena está de folga. A mochila dela, não."]]],
	"ch4-fitas": [4, Vector3(-0.95, 0.54, -3.72), "Rolos de fita", "Olhar", 0, [
		["", "Quatro cores de fita e nenhuma tesoura. Ela cortou tudo com o dente."]]],
	# ------------------------------------------------------------ 05, Gustavo
	"ch5-mala": [5, Vector3(-0.62, 0.7, -3.23), "Mala", "Olhar", 0, [
		["", "A mala explodiu e a cama ficou com metade. Ele chegou faz poucas horas. Impressiona."]]],
	"ch5-cadeira": [5, Vector3(-0.1, 0.65, -0.62), "Cadeira", "Olhar", 0, [
		["", "Três camisas, uma toalha e, em algum lugar embaixo, uma cadeira."]]],
	"ch5-carregador": [5, Vector3(-1.53, 0.78, -0.39), "Luz verde", "Olhar", 28, [
		["hora>=1363", "A luzinha apagou. É a primeira vez que alguma coisa do Gustavo fica quieta."],
		["", "O carregador da caixa de som, piscando. A caixa já foi para a sala de jogos, fazer mal a alguém."]]],
	"ch5-recibo": [5, Vector3(-1.4, 0.75, -0.62), "Nota do posto", "Ler", 24, [
		["", "Auto Posto Serra Abaixo. \"Manual, 1,00. Sacola, 0,10.\" É o presente do amigo secreto, e ele pagou a sacola.", "ch-recibo"]]],
	"ch5-retrato": [5, Vector3(-0.8, 0.76, -0.55), "Foto dobrada", "Olhar", 24, [
		["", "Mora na carteira: o vinco passa bem no meio de duas pessoas. Uma é ele, mais novo. Da outra ele nunca falou.", "ch-retrato"]]],
	"ch5-kit": [5, Vector3(-1.98, 0.62, -4.4), "Primeiros socorros", "Olhar", 0, [
		["", "Gaze, tala e fio de sutura. Quem traz fio de sutura para uma festa espera o quê da festa?"]]],
	"ch5-maleta": [5, Vector3(-0.95, 0.14, -2.4), "Maleta preta", "Olhar", 0, [
		["", "Preta, dois cadeados, meio escondida debaixo da cama. O combinado era deixar as nossas em casa.", "ch-maleta"]]],
	"ch5-faca": [5, Vector3(0.1, 0.57, -4.32), "Faca na bainha", "Olhar", 0, [
		["", "Na cabeceira, a um palmo da mão direita de quem dorme. Do outro lado, um pacote de bala de goma aberto."]]],
}
## Com o dono no quarto, certas coisas ele responde antes de eu olhar.
const DONO := {
	"ch1-radio": ["kaio", "Não encosta. Eu sei a ordem de todos eles."],
	"ch1-contagem": ["kaio", "Tá, é uma folha riscada. Depois eu explico. Quando eu souber explicar."],
	"ch1-letra": ["leroy", "Isso aí é lista de compras."],
	"ch1-guitarra": ["leroy", "Pode olhar. Olhar pode."],
	"ch2-sal": ["agnes", "Se você espalhar, eu começo tudo de novo e faço você ajudar."],
	"ch2-mala": ["agnes", "Ei. Mala dos outros, {nome}."],
	"ch2-lanches": ["caio", "Pega! Mas pega do lado esquerdo. O direito é emergência."],
	"ch3-mochila": ["kim", "Tá pronta. A sua também devia estar."],
	"ch3-postal": ["kim", "Minha irmã. Ela tem quinze anos e não perdoa nada."],
	"ch4-presentes": ["helena", "Nem pensa. Eu contei os laços."],
	"ch4-lista": ["helena", "Não olha a letra! Eu escrevi no carro."],
	"ch5-faca": ["gustavo", "É pra cortar queijo."],
	"ch5-maleta": ["gustavo", "Que maleta? Aquilo é um banquinho."],
	"ch5-mala": ["gustavo", "Tem um sistema. Não encosta no sistema."],
}
const ALCANCE := 1.7

var mundo: Mundo
var chales: Chales
var _peca := {}                       # nome -> nó que se mexe
var _hora: Label3D
var _chama := OmniLight3D.new()
var _gaveta_z := 0.0


func registrar() -> void:
	for n: int in [1, 2, 3, 4, 5]:
		var moveis: Node = chales.casas[n]["dentro"].get_node("moveis")
		for nome in ["guitarra", "mostrador", "gaveta_cartas", "chama", "envelope", "led"]:
			var p := moveis.find_child(nome, true, false)
			if p:
				_peca[nome] = p
	_gaveta_z = _peca["gaveta_cartas"].position.z
	_hora = Label3D.new()
	_hora.font_size = 48
	_hora.pixel_size = 0.0011
	_hora.modulate = Color("#ff3b22")
	_hora.outline_size = 0
	_hora.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(12.0)), Vector3(-1.13, 0.531 + 0.038, -4.405)).translated_local(Vector3(0, 0, 0.0635))
	chales.casas[2]["dentro"].add_child(_hora)
	_chama.light_color = Color("#ffa24d")
	_chama.omni_range = 3.4
	_chama.position = Vector3(-0.6, 0.95, -0.55)
	chales.casas[4]["dentro"].add_child(_chama)
	var m := mundo
	for id: String in COISAS:
		var c: Array = COISAS[id]
		m.registrar(id, Chales.aqui(c[0], c[1]), c[2], c[3], _examinar.bind(id), ALCANCE)
	m.registrar("ch3-escrivaninha", Chales.aqui(3, Vector3(-0.14, 0.79, -0.6)), "Escrivaninha", "Olhar", func(): _cena("escrivaninha", "A folha riscada continua ali. 101.37 e 104.73, de tanto alguém apertar a caneta."), ALCANCE)
	m.registrar("ch4-carta", Chales.aqui(4, Vector3(-0.86, 0.76, -0.56)), "Carta", "Olhar", func(): _cena("carta-helena", "Já basta uma vez."), ALCANCE)
	m.registrar("ch5-envelope", Chales.aqui(5, Vector3(-1.1, 0.76, -0.56)), "Envelope branco", "Olhar", func(): _cena("envelope-05", "O envelope está %s. Fico melhor sem saber mais." % ("virado para baixo" if Estado.fatos.has("virou-carta") else "no lugar")), ALCANCE)
	m.registrar("ch3-tomada", Chales.aqui(3, Vector3(0.52, 0.36, -0.16)), "Tomada", "Carregar", func(): m.comodos._carregar("chale"), 1.6)
	# ------------------------------------------------------------ 06, por fora
	m.registrar("ch6-fita", func(): return Chales.aqui(6, Vector3(1.7, 0.95, Chales.VARANDA)), "Fita zebrada", "Olhar", func():
		if Estado.fatos.has("leva-fita-06"):
			m.pensa("Falta um pedaço na ponta. Está no meu bolso, com cara de má ideia.")
		else:
			m.cenas.rodar("fita-06"), 2.0)
	m.registrar("ch6-janela", Chales.aqui(6, Vector3(-1.21, 1.45, 0.02)), "Fresta na cortina", "Espiar", _espiar, 1.9)
	m.registrar("ch6-soleira", Chales.aqui(6, Vector3(-2.35, 0.55, 0.05)), "Parede", "Olhar", func(): m.pensa("Passei a mão na tábua, no rodapé, no beiral. Para infiltração, está faltando a água.", "p-seis-seco"), 2.4)
	m.registrar("ch6-pegadas", Vector3(-34.45, -0.42, -1.6), "Pegadas molhadas", "Olhar", func(): m.pensa("Pé descalço, pequeno. Saem da varanda do 06 e vão até a porta do 03. Não tem as da volta.", "p-pegadas-03"), 2.2, func(): return Estado.noites >= 2)


## A cena uma vez por noite; depois, só o que sobrou dela.
func _cena(id: String, depois: String) -> void:
	if not Noite1.vale() and id == "envelope-05":
		mundo.pensa("Ele deixou o envelope virado para baixo. Toda noite ele vira.")
	elif Estado.fatos.has("cena:" + id):
		mundo.pensa(depois)
	else:
		mundo.cenas.rodar(id)


func _examinar(id: String) -> void:
	var c: Array = COISAS[id]
	var n: int = c[0]
	if Noite1.vale() and DONO.has(id):
		var p: Pessoa = mundo.pessoas[DONO[id][0]]
		if p.visible and Chales.qual(p.position) == n and not Estado.fatos.has("ouvi-" + id):
			Estado.fato("ouvi-" + id)
			p.olhar(mundo.jogador.camera.global_position, 3.0)
			mundo.ui.falar([{"quem": mundo.noite1.nome_de(p.id), "texto": str(DONO[id][1]).replace("{nome}", Estado.nome)}])
			return
	for t: Array in c[5]:
		var cond: String = t[0]
		if "chama" in cond and not _peca["chama"].visible or not Estado.vale(cond.replace("chama", "")):
			continue
		if c[4] > 0:
			mundo.jogador.olhar_de_perto(Chales.aqui(n, c[1]), c[4], 2.6)
		if t.size() > 2 and t[2] != "":
			Estado.fato(t[2])
		mundo.pensa(t[1], t[3] if t.size() > 3 else "")
		if id == "ch3-gaveta":
			_abrir_gaveta()
		return


func _abrir_gaveta() -> void:
	var g: Node3D = _peca["gaveta_cartas"]
	mundo.sons.toca("gaveta")
	var tw := chales.create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(g, "position:z", _gaveta_z - 0.24, 0.5)
	await tw.finished
	await mundo.ui.ate_passar(6.0)
	if is_instance_valid(g):
		chales.create_tween().set_trans(Tween.TRANS_SINE).tween_property(g, "position:z", _gaveta_z, 0.4)


func porta_do_seis() -> void:
	if chales.tem_ruido():
		mundo.pensa("Encostei o ouvido na porta. Os passos pararam.", "p-seis-passos")
	elif Estado.noites >= 1:
		mundo.pensa("A fita está no lugar e a porta, não: abriu dois dedos. Empurrei com o pé. Tem alguma coisa pesada encostada por dentro.")
	else:
		mundo.pensa("Trancada, com a fita por cima. A fita está nova. A maçaneta está lisa de tanta mão.")


func _espiar() -> void:
	mundo.jogador.olhar_de_perto(Chales.aqui(6, Vector3(-1.2, 1.0, -1.6)), 30.0, 4.0)
	if chales.tem_ruido():
		mundo.pensa("Um lençol acabou de parar de balançar.", "p-seis-passos")
	elif Estado.hora() >= Chales.QUEDA:
		mundo.pensa("No escuro, os lençóis parecem gente sentada. Contei três. Olhei de novo e contei quatro.")
	else:
		mundo.pensa("Quatro dedos de vão. Móveis cobertos com lençol e pegadas de barro no chão. Elas entram. Não saem.", "p-seis-lencois")


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	if _peca.is_empty():
		return
	_peca["guitarra"].visible = minuto < 1228 or Estado.noites > 0
	_peca["chama"].visible = minuto >= 1272 and minuto < 1405 and (Estado.noites > 0 or Estado.hora() >= 1272)
	_chama.visible = _peca["chama"].visible
	_peca["envelope"].visible = true
	_peca["envelope"].rotation = Vector3.ZERO


func no_quadro(_delta: float, _j: Vector3) -> void:
	if _peca.is_empty():
		return
	var luz: bool = mundo.recepcao.energia
	var t := chales._t
	if chales.casas[2]["dentro"].visible:
		var certo := Estado.noites >= 1
		_peca["mostrador"].visible = not certo and luz and fmod(t, 1.0) < 0.6
		_hora.visible = certo or not luz
		_hora.text = Estado.hora_texto() if certo and luz else "17:40"
		_hora.modulate = Color("#ff3b22") if luz else Color("#5a130b")
	if chales.casas[5]["dentro"].visible:
		_peca["led"].visible = luz and fmod(t, 1.6) < 0.8
	if _chama.visible and chales.casas[4]["dentro"].visible:
		_chama.light_energy = 0.75 + sin(t * 11.0) * 0.07 + sin(t * 27.0) * 0.05
		_peca["chama"].scale.y = 1.0
