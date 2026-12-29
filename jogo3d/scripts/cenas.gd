class_name Cenas
extends CanvasLayer
## Conversas com escolha, ações rápidas e o que elas mudam. O texto vem de Roteiro.
## Durante uma cena o relógio espera e a câmera acompanha quem fala.

signal acabou(id: String)
signal falou(quem: String, texto: String, perto: bool)      # para os testes

const AMBAR := Color("#e8b75c")
const FRIO := Color("#9fd4cf")
const CLARO := Color("#efe8da")
const ROXO := Color("#c9a4d8")
const TECLAS := {"toque": KEY_E, "segura": KEY_E, "repete": KEY_E, "desliza-cima": KEY_W, "desliza-baixo": KEY_S, "desliza-esq": KEY_A, "desliza-dir": KEY_D}
const RUMO := {"desliza-cima": Vector2.UP, "desliza-baixo": Vector2.DOWN, "desliza-esq": Vector2.LEFT, "desliza-dir": Vector2.RIGHT}

var mundo: Mundo
var roteiro := Roteiro.ler("res://dados/noite1.txt")
var ativa := ""                      # id da cena que está rodando
var corpos := {}                     # quem fala, quando não é a Pessoa do mundo (dentro do carro)
var olha_livre := false              # no carro a cabeça é do jogador
var acoes: Object                    # quem sabe fazer os "@ nome": Noite1
var mais_acoes: Array = []           # e quem mais sabe: cada trecho do mapa cuida das suas

var _tela := Control.new()
var _vez := 0                        # muda quando a cena é cancelada
var _opcoes: Array = []              # [{texto, ret, i}] na tela
var _escolhida := -1
var _seg := 0.0
var _seg_total := 0.0
var _acao := {}                      # a ação rápida na tela
var _dedo := -99
var _dedo_ini := Vector2.ZERO
var _segurando := false
var _pula := false
var _alvo: Variant = null            # Pessoa ou Vector3 para onde a câmera vai
var _presos := {}                    # Pessoa -> caminho que ela ia fazer
var _lembra := {}                    # aviso "Fulano vai lembrar disso"
var _t := 0.0
var _esperando := false              # alguém ainda está falando: a cena começa quando terminar
var _ultimo := ""                    # quem falou por último
var _idade := 0.0                    # há quanto tempo a frase está na tela
var _toques := {}                    # dedo -> [quando, onde]


func _ready() -> void:
	layer = 6
	for e in roteiro.erros:
		push_error("noite1.txt: " + e)
	_tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tela.draw.connect(_desenhar)
	add_child(_tela)
	Estado.laco_mudou.connect(func(quem: String, n: int): _lembra = {"quem": quem, "n": n, "t": 3.2})


## Junta outro arquivo de cenas ao roteiro.
func juntar(caminho: String) -> void:
	var r := Roteiro.ler(caminho)
	for e in r.erros:
		push_error("%s: %s" % [caminho.get_file(), e])
	for id: String in r.ordem:
		if roteiro.cenas.has(id):
			push_error("%s: cena repetida: %s" % [caminho.get_file(), id])
		roteiro.ordem.append(id)
	roteiro.cenas.merge(r.cenas)
	roteiro.erros.append_array(r.erros)


# ---------------------------------------------------------------- rodar

## A conversa que esta pessoa tem para agora, ou "".
func conversa_de(quem: String) -> String:
	for id: String in roteiro.ordem:
		var c: Dictionary = roteiro.cenas[id]
		if c["quem"] == quem and Estado.hora() >= c["de"] and Estado.hora() < c["ate"] and (c["sempre"] or not Estado.fatos.has("cena:" + id)) and Estado.vale(c["se"]):
			return id
	return ""


