class_name Sinuca
extends Node3D
## Uma partida curta de sinuca contra o Gustavo, em primeira pessoa.
## Quem encaçapar 3 primeiro vence. Encaçapou, joga de novo; a branca na caçapa passa a vez.
##
##     var s := Sinuca.new()
##     s.mundo = mundo
##     mundo.add_child(s)
##     var venceu := await s.jogar()
##
## Tudo que ela muda (câmera, bolas do modelo, pessoas, relógio, mouse) volta como estava.

signal acabou(venceu: bool)
## comecou, jogador_encacapou, gustavo_encacapou, jogador_errou, gustavo_errou, branca_caiu, desistiu
signal momento(nome: String)

const PANO := 0.765                          # altura do pano, medida no modelo
const PARA_VENCER := 3
const LIMITE_ROLANDO := 9.0
const NUMEROS := ["bola_branca", "bola_1", "bola_3", "bola_5", "bola_6", "bola_12"]
const CORES := [Color("#ece7d6"), Color("#e8b02c"), Color("#c9342a"), Color("#e0761f"), Color("#2f8f5b"), Color("#7a4aa0")]
## Branca primeiro. As outras saem daqui, com um pouco de acaso.
const ARRUMACAO := [Vector2(-0.62, 0.0), Vector2(0.86, -0.36), Vector2(0.40, 0.20), Vector2(0.10, -0.30), Vector2(0.72, 0.08), Vector2(-0.12, 0.36)]
const TACO_COMPRIDO := 0.71                  # do meio à ponta
const CURSO := 215.0                         # quanto o polegar puxa até a força toda
const PONTOS := 60
## Por onde o Gustavo anda em volta da mesa, e até onde a câmera pode recuar sem encostar em ninguém.
const ANEL := Vector2(1.66, 1.09)
const FORA := Vector2(2.32, 1.76)
const PERTO := Vector2(1.56, 0.99)            # encostado na mesa, para alcançar a branca

enum { PARADA, MIRA, BATENDO, ROLANDO, PENSA, FIM, SAINDO }

var mundo: Mundo
var semente := -1                            # >= 0 repete a mesma partida
var pontaria := 0.4                          # chance de o Gustavo mirar certo
var fis := Fisica.new()
var estado := PARADA
var vez := 0                                 # 0 você, 1 Gustavo
var placar := [[], []]                       # números das bolas que cada um encaçapou
var angulo := 0.0                            # para onde aponta o taco
var forca := 0.0
var tacadas := 0

var _rng := RandomNumberGenerator.new()
var _raiz := Node3D.new()
var _cam := Camera3D.new()
var _taco := MeshInstance3D.new()
var _bolas: Array[MeshInstance3D] = []
var _sombras := MultiMeshInstance3D.new()
var _linha := MultiMeshInstance3D.new()
var _rumo := MeshInstance3D.new()
var _fantasma := MeshInstance3D.new()
var _camada := CanvasLayer.new()
var _hud := Control.new()
var _montada := false
var _venceu := false
var _desistindo := false
var _sobra := 0.0
var _t := 0.0                                # tempo dentro do estado
var _queda := PackedFloat32Array([0, 0, 0, 0, 0, 0])
var _cam_de := Transform3D.IDENTITY
var _cam_fov := 60.0
var _cam_t := 1.0
var _cam_seg := 1.0
var _cam_alvo := Transform3D.IDENTITY
var _altura := 0.0                           # olhar mais de cima, arrastando na vertical
var _recuo := 0.0                            # do taco
var _recuo_de := 0.0
var _vel := 0.0
var _desde_som := 1.0
var _guardado := {}
var _gente := {}                             # Pessoa -> como estava
var _gustavo: Pessoa
var _pressa := 1.0                           # passo do Gustavo
var _dedos := {}                             # índice -> papel
var _puxou_de := 0.0
var _curso := CURSO
var _mouse_puxando := false
var _aviso := ""
var _ensina := true
# o que a mira encontrou
var _acha_bola := -1
var _acha_fim := Vector2.ZERO
var _acha_rumo := Vector2.ZERO


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	set_process(false)
	set_process_input(false)


## Joga do começo ao fim. Devolve true se o jogador venceu.
func jogar() -> bool:
	if estado != PARADA or mundo == null:
		return false
	_montar()
	momento.emit("comecou")
	if estado != PARADA:                         # alguém pode ter desistido no próprio sinal
		await acabou
	return _venceu


## Larga o taco agora: avisa "desistiu", devolve tudo e só então acaba.
func desistir() -> void:
	if estado == PARADA or _desistindo:
		return
	_desistindo = true                           # quem ouve o aviso pode chamar de novo
	momento.emit("desistiu")
	_desistindo = false
	_venceu = false
	_desmontar()


func jogando() -> bool:
	return estado != PARADA


# ---------------------------------------------------------------- montar e desmontar

func _montar() -> void:
	if not _montada:
		_construir()
	if semente >= 0:
		_rng.seed = semente
	else:
		_rng.randomize()
	var j := mundo.jogador
	var sala: Node3D = mundo.comodos._salas["jogos"]
	_guardado = {"livre": j.livre, "mouse": Input.mouse_mode, "relogio": Estado.correndo, "camera": get_viewport().get_camera_3d(), "nos": []}
	for n in ["bolas_sinuca", "taco"]:
		var no := sala.find_child(n, true, false) as Node3D
		for m: Node3D in no.find_children("*", "MeshInstance3D", true, false) if no else []:
			_guardado["nos"].append([m, m.visible])     # as malhas: o nó de fora, Comodos liga e desliga
			m.visible = false
	var som: Node = mundo.sons._tocadores.get("bolas")
	_guardado["som"] = som.volume_db if som else 0.0
	_guardado["celular"] = mundo.celular != null and mundo.celular.get("_botao_ligado") == true
	if _guardado["celular"]:
		mundo.celular.mostrar_botao(false)
	Estado.correndo = false                      # a noite espera a partida
	j.livre = false
	j.soltar_dedos()
	if j.no_pc:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

	_gustavo = mundo.pessoas.get("gustavo")
	if _gustavo:
		_receber(_gustavo)
		mundo.taco.da_partida = true
		mundo.taco.descansar()
		if not _gustavo.visible or Comodos.de(_gustavo.position) != "jogos":
			_gustavo.position = Vector3(-10.85, 0, -7.0)
			_gustavo.visible = true
	_abrir_espaco()

	placar = [[], []]
	tacadas = 0
	vez = 0
	forca = 0.0
	_altura = 0.0
	_aviso = ""
	_ensina = true
	_venceu = false
	_queda.fill(0.0)
	fis.zerar()
	for i in Fisica.N:
		var p: Vector2 = ARRUMACAO[i]
		if i > 0:
			p += Vector2(_rng.randf_range(-0.05, 0.05), _rng.randf_range(-0.05, 0.05))
			if _rng.randf() < 0.5 and i in [1, 3]:
				p.y = -p.y
			p = fis.vaga(i, p)
		fis.p[i] = p
		_bolas[i].visible = true
		_bolas[i].basis = Basis.from_euler(Vector3(_rng.randf() * TAU, _rng.randf() * TAU, _rng.randf() * TAU))
	_raiz.visible = true
	_camada.visible = true
	_hud.modulate.a = 0.0
	set_process(true)
	set_process_input(true)
	var de := get_viewport().get_camera_3d()
	_cam.global_transform = de.global_transform if de else j.camera.global_transform
	_cam.fov = de.fov if de else j.camera.fov
	_cam.make_current()
	_passar_vez(0, 1.3)
	_por_bolas(0.0)


