class_name Abertura
extends Node3D
## No último banco do carro, até a pousada. O jogador pode olhar em volta.
## A conversa é uma cena de dados/noite1.txt: "carro" na primeira noite, "carro-de-novo" nas outras, em que ninguém fala com você.
## A estrada espera pela conversa, e a conversa espera pela estrada: nada é comentado antes de estar na tela.

signal acabou

const VEL := 4.1                     # m/s. A estrada desenhada em exterior.gd vai até uns 506 m do portão
const PORTAO := 116.0                # segundo em que cruza o portão
const PARADA := 126.0
const FIM := 135.0
const CURTA := PORTAO - 54.0         # nas outras noites, começa aqui
const CAO := PORTAO - 12.0           # antes do cachorro, a viagem não passa deste ponto
const FRENTE := 2.3                  # do meio do carro até o para-choque
const FAROL := 4.0
const AMIGOS := ["kaio", "leroy", "caio", "agnes", "kim"]
## Onde Osvaldo espera, no alto da escada: é o que o para-brisa mostra na chegada.
const ESCADA := Vector3(-2.2, 0, 5.5)
## Em volta do carro, na hora de contar quem desceu.
const RODA := {"kaio": Vector3(-4.3, -0.45, 14.9), "leroy": Vector3(-3.5, -0.45, 14.3), "caio": Vector3(-2.7, -0.45, 14.9),
	"agnes": Vector3(-3.5, -0.45, 15.9), "kim": Vector3(-2.0, -0.45, 16.2)}
## Para virar para trás, cada um roda no banco para o lado do corredor.
const VIRA := {"kim": 1.5, "agnes": 1.6, "caio": -1.5}

var mundo: Mundo
var completa := true
var t := 0.0                         # onde a viagem está
var limite := CAO                    # a estrada não passa daqui até a conversa deixar
var saiu := false

var _carro := Node3D.new()
var _curva := Curve3D.new()
var _ate_o_portao := 0.0
var _feitos := {}
var _cachorro: Node3D
var _farois := SpotLight3D.new()
var _luz_dentro := OmniLight3D.new()
var _luz_escada := OmniLight3D.new()
var _limpando := 1.0                 # 0 = limpador desligado
var _limpadores := []                # [nó, posição de descanso]
var _varrida: ShaderMaterial
var _radio: Node3D
var _chiado := AudioStreamPlayer.new()
var _estalo := AudioStreamPlayer.new()
var _batida := AudioStreamPlayer.new()
var _tremor := 0.0
var _saindo := false
var _chegando := false               # a casa já está à vista: todos olham para ela
var _fora := false                   # já desceram: a viagem acabou
var _rt := 0.0                       # tempo de relógio: limpadores e tremor não param
var _anda := 1.0                     # quanto da velocidade normal o carro está fazendo
var _cao := {}                       # o cachorro na estrada: {s, x, foge}
var _para_em := INF                  # metros de estrada em que o carro tem de estar parado
var _parado := false                 # freou e espera a conversa
var _freio := 0.0
var _bancos := {}                    # nome -> Pessoa sentada aqui dentro
var _virado := ""                    # quem está virado para trás
var _mira := Callable()              # para onde a cena leva o olhar (devolve um ponto do mundo)
var _pressa := 6.0
var _inclina := 0.0                  # 0 no encosto; 1 com a cabeça entre os bancos da frente
var _baixa := 0.0
var _tw_inclina: Tween
var _tw_campo: Tween
var _isqueiro: Node3D
var _tampa: Node3D
var _chama: Node3D
var _mao: SkeletonIK3D
var _punho: BoneAttachment3D
var _tw_isqueiro: Tween