func rodar(id: String) -> void:
	if ocupada() or not roteiro.cenas.has(id):
		return
	if mundo.inventario:
		mundo.inventario.fechar()
	_vez += 1
	var vez := _vez
	if mundo.ui.falando() and not olha_livre:     # ninguém corta ninguém
		_esperando = true
		await mundo.ui.calar(id.begins_with("final"))
		if vez != _vez:
			return
		_esperando = false
	ativa = id
	_ultimo = ""
	_ver_quem_esta_perto()
	Estado.fato("cena:" + id)
	var corria := Estado.correndo
	if not olha_livre:
		Estado.correndo = false
		mundo.jogador.livre = false
		mundo.jogador.soltar_dedos()
	if mundo.celular and mundo.celular.aberto():
		mundo.celular.fechar()
		mundo.jogador.livre = olha_livre
	mundo.ui.em_cena(true)
	var r: String = await _passos(roteiro.cenas[id]["passos"], vez)
	while r.begins_with(">"):
		Estado.fato("cena:" + r.substr(1))
		r = await _passos(roteiro.cenas[r.substr(1)]["passos"], vez)
	if vez != _vez:
		return
	_limpar()
	if corria:
		Estado.correndo = true
	if not olha_livre:
		mundo.jogador.livre = mundo.jogando
	acabou.emit(id)


## Há uma cena no ar, ou uma prestes a começar?
func ocupada() -> bool:
	return ativa != "" or _esperando


## "perto-agnes" e companhia, para o roteiro.
func _ver_quem_esta_perto() -> void:
	var j := mundo.jogador.position
	for id: String in mundo.pessoas:
		var p: Pessoa = mundo.pessoas[id]
		Estado.fatos.erase("perto-" + id)
		if p.visible and p.position.distance_to(j) < 9.0 and Comodos.de(p.position) == Comodos.de(j):
			Estado.fatos["perto-" + id] = true


func cancelar() -> void:
	_vez += 1
	_esperando = false
	if ativa != "":
		_limpar()


func _limpar() -> void:
	ativa = ""
	visor = false
	_opcoes = []
	_acao = {}
	_alvo = null
	_parada = false
	for p: Pessoa in _presos:
		if is_instance_valid(p):
			p.soltar(_presos[p])
	_presos = {}
	mundo.ui.em_cena(false)
	create_tween().tween_property(mundo.jogador.camera, "fov", mundo.jogador.campo_normal(), 0.5)


## Devolve "" para seguir, "fim" para acabar, ">id" para outra cena.
func _passos(lista: Array, vez: int) -> String:
	for p: Dictionary in lista:
		if vez != _vez:
			return "fim"
		var r := ""
		match p["t"]:
			"fala": await _fala(p["quem"], p["texto"], vez)
			"respiro": await _respiro(vez)
			"fato": Estado.fato(p["id"])
			"pista":
				if Estado.dar(p["id"]):
					mundo.sons.toca("ideia")
			"laco": Estado.laco(p["quem"], p["n"])
			"faz":
				var quem := acoes
				for x: Object in mais_acoes:
					if x.has_method("faz_" + p["nome"]):
						quem = x
				await quem.call("faz_" + p["nome"], p["args"])
			"se": r = await _passos(p["sim"] if Estado.vale(p["se"]) else p["nao"], vez)
			"acao": r = await _passos(p["sim"] if await agir(p["lista"]) else p["nao"], vez)
			"escolha": r = await _escolher(p, vez)
			"vai": r = ">" + str(p["id"])
			"fim": r = "fim"
		if r != "":
			return r
	return ""


func corpo(quem: String) -> Pessoa:
	var k := quem.to_lower().replace("í", "i")
	if corpos.has(k):
		return corpos[k]
	var p: Pessoa = mundo.pessoas.get(k)
	return p if p and p.visible else null


## O silêncio entre um assunto e outro.
func _respiro(vez: int) -> void:
	mundo.ui.legenda("", "")
	_ultimo = ""
	var falta := 1.1
	while falta > 0.0 and vez == _vez:
		await get_tree().process_frame
		falta -= get_process_delta_time()


