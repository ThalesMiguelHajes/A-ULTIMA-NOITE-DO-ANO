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
signal laco_mudou(quem: String, quanto: int) # o que você fez aproximou ou afastou alguém
signal recomecou                             # 23h59: a noite volta às 17h40

const ARQUIVO := "user://jogo.json"
const SESSAO := "user://sessao.json"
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
var lugar_salvo := []                        # [x, y, z, giro] de quando parou; vazio = no carro
var mudou := false                           # algo novo desde a última gravação
var nome := ""                               # como a pessoa se chamou, no celular
var fatos := {}                              # o que aconteceu nesta noite; some no recomeço
var lacos := {}                              # quanto cada um gosta de você, nesta noite
var ritmo := 0                               # do texto: índice em Interface.RITMOS; vale para todos os jogos salvos
var feitos := {}                             # caminhos já vividos em qualquer noite, para o diagrama do fim
var queda := ""                              # como terminou a última vez, se o jogo fechou sozinho


var parou_em := ""                           # em que ponto do começo o jogo fechou sozinho da última vez
var leve := false                            # celular que não aguentou: menos chuva, 30 quadros por segundo

const PASSO := "user://comeco.txt"

## Anota em que ponto do começo o jogo está, direto no disco. "" = passou do começo, ou saiu por bem.
func passo(onde: String) -> void:
	if salvar_ligado and OS.has_feature("mobile"):
		var f := FileAccess.open(PASSO, FileAccess.WRITE)
		if f:
			f.store_string(onde)
			f.close()


func _ready() -> void:
	dados = JSON.parse_string(FileAccess.get_file_as_string("res://dados/mundo.json"))
	_ler_sessao()
	_ler_opcoes()
	if FileAccess.file_exists(PASSO):
		parou_em = FileAccess.get_file_as_string(PASSO)
	if leve:
		Engine.max_fps = 30


func tem(id: String) -> bool:
	return marcas.has(id)


func tem_todas(ids: Array) -> bool:
	return ids.all(func(i): return marcas.has(i))


# ---------------------------------------------------------------- escolhas

## Um fato desta noite. Fica também na lista de caminhos já vividos.
func fato(id: String) -> void:
	fatos[id] = true
	feitos[id] = true
	mudou = true


func laco(quem: String, quanto: int) -> void:
	lacos[quem] = int(lacos.get(quem, 0)) + quanto
	mudou = true
	laco_mudou.emit(quem, quanto)


## "a !b kim>=2 noite=0": tudo tem de valer. Nome solto vale para fato, pista ou marca.
func vale(condicao: String) -> bool:
	for c in condicao.split(" ", false):
		var sim := true
		if ">=" in c:
			sim = _numero(c.get_slice(">=", 0)) >= int(c.get_slice(">=", 1))
		elif "<" in c:
			sim = _numero(c.get_slice("<", 0)) < int(c.get_slice("<", 1))
		elif "=" in c:
			sim = _numero(c.get_slice("=", 0)) == int(c.get_slice("=", 1))
		elif c.begins_with("!"):
			sim = not (fatos.has(c.substr(1)) or marcas.has(c.substr(1)))
		else:
			sim = fatos.has(c) or marcas.has(c)
		if not sim:
			return false
	return true


func _numero(n: String) -> int:
	return noites if n == "noite" else (hora() if n == "hora" else int(lacos.get(n, 0)))


## Mensagem que chega por causa do que está acontecendo, sem esperar resposta.
func receber(contato: String, textos: Array) -> void:
	dar(contato)
	for t: String in textos:
		_anotar(contato, "outro", t.replace("{nome}", nome))
	nao_lidas[contato] = int(nao_lidas.get(contato, 0)) + textos.size()
	mudou = true
	mensagem_nova.emit(contato)


## Dá qualquer coisa. Devolve false se já tinha.
func dar(id: String) -> bool:
	if marcas.has(id):
		return false
	marcas[id] = marcas.size()
	mudou = true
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
	fatos = {}
	lacos = {}
	dar("noite-2")                               # daqui em diante ninguém lembra de você
	lugar_salvo = []
	salvar("carro")


# ---------------------------------------------------------------- salvar

func salvar(tomada: String) -> void:
	ponto = tomada
	if not salvar_ligado:
		return
	mudou = false
	_gravar(ARQUIVO, JSON.stringify({"marcas": marcas, "historico": historico, "nao_lidas": nao_lidas,
		"lugares": lugares, "minuto": minuto, "noites": noites, "ponto": ponto, "lugar_salvo": lugar_salvo,
		"nome": nome, "fatos": fatos, "lacos": lacos, "feitos": feitos}))


## Escreve ao lado e só depois troca: se o jogo fechar no meio, o arquivo bom continua lá.
func _gravar(arquivo: String, texto: String) -> void:
	var f := FileAccess.open(arquivo + ".novo", FileAccess.WRITE)
	if f == null:
		push_error("Não consegui salvar: %d" % FileAccess.get_open_error())
		return
	f.store_string(texto)
	f.close()
	DirAccess.rename_absolute(arquivo + ".novo", arquivo)


## O jogo guarda sozinho onde você está. `pos` e `giro` do jogador.
func guardar(pos: Vector3, giro: float) -> void:
	lugar_salvo = [pos.x, pos.y, pos.z, giro]
	salvar(ponto)


## Anota como o jogo vai, para saber o que houve se ele fechar sozinho.
func anotar_sessao(aberto: bool, onde := "") -> void:
	if salvar_ligado:
		_gravar(SESSAO, JSON.stringify({"aberto": aberto, "onde": "%s, %s, noite %d, %d quadros por segundo, %d MB" % [onde, hora_texto(), noites + 1,
			Engine.get_frames_per_second(), (OS.get_static_memory_usage() + RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) / 1048576]}))


func _ler_sessao() -> void:
	if FileAccess.file_exists(SESSAO):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(SESSAO))
		if d is Dictionary and d.get("aberto", false):
			queda = str(d.get("onde", ""))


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
	lugar_salvo = d.get("lugar_salvo", [])
	nome = d.get("nome", "")
	fatos = d.get("fatos", {})
	lacos = d.get("lacos", {})
	feitos = d.get("feitos", {})
	return true


const OPCOES := "user://opcoes.cfg"

func guardar_opcoes() -> void:
	if salvar_ligado:
		var c := ConfigFile.new()
		c.set_value("texto", "ritmo", ritmo)
		c.set_value("video", "leve", leve)
		c.save(OPCOES)


func _ler_opcoes() -> void:
	var c := ConfigFile.new()
	if c.load(OPCOES) == OK:
		ritmo = clampi(int(c.get_value("texto", "ritmo", 0)), 0, 2)
		leve = bool(c.get_value("video", "leve", false))


func recomecar_do_zero() -> void:
	marcas = {}
	historico = {}
	nao_lidas = {}
	lugares = {}
	minuto = INICIO
	noites = 0
	ponto = ""
	lugar_salvo = []
	nome = ""
	fatos = {}
	lacos = {}
	feitos = {}
	if salvar_ligado and FileAccess.file_exists(ARQUIVO):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(ARQUIVO))
