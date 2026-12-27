extends Node
## Tudo que o jogador sabe e abriu. Autoload "Estado". Não conhece tela nem 3D.
## `marcas` guarda qualquer coisa conquistada (pista, contato, conversa, atalho,
## habilidade) pelo id; é também a memória que sobrevive ao recomeço da noite.

signal pista_nova(id: String)
signal contato_novo(id: String)
signal mensagem_nova(contato: String)
signal lugar_novo(id: String)
signal pediu_efeito(nome: String)            # uma mensagem mexe no mundo (ex.: luz_falha)
signal minuto_mudou(minuto: int)             # minutos desde a meia-noite
signal recomecou                             # 23h59: a noite volta às 17h40

const ARQUIVO := "user://jogo.json"
const INICIO := 17 * 60 + 40
const FIM := 23 * 60 + 59
const DURACAO_REAL := 28.0 * 60.0            # a noite inteira, em segundos reais

var dados := {}
var marcas := {}                             # id -> ordem em que veio
var historico := {}                          # contato -> [{de: "eu"|"outro"|"data", texto}]
var nao_lidas := {}                          # contato -> int
var lugares := {}
var minuto := float(INICIO)
var correndo := false                        # o tempo só corre com o jogador no controle
var noites := 0
var ponto := ""                              # última tomada usada
var salvar_ligado := true


func _ready() -> void:
	dados = JSON.parse_string(FileAccess.get_file_as_string("res://dados/mundo.json"))


func tem(id: String) -> bool:
	return marcas.has(id)


func tem_todas(ids: Array) -> bool:
	return ids.all(func(i): return marcas.has(i))


## Dá qualquer coisa. Devolve false se já tinha.
func dar(id: String) -> bool:
	if marcas.has(id):
		return false
	marcas[id] = marcas.size()
	if dados["pistas"].has(id):
		pista_nova.emit(id)
	elif dados["contatos"].has(id):
		contato_novo.emit(id)
	_receber()
	return true


func pistas() -> Array:
	var l: Array = dados["pistas"].keys().filter(tem)
	l.sort_custom(func(a, b): return marcas[a] < marcas[b])
	return l


## Liga duas pistas. {ok, id, nova}
func ligar(a: String, b: String) -> Dictionary:
	for l in dados["ligacoes"]:
		if (l["a"] == a and l["b"] == b) or (l["a"] == b and l["b"] == a):
			if tem(a) and tem(b):
				return {"ok": true, "id": l["da"], "nova": dar(l["da"])}
	return {"ok": false, "id": "", "nova": false}


# ---------------------------------------------------------------- mensagens

func contatos() -> Array:
	return dados["contatos"].keys().filter(func(c): return tem(c) or historico.has(c))


## Assuntos que dá para mandar agora: conhecidos e ainda não enviados.
func assuntos(contato: String) -> Array:
	return dados["conversas"].get(contato, []).filter(func(m):
		return not tem(m["id"]) and tem_todas(m.get("requer", [])))


## Envia e já devolve as respostas; quem mostra (o celular) dá o ritmo de digitação.
func enviar(contato: String, id: String) -> Array:
	for m in assuntos(contato):
		if m["id"] == id:
			dar(id)
			_anotar(contato, "eu", m["eu"])
			for r in m["respostas"]:
				_anotar(contato, "outro", r)
			for d in m.get("da", []):
				dar(d)
			if m.has("efeito"):
				pediu_efeito.emit(m["efeito"])
			return m["respostas"]
	return []


func ler(contato: String) -> void:
	nao_lidas.erase(contato)


func _anotar(contato: String, de: String, texto: String) -> void:
	if not historico.has(contato):
		historico[contato] = []
	historico[contato].append({"de": de, "texto": texto})


func _receber() -> void:
	for m in dados["recebidas"]:
		if not tem(m["id"]) and tem_todas(m["quando"]):
			marcas[m["id"]] = marcas.size()
			for t in m["textos"]:
				_anotar(m["contato"], "outro", t)
			nao_lidas[m["contato"]] = int(nao_lidas.get(m["contato"], 0)) + m["textos"].size()
			mensagem_nova.emit(m["contato"])


# ---------------------------------------------------------------- mundo e tempo

func visitar(id: String) -> void:
	if not lugares.has(id):
		lugares[id] = true
		lugar_novo.emit(id)


func hora() -> int:
	return int(minuto)


func hora_texto(atraso := 0) -> String:
	return "%02d:%02d" % [(hora() - atraso) / 60, (hora() - atraso) % 60]


func _process(delta: float) -> void:
	if correndo:
		avancar(delta)


## Passa `seg` segundos reais. No fim da noite, para e avisa; quem encena o
## recomeço chama recomecar_noite().
func avancar(seg: float) -> void:
	var antes := hora()
	minuto = minf(minuto + seg * (FIM - INICIO) / DURACAO_REAL, FIM)
	for m in range(antes + 1, hora() + 1):
		minuto_mudou.emit(m)
	if minuto >= FIM:
		correndo = false
		recomecou.emit()


## As pessoas esquecem: o que veio de conversa some. O que você sabe fica.
func recomecar_noite() -> void:
	for c in dados["conversas"]:
		for m in dados["conversas"][c]:
			marcas.erase(m["id"])
			for d in m.get("da", []):
				if not dados["pistas"].has(d) and not dados["contatos"].has(d):
					marcas.erase(d)
		if historico.has(c):
			_anotar(c, "data", "19 de dezembro, 17h40")
	minuto = INICIO
	noites += 1
	salvar("carro")


# ---------------------------------------------------------------- salvar

func salvar(tomada: String) -> void:
	ponto = tomada
	if not salvar_ligado:
		return
	var f := FileAccess.open(ARQUIVO, FileAccess.WRITE)
	if f == null:
		push_error("Não consegui salvar: %d" % FileAccess.get_open_error())
		return
	f.store_string(JSON.stringify({"marcas": marcas, "historico": historico, "nao_lidas": nao_lidas,
		"lugares": lugares, "minuto": minuto, "noites": noites, "ponto": ponto}))


func carregar() -> bool:
	if not FileAccess.file_exists(ARQUIVO):
		return false
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(ARQUIVO))
	if not d is Dictionary or not d.has("marcas"):
		return false
	marcas = d["marcas"]
	historico = d["historico"]
	nao_lidas = d["nao_lidas"]
	lugares = d["lugares"]
	minuto = float(d["minuto"])
	noites = int(d["noites"])
	ponto = d["ponto"]
	return true


func recomecar_do_zero() -> void:
	marcas = {}
	historico = {}
	nao_lidas = {}
	lugares = {}
	minuto = INICIO
	noites = 0
	ponto = ""
	if salvar_ligado and FileAccess.file_exists(ARQUIVO):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(ARQUIVO))
