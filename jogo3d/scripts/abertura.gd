class_name Abertura
extends Node3D
## No último banco do carro, até a pousada. O jogador pode olhar em volta.
## Na primeira noite a conversa é uma cena com escolhas (dados/noite1.txt, "carro") e a estrada espera por ela.
## Nas outras é curta, e ninguém fala com você. Ninguém explica isso.

signal acabou

const VEL := 4.6                     # m/s
const PORTAO := 110.0                # segundo em que cruza o portão
const PARADA := 120.0
const FIM := 129.0
const CURTA := PORTAO - 27.0         # nas outras noites, começa aqui

const FALAS := [
	[CURTA + 3.0, "Agnes", "Nem sinal pega aqui."],
	[CURTA + 6.0, "Kim", "Melhor. Uma noite sem ninguém ligar pra gente."],
	[CURTA + 13.0, "Kim", "Ei, e você aí a…"],
	[CURTA + 16.0, "Agnes", "Falando com quem?"],
	[CURTA + 18.5, "Kim", "…Com ninguém."],
	[PORTAO - 4.0, "Leroy", "Pinha."],
	[PORTAO + 3.5, "Kim", "Aquele senhor acenou duas vezes?"],
	[PARADA + 1.0, "Kaio", "Desceu todo mundo?"],
	[PARADA + 3.3, "Agnes", "Cinco. Todo mundo."],
]

var mundo: Mundo
var completa := true
var t := 0.0                         # onde a viagem está
var limite := PORTAO - 14.0          # na primeira noite, a estrada não passa daqui até a conversa deixar
var saiu := false

var _carro := Node3D.new()
var _curva := Curve3D.new()
var _ate_o_portao := 0.0
var _feitos := {}
var _cachorro: Node3D
var _farois := SpotLight3D.new()
var _luz_dentro := OmniLight3D.new()
var _limpadores := []                # [nó, posição de descanso]
var _varrida: ShaderMaterial
var _radio: Node3D
var _tremor := 0.0
var _saindo := false
var _rt := 0.0                       # tempo de relógio: limpadores e tremor não param
var _cao := INF                      # quando o cachorro apareceu
var _freio := 0.0
var _bancos := {}                    # nome -> Pessoa sentada aqui dentro


func _ready() -> void:
	t = 0.0 if completa else CURTA
	var c := Exterior.CHAO
	var z := 36.0 + VEL * PORTAO
	while z > 36.0:                              # desce a serra acompanhando a estrada
		var v := Vector3(Exterior.estrada_x(z - 2.0) - Exterior.estrada_x(z + 2.0), Exterior.chao(z - 2.0) - Exterior.chao(z + 2.0), -4.0) * 0.6
		_curva.add_point(Vector3(Exterior.estrada_x(z), Exterior.chao(z), z), -v, v)
		z -= 7.5
	_curva.add_point(Vector3(0, Exterior.chao(33), 33), Vector3(0, 0, 1.5), Vector3(0, 0, -6))
	_ate_o_portao = _curva.get_baked_length()
	_curva.add_point(Vector3(-6, c, 19), Vector3(0, 0, 6), Vector3(0, 0, -2))
	_curva.add_point(Mundo.CARRO)
	add_child(_carro)
	_montar_carro()
	_cachorro = Pecas.por(self, "objetos/cachorro", Vector3(-5, c, 0), 90, Vector3(0.25, 0.5, 0.8))
	_cachorro.visible = false
	mundo.exterior.get_children()               # o exterior já existe; o carro estacionado some até chegarmos
	_mostrar_estacionado(false)
	for p in ["kaio", "leroy", "caio", "agnes", "kim"]:
		mundo.pessoas[p].visible = false

	mundo.sons.por("radio_carro", Vector3.INF, -4)
	mundo.jogador.sentado = true
	mundo.jogador.livre = true
	mundo.jogador.virar_para(0.0, -0.04)
	mundo.ui.escurecer(0.0, 3.0)
	if not completa:
		mundo.ui.mostrar_pular(func(): t = maxf(t, FIM - 1.0))
	mundo.noite1.carro = self
	if mundo.celular:
		mundo.celular.mostrar_botao(true)
	_mover()
	if completa:
		mundo.cenas.corpos = _bancos
		mundo.cenas.olha_livre = true
		_conversar()


func _conversar() -> void:
	await get_tree().process_frame
	mundo.cenas.rodar("carro")


## Para o roteiro: espera a viagem chegar a este ponto.
func ate(seg: float) -> void:
	limite = maxf(limite, seg + 1.5 if seg < PARADA else FIM - 0.5)
	while is_inside_tree() and not _saindo and t < seg:
		await get_tree().process_frame


func frente() -> Vector3:
	return -_carro.global_basis.z


func no_carro(no: Node3D, onde: Vector3) -> void:
	_carro.add_child(no)
	no.position = onde


func cachorro() -> void:
	_cao = _rt


func frear() -> void:
	_freio = 1.0
	mundo.sons.toca("examinar")