func _fala(quem: String, texto: String, vez: int) -> void:
	texto = texto.replace("{nome}", Estado.nome)
	var p := corpo(quem)
	if p and mundo.jogador.global_position.distance_to(p.global_position) < 9.0:
		prender(p)
		_alvo = p
		Estado.marcas.get_or_add("conhece-" + p.id, Estado.marcas.size())
	if p:
		_abrir_visao(p)
	falou.emit(quem, texto, p != null and mundo.jogador.global_position.distance_to(p.global_position) < 9.0)
	if _ultimo != "" and _ultimo != quem:            # trocou quem fala: a câmera chega antes da voz
		mundo.ui.legenda("", "")
		await _espera(0.45, vez)
	_ultimo = quem
	if vez != _vez:
		return
	mundo.ui.legenda(quem, texto)
	_pula = false
	_idade = 0.0
	var falta := mundo.ui.tempo_de(texto)
	while (falta > 0.0 or Estado.ritmo == 2) and not _pula and vez == _vez:
		await get_tree().process_frame
		falta -= get_process_delta_time()
		_idade += get_process_delta_time()


func _espera(seg: float, vez: int) -> void:
	while seg > 0.0 and vez == _vez:
		await get_tree().process_frame
		seg -= get_process_delta_time()


## Quem está na conversa para, e olha para você.
func prender(p: Pessoa) -> void:
	if not _presos.has(p) and not p in corpos.values():
		_presos[p] = p.segurar()
	p.alvo_olhar = mundo.jogador.camera.global_position


## Fica num ponto certo, de frente para a lente, até a cena soltar.
func posar(p: Pessoa, onde: Vector3, lente: Vector3) -> void:
	p.segurar()
	_presos[p] = []
	p.ocupada = false
	p.position = onde
	p.posando = lente
	p.encarar(lente)


## Pelo visor de uma máquina fotográfica. Fica por baixo das legendas.
var visor := false:
	set(sim):
		visor = sim
		if sim and _vidro == null:
			var c := CanvasLayer.new()
			c.layer = 0
			add_child(c)
			_vidro = Control.new()
			_vidro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			_vidro.mouse_filter = Control.MOUSE_FILTER_IGNORE
			_vidro.draw.connect(_desenhar_visor)
			c.add_child(_vidro)
		if _vidro:
			_vidro.visible = sim
var _vidro: Control
const CAMPO_DO_VISOR := 74.0

func _desenhar_visor() -> void:
	var s := _vidro.size
	var r := Rect2(s.x / 2 - s.y * 0.46, s.y * 0.05, s.y * 0.92, s.y * 0.84)
	var preto := Color(0.01, 0.01, 0.012, 0.95)
	for b in [Rect2(0, 0, s.x, r.position.y), Rect2(0, r.end.y, s.x, s.y - r.end.y), Rect2(0, r.position.y, r.position.x, r.size.y), Rect2(r.end.x, r.position.y, s.x - r.end.x, r.size.y)]:
		_vidro.draw_rect(b, preto)
	for c: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
		var p := r.get_center() - c * (r.size / 2 - Vector2(26, 26))
		_vidro.draw_line(p, p + Vector2(c.x * 46, 0), Color(CLARO, 0.8), 3, true)
		_vidro.draw_line(p, p + Vector2(0, c.y * 46), Color(CLARO, 0.8), 3, true)
	_vidro.draw_arc(r.get_center(), 15, 0, TAU, 32, Color(CLARO, 0.6), 2, true)


## Um minijogo toma a tela por um tempo; a cena continua depois.
var _parada := false

func pausar(sim: bool) -> void:
	_parada = sim
	_alvo = null
	mundo.ui.legenda("", "")


## O relógio vai pular: ninguém volta para o caminho que fazia antes.
func largar() -> void:
	for p: Pessoa in _presos:
		p.alvo_olhar = Vector3.INF
	_presos = {}


func olhar(onde: Variant) -> void:
	_alvo = onde
	if onde is Pessoa:
		_abrir_visao(onde)