func _desmontar() -> void:
	estado = PARADA
	mundo.taco.da_partida = false
	set_process(false)
	set_process_input(false)
	_dedos.clear()
	_mouse_puxando = false
	_raiz.visible = false
	_camada.visible = false
	for x: Array in _guardado.get("nos", []):
		if is_instance_valid(x[0]):
			x[0].visible = x[1]
	for q: Pessoa in _gente:
		if is_instance_valid(q):
			var g: Dictionary = _gente[q]
			q.position = g["pos"]
			q.rotation.y = g["giro"]
			q.visible = g["visivel"]
			q.ocupada = g["ocupada"]
			q.alvo_olhar = g["olhar"]
			q.ir(g["caminho"])
	_gente.clear()
	mundo.sons.volume("bolas", _guardado["som"])
	if _guardado["celular"]:
		mundo.celular.mostrar_botao(true)
	Estado.correndo = _guardado["relogio"]
	Input.mouse_mode = _guardado["mouse"]
	var c: Camera3D = _guardado["camera"] if is_instance_valid(_guardado["camera"]) else mundo.jogador.camera
	_cam.clear_current(false)
	c.make_current()
	mundo.jogador.soltar_dedos()
	mundo.jogador.livre = _guardado["livre"]
	acabou.emit(_venceu)


func _exit_tree() -> void:
	if estado != PARADA and is_instance_valid(mundo) and mundo.is_inside_tree() and not mundo.is_queued_for_deletion():
		desistir()


## Os nós são feitos uma vez só e ficam escondidos entre uma partida e outra.
func _construir() -> void:
	_montada = true
	var sala: Node3D = mundo.comodos._salas["jogos"]
	var mesa: Node3D = sala.find_child("mesa_sinuca", true, false)
	add_child(_raiz)
	_raiz.global_transform = Transform3D(mesa.global_basis.orthonormalized(), mesa.global_position) if mesa else Transform3D(Basis.IDENTITY, Vector3(-8.9, 0, -7.3))
	var modelo: Node3D = sala.find_child("bolas_sinuca", true, false)
	for i in Fisica.N:
		var b := MeshInstance3D.new()
		var orig: MeshInstance3D = modelo.find_child(NUMEROS[i], true, false) if modelo else null
		if orig:                                 # a mesma malha e o mesmo material das bolas da mesa
			b.mesh = orig.mesh
			b.material_override = orig.get_active_material(0)
		else:
			b.mesh = _esfera(Fisica.R, 20, 10)
			b.material_override = _material(CORES[i], false)
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_raiz.add_child(b)
		_bolas.append(b)

	var taco_modelo: Node = sala.find_child("taco", true, false)
	var tm: Array = taco_modelo.find_children("*", "MeshInstance3D", true, false) if taco_modelo else []
	if not tm.is_empty():
		_taco.mesh = tm[0].mesh
		_taco.material_override = tm[0].get_active_material(0)
		_taco.set_meta("eixo", 0.0078)           # a ponta, acima da origem do modelo
	else:
		var c := CylinderMesh.new()
		c.top_radius = 0.006
		c.bottom_radius = 0.014
		c.height = TACO_COMPRIDO * 2.0
		c.radial_segments = 10
		_taco.mesh = c
		_taco.material_override = _material(Color("#8a5a2e"), false)
	_taco.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_raiz.add_child(_taco)

	# a sombra de contato de todas as bolas, num desenho só
	var g := Gradient.new()
	g.set_color(0, Color(0, 0, 0, 0.62))
	g.set_color(1, Color(0, 0, 0, 0.0))
	g.add_point(0.38, Color(0, 0, 0, 0.45))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	gt.width = 64
	gt.height = 64
	var ms := _material(Color.WHITE, true)
	ms.albedo_texture = gt
	_muitos(_sombras, Vector2(0.088, 0.088), ms, Fisica.N)
	_sombras.multimesh.visible_instance_count = Fisica.N
	var ml := _material(Color(Interface.CLARO, 0.62), true)
	_muitos(_linha, Vector2(0.016, 0.0055), ml, PONTOS)
	var q := PlaneMesh.new()
	q.size = Vector2(1.0, 0.006)
	_rumo.mesh = q
	_rumo.material_override = _material(Color(Interface.CLARO, 0.85), true)
	_rumo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_raiz.add_child(_rumo)
	_fantasma.mesh = _esfera(Fisica.R, 20, 10)
	_fantasma.material_override = _material(Color(Interface.CLARO, 0.34), true)
	_fantasma.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_raiz.add_child(_fantasma)

	_cam.near = 0.04
	_cam.far = mundo.jogador.camera.far
	_cam.cull_mask = mundo.jogador.camera.cull_mask
	_raiz.add_child(_cam)
	_camada.layer = 0                            # por baixo das legendas e do menu de pausa
	add_child(_camada)
	_hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud.draw.connect(_desenhar)
	_camada.add_child(_hud)


func _esfera(r: float, lados: int, aneis: int) -> SphereMesh:
	var e := SphereMesh.new()
	e.radius = r
	e.height = r * 2.0
	e.radial_segments = lados
	e.rings = aneis
	return e


