extends Node3D
## Parte 1: monta a recepção, liga os objetos ao roteiro e encena os efeitos.
## Modelo que ainda não existe vira uma caixa do tamanho certo, para dar para jogar.

const PERTO := 1.75
const LONGE := 5.5
const CONE := 0.30                   # quão no centro da visão (rad) para dar foco
const BASE := 1.08                   # altura do balcão

## id: [modelo, posição, giro em graus, tamanho da caixa provisória, altura do ponto, nome, verbo]
const OBJETOS := {
	"relogio": ["objetos/relogio", Vector3(0.4, 1.9, -3), 0, Vector3(0.42, 1.25, 0.2), 0.3, "Relógio", "Olhar"],
	"computador": ["objetos/computador", Vector3(1.25, BASE, -1.12), 155, Vector3(0.42, 0.42, 0.42), 0.27, "Computador", "Olhar"],
	"telefone": ["objetos/telefone", Vector3(-0.85, BASE, -1.05), 180, Vector3(0.24, 0.14, 0.22), 0.1, "Telefone", "Tocar"],
	"luminaria": ["objetos/luminaria", Vector3(-0.35, BASE, -1.1), 0, Vector3(0.2, 0.42, 0.2), 0.3, "Luminária", "Tocar"],
	"livro": ["objetos/livro_hospedes", Vector3(0.35, BASE, -1.0), 0, Vector3(0.44, 0.05, 0.3), 0.05, "Livro de hóspedes", "Ler"],
	"caneca": ["objetos/caneca", Vector3(1.85, BASE, -1.1), 0, Vector3(0.09, 0.1, 0.09), 0.06, "Caneca", "Ler"],
	"flores": ["objetos/vaso_flores", Vector3(-1.2, BASE, -1.15), 0, Vector3(0.14, 0.35, 0.14), 0.25, "", ""],
	"sineta": ["objetos/sineta", Vector3(0.78, BASE, -0.92), 0, Vector3(0.09, 0.07, 0.09), 0.05, "Sineta", "Tocar"],
	"chaves": ["objetos/quadro_chaves", Vector3(1.75, 1.65, -3), 0, Vector3(0.8, 0.6, 0.05), 0.0, "Quadro de chaves", "Olhar"],
	"mapa": ["objetos/mapa_turistico", Vector3(4, 1.55, 0.2), -90, Vector3(0.9, 0.65, 0.03), 0.0, "Mapa da região", "Olhar"],
	"beatriz": ["personagens/beatriz", Vector3(1.3, 0, -2.0), 0, Vector3(0.45, 1.65, 0.35), 1.35, "Moça do balcão", "Falar"],
	"porta": ["arquitetura/porta_varanda", Vector3(-2.7, 0, 3), 0, Vector3(1.0, 2.15, 0.06), 1.05, "Porta da varanda", "Abrir"],
	"porta_escritorio": ["arquitetura/porta_simples", Vector3(-3.55, 0, -3), 0, Vector3(0.9, 2.1, 0.06), 1.05, "Porta do escritório", "Abrir"],
	"porta_salao": ["arquitetura/porta_simples", Vector3(4, 0, 1.55), -90, Vector3(0.9, 2.1, 0.06), 1.05, "Porta do salão", "Abrir"],
	"porta_sala": ["arquitetura/porta_dupla", Vector3(-4, 0, 0.4), 90, Vector3(1.4, 2.2, 0.06), 1.05, "Sala de estar", "Abrir"],
}
const CENARIO := [
	["arquitetura/balcao", Vector3(0.4, 0, -1.1), 0, Vector3(3.6, 1.08, 0.65)],
	["arquitetura/lustre", Vector3(0, 2.9, 0.6), 0, Vector3(0.8, 0.5, 0.8)],
	["arquitetura/banco", Vector3(3.65, 0, 0.2), -90, Vector3(1.4, 0.45, 0.5)],
]
## Onde fica o meio da porta, já que a origem dela é a dobradiça.
const MEIO_DA_PORTA := {"porta": Vector3(-2.2, 1.05, 2.95), "porta_escritorio": Vector3(-3.1, 1.05, -2.95),
	"porta_salao": Vector3(3.95, 1.05, 2.0), "porta_sala": Vector3(-3.95, 1.05, 0.4)}