## Quem está de pé entre você e quem fala.
func tapando(p: Pessoa) -> Array:
	var de := Vector2(mundo.jogador.position.x, mundo.jogador.position.z)
	var ate := _onde_para(p)
	var l := []
	if olha_livre or de.distance_to(ate) < 0.6 or de.distance_to(ate) > 9.0:
		return l
	for q: Pessoa in mundo.pessoas.values():
		if q != p and q.visible and not q.sentada() and q.posando == Vector3.INF and _desvio(de, ate, _onde_para(q)) < 0.36:
			l.append(q)
	return l


func _onde_para(q: Pessoa) -> Vector2:
	var f: Vector3 = q._caminho[-1] if q.conversando and q.andando() else q.position
	return Vector2(f.x, f.z)


## A que distância da linha do olhar o ponto está; INF se ficou atrás de alguém ou de você.
static func _desvio(de: Vector2, ate: Vector2, x: Vector2) -> float:
	var d := (ate - de).normalized()
	var t := (x - de).dot(d)
	return absf((x - de).cross(d)) if t > 0.1 and t < de.distance_to(ate) - 0.1 else INF


## Eles dão um passo para o lado: para onde couber, sem entrar em parede, em móvel nem em outra pessoa.
func _abrir_visao(p: Pessoa) -> void:
	var de := Vector2(mundo.jogador.position.x, mundo.jogador.position.z)
	var ate := _onde_para(p)
	var lado := (ate - de).normalized().orthogonal()
	var espaco := mundo.get_world_3d().direct_space_state
	for q: Pessoa in tapando(p):
		var x := _onde_para(q)
		var s := signf((x - de).dot(lado))
		var melhor := Vector2.INF
		for passo: float in [0.5, 0.75, 1.0, 1.3]:
			for m: float in [s if s != 0.0 else 1.0, -s if s != 0.0 else -1.0]:
				var v: Vector2 = x + lado * (m * passo - (x - de).dot(lado))
				if melhor != Vector2.INF or v.distance_to(de) < 0.6:
					continue
				if mundo.pessoas.values().any(func(o: Pessoa): return o != q and o.visible and _onde_para(o).distance_to(v) < 0.45):
					continue
				var a := q.position + Vector3(0, 0.45, 0)
				var b := Vector3(v.x, a.y, v.y)
				var r := PhysicsRayQueryParameters3D.create(a, b + (b - a).normalized() * 0.28)
				r.exclude = [mundo.jogador.get_rid()]
				if espaco.intersect_ray(r).is_empty():
					melhor = v
		if melhor != Vector2.INF:
			if not _presos.has(q) and not q in corpos.values():
				_presos[q] = q.segurar()
			q.alvo_olhar = p.olhos()
			q.ir([Vector3(melhor.x, q.position.y, melhor.y)])


func _escolher(p: Dictionary, vez: int) -> String:
	var l: Array = p["opcoes"].filter(func(o): return Estado.vale(o["se"]) and not (o["uma"] and Estado.fatos.has("dito:%d" % o.hash())))
	if l.is_empty():
		return ""
	_opcoes = []
	for i in l.size():
		_opcoes.append({"texto": str(l[i]["texto"]).replace("{nome}", Estado.nome), "calado": l[i]["calado"], "ret": Rect2()})
	_arrumar()
	_escolhida = -1
	_seg = 0.0
	if p["seg"] > 0.0 and Estado.ritmo < 2:          # tempo de ler todas, e mais um pouco para escolher
		var letras := 0
		for o in _opcoes:
			letras += o["texto"].length()
		_seg = maxf(p["seg"], 5.0 + 0.085 * letras) * float(mundo.ui.RITMOS[Estado.ritmo][1])
	_seg_total = _seg
	var solto := Input.mouse_mode
	if mundo.jogador.no_pc:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	mundo.ui.legenda_no_alto(true)
	while _escolhida < 0 and vez == _vez:
		await get_tree().process_frame
		if _seg_total > 0.0:
			_seg -= get_process_delta_time()
			if _seg <= 0.0:                      # ninguém respondeu: fica o silêncio, ou a última
				_escolhida = l.size() - 1
				for i in l.size():
					if l[i]["calado"]:
						_escolhida = i
	Input.mouse_mode = solto
	mundo.ui.legenda_no_alto(false)
	_opcoes = []
	if vez != _vez:
		return "fim"
	var o: Dictionary = l[_escolhida]
	if o["uma"]:
		Estado.fatos["dito:%d" % o.hash()] = true
	mundo.sons.toca("examinar")
	return await _passos(o["passos"], vez)