func _material(cor: Color, luz_propria: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.roughness = 0.28
	if luz_propria:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.disable_fog = true
	return m


func _muitos(no: MultiMeshInstance3D, tam: Vector2, m: Material, quantos: int) -> void:
	var q := PlaneMesh.new()
	q.size = tam
	q.material = m
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = q
	mm.instance_count = quantos
	mm.custom_aabb = AABB(Vector3(-1.3, PANO - 0.05, -0.75), Vector3(2.6, 0.2, 1.5))
	no.multimesh = mm
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_raiz.add_child(no)


# ---------------------------------------------------------------- quem está na sala

func _receber(q: Pessoa) -> void:
	_gente[q] = {"pos": q.position, "giro": q.rotation.y, "visivel": q.visible, "ocupada": q.ocupada, "olhar": q.alvo_olhar, "caminho": q._caminho.duplicate()}
	q.ocupada = true
	q.ir([])


## Quem está encostado na mesa dá um passo para trás: a câmera precisa caber ali.
func _abrir_espaco() -> void:
	for q: Pessoa in mundo.pessoas.values():
		if not q.visible or Comodos.de(q.position) != "jogos" or (q != _gustavo and q.andando()):
			continue
		var p := _na_mesa(q.position)
		if absf(p.x) < FORA.x - 0.01 and absf(p.y) < FORA.y - 0.01:
			if not _gente.has(q):
				_receber(q)
			q.ir([_no_mundo(_para_fora(p, q))])


## O lugar de espera mais perto de p, fora do alcance da câmera e longe dos outros.
func _para_fora(p: Vector2, quem: Pessoa) -> Vector2:
	var por_x := FORA.x - absf(p.x) < FORA.y - absf(p.y)
	var s := Vector2(1.0 if p.x >= 0.0 else -1.0, 1.0 if p.y >= 0.0 else -1.0)
	var fim := Vector2(s.x * FORA.x, p.y) if por_x else Vector2(p.x, s.y * FORA.y)
	var ao_longo := Vector2(0, 1) if por_x else Vector2(1, 0)
	for passo in [0.0, 0.7, -0.7, 1.4, -1.4]:
		var c: Vector2 = fim + ao_longo * passo
		if mundo.pessoas.values().all(func(o: Pessoa): return o == quem or not o.visible or _na_mesa(o.position).distance_to(c) > 0.6):
			return c
	return fim


func _na_mesa(p: Vector3) -> Vector2:
	var l := _raiz.global_transform.affine_inverse() * p
	return Vector2(l.x, l.z)


func _no_mundo(p: Vector2) -> Vector3:
	var g := _raiz.global_transform * Vector3(p.x, 0, p.y)
	return Vector3(g.x, 0, g.z)


## Caminho em volta da mesa, pelo lado mais curto.
func _dar_a_volta(de: Vector2, para: Vector2) -> Array:
	var total := 4.0 * (ANEL.x + ANEL.y)
	var a := _no_anel(de)
	var b := _no_anel(para)
	var frente := fposmod(b - a, total)
	var sentido := 1.0 if frente <= total * 0.5 else -1.0
	var dist := frente if sentido > 0.0 else total - frente
	var cantos := [2.0 * ANEL.x, 2.0 * (ANEL.x + ANEL.y), 4.0 * ANEL.x + 2.0 * ANEL.y, total]
	var pontos := []
	for c: float in cantos:
		var d := fposmod((c - a) * sentido, total)
		if d < dist:
			pontos.append([d, c])
	pontos.sort_custom(func(x, y): return x[0] < y[0])
	var caminho := [_no_mundo(_do_anel(a))]
	for x: Array in pontos:
		caminho.append(_no_mundo(_do_anel(x[1])))
	caminho.append(_no_mundo(para))
	return caminho


## Posição ao longo do retângulo do anel, do canto (-x, -z) no sentido (+x, -z).
func _no_anel(p: Vector2) -> float:
	var q := p.clamp(-ANEL, ANEL)
	if ANEL.x - absf(q.x) < ANEL.y - absf(q.y):
		return 2.0 * ANEL.x + (q.y + ANEL.y) if q.x > 0.0 else 4.0 * ANEL.x + 2.0 * ANEL.y + (ANEL.y - q.y)
	return q.x + ANEL.x if q.y < 0.0 else 2.0 * (ANEL.x + ANEL.y) + (ANEL.x - q.x)


func _do_anel(s: float) -> Vector2:
	s = fposmod(s, 4.0 * (ANEL.x + ANEL.y))
	if s < 2.0 * ANEL.x:
		return Vector2(s - ANEL.x, -ANEL.y)
	s -= 2.0 * ANEL.x
	if s < 2.0 * ANEL.y:
		return Vector2(ANEL.x, s - ANEL.y)
	s -= 2.0 * ANEL.y
	if s < 2.0 * ANEL.x:
		return Vector2(ANEL.x - s, ANEL.y)
	return Vector2(-ANEL.x, ANEL.y - (s - 2.0 * ANEL.x))


func _andar_ate(caminho: Array, seg: float) -> void:
	var d := 0.0
	var antes := _gustavo.position
	for p: Vector3 in caminho:
		d += antes.distance_to(p)
		antes = p
	_pressa = clampf(d / maxf(seg, 0.1) / Pessoa.PASSO, 1.0, 1.75)
	_gustavo.ir(caminho)


# ---------------------------------------------------------------- a partida

func _passar_vez(de_quem: int, seg := 0.9) -> void:
	vez = de_quem
	_t = 0.0
	forca = 0.0
	_dedos.clear()
	_mouse_puxando = false
	_abrir_espaco()
	if vez == 0:
		estado = MIRA
		_altura = 0.0
		_recuo = 0.0
		var perto := fis.mais_perto()
		angulo = (fis.p[perto] - fis.p[0]).angle() if perto > 0 else 0.0
		_mirar()
	else:
		estado = PENSA
		_escolher()
	_mover_camera(seg)
	_hud.queue_redraw()


## O taco encostou na branca.
func _bater(vel: float) -> void:
	tacadas += 1
	if vez == 0:
		_ensina = false
	fis.tacada(Vector2.from_angle(angulo), vel)
	estado = ROLANDO
	_t = 0.0
	_sobra = 0.0
	_aviso = ""
	_mostrar_mira(false)
	if vez == 0:
		_mover_camera(0.8)
	_hud.queue_redraw()


func _soltar_taco() -> void:
	_vel = lerpf(0.35, 4.3, pow(forca, 1.6))
	_recuo_de = _recuo
	estado = BATENDO
	_t = 0.0
	_mostrar_mira(false)


func _parou() -> void:
	var branca := fis.viva[0] == 0
	var caiu := false
	for i in range(1, Fisica.N):
		if fis.caiu[i] == 1:
			caiu = true
			placar[vez].append(i)
	fis.caiu.fill(0)
	if branca:
		fis.viva[0] = 1
		fis.p[0] = fis.vaga(0, ARRUMACAO[0])
		_queda[0] = 0.0
		_bolas[0].visible = true
		_aviso = "A branca caiu"
	var quem: String = ["jogador", "gustavo"][vez]
	if caiu:
		momento.emit(quem + "_encacapou")
	if branca:
		momento.emit("branca_caiu")
	elif not caiu:
		momento.emit(quem + "_errou")
	if estado != ROLANDO:                        # desistiram no meio do sinal
		return
	for q in 2:
		if placar[q].size() >= PARA_VENCER:
			_venceu = q == 0
			_aviso = "Você venceu" if _venceu else "Gustavo venceu"
			estado = FIM
			_t = 0.0
			if _gustavo:
				var casa := _na_mesa(_gente[_gustavo]["pos"])
				_andar_ate(_dar_a_volta(_na_mesa(_gustavo.position), casa), 2.6)
			_mover_camera(1.0)
			_hud.queue_redraw()
			return
	_passar_vez(vez if caiu and not branca else 1 - vez)


# ---------------------------------------------------------------- o Gustavo joga

## A melhor tacada, com o erro de gente dele.
func sortear_tacada() -> void:
	var t := melhor_tacada(_rng.randf() * 0.5)
	_vel = t[1]
	angulo = t[0]
	if t[2] and _rng.randf() > pontaria:
		# erra por pouco: a bola passa raspando na boca da caçapa
		var lado := 1.0 if _rng.randf() < 0.5 else -1.0
		angulo += lado * _rng.randf_range(1.5, 2.9) * float(t[3])
		_vel *= _rng.randf_range(0.9, 1.2)
	elif not t[2]:
		angulo += _rng.randfn(0.0, 0.02)


func _escolher() -> void:
	sortear_tacada()
	_mirar()
	_mostrar_mira(false)
	if _gustavo == null:
		return
	# ele vai até atrás do taco, do lado de fora da mesa
	var d := Vector2.from_angle(angulo)
	var atras := fis.p[0]
	while absf(atras.x) < ANEL.x and absf(atras.y) < ANEL.y:
		atras -= d * 0.02
	var lugar := _do_anel(_no_anel(atras - d.orthogonal() * 0.18)) * PERTO / ANEL      # o taco passa pela mão direita
	_andar_ate(_dar_a_volta(_na_mesa(_gustavo.position), lugar), 2.1)


## [ângulo, velocidade, tem bola para encaçapar, folga do ângulo]. Só geometria; `acaso` muda a preferência.
func melhor_tacada(acaso := 0.0) -> Array:
	var c := fis.p[0]
	var melhor := -INF
	var r := [0.0, 1.6, false, 0.0]
	for i in range(1, Fisica.N):
		if fis.viva[i] == 0:
			continue
		var b := fis.p[i]
		for k in 6:
			var folga := fis.folga(b, k)
			if folga < 0.004:
				continue
			var d := (Fisica.BOCAS[k] - b).normalized()
			var alvo := b - d * Fisica.R * 2.0
			var e := (alvo - c)
			var corte := e.normalized().dot(d)
			if corte < 0.3 or absf(alvo.x) > Fisica.MX - Fisica.R or absf(alvo.y) > Fisica.MZ - Fisica.R:
				continue
			if not fis.livre(c, alvo, 0, i) or not fis.livre(b, Fisica.BOCAS[k], i, 0):
				continue
			var ate := b.distance_to(Fisica.BOCAS[k])
			# quanto o ângulo do taco pode errar e a bola ainda entrar
			var margem := folga / maxf(ate, 0.05) * Fisica.R * 2.0 * corte / maxf(e.length(), 0.06)
			var nota := log(margem) + _rng.randf() * acaso
			if nota > melhor:
				melhor = nota
				var chega := sqrt(0.36 + 1.1 * ate) * 1.4 / (corte * 0.97)
				r = [e.angle(), clampf(sqrt(chega * chega + 1.1 * e.length()) * 1.4, 1.0, 4.0), true, margem]
	if not r[2]:
		var perto := fis.mais_perto()
		if perto > 0:
			r[0] = (fis.p[perto] - c).angle()
	return r


# ---------------------------------------------------------------- a cada quadro

func _process(delta: float) -> void:
	_t += delta
	_desde_som += delta
	if mundo.jogador.livre:                      # outra coisa devolveu o andar no meio da partida
		mundo.jogador.livre = false
	if _gustavo and _gustavo.andando() and _pressa > 1.0:
		_gustavo._process(delta * (_pressa - 1.0))
	match estado:
		MIRA:
			_recuo = lerpf(_recuo, forca, minf(18.0 * delta, 1.0))
		PENSA:
			# anda, pensa um instante, puxa o taco e bate
			var pronto := _gustavo == null or not _gustavo.andando()
			if _t > 1.3 and pronto and (_gustavo == null or mundo.taco.pronto()) or _t > 4.2:
				estado = BATENDO
				_t = 0.0
				_recuo_de = 0.0
		BATENDO:
			var puxa := 0.0 if vez == 0 else 0.55
			if _t < puxa:
				_recuo = smoothstep(0.0, 1.0, _t / puxa) * clampf(_vel / 4.0, 0.25, 0.8)
				_recuo_de = _recuo
			else:
				var f := clampf((_t - puxa) / 0.075, 0.0, 1.0)
				_recuo = _recuo_de * (1.0 - f * f)
				if f >= 1.0:
					_bater(_vel)
		ROLANDO:
			_rolar(delta)
		FIM:
			if _t > 2.4:
				estado = SAINDO
				_t = 0.0
				_mover_camera(0.9)
		SAINDO:
			if _t >= 0.95:
				_desmontar()
				return
	if _gustavo and not _gustavo.andando():
		var olha := _no_mundo(Vector2.ZERO)
		if vez == 1 and estado != FIM:           # de frente para a jogada
			olha = _gustavo.position + _no_mundo(Vector2.from_angle(angulo)) - _no_mundo(Vector2.ZERO)
		_gustavo._virar_para(olha, 7.0 * delta)
	for q: Pessoa in _gente:
		if q != _gustavo and is_instance_valid(q) and not q.andando():
			q._virar_para(_no_mundo(Vector2.ZERO), 4.0 * delta)
	_hud.modulate.a = move_toward(_hud.modulate.a, 0.0 if estado == SAINDO else 1.0, 2.5 * delta)
	_por_taco()
	_por_camera(delta)


func _rolar(delta: float) -> void:
	_sobra = minf(_sobra + delta, 0.1)           # aparelho engasgado: a bola fica lenta, não pula
	var andou := 0.0
	while _sobra >= Fisica.DT and not fis.parada:
		fis.passo()
		_sobra -= Fisica.DT
		andou += Fisica.DT
	if fis.choque > 0.3 and _desde_som > 0.09:
		mundo.sons.volume("bolas", float(_guardado["som"]) + lerpf(-13.0, 1.0, clampf(fis.choque / 2.4, 0.0, 1.0)))
		mundo.sons.toca("bolas")
		_desde_som = 0.0
	fis.choque = 0.0
	if _t > LIMITE_ROLANDO:
		fis.parar()
	_por_bolas(andou)
	var caindo := false
	for i in Fisica.N:
		if fis.viva[i] == 0 and _queda[i] < 1.0:
			caindo = true
			_queda[i] = minf(_queda[i] + delta / 0.24, 1.0)
	if fis.parada and not caindo and _t > 0.5:
		_parou()
		if estado != PARADA:
			_por_bolas(0.0)


## Bolas e sombras onde a física diz.
func _por_bolas(andou: float) -> void:
	var mm := _sombras.multimesh
	for i in Fisica.N:
		var p := fis.p[i]
		var no := _bolas[i]
		var y := PANO + Fisica.R
		if fis.viva[i] == 0:                     # some pela boca escura da caçapa
			y -= _queda[i] * _queda[i] * 0.1
			no.visible = _queda[i] < 1.0
		no.position = Vector3(p.x, y, p.y)
		var g := fis.u[i]
		var quanto := g.length() * andou / Fisica.R
		if quanto > 0.0001:
			no.basis = (Basis(Vector3(g.y, 0, -g.x).normalized(), quanto) * no.basis).orthonormalized()
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * (1.0 if fis.viva[i] == 1 else 0.0)), Vector3(p.x, PANO + 0.0017, p.y)))