func _ready() -> void:
	t = 0.0 if completa else CURTA
	limite = CAO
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
	_cachorro.scale = Vector3.ONE * 1.25
	_cachorro.visible = false
	_mostrar_estacionado(false)                  # o carro estacionado some até chegarmos
	for p: String in AMIGOS:
		mundo.pessoas[p].visible = false
	var osvaldo: Pessoa = mundo.pessoas["osvaldo"]
	osvaldo.position = ESCADA
	osvaldo.conversando = true                   # de frente para nós, sem seguir a rotina
	_luz_escada.position = ESCADA + Vector3(0.5, 1.7, 1.5)
	_luz_escada.light_color = Color("#ffd9a0")   # os faróis na cara dele: sem isto ele some contra a parede
	_luz_escada.light_energy = 0.0
	_luz_escada.omni_range = 3.4
	add_child(_luz_escada)

	for s in [[_chiado, "radio_chiado", 1.0, -6.0], [_estalo, "relogio_tique", 1.9, 2.0], [_batida, "porta_destranca", 0.55, 4.0]]:
		if ResourceLoader.exists("res://sons/%s.ogg" % s[1]):
			s[0].stream = load("res://sons/%s.ogg" % s[1])
		s[0].pitch_scale = s[2]
		s[0].volume_db = s[3]
		add_child(s[0])
	mundo.jogador.sentado = true
	mundo.jogador.livre = true
	mundo.jogador.virar_para(0.0, -0.04)
	mundo.ui.escurecer(0.0, 3.0)
	if not completa:
		mundo.ui.mostrar_pular(func(): saiu = true)
	mundo.noite1.carro = self
	if mundo.celular:
		mundo.celular.mostrar_botao(true)
	_mover()
	mundo.cenas.corpos = _bancos if completa else {}      # nas outras noites, quem fala não se vira para você
	mundo.cenas.olha_livre = true
	_conversar()


func _conversar() -> void:
	await get_tree().process_frame
	if not _saindo:
		mundo.cenas.rodar("carro" if completa else "carro-de-novo")


# ---------------------------------------------------------------- o que o roteiro pede

## Espera a viagem chegar a este ponto.
func ate(seg: float) -> void:
	limite = maxf(limite, seg + 1.5)
	while _viva() and t < seg:
		await get_tree().process_frame


func _viva() -> bool:
	return is_inside_tree() and not _saindo


func _pausa(seg: float) -> void:
	var fim := _rt + seg
	while _viva() and _rt < fim:
		await get_tree().process_frame


func frente() -> Vector3:
	return -_carro.global_basis.z


func pessoa(nome: String) -> Pessoa:
	return _bancos.get(nome)


func rosto(nome: String) -> Vector3:
	return pessoa(nome).global_position + Vector3(0, 1.12, 0)


## A cena leva o olhar do jogador até um ponto que se mexe. "soltar" devolve a cabeça a ele.
func guiar(mira: Callable, campo: float, pressa := 6.0) -> void:
	_mira = mira
	_pressa = pressa
	mundo.jogador.livre = false
	mundo.jogador.soltar_dedos()
	aproximar(campo)


func soltar() -> void:
	_mira = Callable()
	mundo.jogador.livre = true
	aproximar(0.0)


## Campo de visão; 0 volta ao normal.
func aproximar(campo: float, seg := 0.8) -> void:
	if _tw_campo:
		_tw_campo.kill()
	_tw_campo = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tw_campo.tween_property(mundo.jogador.camera, "fov", campo if campo > 0.0 else mundo.jogador.campo_normal(), seg)


## Põe a cabeça entre os bancos da frente (1) ou volta para o encosto (0).
## baixa: metros a menos de altura, para o retrovisor não tapar o que está longe.
func inclinar(quanto: float, seg := 0.9, baixa := 0.0) -> void:
	if _tw_inclina:
		_tw_inclina.kill()
	_tw_inclina = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tw_inclina.tween_property(self, "_inclina", quanto, seg)
	_tw_inclina.parallel().tween_property(self, "_baixa", baixa, seg)


func voltar() -> void:
	inclinar(0.0, 1.1)
	soltar()
	await _pausa(1.1)


## Kim, Agnes ou Caio roda no banco para falar com você; "" e todos olham para a frente.
func virar_banco(nome: String) -> void:
	_virado = nome if VIRA.has(nome) else ""