func _montar_carro() -> void:
	var no := Pecas.por(_carro, "objetos/carro_interior", Vector3.ZERO)
	if not Pecas.existe("objetos/carro_interior"):
		(no.get_child(0) as Node3D).visible = false
		for b in [[Vector3(0, 0.35, 0), Vector3(1.8, 0.1, 4.6)], [Vector3(0, 1.72, 0.2), Vector3(1.7, 0.06, 3.6)], [Vector3(-0.9, 0.7, 0), Vector3(0.06, 0.7, 4.6)],
			[Vector3(0.9, 0.7, 0), Vector3(0.06, 0.7, 4.6)], [Vector3(0, 0.85, -1.55), Vector3(1.75, 0.3, 0.4)], [Vector3(-0.42, 0.95, -0.35), Vector3(0.5, 0.7, 0.12)],
			[Vector3(0.42, 0.95, -0.35), Vector3(0.5, 0.7, 0.12)], [Vector3(0, 0.95, 0.75), Vector3(1.5, 0.6, 0.12)]]:
			Pecas.caixa(no, b[0], b[1], "mat_metal_escuro")
	for n in ["limpador_e", "limpador_d"]:
		var l: Node3D = no.find_child(n, true, false)
		if l:
			_limpadores.append([l, l.basis])
	for c in [["chuva_vidro", -1.0, Vector3(0, -0.55, -0.83)], ["chuva_varrida", 0.0, Vector3.ZERO], ["chuva_lateral", -1.0, Vector3(0, -0.9, 0.5)]]:
		var g: MeshInstance3D = no.find_child(c[0], true, false)
		if g:
			var m := ShaderMaterial.new()
			m.shader = load("res://scripts/chuva_vidro.gdshader")
			m.set_shader_parameter("varrido", c[1])
			m.set_shader_parameter("desce", c[2])
			g.material_override = m
			if c[1] == 0.0:
				_varrida = m
	_radio = no.find_child("radio_luz", true, false)
	# os cinco, de costas para você
	var padrao := [Vector3(-0.42, 0.62, -0.5), Vector3(0.42, 0.62, -0.5), Vector3(-0.5, 0.62, 0.6), Vector3(0, 0.62, 0.6), Vector3(0.5, 0.62, 0.6)]
	var cores := ["#c98b5e", "#8e9aa8", "#7d9b6a", "#b07aa0", "#d0c27a"]
	var nomes := ["kaio", "leroy", "caio", "agnes", "kim"]
	for i in 5:
		var lugar: Node3D = no.find_child("lugar_%d" % (i + 1), true, false)
		var pronto := Pecas.existe("personagens/" + nomes[i])
		var a := Pessoa.nova(_carro, "", nomes[i] if pronto else "agente_sentado" if Pecas.existe("personagens/agente_sentado") else "agente", Color(cores[i]))
		_bancos[nomes[i]] = a
		a.position = lugar.position if lugar else padrao[i]
		a.rotation.y = PI
		if pronto:
			a.parada = "dirigindo" if i == 0 else "sentado_carro"
			a.position.y -= 0.45                 # o clipe senta a 0,45 m do chão
		elif not Pecas.existe("personagens/agente_sentado"):
			a.scale = Vector3(0.8, 0.45, 0.8)
			a.set_process(false)
	_luz_dentro.position = Vector3(0, 1.2, -1.2)
	_luz_dentro.light_color = Color("#8fd0ff")
	_luz_dentro.light_energy = 0.5
	_luz_dentro.omni_range = 2.6
	_carro.add_child(_luz_dentro)
	_farois.position = Vector3(0, 0.8, -2.4)
	_farois.light_color = Color("#fff0cf")
	_farois.light_energy = 4.0
	_farois.spot_range = 26.0
	_farois.spot_angle = 32.0
	_carro.add_child(_farois)


func _mostrar_estacionado(sim: bool) -> void:
	for n in mundo.exterior.get_children():
		if n is Node3D and not n is StaticBody3D and n.position.distance_to(Mundo.CARRO) < 0.1:
			n.visible = sim


func _distancia(s: float) -> float:
	var total := _curva.get_baked_length()
	if s <= PORTAO:
		return _ate_o_portao * s / PORTAO
	var k := clampf((s - PORTAO) / (PARADA - PORTAO), 0.0, 1.0)
	return lerpf(_ate_o_portao, total, 1.0 - pow(1.0 - k, 2.0))


func _mover() -> void:
	var d := _distancia(t)
	_carro.position = _curva.sample_baked(d)
	var frente := _curva.sample_baked(minf(d + 1.0, _curva.get_baked_length()))
	var v := frente - _carro.position
	if v.length() > 0.2:
		var yaw := atan2(-v.x, -v.z)
		var gira := wrapf(yaw - _carro.rotation.y, -PI, PI)
		_carro.rotation.y += gira
		_carro.rotation.x = atan2(v.y, Vector2(v.x, v.z).length())
		mundo.jogador.rotation.y += gira         # o corpo vira junto com o carro
	var parado := t > PARADA
	_tremor = 0.0 if parado else 0.008 * sin(_rt * 21.0) + 0.012 * sin(_rt * 5.3)
	mundo.jogador.global_position = _carro.global_transform * Vector3(0, 1.25 - Jogador.ALTURA_OLHOS + _tremor, 1.55 - 0.1 * _freio * _freio)