func _por_taco() -> void:
	var guardou := 1.0 if estado != ROLANDO else 1.0 - smoothstep(0.25, 0.5, _t)
	_taco.visible = guardou > 0.0 and estado in [MIRA, BATENDO, ROLANDO, PENSA] and not (estado == PENSA and _t < 0.9)
	var dele := _gustavo != null and vez == 1    # o taco dele é outro, e está nas mãos dele
	_taco.visible = _taco.visible and not dele
	if not (_taco.visible or dele):
		mundo.taco.descansar()
		return
	var d := Vector2.from_angle(angulo)
	# mais inclinado quando a branca está colada na tabela, para o cabo passar por cima
	var ate := fis.ate_a_tabela(fis.p[0], -d)
	var sobe := clampf(atan2(0.052, maxf(ate, 0.001)), deg_to_rad(4.5), deg_to_rad(17.0))
	var o := fis.saiu if estado == ROLANDO else fis.p[0]
	var tras := Fisica.R + 0.012 + _recuo * 0.24
	if estado == ROLANDO:
		tras = Fisica.R - 0.05 * smoothstep(0.0, 0.08, _t) + 0.4 * smoothstep(0.15, 0.5, _t)
	var eixo := Vector3(d.x * cos(sobe), -sin(sobe), d.y * cos(sobe))
	var ponta := Vector3(o.x, PANO + Fisica.R + 0.004, o.y) - eixo * tras
	if dele:
		if estado == PENSA or estado == BATENDO or estado == ROLANDO and _t < 0.9:
			mundo.taco.mirar(_raiz.global_transform * ponta, _raiz.global_basis * eixo)
		else:
			mundo.taco.descansar()
		return
	_taco.basis = _base_do_taco(eixo)
	_taco.position = ponta - eixo * TACO_COMPRIDO - _taco.basis.y * float(_taco.get_meta("eixo", 0.0))