# ---------------------------------------------------------------- ação rápida

## ["toque:1.2", "desliza-cima:1.5", "segura:2", "repete:4:12"] -> acertou todas
func agir(lista: Array) -> bool:
	var vez := _vez
	var s := _tela.size
	for i in lista.size():
		var p := str(lista[i]).split(":")
		var lado := 1.0 if i % 2 == 0 else -1.0
		_acao = {"tipo": p[0], "seg": float(p[1]), "total": float(p[1]), "alvo": int(p[2]) if p.size() > 2 else 1, "fez": 0.0, "ok": false, "errou": false,
			"onde": Vector2(s.x * (0.5 + 0.29 * lado), s.y * (0.5 + 0.08 * (i % 3)))}
		_segurando = false
		while _acao["seg"] > 0.0 and not _acao["ok"]:
			await get_tree().process_frame
			if vez != _vez or _acao.is_empty():      # a cena foi cancelada no meio
				return false
			var d := get_process_delta_time()
			_acao["seg"] -= d
			if _acao["tipo"] == "segura":
				if _segurando:
					_acao["fez"] += d
					_acao["seg"] += d            # enquanto segura, o tempo não foge
				_acao["ok"] = _acao["fez"] >= _acao["total"] * 0.6
		var foi: bool = _acao["ok"]
		mundo.sons.toca("ligar_ok" if foi else "ligar_erro")
		if not foi:
			_acao["errou"] = true
			await get_tree().create_timer(0.25).timeout
			_acao = {}
			return false
		await get_tree().create_timer(0.12).timeout
	_acao = {}
	return true


func _na_acao(tipo: String, forca := 1.0) -> void:
	if _acao.is_empty() or _acao["ok"] or _acao["tipo"] != tipo:
		return
	_acao["fez"] += forca
	if tipo == "repete":
		_acao["ok"] = _acao["fez"] >= _acao["alvo"]
	elif tipo != "segura":
		_acao["ok"] = true


# ---------------------------------------------------------------- dedos

func _input(ev: InputEvent) -> void:
	if ativa == "" or _parada or get_tree().paused:
		return
	if ev is InputEventMouse and ev.device == InputEvent.DEVICE_ID_EMULATION:
		if not _opcoes.is_empty() or not _acao.is_empty():
			get_viewport().set_input_as_handled()
		return
	if mundo.ui.foto_aberta and _aperto(ev):         # a foto na mão: fecha, e este aperto não vale mais nada
		if mundo.ui.fechar_foto():
			_toques.clear()
		get_viewport().set_input_as_handled()
		return
	var usado := false
	if ev is InputEventScreenTouch:
		mundo.jogador.no_pc = false
		usado = _toque(ev.index, ev.position, ev.pressed)
	elif ev is InputEventScreenDrag:
		usado = _arrasto(ev.index, ev.position)
	elif ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		usado = _toque(-1, ev.position, ev.pressed)
	elif ev is InputEventMouseMotion and _dedo == -1:
		usado = _arrasto(-1, ev.position)
	elif ev is InputEventKey and not ev.echo:
		if get_viewport().gui_get_focus_owner() is LineEdit:
			return                               # a pessoa está escrevendo o nome: a tecla é da caixa de texto
		usado = _tecla(ev)
	if usado:
		get_viewport().set_input_as_handled()


