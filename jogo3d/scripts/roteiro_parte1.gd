class_name RoteiroParte1
extends RefCounted
## O roteiro da Parte 1, sem nada de 3D: em que passo estamos, o que o
## protagonista quer agora, que ajuda dar a quem travou e o que acontece ao
## tocar em cada coisa. A cena ouve `efeito` e `falas` e mostra na tela.
##
## Regra: o mistério é sobre a história, nunca sobre os controles.

signal mudou_passo(passo: String)
signal falas(linhas: Array)          # [{quem, texto}]
signal efeito(nome: String)

const ORDEM := ["olhar", "relogio", "computador", "beatriz", "luminaria", "telefone", "porta", "fim"]

## intencao: sempre na tela. ajudas: aparecem se a pessoa demorar, cada vez
## mais diretas. alvo: para onde a seta aponta na última ajuda.
const PASSOS := {
	"olhar": {"intencao": "Esse som… de onde vem?", "alvo": "relogio",
		"ajudas": ["{olhar}", "O tique-taque vem de trás do balcão."]},
	"relogio": {"intencao": "Chegar perto do relógio.", "alvo": "relogio",
		"ajudas": ["{andar}", "{tocar}", "O relógio está na parede, atrás do balcão."]},
	"computador": {"intencao": "Que horas são de verdade?", "alvo": "computador",
		"ajudas": ["Deve haver outro relógio por aqui.", "O computador no balcão mostra a hora."]},
	"beatriz": {"intencao": "Perguntar para a moça do balcão.", "alvo": "beatriz",
		"ajudas": ["Chegue perto dela e toque."]},
	"luminaria": {"intencao": "Alguma coisa aqui tem que me sentir.", "alvo": "luminaria",
		"ajudas": ["Toque nas coisas do balcão.", "Um zumbido… a luminária."]},
	"telefone": {"intencao": "O que tem corrente me responde. O que mais?", "alvo": "telefone",
		"ajudas": ["Algo que faça ela prestar atenção.", "O telefone, na ponta do balcão."]},
	"porta": {"intencao": "Tem alguém lá fora. Sair.", "alvo": "porta",
		"ajudas": ["A porta da varanda destrancou.", "A porta fica do lado da janela."]},
	"fim": {"intencao": "", "alvo": "", "ajudas": []},
}

const ELETRICOS := ["computador", "luminaria", "telefone"]

var passo := "olhar"
var minuto := 17 * 60 + 40           # hora do mundo; o relógio anda 7 atrás
var ocupado := false                 # durante uma cena, tocar não faz nada


func dados() -> Dictionary:
	return PASSOS[passo]


func terminou_de_olhar() -> void:
	if passo == "olhar":
		_ir("relogio")


## Toque num objeto. Devolve true se a história andou.
func tocar(id: String) -> bool:
	if ocupado or passo == "fim":
		return false
	if passo == "olhar":
		_ir("relogio")               # achou sozinho: não segura quem já entendeu
	if id == passo:
		_avancar(id)
		return true
	# computador antes do relógio, telefone antes da luminária…: vale como
	# curiosidade, mas não pula o que ensina a regra
	falas.emit([{"quem": "", "texto": _comentario(id)}])
	if id in ELETRICOS and _passou("beatriz"):
		efeito.emit("faisca_" + id)
	return false


func _avancar(id: String) -> void:
	match id:
		"relogio":
			efeito.emit("perto_relogio")
			falas.emit([_eu("Dezessete e trinta e três.")])
			_ir("computador")
		"computador":
			efeito.emit("perto_computador")
			efeito.emit("farois")
			falas.emit([_eu("Aqui diz dezessete e quarenta."), _eu("Um dos dois está errado. Sete minutos.")])
			_ir("beatriz")
		"beatriz":
			falas.emit([_eu("Moça? Com licença…"), _eu("Ela não levanta a cabeça."), _eu("Ela não me ouve.")])
			_ir("luminaria")
		"luminaria":
			efeito.emit("luz_falha")
			falas.emit([_bia("Hm?"), _eu("Ela viu a luz piscar. Fui eu que fiz isso.")])
			_ir("telefone")
		"telefone":
			efeito.emit("telefone")
			falas.emit([_bia("Pousada Vale do Cedro, boa tarde."), _bia("Alô?"), _bia("…De novo, não.")])
			minuto = 17 * 60 + 43
			_ir("porta")
		"porta":
			efeito.emit("sair")
			_ir("fim")


func _comentario(id: String) -> String:
	var travada := passo != "porta"
	match id:
		"porta":
			return "Trancada." if travada else ""
		"porta_sala", "porta_escritorio", "porta_salao":
			return "Não abre. Minha mão nem encosta."
		"beatriz":
			return "Ela continua digitando. Como se eu não existisse."
		"relogio":
			return "Sete minutos atrás. No mesmo ritmo que eu." if _passou("computador") else "Dezessete e trinta e três."
		"computador":
			return "Reservas da pousada. 19 de dezembro."
		"livro":
			return "Nomes. A mesma data em todas as páginas: 19 de dezembro."
		"chaves":
			return "Falta a chave do chalé seis."
		"caneca":
			return "\"Hoje vai ser um bom dia.\""
		"mapa":
			return "Um mapa da região. Colaram uma etiqueta perto do lago."
		"sineta":
			return "Minha mão atravessa. Nenhum som."
		"telefone", "luminaria":
			return "Um formigamento nos dedos." if not _passou("luminaria") else "O formigamento de novo."
	return "Minha mão atravessa. Não sinto nada."


func _passou(p: String) -> bool:
	return ORDEM.find(passo) > ORDEM.find(p)


func _ir(p: String) -> void:
	passo = p
	mudou_passo.emit(p)


func _eu(t: String) -> Dictionary:
	return {"quem": "", "texto": t}


func _bia(t: String) -> Dictionary:
	return {"quem": "Beatriz", "texto": t}