## O modelo do taco deita no eixo x.
func _base_do_taco(eixo: Vector3) -> Basis:
	var lado := eixo.cross(Vector3.UP).normalized()
	if _taco.mesh is CylinderMesh:
		return Basis(lado, eixo, lado.cross(eixo))
	return Basis(eixo, lado.cross(eixo), lado)


# ---------------------------------------------------------------- câmera

func _mover_camera(seg: float) -> void:
	_cam_de = _cam.global_transform
	_cam_fov = _cam.fov
	_cam_t = 0.0
	_cam_seg = seg
	if vez == 1 or estado == FIM:
		_cam_alvo = _de_lado()


func _por_camera(delta: float) -> void:
	_cam_t = minf(_cam_t + delta / _cam_seg, 1.0)
	var fov := mundo.jogador.campo_normal() - 8.0
	var alvo := _cam_alvo
	if estado == SAINDO:
		var c: Camera3D = _guardado["camera"] if is_instance_valid(_guardado["camera"]) else mundo.jogador.camera
		alvo = c.global_transform
		fov = c.fov
	elif vez == 0 and estado != FIM:
		alvo = _atras_da_branca()
	var f := smoothstep(0.0, 1.0, _cam_t)
	_cam.global_transform = _cam_de.interpolate_with(alvo, f) if f < 1.0 else alvo
	_cam.fov = lerpf(_cam_fov, fov, f)


func _atras_da_branca() -> Transform3D:
	var d := Vector2.from_angle(angulo)
	var rolando := estado == ROLANDO
	var o := fis.saiu if rolando else fis.p[0]
	var alto := 0.36 + 0.42 * _altura + (0.26 if rolando else 0.0)
	var tras := 0.74 - 0.16 * _altura
	var olho := Vector3(o.x - d.x * tras, PANO + alto, o.y - d.y * tras)
	var mira := Vector3(o.x + d.x * 0.42, PANO + 0.02, o.y + d.y * 0.42)
	return _raiz.global_transform * Transform3D(Basis.IDENTITY, olho).looking_at(mira)


## De um canto da sala, do lado oposto ao do Gustavo, sem ninguém na frente.
func _de_lado() -> Transform3D:
	var g := Vector2(-FORA.x, 0.3)
	if _gustavo:
		g = _na_mesa(_gustavo._caminho[-1] if _gustavo.andando() else _gustavo.position)
	var melhor := -INF
	var fica := Vector2(1.7, -1.7)
	for c: Vector2 in [Vector2(1.75, -1.75), Vector2(-1.75, -1.75), Vector2(1.75, 1.75), Vector2(-1.75, 1.75)]:
		var nota := c.normalized().dot(-g.normalized())
		for q: Pessoa in mundo.pessoas.values():
			if q == _gustavo or not q.visible:
				continue
			var p := _na_mesa(q.position)
			if p.distance_to(c) < 0.75:
				nota -= 3.0
			elif p.distance_to(c) < 2.1 and absf((p - c).angle_to(g * 0.42 - c)) < 0.95:
				nota -= 1.0                      # de costas, enchendo a tela
			elif Geometry2D.get_closest_point_to_segment(p, c, g * 0.8).distance_to(p) < 0.45:
				nota -= 1.5
		if nota > melhor:
			melhor = nota
			fica = c
	var meio := g * 0.42
	return _raiz.global_transform * Transform3D(Basis.IDENTITY, Vector3(fica.x, 1.58, fica.y)).looking_at(Vector3(meio.x, 0.86, meio.y))


# ---------------------------------------------------------------- mira

func _mostrar_mira(sim: bool) -> void:
	_linha.visible = sim
	_fantasma.visible = sim
	_rumo.visible = sim and _acha_bola > 0


## Linha até a primeira bola ou tabela, a bola fantasma e o rumo de quem ela acerta.
func _mirar() -> void:
	angulo = wrapf(angulo, -PI, PI)
	var o := fis.p[0]
	var d := Vector2.from_angle(angulo)
	_acha_bola = fis.primeira(o, d)
	var dist := fis.achou
	_acha_fim = o + d * dist
	var n := 0
	var passo := 0.036
	var s := Fisica.R + 0.03
	var base := Basis(Vector3.UP, -angulo)
	while s < dist - Fisica.R - 0.006 and n < PONTOS:
		_linha.multimesh.set_instance_transform(n, Transform3D(base, Vector3(o.x + d.x * s, PANO + 0.0024, o.y + d.y * s)))
		s += passo
		n += 1
	_linha.multimesh.visible_instance_count = n
	_fantasma.position = Vector3(_acha_fim.x, PANO + Fisica.R, _acha_fim.y)
	if _acha_bola > 0:
		var b := fis.p[_acha_bola]
		_acha_rumo = (b - _acha_fim).normalized()
		var compr := 0.12 + 0.2 * maxf(d.dot(_acha_rumo), 0.0)
		var meio := b + _acha_rumo * (Fisica.R + 0.012 + compr * 0.5)
		_rumo.transform = Transform3D(Basis(Vector3.UP, -_acha_rumo.angle()).scaled_local(Vector3(compr, 1, 1)), Vector3(meio.x, PANO + 0.0026, meio.y))
		# fica âmbar quando a bola atingida tem o caminho da caçapa
		var cor: Color = Interface.AMBAR if fis.vai_cair(_acha_bola, _acha_rumo) else Interface.CLARO
		(_rumo.material_override as StandardMaterial3D).albedo_color = Color(cor, 0.9)
	_mostrar_mira(true)