var roteiro := RoteiroParte1.new()
var jogador := Jogador.new()
var ui := Interface.new()
var itens := {}                      # id -> {no, ponto}
var foco_id := ""

var _luz_mesa := OmniLight3D.new()
var _farol := SpotLight3D.new()
var _sons := {}
var _materiais := {}
var _tela_vp: SubViewport
var _tela_hora: Label
var _t := 0.0
var _seg := -1
var _parado := 0.0                   # segundos sem avançar na história
var _ajuda_n := -1
var _atraso_falas := 0.0
var _intencao_nova := true
var _comecou := false
var _luz_base := 0.7


func _ready() -> void:
	_ambiente()
	_casca()
	for c in CENARIO:
		_por(c[0], c[1], c[2], c[3])
	for id in OBJETOS:
		var o: Array = OBJETOS[id]
		var no := _por(o[0], o[1], o[2], o[3])
		var ponto: Vector3 = MEIO_DA_PORTA.get(id, o[1] + Vector3(0, o[4], 0))
		if id == "relogio":
			ponto.z += 0.2
		itens[id] = {"no": no, "ponto": ponto}
	_colisao(Vector3(0.4, 0.54, -1.1), Vector3(3.6, 1.08, 0.65))
	_colisao(Vector3(3.65, 0.4, 0.2), Vector3(0.5, 0.8, 1.4))
	for id in MEIO_DA_PORTA:
		var lado := Vector3(0.12, 2.2, 1.5) if id in ["porta_salao", "porta_sala"] else Vector3(1.1, 2.2, 0.12)
		_colisao(MEIO_DA_PORTA[id] * Vector3(1.02, 1, 1.03), lado)
	_tela_do_computador()
	_montar_sons()

	jogador.position = Vector3(0.2, 0, 1.7)
	jogador.rotation.y = -PI / 2
	add_child(jogador)
	ui.jogador = jogador
	add_child(ui)
	jogador.usar.connect(_usar_foco)
	jogador.tocou_na_tela.connect(_toque)
	ui.botao_usar.connect(_usar_foco)
	roteiro.falas.connect(_falas)
	roteiro.efeito.connect(_efeito)
	roteiro.mudou_passo.connect(func(_p):
		_parado = 0.0
		_ajuda_n = -1
		_intencao_nova = true
		ui.ajudar("")
		ui.seta = Vector2.INF)
	_acertar_relogios()

	for a in OS.get_cmdline_user_args():
		if a.begins_with("--captura="):
			var c: Node = load("res://testes/captura.gd").new()
			c.set("cena", self)
			c.set("pasta", a.trim_prefix("--captura="))
			add_child(c)
	_abertura()


func _abertura() -> void:
	# primeiro só o som; a sala aparece devagar
	ui.ajudar("Melhor com fones de ouvido")
	await get_tree().create_timer(3.0).timeout
	ui.ajudar("")
	await ui.escurecer(0.0, 3.0).finished
	jogador.livre = true
	_comecou = true


# ---------------------------------------------------------------- montagem

func _ambiente() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#46566a")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#8a8fa6")
	env.ambient_light_energy = 0.32
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var lustre := OmniLight3D.new()
	lustre.position = Vector3(0, 2.2, 0.6)
	lustre.light_color = Color("#ffc07a")
	lustre.light_energy = 0.75
	lustre.omni_range = 7.0
	lustre.shadow_enabled = true
	lustre.shadow_opacity = 0.8
	add_child(lustre)

	_luz_mesa.position = Vector3(-0.35, 1.55, -1.1)
	_luz_mesa.light_color = Color("#ffd08a")
	_luz_mesa.light_energy = _luz_base
	_luz_mesa.omni_range = 3.2
	add_child(_luz_mesa)

	# fim de tarde chuvoso entrando pela janela; também faz o papel dos faróis
	_farol.position = Vector3(1.4, 2.3, 5.0)
	_farol.rotation_degrees = Vector3(-18, 0, 0)
	_farol.light_color = Color("#9db8d8")
	_farol.light_energy = 1.6
	_farol.spot_range = 10.0
	_farol.spot_angle = 34.0
	add_child(_farol)