static func _aperto(ev: InputEvent) -> bool:
	return ev.is_pressed() and not ev.is_echo() and (ev is InputEventScreenTouch or ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT
		or ev is InputEventKey and tecla_de(ev) in [KEY_E, KEY_SPACE, KEY_ENTER])


func _toque(i: int, p: Vector2, desce: bool) -> bool:
	if not _acao.is_empty():
		if desce:
			_dedo = i
			_dedo_ini = p
			# com o mouse preso na tela não há ponteiro: o clique vale em qualquer lugar
			_segurando = p.distance_to(_acao["onde"]) < 190.0 or (i == -1 and mundo.jogador.no_pc)
			if _segurando:
				_na_acao("toque")
				_na_acao("repete")
		elif i == _dedo:
			_dedo = -99
			_segurando = false
		return true
	if not _opcoes.is_empty():
		for k in _opcoes.size():
			if _opcoes[k]["ret"].grow(6).has_point(p):
				if desce:
					_dedo = i
					_opcoes[k]["dedo"] = true
				elif _opcoes[k].get("dedo", false):
					_escolhida = k
				return true
		for o in _opcoes:
			o["dedo"] = false
		return not olha_livre
	# Um toque curto e parado adianta a fala. O dedo que anda ou vira a cabeça, não.
	if desce:
		_toques[i] = [_t, p]
	elif _toques.has(i):
		if _t - _toques[i][0] < 0.35 and p.distance_to(_toques[i][1]) < 24.0 and _idade > 0.5:
			_pula = true
		_toques.erase(i)
	return not olha_livre


func _arrasto(i: int, p: Vector2) -> bool:
	if not _acao.is_empty():
		var d := p - _dedo_ini
		if i == _dedo and d.length() > 70.0:
			for t: String in RUMO:
				if d.normalized().dot(RUMO[t]) > 0.75:
					_na_acao(t)
		return true
	return not _opcoes.is_empty() or not olha_livre


## A posição da tecla ou, quando o sistema não informa, a letra dela.
static func tecla_de(ev: InputEventKey) -> Key:
	if ev.physical_keycode != KEY_NONE:
		return ev.physical_keycode
	if ev.keycode != KEY_NONE or ev.unicode == 0:
		return ev.keycode
	return OS.find_keycode_from_string(char(ev.unicode).to_upper())      # chegou só o texto (método de entrada ligado)


func _tecla(ev: InputEventKey) -> bool:
	var k := tecla_de(ev)
	if not _acao.is_empty():
		var certa: Key = TECLAS.get(_acao["tipo"], KEY_E)
		if k == certa or ev.keycode == certa or (certa == KEY_E and k == KEY_SPACE):
			_segurando = ev.pressed
			if ev.pressed:
				_na_acao(_acao["tipo"])
		return true
	if ev.pressed and not _opcoes.is_empty() and k >= KEY_1 and k < KEY_1 + _opcoes.size():
		_escolhida = k - KEY_1
		return true
	if ev.pressed and k in [KEY_SPACE, KEY_E, KEY_ENTER]:
		_pula = _idade > 0.5
		return true
	return false


# ---------------------------------------------------------------- câmera e tela

## Sem energia, a conversa ganha a claridade do seu celular: dá para ver o rosto de quem fala.
var _claro: OmniLight3D

func _clarear(delta: float) -> void:
	var j := mundo.jogador
	var quer := 0.0
	if ativa != "" and not olha_livre and not mundo.recepcao.energia and (j.position.z < 3.4 or not Comodos.ao_ar_livre(j.position)) and not mundo._lanterna.visible:
		quer = 0.9
	if _claro == null:
		if quer == 0.0:
			return
		_claro = OmniLight3D.new()
		_claro.light_color = Color("#c9dcec")
		_claro.light_energy = 0.0
		_claro.omni_range = 5.5
		_claro.position = Vector3(0.25, -0.25, -0.2)
		j.camera.add_child(_claro)
	_claro.light_energy = move_toward(_claro.light_energy, quer, delta * 1.2)
	_claro.visible = _claro.light_energy > 0.01