func _girar(rel: Vector2, escala: float, fino := false) -> void:
	# devagar é fino, rápido dá a volta na mesa
	var g := lerpf(0.0005, 0.0034, clampf(absf(rel.x) / 26.0, 0.0, 1.0)) * escala * (0.2 if fino else 1.0)
	angulo += rel.x * g
	if absf(rel.y) > absf(rel.x):                # na vertical, olha mais de cima
		_altura = clampf(_altura + rel.y * 0.0025 * escala, 0.0, 1.0)
	_mirar()


# ---------------------------------------------------------------- dedos e mouse

func _botao_sair() -> Rect2:
	return Rect2(44, 28, 132, 60)


## O trilho da força: [topo, base] em x fixo, ao alcance do polegar direito.
func _trilho() -> Array:
	var s := _hud.size
	var topo := s.y * 0.40
	return [Vector2(s.x - 104, topo), Vector2(s.x - 104, topo + CURSO)]


func _papel(pos: Vector2) -> String:
	var s := _hud.size
	if _botao_sair().grow(14).has_point(pos):
		return "sair"
	if pos.x > s.x - 220.0 and pos.y > s.y * 0.24:
		return "forca"
	return "mira"


func _input(ev: InputEvent) -> void:
	if mundo.celular and mundo.celular.aberto():
		return
	if ev is InputEventMouse and ev.device == InputEvent.DEVICE_ID_EMULATION:
		get_viewport().set_input_as_handled()    # o clique falso que o Godot cria para cada toque
		return
	if estado == FIM and _t > 0.4 and Cenas._aperto(ev):     # já viu quem venceu
		_t = 3.0
		get_viewport().set_input_as_handled()
		return
	if ev is InputEventScreenTouch:
		mundo.jogador.no_pc = false
		_toque(ev)
	elif ev is InputEventScreenDrag:
		_arrasto(ev)
	elif ev is InputEventMouse:
		_mouse(ev)
	elif ev is InputEventKey:
		if ev.pressed and not ev.echo and Cenas.tecla_de(ev) == KEY_ESCAPE:
			get_viewport().set_input_as_handled()
			desistir()
			return
	else:
		return
	if is_inside_tree():
		get_viewport().set_input_as_handled()


func _toque(ev: InputEventScreenTouch) -> void:
	if ev.pressed:
		var papel := _papel(ev.position)
		if papel != "sair" and (estado != MIRA or papel in _dedos.values()):
			return
		_dedos[ev.index] = papel
		if papel == "forca":
			_puxou_de = ev.position.y
			# quem começou perto da borda de baixo ainda alcança a força toda
			_curso = clampf(_hud.size.y - 30.0 - ev.position.y, 90.0, CURSO)
			forca = 0.0
	elif _dedos.has(ev.index):
		var papel: String = _dedos[ev.index]
		_dedos.erase(ev.index)
		if papel == "sair" and not ev.canceled and _papel(ev.position) == "sair":
			desistir()
			return
		if papel == "forca":
			_soltou(ev.canceled)
	_hud.queue_redraw()


func _arrasto(ev: InputEventScreenDrag) -> void:
	if estado != MIRA:
		return
	match _dedos.get(ev.index, ""):
		"mira":
			_girar(ev.relative, 1.0)
		"forca":
			forca = _de_puxada((ev.position.y - _puxou_de) / _curso)
			_hud.queue_redraw()


## O começo do curso não conta: é onde se solta para desistir da tacada.
func _de_puxada(f: float) -> float:
	return clampf((f - 0.07) / 0.93, 0.0, 1.0)


func _soltou(cancelou: bool) -> void:
	if estado == MIRA and forca > 0.0 and not cancelou:
		_soltar_taco()
	else:
		forca = 0.0
	_hud.queue_redraw()


func _mouse(ev: InputEventMouse) -> void:
	if ev is InputEventMouseButton:
		var b := ev as InputEventMouseButton
		if b.pressed and b.button_index == MOUSE_BUTTON_LEFT and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			if _papel(b.position) == "sair":
				desistir()
				return
			mundo.jogador.no_pc = true
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			return
		if estado != MIRA:
			return
		match b.button_index:
			MOUSE_BUTTON_LEFT:
				if b.pressed:
					_mouse_puxando = true
					_puxou_de = 0.0
					forca = 0.0
				elif _mouse_puxando:
					_mouse_puxando = false
					_soltou(false)
			MOUSE_BUTTON_RIGHT:
				_mouse_puxando = false
				_soltou(true)
			MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
				if b.pressed:
					angulo += deg_to_rad(0.08) * (-1.0 if b.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0)
					_mirar()
	elif ev is InputEventMouseMotion and estado == MIRA:
		if _mouse_puxando:
			_puxou_de = clampf(_puxou_de + ev.relative.y, 0.0, CURSO * 1.1)
			forca = _de_puxada(_puxou_de / CURSO)
			_hud.queue_redraw()
		elif Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			_girar(ev.relative, 0.6, ev.shift_pressed)


func _notification(o: int) -> void:
	if o == NOTIFICATION_APPLICATION_PAUSED or o == NOTIFICATION_PAUSED:
		_dedos.clear()                           # os dedos não voltam de outro app
		_mouse_puxando = false
		forca = 0.0
	elif o == NOTIFICATION_UNPAUSED and estado != PARADA and mundo.jogador.no_pc:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


# ---------------------------------------------------------------- na tela