func _casca() -> void:
	if ResourceLoader.exists("res://modelos/arquitetura/recepcao_casca.glb"):
		_por("arquitetura/recepcao_casca", Vector3.ZERO, 0, Vector3.ONE)
	else:
		_caixa(self, Vector3(0, -0.05, 0), Vector3(8, 0.1, 6), "mat_piso")
		_caixa(self, Vector3(0, 2.95, 0), Vector3(8, 0.1, 6), "mat_teto")
		_caixa(self, Vector3(0, 1.45, -3.07), Vector3(8, 2.9, 0.14), "mat_parede")
		_caixa(self, Vector3(-4.07, 1.45, 0), Vector3(0.14, 2.9, 6), "mat_parede")
		_caixa(self, Vector3(4.07, 1.45, 0), Vector3(0.14, 2.9, 6), "mat_parede")
		_caixa(self, Vector3(-1.85, 1.45, 3.07), Vector3(4.3, 2.9, 0.14), "mat_parede")
		_caixa(self, Vector3(3.25, 1.45, 3.07), Vector3(1.5, 2.9, 0.14), "mat_parede")
		_caixa(self, Vector3(1.4, 0.45, 3.07), Vector3(2.2, 0.9, 0.14), "mat_parede")
		_caixa(self, Vector3(1.4, 2.5, 3.07), Vector3(2.2, 0.8, 0.14), "mat_parede")
	# paredes de colisão próprias, para o jogador nunca escapar da sala
	_colisao(Vector3(0, 1.45, -3.1), Vector3(8.6, 3, 0.2))
	_colisao(Vector3(0, 1.45, 3.1), Vector3(8.6, 3, 0.2))
	_colisao(Vector3(-4.1, 1.45, 0), Vector3(0.2, 3, 6.4))
	_colisao(Vector3(4.1, 1.45, 0), Vector3(0.2, 3, 6.4))


func _por(modelo: String, pos: Vector3, giro: float, tam: Vector3) -> Node3D:
	var caminho := "res://modelos/%s.glb" % modelo
	var no: Node3D
	if ResourceLoader.exists(caminho):
		no = load(caminho).instantiate()
		_vestir(no)
	else:
		no = Node3D.new()
		var y := 0.0 if modelo.ends_with("relogio") or modelo.ends_with("chaves") or modelo.ends_with("turistico") else tam.y / 2
		if modelo.ends_with("lustre"):
			y = -tam.y / 2
		_caixa(no, Vector3(tam.x / 2 if "porta" in modelo and not "dupla" in modelo else 0.0, y, 0), tam, "mat_madeira_escura")
	no.position = pos
	no.rotation_degrees.y = giro
	add_child(no)
	return no


func _caixa(pai: Node, pos: Vector3, tam: Vector3, mat: String) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tam
	m.mesh = b
	m.position = pos
	m.material_override = _material(mat, null)
	pai.add_child(m)


func _colisao(pos: Vector3, tam: Vector3) -> void:
	var c := StaticBody3D.new()
	var f := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = tam
	f.shape = b
	c.add_child(f)
	c.position = pos
	add_child(c)


## Troca os materiais do GLB pelos do jogo (mesmos nomes do guia de modelagem).
func _vestir(no: Node) -> void:
	for m: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var orig := m.mesh.surface_get_material(i)
			if orig:
				m.set_surface_override_material(i, _material(orig.resource_name, orig))


const COR_PADRAO := {"mat_piso": "#5a3a24", "mat_teto": "#4a3422", "mat_parede": "#c9b592", "mat_madeira_escura": "#3f2718"}
## Metros cobertos por uma repetição da textura.
const METROS := {}