func radio_falha() -> void:
	mundo.ui.legenda("", "")
	_chiado.play(fposmod(_rt, 3.0))
	var tw := create_tween()
	for k in [0.05, 0.6, 0.0, 0.35, 0.0]:
		tw.tween_property(_luz_dentro, "light_energy", k, 0.02)
		tw.tween_callback(func(): if _radio: _radio.visible = k > 0.1)
		tw.tween_interval(0.16)
	await _pausa(1.2)
	_chiado.stop()
	_estalo.play()
	if _radio:
		_radio.visible = true
	create_tween().tween_property(_luz_dentro, "light_energy", 0.5, 1.5)


## Bate no teto, rola, escorrega pelo para-brisa e some do capô.
func pinha() -> void:
	mundo.ui.legenda("", "")
	var p := Pecas.por(_carro, "exterior/pinha", Vector3(0.05, 1.86, 0.2), 0, Vector3(0.16, 0.18, 0.16))
	p.scale = Vector3.ONE * 1.35
	_batida.play()
	_freio = 0.35
	var j := mundo.jogador
	guiar(func(): return _carro.to_global(Vector3(0.0, 1.72, 0.1)), 58.0, 9.0)      # todo mundo olha para cima
	create_tween().tween_property(_luz_dentro, "light_energy", 0.5, 0.5).from(0.1)
	for b: Pessoa in _bancos.values():
		b.alvo_olhar = _carro.to_global(Vector3(0, 2.6, -0.6))
	j.camera.position.x = 0.02
	create_tween().tween_property(j.camera, "position:x", 0.0, 0.3).set_trans(Tween.TRANS_ELASTIC)
	await _pausa(0.8)
	inclinar(0.7)
	guiar(func(): return p.global_position if is_instance_valid(p) else _carro.to_global(Vector3(0.15, 1.2, -2.0)), 46.0, 6.0)
	var tw := p.create_tween()
	tw.tween_property(p, "position", Vector3(0.10, 1.76, -0.55), 0.6)
	tw.tween_callback(_batida.play)
	tw.tween_property(p, "position", Vector3(0.18, 1.20, -1.18), 1.1).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(6.0)                       # fica presa no limpador, para dar tempo de ver
	tw.tween_property(p, "position", Vector3(0.55, 1.06, -1.9), 0.7).set_ease(Tween.EASE_IN)
	tw.tween_property(p, "position", Vector3(0.9, 0.1, -2.6), 0.5).set_ease(Tween.EASE_IN)
	tw.tween_callback(p.queue_free)
	p.create_tween().tween_property(p, "rotation", Vector3(-9, 1.5, 2), 1.7)
	await _pausa(1.9)


## Atravessa na nossa frente, na luz dos faróis. Volta quando já dá para ver o bicho.
func cachorro() -> void:
	mundo.ui.legenda("", "")
	virar_banco("")
	var s := _distancia(t) + FRENTE + 13.0
	_cao = {"s": s, "x": 2.9, "foge": false}
	_para_em = s - FRENTE - 6.0
	_cachorro.visible = true
	inclinar(1.0, 0.8)
	guiar(func(): return _cachorro.global_position + Vector3(0, 0.45, 0), 28.0, 7.0)
	create_tween().tween_property(_farois, "light_energy", 11.0, 0.3)               # farol alto
	await _pausa(0.9)


func frear(fica := false) -> void:
	_parado = true
	_freio = 1.0
	_batida.play()
	aproximar(20.0, 0.6)
	await _pausa(1.1)
	if not _cao.is_empty() and not fica:
		_cao["foge"] = true


## O cachorro acabou de passar: o carro segue até o portão.
func arrancar() -> void:
	_parado = false
	_para_em = INF
	_feitos["solto"] = true
	limite = PORTAO - 1.0
	if not _cao.is_empty():
		_cao["foge"] = true
	create_tween().tween_property(_farois, "light_energy", FAROL, 1.0)
	await _pausa(0.6)