func _uma_vez(quando: float, id: String) -> bool:
	if t >= quando and not _feitos.has(id):
		_feitos[id] = true
		return t < quando + 1.0                  # pulou? não toca tudo de uma vez
	return false


func _process(delta: float) -> void:
	if _saindo:
		return
	_rt += delta
	_freio = move_toward(_freio, 0.0, delta * 0.9)
	var anda := 1.0 - 0.85 * _freio
	if completa and not saiu:
		anda *= clampf((limite - t) / 5.0, 0.0, 1.0)      # chegando ao limite, vai devagar pela neblina
	t += delta * anda
	_mover()
	for w in _limpadores:                        # 0 = deitado; sobe até o fim do arco
		w[0].basis = w[1] * Basis(Vector3.BACK, (0.5 - 0.5 * cos(_rt * 2.6)) * 1.3)
	if _varrida:
		_varrida.set_shader_parameter("varrido", fposmod(_rt * 2.6 - PI / 2, PI) / 2.6)
	for f in FALAS:
		if not completa and _uma_vez(f[0], f[2]):
			mundo.ui.falar([{"quem": f[1], "texto": f[2]}])
	for s in ([3.0, 34.0, PORTAO - 9.0] if completa else [CURTA + 9.0, PORTAO - 9.0]):
		if _uma_vez(s, "radio%d" % s):
			mundo.sons.toca("radio_carro")
			create_tween().tween_property(_luz_dentro, "light_energy", 0.5, 0.8).from(0.05)
	if _uma_vez(PORTAO - 6.0, "pinha") and not completa:
		mundo.sons.toca("porta_destranca")
	# atravessa a estrada e fica no barranco, olhando o carro passar
	if not completa and _uma_vez(PORTAO - 16.0, "bicho"):
		cachorro()
	var c := _rt - _cao
	if c >= 0.0 and c < 13.0:
		_cachorro.visible = true
		if not _feitos.has("cao"):
			_feitos["cao"] = _carro.position.z - (20.0 if completa else 26.0)
		var z: float = _feitos["cao"]
		var x := maxf(3.4 - c * 3.2, -4.4)
		var barranco := 1.5 * smoothstep(3.7, 8.5, absf(x))
		_cachorro.position = Vector3(Exterior.estrada_x(z) + x, Exterior.chao(z) + barranco, z)
		if x > -4.4:
			_cachorro.rotation.y = -PI / 2
		else:
			var ate_nos := _carro.position - _cachorro.position
			_cachorro.rotation.y = lerp_angle(_cachorro.rotation.y, atan2(ate_nos.x, ate_nos.z), delta * 4.0)
	else:
		_cachorro.visible = false
	# Osvaldo acena duas vezes
	var braco: Node3D = mundo.pessoas["osvaldo"].find_child("braco", true, false)
	if not braco:
		for k in 2:
			if _uma_vez(PORTAO + 1.6 + k * 2.8, "aceno%d" % k):
				mundo.pessoas["osvaldo"].acenar()
	if braco:
		var a := t - PORTAO - 2.0
		braco.rotation.z = (2.3 + 0.3 * sin(t * 9.0)) if (a > 0 and a < 1.6) or (a > 2.8 and a < 4.4) else 0.0
	if _uma_vez(PARADA + 0.6, "parou"):
		create_tween().tween_property(_farois, "light_energy", 0.0, 0.4)
	if t >= FIM - 2.5 and not _feitos.has("portas"):
		_feitos["portas"] = true
		mundo.sons.toca("porta_destranca")
	if t >= FIM or saiu:
		_sair()


func _sair() -> void:
	_saindo = true
	mundo.noite1.carro = null
	Estado.dar("abertura")
	if completa:
		if mundo.cenas.ativa == "carro":
			mundo.cenas.cancelar()
		for n in mundo.get_children():               # a mensagem do nome ficou sem resposta
			if n is PedirNome:
				n.queue_free()
		mundo.cenas.corpos = {}
		mundo.cenas.olha_livre = false
		if Estado.nome == "":
			Estado.nome = "Alex"
		Estado.fato("cena:carro")
	else:
		Estado.dar("p-seis")
	mundo.ui.mostrar_pular(Callable())
	mundo.jogador.livre = false
	mundo.jogador.soltar_dedos()
	await mundo.ui.escurecer(1.0, 0.8).finished
	_mostrar_estacionado(true)
	mundo.jogador.sentado = false
	mundo.jogador.global_position = Mundo.CARRO + Vector3(1.2, 0.02, 4.2)
	mundo.jogador.velocity = Vector3.ZERO
	mundo.jogador.virar_para(-0.38, 0.03)
	if completa:
		await mundo.ui.titulo("A ÚLTIMA NOITE DO ANO")
	mundo.ui.escurecer(0.0, 2.0)
	acabou.emit()