func _material(nome: String, orig: Material) -> Material:
	if _materiais.has(nome):
		return _materiais[nome]
	var m: StandardMaterial3D = orig.duplicate() if orig is StandardMaterial3D else StandardMaterial3D.new()
	if orig == null:
		m.albedo_color = Color(COR_PADRAO.get(nome, "#888888"))
	var pasta := "res://texturas/%s/" % nome
	if ResourceLoader.exists(pasta + "cor.jpg"):
		m.albedo_texture = load(pasta + "cor.jpg")
		m.albedo_color = Color.WHITE
		m.normal_enabled = ResourceLoader.exists(pasta + "normal.jpg")
		if m.normal_enabled:
			m.normal_texture = load(pasta + "normal.jpg")
		if ResourceLoader.exists(pasta + "rugosidade.jpg"):
			m.roughness_texture = load(pasta + "rugosidade.jpg")
		var e := 1.0 / float(METROS.get(nome, 1.0))
		m.uv1_scale = Vector3(e, e, e)
	_materiais[nome] = m
	return m


func _tela_do_computador() -> void:
	_tela_vp = SubViewport.new()
	_tela_vp.size = Vector2i(320, 240)
	_tela_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(_tela_vp)
	var f := ColorRect.new()
	f.color = Color("#0d2a3d")
	f.size = Vector2(320, 240)
	_tela_vp.add_child(f)
	_tela_hora = _texto_tela("", 84, 74)
	_texto_tela("POUSADA VALE DO CEDRO", 20, 14)
	_texto_tela("sexta, 19/12/2025", 22, 178)
	var tela: MeshInstance3D = itens["computador"]["no"].find_child("tela", true, false)
	if tela:
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_texture = _tela_vp.get_texture()
		tela.material_override = m


func _texto_tela(t: String, tam: int, y: float) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", Color("#bfe6f2"))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.position = Vector2(0, y)
	l.size = Vector2(320, 30)
	_tela_vp.add_child(l)
	return l


# ---------------------------------------------------------------- som

func _montar_sons() -> void:
	var rel: Vector3 = itens["relogio"]["ponto"]
	var tel: Vector3 = itens["telefone"]["ponto"]
	var mesa: Vector3 = itens["luminaria"]["ponto"]
	var porta: Vector3 = itens["porta"]["ponto"]
	_som("relogio_tique", rel, 4)
	_som("relogio_taque", rel, 4)
	_som("chuva_interior", Vector3.INF, 0, true)
	_som("ambiente_sala", Vector3.INF, 0, true)
	_som("corrente_zumbido", mesa, -12, true)
	_som("luminaria_falha", mesa, 0)
	_som("telefone_toque", tel, 2)
	_som("telefone_atende", tel, 0)
	_som("telefone_desliga", tel, 0)
	_som("telefone_chiado", tel, 0, true, false)
	_som("vidro_quebra", Vector3(-2.6, 1, 5), 4)
	_som("carro_chega", Vector3(2, 1, 7), 4)
	_som("porta_destranca", porta, 2)
	_som("porta_abre", porta, 2)
	_som("examinar", Vector3.INF, 0)
	_som("ideia", Vector3.INF, 0)
	for i in 4:
		_som("passos_madeira_%d" % (i + 1), Vector3.INF, 0)


func _som(nome: String, onde: Vector3, db: float, laco := false, ja := true) -> void:
	var caminho := "res://sons/%s.ogg" % nome
	if not ResourceLoader.exists(caminho):
		return
	var st: AudioStreamOggVorbis = load(caminho)
	st.loop = laco
	var p: Node
	if onde == Vector3.INF:
		p = AudioStreamPlayer.new()
	else:
		p = AudioStreamPlayer3D.new()
		p.position = onde
		p.unit_size = 3.0
	p.stream = st
	p.volume_db = db
	add_child(p)
	_sons[nome] = p
	if laco and ja:
		p.play()


func _toca(nome: String) -> void:
	if _sons.has(nome):
		_sons[nome].play()


# ---------------------------------------------------------------- a cada quadro

var _andou_som := 0.0