func _process(delta: float) -> void:
	_t += delta
	_clarear(delta)
	if not _lembra.is_empty():
		_lembra["t"] -= delta
		if _lembra["t"] <= 0.0:
			_lembra = {}
	_tela.queue_redraw()
	if ativa == "" or _alvo == null or olha_livre:
		return
	var j := mundo.jogador
	var p: Vector3 = _alvo.olhos() + Vector3(0, 0.08 if _alvo.sentada() == false else -0.38, 0) if _alvo is Pessoa else _alvo
	var d := p - j.camera.global_position
	if d.length() < 0.2:
		return
	var f := 1.0 - exp(-3.4 * delta)
	var sobe := 0.0                              # o rosto fica no terço de cima; a legenda, embaixo dele
	if _alvo is Pessoa:
		sobe = deg_to_rad(j.camera.fov) * (0.1 if _opcoes.is_empty() else 0.2)
	var yaw := lerp_angle(j.rotation.y, atan2(-d.x, -d.z), f)
	j.virar_para(yaw, lerpf(j.camera.rotation.x, atan2(d.y, Vector2(d.x, d.z).length()) - sobe, f))
	j.camera.fov = lerpf(j.camera.fov, clampf(rad_to_deg(2.0 * atan(0.95 / d.length())), 34.0, j.campo_normal()) if _alvo is Pessoa else (CAMPO_DO_VISOR if visor else j.campo_normal()), f * 0.6)


## Duas colunas, cada uma ao alcance de um polegar.
func _arrumar() -> void:
	var s := _tela.get_viewport_rect().size
	var larg := minf(430.0, s.x * 0.34)
	var linhas := ceili(_opcoes.size() / 2.0)
	for i in _opcoes.size():
		var x := 48.0 if i % 2 == 0 else s.x - 48.0 - larg
		_opcoes[i]["ret"] = Rect2(x, s.y - 44.0 - 108.0 * (linhas - i / 2), larg, 94.0)