func _desenhar() -> void:
	var s := _hud.size
	var fonte := ThemeDB.fallback_font
	# placar: três bolinhas de cada um, da cor das que caíram
	for q in 2:
		var lado := -1.0 if q == 0 else 1.0
		var meu := vez == q and estado != FIM and estado != SAINDO
		var cor := Interface.AMBAR if meu else Color(Interface.CLARO, 0.62)
		for i in PARA_VENCER:
			var c := Vector2(s.x / 2 + lado * (26 + i * 27), 50)
			if q == 0:
				c.x = s.x / 2 - 26 - (PARA_VENCER - 1 - i) * 27
			_hud.draw_circle(c, 11.0, Color(0, 0, 0, 0.45))
			if i < placar[q].size():
				_hud.draw_circle(c, 9.0, CORES[placar[q][i]], true, -1.0, true)
				_hud.draw_circle(c + Vector2(-2.5, -3), 2.4, Color(1, 1, 1, 0.55), true, -1.0, true)
			else:
				_hud.draw_arc(c, 9.0, 0, TAU, 28, Color(cor, 0.75), 2.0, true)
		var nome: String = ["Você", "Gustavo"][q]
		var larg := fonte.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		_escrever(nome, Vector2(s.x / 2 - 102 - larg if q == 0 else s.x / 2 + 102, 58), 24, cor)
	if _aviso != "":
		var tam := 40 if estado in [FIM, SAINDO] else 26
		_no_meio(_aviso, 104 if tam == 26 else 116, tam, Interface.CLARO)
	elif estado == MIRA and _ensina:
		_no_meio("Mouse para mirar, roda para ajuste fino. Segure o botão, puxe e solte." if mundo.jogador.no_pc else "Arraste para mirar. Puxe a barra para baixo e solte.", 104, 24, Interface.FRIO)
	# sair
	if estado != SAINDO:
		var r := _botao_sair()
		var caixa := StyleBoxFlat.new()
		caixa.bg_color = Color(0.05, 0.06, 0.08, 0.4) if not "sair" in _dedos.values() else Color(Interface.AMBAR, 0.35)
		caixa.border_color = Color(Interface.AMBAR, 0.4)
		caixa.set_border_width_all(2)
		caixa.set_corner_radius_all(30)
		_hud.draw_style_box(caixa, r)
		var t := "Sair (Esc)" if mundo.jogador.no_pc else "Sair"
		var l := fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
		_escrever(t, Vector2(r.get_center().x - l / 2, r.get_center().y + 8), 22, Interface.CLARO)
	if estado == MIRA or (estado == BATENDO and vez == 0):
		var tr := _trilho()
		var a: Vector2 = tr[0]
		var b: Vector2 = tr[1]
		var puxando: bool = _mouse_puxando or "forca" in _dedos.values()
		_hud.draw_line(a, b, Color(0, 0, 0, 0.45), 16.0, true)
		_hud.draw_circle(a, 8.0, Color(0, 0, 0, 0.45))
		_hud.draw_circle(b, 8.0, Color(0, 0, 0, 0.45))
		for i in 5:
			var y := lerpf(a.y, b.y, i / 4.0)
			_hud.draw_line(Vector2(a.x + 16, y), Vector2(a.x + (30 if i % 4 == 0 else 24), y), Color(Interface.CLARO, 0.4), 2.0)
		var m := a.lerp(b, forca)
		if forca > 0.0:
			_hud.draw_line(a, m, Color(Interface.AMBAR, 0.9), 8.0, true)
		_hud.draw_circle(m, 25.0, Color(0.05, 0.06, 0.08, 0.72), true, -1.0, true)
		_hud.draw_arc(m, 25.0, 0, TAU, 40, Color(Interface.AMBAR, 1.0 if puxando else 0.7), 3.0, true)
		for k in [-1, 1]:                        # uma setinha para baixo
			_hud.draw_line(m + Vector2(k * 8, -4), m + Vector2(0, 5), Color(Interface.CLARO, 0.9), 3.0, true)


func _no_meio(t: String, y: float, tam: int, cor: Color) -> void:
	var l := ThemeDB.fallback_font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	_escrever(t, Vector2((_hud.size.x - l) / 2, y), tam, cor)


func _escrever(t: String, p: Vector2, tam: int, cor: Color) -> void:
	var fonte := ThemeDB.fallback_font
	_hud.draw_string_outline(fonte, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 8, Color(0, 0, 0, 0.8 * cor.a))
	_hud.draw_string(fonte, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)


# ---------------------------------------------------------------- física