func _process(delta: float) -> void:
	_t += delta
	_relogio_vivo()
	itens["beatriz"]["ponto"] = itens["beatriz"]["no"].position + Vector3(0, OBJETOS["beatriz"][4], 0)
	if jogador.andou - _andou_som > 0.85:
		_andou_som = jogador.andou
		_toca("passos_madeira_%d" % (randi() % 4 + 1))
	if not _comecou or roteiro.passo == "fim":
		ui.foco = {}
		ui.pontos = []
		return
	_achar_foco()
	if _intencao_nova and not ui.falando() and _atraso_falas <= 0.0:
		_intencao_nova = false
		ui.intencao(roteiro.dados()["intencao"])
	if roteiro.passo == "olhar" and (foco_id == "relogio" or jogador.giro_total > 5.0):
		roteiro.terminou_de_olhar()
	if jogador.livre and not ui.falando():
		_parado += delta
	_ajudar()


func _relogio_vivo() -> void:
	var no: Node3D = itens["relogio"]["no"]
	var p: Node3D = no.find_child("pendulo", true, false)
	if p:
		p.rotation.z = sin(_t * PI) * 0.1
	if int(_t) != _seg:
		_seg = int(_t)
		_toca("relogio_tique" if _seg % 2 == 0 else "relogio_taque")


func _acertar_relogios() -> void:
	var no: Node3D = itens["relogio"]["no"]
	var m := roteiro.minuto - 7
	var pm: Node3D = no.find_child("ponteiro_minuto", true, false)
	var ph: Node3D = no.find_child("ponteiro_hora", true, false)
	if pm and ph:
		pm.rotation.z = -TAU * (m % 60) / 60.0
		ph.rotation.z = -TAU * (m % 720) / 720.0
	_tela_hora.text = "%02d:%02d" % [roteiro.minuto / 60, roteiro.minuto % 60]
	_tela_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _achar_foco() -> void:
	var cam := jogador.camera
	var frente := -cam.global_basis.z
	var melhor := CONE
	foco_id = ""
	ui.pontos = []
	for id in itens:
		if OBJETOS[id][5] == "":
			continue
		var p: Vector3 = itens[id]["ponto"]
		var d := p - cam.global_position
		if d.length() > LONGE or cam.is_position_behind(p):
			continue
		var ang := frente.angle_to(d.normalized())
		# o objetivo atual ganha preferência leve quando há coisas juntas
		if id == roteiro.dados()["alvo"]:
			ang *= 0.7
		if ang < melhor:
			melhor = ang
			foco_id = id
		if d.length() < 3.0:
			ui.pontos.append({"tela": cam.unproject_position(p), "eletrico": _eletrico(id), "id": id})
	ui.foco = {}
	if foco_id != "":
		ui.pontos = ui.pontos.filter(func(x): return x["id"] != foco_id)
		ui.foco = {"tela": cam.unproject_position(itens[foco_id]["ponto"]), "nome": _nome(foco_id),
			"verbo": OBJETOS[foco_id][6], "perto": _perto(foco_id), "eletrico": _eletrico(foco_id)}


func _nome(id: String) -> String:
	return "Beatriz" if id == "beatriz" and roteiro.passo in ["telefone", "porta"] else OBJETOS[id][5]


## Só depois que a luz pisca o jogo marca em azul o que tem corrente.
func _eletrico(id: String) -> bool:
	return id in RoteiroParte1.ELETRICOS and roteiro.passo in ["telefone", "porta"]


func _perto(id: String) -> bool:
	var p: Vector3 = itens[id]["ponto"]
	return Vector2(p.x - jogador.position.x, p.z - jogador.position.z).length() < PERTO


# ---------------------------------------------------------------- ajuda