## O isqueiro de Kim, aceso e apagado entre os dedos.
func isqueiro() -> void:
	if _isqueiro:
		return
	_isqueiro = Node3D.new()
	var latao := StandardMaterial3D.new()        # claro e quente, para aparecer no meio de tanto cinza
	latao.albedo_color = Color("#d9a94a")
	latao.roughness = 0.35
	latao.emission_enabled = true
	latao.emission = Color("#6b4714")
	_tampa = Node3D.new()
	_tampa.position = Vector3(0.021, 0.010, 0)
	_isqueiro.add_child(_tampa)
	Pecas.caixa(_isqueiro, Vector3(0, -0.012, 0), Vector3(0.042, 0.042, 0.015), "mat_metal").material_override = latao
	Pecas.caixa(_isqueiro, Vector3(0, 0.014, 0), Vector3(0.022, 0.014, 0.010), "mat_metal_escuro")
	Pecas.caixa(_tampa, Vector3(-0.021, 0.011, 0), Vector3(0.042, 0.022, 0.015), "mat_metal").material_override = latao
	_chama = MeshInstance3D.new()
	var gota := SphereMesh.new()
	gota.radius = 0.007
	gota.height = 0.034
	gota.radial_segments = 8
	gota.rings = 5
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("#ffc46a")
	gota.material = m
	_chama.mesh = gota
	_chama.position = Vector3(0, 0.036, 0)
	_isqueiro.add_child(_chama)
	_isqueiro.scale = Vector3.ONE * 1.3
	_carro.add_child(_isqueiro)
	var osso := pessoa("kim")._osso
	if osso:
		_mao = SkeletonIK3D.new()
		_mao.root_bone = "braco_e"
		_mao.tip_bone = "mao_e"
		_mao.override_tip_basis = false
		osso.add_child(_mao)
		var alvo := Node3D.new()
		_carro.add_child(alvo)
		alvo.position = MAO
		_mao.target_node = _mao.get_path_to(alvo)
		_mao.start()
		_punho = BoneAttachment3D.new()          # segue o osso já com o braço erguido
		_punho.bone_name = "dedo11_e"
		osso.add_child(_punho)


const MAO := Vector3(0.30, 1.08, 0.88)