func _desenhar() -> void:
	var fonte := ThemeDB.fallback_font
	var s := _tela.size
	if not _lembra.is_empty():
		var a := minf(_lembra["t"], 1.0) * minf((3.2 - _lembra["t"]) * 4.0, 1.0)
		var q: String = {"livia": "Lívia"}.get(_lembra["quem"], str(_lembra["quem"]).capitalize())
		var txt := "%s vai lembrar disso." % q if absi(_lembra["n"]) > 1 else ("%s gostou." % q if _lembra["n"] > 0 else "%s não gostou." % q)
		var larg := fonte.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
		var o := Vector2((s.x - larg) / 2, 46)
		var cor := FRIO if _lembra["n"] > 0 else Color("#e08a76")
		var c := o + Vector2(-20, -8)
		var v := -7.0 if _lembra["n"] > 0 else 7.0
		_tela.draw_colored_polygon([c + Vector2(-8, -v / 2), c + Vector2(8, -v / 2), c + Vector2(0, v)], Color(cor, a))
		_tela.draw_string_outline(fonte, o, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 8, Color(0, 0, 0, 0.8 * a))
		_tela.draw_string(fonte, o, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(cor, a))
	for i in _opcoes.size():
		var o: Dictionary = _opcoes[i]
		var r: Rect2 = o["ret"]
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.05, 0.06, 0.08, 0.86) if not o.get("dedo", false) else Color(0.35, 0.27, 0.13, 0.95)
		sb.set_corner_radius_all(14)
		sb.border_color = Color(CLARO, 0.35) if o["calado"] else Color(AMBAR, 0.85)
		sb.border_width_left = 5 if i % 2 == 0 else 0
		sb.border_width_right = 0 if i % 2 == 0 else 5
		_tela.draw_style_box(sb, r)
		var cor := Color(CLARO, 0.62) if o["calado"] else CLARO
		var larg := r.size.x - 44.0
		var tam := 25
		var alt := fonte.get_multiline_string_size(o["texto"], HORIZONTAL_ALIGNMENT_LEFT, larg, tam).y
		_tela.draw_multiline_string(fonte, Vector2(r.position.x + 22, r.get_center().y - alt / 2 + fonte.get_ascent(tam)), o["texto"], HORIZONTAL_ALIGNMENT_LEFT, larg, tam, 2, cor)
		if mundo.jogador.no_pc:
			_tela.draw_string(fonte, Vector2(r.end.x - 24, r.position.y + 24), str(i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(AMBAR, 0.8))
	if Estado.ritmo == 2 and ativa != "" and _opcoes.is_empty() and _acao.is_empty() and _idade > 0.6 and mundo.ui.tem_legenda():
		var c := Vector2(s.x / 2, s.y * 0.76 + 108 + sin(_t * 4.0) * 3.0)      # falta um toque
		_tela.draw_colored_polygon([c + Vector2(-13, -7), c + Vector2(13, -7), c + Vector2(0, 9)], Color(AMBAR, 0.9))
	if not _opcoes.is_empty() and _seg_total > 0.0:
		var m := Vector2(s.x / 2, s.y - 92)
		_tela.draw_arc(m, 26, 0, TAU, 40, Color(0, 0, 0, 0.5), 8, true)
		_tela.draw_arc(m, 26, -PI / 2, -PI / 2 + TAU * _seg / _seg_total, 40, AMBAR if _seg > 2.0 else Color("#e0705a"), 6, true)
	if not _acao.is_empty():
		_desenhar_acao(fonte)


func _desenhar_acao(fonte: Font) -> void:
	var c: Vector2 = _acao["onde"]
	var t: String = _acao["tipo"]
	var cor := Color("#e0705a") if _acao["errou"] else (FRIO if _acao["ok"] else AMBAR)
	var resta: float = clampf(_acao["seg"] / _acao["total"], 0, 1)
	_tela.draw_circle(c, 78, Color(0.03, 0.04, 0.05, 0.72))
	_tela.draw_arc(c, 78, 0, TAU, 56, Color(cor, 0.35), 4, true)
	if t == "segura":
		_tela.draw_arc(c, 78, -PI / 2, -PI / 2 + TAU * minf(_acao["fez"] / (_acao["total"] * 0.6), 1.0), 56, FRIO, 10, true)
	elif t == "repete":
		_tela.draw_arc(c, 78, -PI / 2, -PI / 2 + TAU * minf(_acao["fez"] / _acao["alvo"], 1.0), 56, FRIO, 10, true)
	_tela.draw_arc(c, 78 + 74 * resta, 0, TAU, 64, Color(cor, 0.95), 5, true)      # fecha até a borda: acabou
	if RUMO.has(t):
		var d: Vector2 = RUMO[t]
		var o := c + d * (sin(_t * 7.0) * 9.0)
		var n := d.orthogonal()
		_tela.draw_line(o - d * 34, o + d * 16, CLARO, 9, true)
		_tela.draw_colored_polygon([o + d * 44, o + d * 10 + n * 25, o + d * 10 - n * 25], CLARO)
	else:
		var r := 22.0 + (6.0 * absf(sin(_t * (16.0 if t == "repete" else 5.0))) if not _segurando else 9.0)
		_tela.draw_circle(c, r, CLARO)
	var nome: String = {"toque": "Toque", "segura": "Segure", "repete": "Toque sem parar"}.get(t, "Deslize")
	if mundo.jogador.no_pc:
		nome = "[%s]  %s" % [OS.get_keycode_string(TECLAS[t]), nome]
	var larg := fonte.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
	var p := c + Vector2(-larg / 2, 78 + 104)
	_tela.draw_string_outline(fonte, p, nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 9, Color(0, 0, 0, 0.85))
	_tela.draw_string(fonte, p, nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, CLARO)