func _ajudar() -> void:
	var d := roteiro.dados()
	var ajudas: Array = d["ajudas"]
	var n := -1
	if roteiro.passo == "olhar":
		n = 0 if _parado > 1.5 else -1
		n = 1 if _parado > 14.0 else n
	elif roteiro.passo == "relogio":
		# aqui se aprende a andar e a tocar: ensina na hora, sem esperar travar
		if _perto("relogio"):
			n = 1
		elif jogador.andou < 0.8:
			n = 0
		elif _parado > 20.0:
			n = 2
	else:
		for i in ajudas.size():
			if _parado > 18.0 * (i + 1):
				n = i
	var t := ""
	if n >= 0:
		t = ajudas[n]
		t = t.replace("{olhar}", "Mova o mouse para olhar em volta" if jogador.no_pc else "Arraste o polegar direito para olhar em volta")
		t = t.replace("{andar}", "Ande com W A S D" if jogador.no_pc else "Polegar esquerdo no círculo: empurre para andar")
		t = t.replace("{tocar}", "Aperte E para olhar" if jogador.no_pc else "Toque no relógio")
	if n != _ajuda_n:
		_ajuda_n = n
		ui.ajudar(t)
		ui.ensina_andar = n == 0 and roteiro.passo == "relogio" and not jogador.no_pc
	_apontar(d["alvo"] if _parado > 18.0 * ajudas.size() + 6.0 else "")


func _apontar(id: String) -> void:
	if id == "":
		ui.seta = Vector2.INF
		return
	var cam := jogador.camera
	var p: Vector3 = itens[id]["ponto"]
	var s := cam.unproject_position(p)
	var area := Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).grow(-40)
	if cam.is_position_behind(p) or not area.has_point(s):
		var l := cam.to_local(p)
		ui.seta_fora = true
		ui.seta = area.get_center() + Vector2(l.x, -l.y * 0.3).normalized() * 400.0
	else:
		ui.seta_fora = false
		ui.seta = s


# ---------------------------------------------------------------- tocar nas coisas

func _toque(pos: Vector2) -> void:
	if not _comecou or not jogador.livre:
		return
	var melhor := 105.0
	var id := ""
	var cam := jogador.camera
	for k in itens:
		var p: Vector3 = itens[k]["ponto"]
		if OBJETOS[k][5] == "" or cam.is_position_behind(p) or p.distance_to(cam.global_position) > LONGE:
			continue
		var d := cam.unproject_position(p).distance_to(pos)
		if d < melhor:
			melhor = d
			id = k
	if id != "":
		_usar(id)


func _usar_foco() -> void:
	if foco_id != "":
		_usar(foco_id)


func _usar(id: String) -> void:
	if not _comecou or not jogador.livre or roteiro.ocupado:
		return
	if not _perto(id):
		ui.falar([{"quem": "", "texto": "Preciso chegar mais perto."}])
		return
	if id == "computador" and jogador.position.z > -1.1:
		ui.falar([{"quem": "", "texto": "Daqui só vejo as costas. A tela fica do outro lado do balcão."}])
		return
	_toca("examinar")
	roteiro.tocar(id)


func _falas(linhas: Array) -> void:
	linhas = linhas.filter(func(l): return l["texto"] != "")
	if _atraso_falas > 0.0:
		await get_tree().create_timer(_atraso_falas).timeout
		_atraso_falas = 0.0
	if not linhas.is_empty():
		ui.falar(linhas)


# ---------------------------------------------------------------- encenação

func _efeito(nome: String) -> void:
	match nome:
		"perto_relogio":
			jogador.olhar_de_perto(itens["relogio"]["ponto"], 34.0, 2.4)
		"perto_computador":
			jogador.olhar_de_perto(itens["computador"]["ponto"], 34.0, 3.6)
		"farois":
			_farois()
		"luz_falha":
			_atraso_falas = 1.9
			_toca("luminaria_falha")
			_piscar(6)
			_olhar_beatriz(itens["luminaria"]["ponto"], 0.5, 3.5)
			get_tree().create_timer(4.2).timeout.connect(_toca.bind("ideia"))
		"telefone":
			_cena_do_telefone()
		"sair":
			_sair()
		_:
			if nome == "faisca_luminaria":
				_toca("luminaria_falha")
				_piscar(6)


## Momentos em que a lâmpada fica acesa em luminaria_falha.ogg (começo, fim).
const FALHA := [[0.0, 0.07], [0.13, 0.17], [0.31, 0.58], [0.63, 0.66], [0.70, 0.74], [0.97, 1.42]]