## Solta da mão, passa por cima do banco e atravessa a cabine bem na sua frente. Fica no ar o tempo de alguém pegar.
func voa_isqueiro() -> void:
	if not _isqueiro:
		isqueiro()
	_isqueiro.set_meta("voa", true)
	_chama.visible = true                        # voa aceso
	_tampa.rotation.z = -2.0
	if _mao:
		_mao.stop()
	_isqueiro.position = Vector3(0.34, 1.30, 0.10)
	guiar(func(): return _isqueiro.global_position, 46.0, 5.0)
	_tw_isqueiro = _isqueiro.create_tween()
	_tw_isqueiro.tween_property(_isqueiro, "position", Vector3(0.14, 1.42, -0.36), 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	_tw_isqueiro.tween_property(_isqueiro, "position", Vector3(-0.02, 1.39, -0.42), 4.0)
	_isqueiro.create_tween().tween_property(_isqueiro, "rotation", Vector3(2.0, 5, 9), 4.4)
	await _pausa(0.35)


## Pegou: ele vem para a sua mão. Não pegou: cai e some embaixo do banco.
func fim_do_voo(pegou: bool) -> void:
	if not _isqueiro:
		return
	if _tw_isqueiro:
		_tw_isqueiro.kill()
	_tw_isqueiro = _isqueiro.create_tween()
	if pegou:
		_tw_isqueiro.tween_property(_isqueiro, "position", _isqueiro.position.lerp(Vector3(0.05, 1.30, -0.15), 0.8), 0.3).set_ease(Tween.EASE_OUT)
		_estalo.play()
		await _pausa(0.7)
	else:
		_tw_isqueiro.tween_property(_isqueiro, "position", Vector3(0.02, 0.45, -0.30), 0.45).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		_tw_isqueiro.tween_callback(_batida.play)
		await _pausa(0.9)
	_isqueiro.queue_free()
	_isqueiro = null
	await voltar()


## A casa aparece no para-brisa, depois do portão. Volta quando ela já está inteira na tela.
func avistar() -> void:
	mundo.ui.legenda("", "")
	virar_banco("")
	await ate(PORTAO - 3.0)
	limite = FIM
	_chegando = true
	inclinar(1.0, 1.4, 0.15)
	guiar(func(): return _perto_da_frente(ESCADA + Vector3(0, 1.6, 0), 0.24), 46.0, 4.0)
	await ate(PORTAO - 0.4)


## Um ponto na direção de "p", sem virar mais que "angulo" para o lado: na curva do pátio, a cabeça de Leroy taparia a casa.
func _perto_da_frente(p: Vector3, angulo: float) -> Vector3:
	var olho := mundo.jogador.camera.global_position
	var d := p - olho
	var f := frente()
	var a := clampf(wrapf(atan2(-d.x, -d.z) - atan2(-f.x, -f.z), -PI, PI), -angulo, angulo) + atan2(-f.x, -f.z)
	return olho + Vector3(-sin(a) * 10.0, 10.0 * d.y / Vector2(d.x, d.z).length(), -cos(a) * 10.0)


## Osvaldo acena da escada, uma vez e depois outra, igual. Volta quando ele baixou o braço da segunda.
func aceno() -> void:
	mundo.ui.legenda("", "")
	var o: Pessoa = mundo.pessoas["osvaldo"]
	await ate(PORTAO + 5.5)
	create_tween().tween_property(self, "_limpando", 0.0, 0.8)                     # nada passa na frente dele
	create_tween().tween_property(_luz_escada, "light_energy", 2.2, 1.0)
	inclinar(1.0, 0.8, 0.15)
	guiar(func(): return o.global_position + Vector3(0, 1.05, 0), 19.0, 3.5)
	await ate(PORTAO + 6.8)
	for k in 2:
		o.acenar()
		await _pausa(3.5 if k == 0 else 2.9)


## Já do lado de fora, com todo mundo em volta do carro.
func descer() -> void:
	await mundo.ui.escurecer(1.0, 0.7).finished
	if not _viva():
		return
	mundo.ui.legenda("", "")
	for k in 3:
		mundo.sons.toca("porta_destranca")
		await _pausa(0.35)
	_fora = true
	_mira = Callable()
	_carro.visible = false
	_mostrar_estacionado(true)
	mundo.cenas.corpos = {}
	mundo.cenas.olha_livre = false
	for p: String in AMIGOS:
		var q: Pessoa = mundo.pessoas[p]
		q.visible = true
		q.position = RODA[p]
		q.conversando = true
		q.alvo_olhar = Vector3(-3.3, 1.0, 16.2)  # uns para os outros
		q._virar_para(q.alvo_olhar, 1.0)
		if not completa:                         # e ninguém se vira para você
			mundo.cenas.corpos[p] = null
	_de_pe()
	aproximar(0.0, 0.01)
	await _pausa(0.2)
	mundo.ui.escurecer(0.0, 0.8)
	await _pausa(0.9)


func _de_pe() -> void:
	var j := mundo.jogador
	j.livre = false
	j.soltar_dedos()
	j.camera.position = Vector3(0, Jogador.ALTURA_OLHOS, 0)
	j.global_position = Mundo.CARRO + Vector3(1.2, 0.02, 4.2)
	j.velocity = Vector3.ZERO
	j.virar_para(-0.38, 0.03)


# ---------------------------------------------------------------- o carro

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
	var enfeite: Node3D = no.find_child("pendurico", true, false)
	if enfeite:
		enfeite.visible = false                  # balança bem na frente do que o para-brisa tem de mostrar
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
	_farois.light_energy = FAROL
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


## Do encosto até entre os bancos da frente, passando entre Caio e Agnes.
func _olho() -> Vector3:
	const A := Vector3(0, 1.25, 1.55)
	const B := Vector3(-0.19, 1.45, 0.75)
	const C := Vector3(-0.10, 1.41, 0.10)
	return A.lerp(B, _inclina).lerp(B.lerp(C, _inclina), _inclina)


func _mover() -> void:
	var d := _distancia(t)
	_carro.position = _curva.sample_baked(d)
	var adiante := _curva.sample_baked(minf(d + 1.0, _curva.get_baked_length()))
	var v := adiante - _carro.position
	if v.length() > 0.2:
		var yaw := atan2(-v.x, -v.z)
		var gira := wrapf(yaw - _carro.rotation.y, -PI, PI)
		_carro.rotation.y += gira
		_carro.rotation.x = atan2(v.y, Vector2(v.x, v.z).length()) - 0.03 * _freio * _freio      # a frente abaixa na freada
		mundo.jogador.rotation.y += gira         # o corpo vira junto com o carro
	var parado := t > PARADA
	_tremor = 0.0 if parado else (0.008 * sin(_rt * 21.0) + 0.012 * sin(_rt * 5.3)) * (0.3 + 0.7 * minf(_anda, 1.0)) * (1.0 - 0.6 * _inclina)
	mundo.jogador.global_position = _carro.global_transform * (_olho() + Vector3(0, _tremor - _baixa - Jogador.ALTURA_OLHOS, -0.1 * _freio * _freio))


## A velocidade que o carro quer agora (1 = normal).
func _ritmo() -> float:
	if t >= PARADA:                              # parado no pátio: só a conversa tira a gente do carro
		return clampf(FIM - 2.0 - t, 0.0, 1.0)
	if _parado:
		return 0.0
	var falta := limite - t
	if _para_em < INF:                           # tem um bicho na estrada e Kaio ainda não viu
		var m := _para_em - _distancia(t)
		return clampf((m - 0.9) / 1.2, 0.0, 0.8)
	if _feitos.has("solto"):                     # depois do susto, o que falta de estrada passa sem demora
		return clampf((PORTAO - t) / 8.0, 1.0, 1.4) * clampf(falta / 1.5, 0.0, 1.0)
	return clampf(falta / 26.0, 0.42, 1.0) * clampf(falta / 3.0, 0.0, 1.0)


func _uma_vez(quando: float, id: String) -> bool:
	if t >= quando and not _feitos.has(id):
		_feitos[id] = true
		return t < quando + 1.0                  # pulou? não toca tudo de uma vez
	return false


func _process(delta: float) -> void:
	if _saindo:
		return
	_rt += delta
	if saiu or t >= FIM:
		_sair()
		return
	if _fora:
		return
	_freio = move_toward(_freio, 0.0, delta * 0.9)
	var quer := _ritmo()
	_anda = move_toward(_anda, quer, delta * (3.2 if quer < _anda else 0.5))
	t += delta * _anda
	if _para_em < INF and _distancia(t) > _para_em:
		t = _para_em / _ate_o_portao * PORTAO
	_mover()
	for w in _limpadores:                        # 0 = deitado; sobe até o fim do arco
		w[0].basis = w[1] * Basis(Vector3.BACK, (0.5 - 0.5 * cos(_rt * 2.6)) * 1.3 * _limpando)
	if _varrida:
		_varrida.set_shader_parameter("varrido", fposmod(_rt * 2.6 - PI / 2, PI) / 2.6)
	_mexer_bancos(delta)
	_mexer_isqueiro()
	_mexer_cachorro(delta)
	mundo.pessoas["osvaldo"].alvo_olhar = mundo.jogador.camera.global_position
	if _uma_vez(PARADA - 7.6, "chega"):          # o som reduz, para no cascalho e desliga
		mundo.sons.toca("carro_chega")
	if _uma_vez(PARADA + 0.6, "parou"):
		create_tween().tween_property(_farois, "light_energy", 0.0, 0.4)
	_olhar_guiado(delta)


func _olhar_guiado(delta: float) -> void:
	if not _mira.is_valid():
		return
	var j := mundo.jogador
	var d: Vector3 = _mira.call() - j.camera.global_position
	var f := 1.0 - exp(-_pressa * delta)
	j.virar_para(lerp_angle(j.rotation.y, atan2(-d.x, -d.z), f), lerpf(j.camera.rotation.x, atan2(d.y, Vector2(d.x, d.z).length()), f))


func _mexer_bancos(delta: float) -> void:
	for n: String in _bancos:
		var b: Pessoa = _bancos[n]
		b.rotation.y = lerp_angle(b.rotation.y, PI + (VIRA[n] if n == _virado else 0.0), 1.0 - exp(-5.0 * delta))
		if n == _virado:
			b.alvo_olhar = mundo.jogador.camera.global_position
	if not _cao.is_empty():
		for n: String in _bancos:
			if n != _virado:
				_bancos[n].alvo_olhar = _cachorro.global_position
	elif _chegando:
		for n: String in _bancos:
			if n != "kaio":
				_bancos[n].alvo_olhar = mundo.pessoas["osvaldo"].olhos()
	if _cao.is_empty():
		_bancos["kaio"].alvo_olhar = Vector3.INF                  # quem dirige olha a estrada


func _mexer_isqueiro() -> void:
	if not _isqueiro or _isqueiro.has_meta("voa"):
		return
	if _punho:
		_isqueiro.global_position = _punho.global_position + Vector3(0, 0.045, 0)
	else:
		_isqueiro.position = MAO
	var c := fposmod(_rt, 1.9)                   # abre, acende, fecha
	var aberta := smoothstep(0.0, 0.12, c) * (1.0 - smoothstep(1.2, 1.3, c))
	if aberta > 0.5 != _chama.visible:
		_chama.visible = aberta > 0.5
		_estalo.play()
	_tampa.rotation.z = -2.0 * aberta
	_chama.scale = Vector3.ONE * (1.0 + 0.15 * sin(_rt * 23.0))


func _mexer_cachorro(delta: float) -> void:
	if _cao.is_empty():
		return
	var alvo := -4.6 if _cao["foge"] else 0.25   # para no meio da estrada, ofuscado; depois corre
	var v := 3.6 if _cao["foge"] else 1.05
	var x := move_toward(_cao["x"], alvo, v * delta)
	var correndo: bool = x != _cao["x"]
	_cao["x"] = x
	var z := _curva.sample_baked(_cao["s"]).z
	var barranco := 1.5 * smoothstep(3.7, 8.5, absf(x))
	var pulo := absf(sin(_rt * (13.0 if _cao["foge"] else 8.0))) * (0.07 if _cao["foge"] else 0.02) if correndo else 0.0
	_cachorro.position = Vector3(Exterior.estrada_x(z) + x, Exterior.chao(z) + barranco + pulo, z)
	var ate_nos := mundo.jogador.camera.global_position - _cachorro.position
	var gira := -PI / 2 if correndo else atan2(ate_nos.x, ate_nos.z)
	_cachorro.rotation.y = lerp_angle(_cachorro.rotation.y, gira, 1.0 - exp(-6.0 * delta))
	if _carro.position.z < z - 14.0:
		_cachorro.visible = false
		_cao = {}


func _sair() -> void:
	_saindo = true
	mundo.noite1.carro = null
	Estado.dar("abertura")
	if mundo.cenas.ativa != "":
		mundo.cenas.cancelar()
	mundo.cenas.corpos = {}
	mundo.cenas.olha_livre = false
	if completa:
		for n in mundo.get_children():               # a mensagem do nome ficou sem resposta
			if n is PedirNome:
				n.queue_free()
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
	mundo.jogador.camera.fov = mundo.jogador.campo_normal()
	_de_pe()
	if completa:
		await mundo.ui.titulo("A ÚLTIMA NOITE DO ANO")
	mundo.ui.escurecer(0.0, 2.0)
	acabou.emit()                                    # aqui o mundo já pôs todos nos lugares da hora
	var osvaldo: Pessoa = mundo.pessoas["osvaldo"]
	var canto := osvaldo.position
	osvaldo.position = ESCADA                        # estava na escada; volta andando para o canto dele
	osvaldo.ir([canto])