## Bolas de sinuca vistas de cima, em metros, no centro da mesa. Passo fixo, sem alocar nada:
## a mesma tacada dá sempre o mesmo resultado. As medidas vieram dos vértices do modelo.
class Fisica:
	extends RefCounted

	const N := 6
	const R := 0.0286
	const DT := 1.0 / 240.0
	const MX := 1.12                             # face da tabela curta
	const MZ := 0.55                             # face da tabela comprida
	const DESLIZE := 0.2 * 9.8 * DT              # atrito da bola que escorrega
	const ROLA := 0.2                            # e da que já rola: parte fixa e parte da velocidade
	const ROLA_V := 0.26
	const QUIQUE := 0.94
	const TABELA := 0.74
	const RAIO_BOCA := 0.06
	const BURACOS: Array[Vector2] = [Vector2(-1.142, -0.572), Vector2(0, -0.588), Vector2(1.142, -0.572), Vector2(-1.142, 0.572), Vector2(0, 0.588), Vector2(1.142, 0.572)]
	## O meio da abertura entre as tabelas, para onde se mira.
	const BOCAS: Array[Vector2] = [Vector2(-1.0825, -0.5125), Vector2(0, -0.55), Vector2(1.0825, -0.5125), Vector2(-1.0825, 0.5125), Vector2(0, 0.55), Vector2(1.0825, 0.5125)]
	const MEIA_BOCA: Array[float] = [0.053, 0.062, 0.053, 0.053, 0.062, 0.053]

	var p := PackedVector2Array()                # onde
	var v := PackedVector2Array()                # velocidade
	var u := PackedVector2Array()                # giro, em metros por segundo do pano (rolando, u = v)
	var viva := PackedByteArray()
	var caiu := PackedByteArray()                # encaçapadas nesta tacada
	var parada := true
	var choque := 0.0                            # a batida mais forte desde a última leitura
	var saiu := Vector2.ZERO                     # de onde a branca partiu
	var achou := 0.0                             # distância medida por primeira()
	var _a := PackedVector2Array()               # pontas das tabelas e das quinas das caçapas
	var _b := PackedVector2Array()


	func _init() -> void:
		for sx: float in [-1.0, 1.0]:
			_parede(Vector2(sx * MX, -0.475), Vector2(sx * MX, 0.475))
			for sz: float in [-1.0, 1.0]:
				_parede(Vector2(sx * 0.062, sz * MZ), Vector2(sx * 1.045, sz * MZ))
				_parede(Vector2(sx * 0.062, sz * MZ), Vector2(sx * 0.023, sz * 0.605))
				_parede(Vector2(sx * 1.045, sz * MZ), Vector2(sx * 1.084, sz * 0.605))
				_parede(Vector2(sx * MX, sz * 0.475), Vector2(sx * 1.175, sz * 0.513))
		zerar()


	func _parede(a: Vector2, b: Vector2) -> void:
		_a.append(a)
		_b.append(b)


	func zerar() -> void:
		p.resize(N)
		v.resize(N)
		u.resize(N)
		viva.resize(N)
		caiu.resize(N)
		viva.fill(1)
		caiu.fill(0)
		parar()


	func parar() -> void:
		v.fill(Vector2.ZERO)
		u.fill(Vector2.ZERO)
		parada = true


	func tacada(d: Vector2, vel: float) -> void:
		saiu = p[0]
		v[0] = d * vel
		parada = false


	func passo() -> void:
		parada = true
		for i in N:
			if viva[i] == 0:
				continue
			var vi := v[i]
			var ui := u[i]
			if vi == Vector2.ZERO and ui == Vector2.ZERO:
				continue
			parada = false
			var s := vi - ui
			var sl := s.length()
			if sl > 0.002:                       # escorrega até rolar
				var k := minf(DESLIZE, sl / 3.5) / sl
				vi -= s * k
				ui += s * (2.5 * k)
			else:
				var vl := vi.length()
				var perde := (ROLA + ROLA_V * vl) * DT
				vi = vi * (1.0 - perde / vl) if vl > perde else Vector2.ZERO
				ui = vi
			var q := p[i] + vi * DT
			var ax := absf(q.x)
			var az := absf(q.y)
			if ax > MX - R or az > MZ - R:
				var b := BURACOS[(0 if q.x < -0.5 else (2 if q.x > 0.5 else 1)) + (3 if q.y > 0.0 else 0)]
				if q.distance_squared_to(b) < RAIO_BOCA * RAIO_BOCA or ax > 1.2 or az > 0.64:
					viva[i] = 0
					caiu[i] = 1
					p[i] = b
					v[i] = Vector2.ZERO
					u[i] = Vector2.ZERO
					continue
				for w in _a.size():
					var pa := _a[w]
					var ab := _b[w] - pa
					var c := pa + ab * clampf((q - pa).dot(ab) / ab.length_squared(), 0.0, 1.0)
					var n := q - c
					var d2 := n.length_squared()
					if d2 >= R * R or d2 < 1e-12:
						continue
					n /= sqrt(d2)
					q = c + n * R
					var vn := vi.dot(n)
					if vn < 0.0:
						vi = (vi - n * vn) * 0.96 - n * (vn * TABELA)
						ui = (ui - n * (1.7 * ui.dot(n))) * 0.6
			p[i] = q
			v[i] = vi
			u[i] = ui
		if parada:
			return
		for i in N - 1:
			if viva[i] == 0:
				continue
			for j in range(i + 1, N):
				if viva[j] == 0:
					continue
				var d := p[j] - p[i]
				if absf(d.x) >= 2.0 * R or absf(d.y) >= 2.0 * R or d.length_squared() >= 4.0 * R * R:
					continue
				var rel := v[i] - v[j]
				var b := d.dot(rel)
				var volta := 0.0
				if b > 0.0:
					# volta ao instante exato do toque: é isso que faz a mira valer
					var a := rel.length_squared()
					volta = minf((sqrt(maxf(b * b - a * (d.length_squared() - 4.0 * R * R), 0.0)) - b) / a, DT)
					p[i] -= v[i] * volta
					p[j] -= v[j] * volta
					d = p[j] - p[i]
				var n := d.normalized() if d.length_squared() > 1e-12 else Vector2.RIGHT
				if b > 0.0:
					var forte := rel.dot(n)
					choque = maxf(choque, forte)
					var j2 := n * (forte * (1.0 + QUIQUE) * 0.5)
					v[i] -= j2
					v[j] += j2
					p[i] += v[i] * volta
					p[j] += v[j] * volta
					d = p[j] - p[i]
				var falta := 2.0 * R - d.length()
				if falta > 0.0:
					n = d.normalized() if d.length_squared() > 1e-12 else n
					p[i] -= n * (falta * 0.5 + 1e-6)
					p[j] += n * (falta * 0.5 + 1e-6)


	## O lugar livre mais perto de q para a bola i.
	func vaga(i: int, q: Vector2) -> Vector2:
		for k in 80:
			var c := q + Vector2.from_angle(k * 2.4) * 0.012 * k
			if absf(c.x) > MX - R * 1.5 or absf(c.y) > MZ - R * 1.5:
				continue
			var ok := true
			for j in N:
				if j != i and viva[j] == 1 and (i == 0 or j < i) and c.distance_to(p[j]) < 2.3 * R:
					ok = false
			if ok:
				return c
		return q


	func mais_perto() -> int:
		var r := -1
		for i in range(1, N):
			if viva[i] == 1 and (r < 0 or p[i].distance_squared_to(p[0]) < p[r].distance_squared_to(p[0])):
				r = i
		return r


	## A primeira bola no caminho da branca (ou -1), com a distância em `achou`.
	func primeira(o: Vector2, d: Vector2) -> int:
		var r := -1
		achou = INF
		for i in range(1, N):
			if viva[i] == 0:
				continue
			var t := _toca(o, d, p[i], 2.0 * R)
			if t < achou:
				achou = t
				r = i
		var parede := ate_a_tabela(o, d)
		for b in BURACOS:                        # na boca da caçapa não há tabela
			var t := _toca(o, d, b, RAIO_BOCA)
			if t < parede + 0.14 and t < achou:
				achou = t
				r = -1
				parede = INF
		if parede < achou:
			achou = parede
			r = -1
		return r


	## Distância até o centro da bola encostar na tabela.
	func ate_a_tabela(o: Vector2, d: Vector2) -> float:
		var tx := ((MX - R) * signf(d.x) - o.x) / d.x if absf(d.x) > 1e-6 else INF
		var tz := ((MZ - R) * signf(d.y) - o.y) / d.y if absf(d.y) > 1e-6 else INF
		return maxf(minf(tx, tz), 0.0)


	func _toca(o: Vector2, d: Vector2, c: Vector2, raio: float) -> float:
		var m := c - o
		var b := m.dot(d)
		var h := raio * raio - (m.length_squared() - b * b)
		if b <= 0.0 or h < 0.0:
			return INF
		return maxf(b - sqrt(h), 0.0)


	## Nada entre a e b, fora as duas bolas da jogada?
	func livre(a: Vector2, b: Vector2, i1: int, i2: int) -> bool:
		for i in N:
			if i == i1 or i == i2 or viva[i] == 0:
				continue
			if Geometry2D.get_closest_point_to_segment(p[i], a, b).distance_to(p[i]) < 2.0 * R + 0.002:
				return false
		return true


	## Quanto a bola vinda de b pode errar o meio da boca k e ainda entrar.
	func folga(b: Vector2, k: int) -> float:
		var d := (BOCAS[k] - b).normalized()
		var eixo := (BURACOS[k] - BOCAS[k]).normalized()
		return MEIA_BOCA[k] * d.dot(eixo) - R + 0.004


	func vai_cair(i: int, d: Vector2) -> bool:
		for k in 6:
			var m := BOCAS[k] - p[i]
			if m.dot(d) > 0.0 and absf(m.cross(d)) < folga(p[i], k) and livre(p[i], BOCAS[k], i, 0):
				return true
		return false