func _piscar(vezes: int) -> void:
	var tw := create_tween()
	var t := 0.0
	for f: Array in FALHA.slice(0, vezes):
		if f[0] > t:
			tw.tween_interval(f[0] - t)
		tw.tween_callback(func(): _luz_mesa.light_energy = _luz_base * 1.3)
		tw.tween_interval(f[1] - f[0])
		tw.tween_callback(func(): _luz_mesa.light_energy = 0.03)
		t = f[1]
	tw.tween_interval(0.3)
	tw.tween_property(_luz_mesa, "light_energy", _luz_base, 0.4)


func _farois() -> void:
	_toca("carro_chega")
	var cor := _farol.light_color
	var en := _farol.light_energy
	var tw := create_tween()
	tw.tween_interval(3.0)
	tw.tween_callback(func(): _farol.light_color = Color("#fff0cf"))
	tw.tween_property(_farol, "light_energy", 6.0, 1.4)
	tw.parallel().tween_property(_farol, "rotation_degrees:y", 24.0, 1.4)
	tw.tween_property(_farol, "rotation_degrees:y", -20.0, 3.2)      # para aos 7,6 s
	tw.tween_interval(2.6)
	tw.tween_property(_farol, "light_energy", 0.0, 0.15)             # desliga aos 10,2 s
	tw.tween_callback(func():
		_farol.light_color = cor
		_farol.rotation_degrees.y = 0.0)
	tw.tween_property(_farol, "light_energy", en, 1.5)


## Vira a cabeça de Beatriz para um ponto e depois volta para a tela.
func _olhar_beatriz(p: Vector3, seg: float, segura: float) -> void:
	var cab: Node3D = itens["beatriz"]["no"].find_child("cabeca", true, false)
	if cab == null:
		return
	var d := p - cab.global_position
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(cab, "rotation", Vector3(0.1, clampf(atan2(d.x, d.z), -1.3, 1.3), 0), seg)
	tw.tween_interval(segura)
	tw.tween_property(cab, "rotation", Vector3(0.28, 0, 0), 0.8)


func _cena_do_telefone() -> void:
	roteiro.ocupado = true
	_atraso_falas = 4.2
	var bia: Node3D = itens["beatriz"]["no"]
	var fone: Node3D = itens["telefone"]["no"].find_child("monofone", true, false)
	var volta := bia.position
	_toca("telefone_toque")
	_olhar_beatriz(itens["telefone"]["ponto"], 0.4, 11.0)
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_interval(1.4)
	tw.tween_callback(func(): _toca("telefone_toque"))
	tw.tween_property(bia, "position", Vector3(-0.7, 0, -1.85), 1.8)
	tw.tween_callback(func():
		if _sons.has("telefone_toque"):
			_sons["telefone_toque"].stop()
		_toca("telefone_atende")
		if fone:
			fone.visible = false
		_toca("telefone_chiado"))
	tw.tween_interval(8.5)
	tw.tween_callback(func():
		if _sons.has("telefone_chiado"):
			_sons["telefone_chiado"].stop()
		_toca("telefone_desliga")
		if fone:
			fone.visible = true)
	tw.tween_interval(0.7)
	tw.tween_callback(func():
		_toca("vidro_quebra")
		_olhar_beatriz(itens["porta"]["ponto"], 0.2, 5.0)
		_acertar_relogios())
	tw.tween_interval(1.6)
	tw.tween_callback(func():
		_toca("porta_destranca")
		roteiro.ocupado = false)
	tw.tween_property(bia, "position", volta, 2.4)


func _sair() -> void:
	jogador.livre = false
	jogador.soltar_dedos()
	_toca("porta_abre")
	create_tween().tween_property(itens["porta"]["no"], "rotation_degrees:y", 80.0, 1.6).set_trans(Tween.TRANS_SINE)
	await ui.escurecer(1.0, 2.0).finished
	ui.tela_final("Fim da Parte 1", "Lá fora, alguém deixou cair uma caixa de taças. São dezessete e quarenta e três.\n\nContinua na varanda.",
		func(): get_tree().reload_current_scene())
