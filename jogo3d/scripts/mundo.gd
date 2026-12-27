class_name Mundo
extends Node3D
## O mundo contínuo: junta os lugares, as pessoas, o jogador, o clima e a noite.
## Nada aqui diz ao jogador o que fazer. Cada lugar registra o que dá para tocar.

const LONGE := 5.0
const CONE := 0.28
const CARRO := Vector3(-6, -0.45, 15)

## minuto: [céu, luz ambiente, energia ambiente, densidade da neblina, luz do céu]
const CLIMA := {
	1060: ["#6d7f92", "#93a0b4", 0.75, 0.030, 0.55],
	1110: ["#4a566e", "#7f86a4", 0.55, 0.034, 0.32],
	1160: ["#1b2233", "#56607f", 0.34, 0.040, 0.10],
	1290: ["#10141f", "#48506c", 0.28, 0.052, 0.06],
	1439: ["#0a0c14", "#4a5476", 0.30, 0.060, 0.05],
}

var jogador := Jogador.new()
var ui := Interface.new()
var sons := Sons.new()
var recepcao: Recepcao
var exterior: Exterior
var celular: Node
var itens := {}                      # id -> {ponto: Callable, nome, verbo, usar, alcance, vale: Callable}
var pessoas := {}
var foco_id := ""
var jogando := false                 # fora da abertura, do menu e do recomeço

var _env := Environment.new()
var _ceu := DirectionalLight3D.new()
var _chuva := GPUParticles3D.new()
var _lanterna := SpotLight3D.new()
var _lugar := ""
var _dentro := 0.0                   # 0 fora, 1 dentro da casa: menos luz do céu e neblina
var _andou_som := 0.0
var _dedo := Vector3.ZERO            # direção do toque, só enquanto ele é resolvido
var _ultimo := ""
var _desde_guardar := 0.0
var _ultimo_ms := 0


func _ready() -> void:
	add_child(sons)
	_montar_clima()
	recepcao = Recepcao.new()
	recepcao.mundo = self
	add_child(recepcao)
	exterior = Exterior.new()
	exterior.mundo = self
	add_child(exterior)
	_montar_pessoas()

	jogador.position = CARRO + Vector3(0, 0.1, 5)
	add_child(jogador)
	_lanterna.light_energy = 2.2
	_lanterna.spot_range = 14.0
	_lanterna.spot_angle = 27.0
	_lanterna.visible = false
	jogador.camera.add_child(_lanterna)
	ui.mundo = self
	ui.jogador = jogador
	jogador.em_botao = ui.em_botao
	add_child(ui)
	_montar_celular()

	jogador.usar.connect(func(): if foco_id != "": usar(foco_id))
	jogador.tocou_na_tela.connect(_toque)
	ui.botao_usar.connect(func(): if foco_id != "": usar(foco_id))
	Estado.minuto_mudou.connect(_minuto)
	Estado.recomecou.connect(_fim_da_noite)
	for i in 4:
		sons.por("passos_madeira_%d" % (i + 1))
	sons.por("chuva_interior", Vector3.INF, 0, true)
	sons.por("examinar")
	sons.por("ideia")
	sons.toca("chuva_interior")
	_aplicar_clima(Estado.minuto)

	var teste := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--captura="):
			teste = a.trim_prefix("--captura=")
	if teste != "":
		Estado.salvar_ligado = false
		var c: Node = load("res://testes/captura.gd").new()
		c.set("mundo", self)
		c.set("pasta", teste)
		add_child(c)
		abertura(true)
	elif Estado.salvar_ligado and Estado.carregar():
		ui.menu_inicial(_continuar, _do_zero)
	else:
		abertura(true)


func _do_zero() -> void:
	Estado.recomecar_do_zero()
	abertura(true)


func _continuar() -> void:
	if Estado.lugar_salvo.size() == 4:
		var l: Array = Estado.lugar_salvo
		jogador.position = Vector3(l[0], l[1] + 0.05, l[2])
		jogador.virar_para(l[3])
		_andou_som = jogador.andou
		comecar()
		ui.escurecer(0.0, 1.5)
		return
	if Estado.ponto == "recepcao":
		jogador.position = Vector3(3.1, 0.05, -0.9)
		jogador.virar_para(PI / 2)
		comecar()
		ui.escurecer(0.0, 1.5)
	else:
		abertura(Estado.noites == 0)


## Guarda tudo, sozinho: a cada descoberta, de tempos em tempos e ao sair.
func guardar() -> void:
	if jogando:
		Estado.guardar(jogador.position, jogador.rotation.y)


func _guardar_sempre(delta: float) -> void:
	_desde_guardar += delta
	if jogando and (_desde_guardar > 15.0 or (Estado.mudou and _desde_guardar > 1.0)):
		guardar()
		Estado.anotar_sessao(true, _lugar)
		_desde_guardar = 0.0


# ---------------------------------------------------------------- a noite

func abertura(completa: bool) -> void:
	jogando = false
	Estado.correndo = false
	if celular and celular.aberto():
		celular.fechar()
	situar_tudo()
	var a := Abertura.new()
	a.mundo = self
	a.completa = completa
	add_child(a)
	await a.acabou
	a.queue_free()
	comecar()


func comecar() -> void:
	situar_tudo()
	jogador.sentado = false
	jogador.livre = true
	jogando = true
	Estado.correndo = true
	if celular:
		celular.mostrar_botao(true)


func situar_tudo() -> void:
	for p in pessoas.values():
		p.situar(Estado.hora())
	exterior.situar(Estado.hora())
	recepcao.situar(Estado.hora())
	_dentro = 1.0 if jogador.global_position.z < 3.0 else 0.0
	_aplicar_clima(Estado.minuto)


func _minuto(m: int) -> void:
	for p in pessoas.values():
		p.no_minuto(m)
	exterior.no_minuto(m)
	recepcao.no_minuto(m)
	if m == Estado.FIM - 1:
		sons.para("chuva_interior")          # 23h58: silêncio absoluto


func _fim_da_noite() -> void:
	jogando = false
	jogador.livre = false
	jogador.soltar_dedos()
	if celular:
		celular.mostrar_botao(false)
		if celular.aberto():
			celular.fechar()
	await ui.escurecer(1.0, 1.2).finished
	await get_tree().create_timer(2.5).timeout
	Estado.recomecar_noite()
	sons.toca("chuva_interior")
	abertura(false)


# ---------------------------------------------------------------- pessoas

func _montar_pessoas() -> void:
	var fora := Vector3(-2.2, -0.45, 8.5)
	var topo := Vector3(-2.2, 0, 5.6)
	var porta := Vector3(-2.2, 0, 2.2)
	var c := -0.45

	var b := _pessoa("beatriz", "beatriz")
	b.rotina = [
		{"as": 1060, "por": [Vector3(1.3, 0, -2.0)], "olha": Vector3(1.25, 0, -1.0)},
		{"as": 1175, "por": [Vector3(-2.0, 0, -2.2), Vector3(-3.1, 0, -2.4), Vector3(-3.1, 0, -4.0)], "some": true},
		{"as": 1260, "por": [Vector3(-3.1, 0, -4.0), Vector3(-3.1, 0, -2.4), Vector3(-2.0, 0, -2.2), Vector3(1.3, 0, -2.0)], "olha": Vector3(1.25, 0, -1.0)},
		{"as": 1365, "por": [Vector3(-2.0, 0, -2.2), Vector3(-3.1, 0, -2.4), Vector3(-3.1, 0, -4.0)], "some": true}]
	b.parada = "digitar"
	var l := _pessoa("livia", "livia")
	l.rotina = [
		{"as": 1060, "por": [Vector3(9, 0, 4.8)], "olha": Vector3(-2, 0, 4.8)},
		{"as": 1061, "por": [Vector3(-1.2, 0, 4.7)], "olha": Vector3(-2.2, 0, 3.4)},
		{"as": 1072, "por": [Vector3(-2.2, 0, 4.2), porta, Vector3(-3.0, 0, 0.4), Vector3(-5.0, 0, 0.4)], "some": true}]
	var o := _pessoa("osvaldo", "osvaldo")
	o.rotina = [
		{"as": 1060, "por": [Vector3(3.5, 0, 5.4)], "olha": Vector3(-2, 0, 20)},
		{"as": 1085, "por": [Vector3(12.6, 0, 5.2)], "some": true}]
	var m := _pessoa("mauro", "mauro")
	m.rotina = [
		{"as": 1100, "por": [Vector3(12.6, 0, 5.2), Vector3(8.6, 0, 4.6)], "olha": Vector3(8.6, 0, 9)},
		{"as": 1155, "por": [Vector3(12.6, 0, 5.2)], "some": true}]
	var cores := ["#c98b5e", "#8e9aa8", "#7d9b6a", "#b07aa0", "#d0c27a"]
	var nomes := ["kaio", "leroy", "caio", "agnes", "kim"]
	for i in 5:
		var a := _pessoa(nomes[i], "agente", Color(cores[i]))
		var lado := -1.5 if i % 2 == 0 else 1.5
		var saida := CARRO + Vector3(lado, 0, 0.9 - i * 0.55)
		var no_balcao := Vector3(-0.9 + i * 0.72, 0, 0.15 + (i % 2) * 0.75)
		a.rotina = [
			{"as": 1060, "por": [saida], "olha": Vector3(-2, 0, 5)},
			{"as": 1061 + i / 2, "por": [Vector3(-3.6 + i * 0.4, c, 10.5), fora, topo, porta, no_balcao], "olha": Vector3(0.6, 0, -2)},
			{"as": 1090 + i, "por": [porta, topo, fora, Vector3(-8, c, 9.4), Vector3(-13, c, 9)], "some": true}]


func _pessoa(id: String, modelo: String, cor := Color.WHITE) -> Pessoa:
	var p := Pessoa.nova(self, id, modelo, cor)
	pessoas[id] = p
	return p


func alguem_perto(p: Vector3, raio: float) -> bool:
	return pessoas.values().any(func(x): return x.visible and x.global_position.distance_to(p) < raio)


# ---------------------------------------------------------------- clima

func _montar_clima() -> void:
	_env.background_mode = Environment.BG_COLOR
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.fog_enabled = true
	var we := WorldEnvironment.new()
	we.environment = _env
	add_child(we)
	_ceu.rotation_degrees = Vector3(-62, 35, 0)
	_ceu.light_color = Color("#b9c8dc")
	add_child(_ceu)

	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(9, 0.5, 9)
	pm.direction = Vector3(0.08, -1, 0)
	pm.spread = 2.0
	pm.initial_velocity_min = 11.0
	pm.initial_velocity_max = 14.0
	pm.gravity = Vector3.ZERO
	var q := QuadMesh.new()
	q.size = Vector2(0.012, 0.42)
	var qm := StandardMaterial3D.new()
	qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qm.albedo_color = Color(0.75, 0.82, 0.92, 0.22)
	qm.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	q.material = qm
	_chuva.process_material = pm
	_chuva.draw_pass_1 = q
	_chuva.amount = 500
	_chuva.lifetime = 0.75
	_chuva.visibility_aabb = AABB(Vector3(-12, -12, -12), Vector3(24, 24, 24))
	add_child(_chuva)


func _aplicar_clima(minuto: float) -> void:
	var ks: Array = CLIMA.keys()
	var i := 0
	while i < ks.size() - 2 and minuto >= ks[i + 1]:
		i += 1
	var t := clampf((minuto - ks[i]) / float(ks[i + 1] - ks[i]), 0.0, 1.0)
	var a: Array = CLIMA[ks[i]]
	var b: Array = CLIMA[ks[i + 1]]
	var ceu := Color(a[0]).lerp(Color(b[0]), t)
	_env.background_color = ceu
	_env.fog_light_color = ceu
	_env.fog_density = lerpf(a[3], b[3], t)
	_env.ambient_light_color = Color(a[1]).lerp(Color(b[1]), t)
	_env.ambient_light_energy = lerpf(a[2], b[2], t) * lerpf(1.0, 0.5 if recepcao.energia else 1.15, _dentro)
	_env.fog_density *= lerpf(1.0, 0.25, _dentro)
	_ceu.light_energy = lerpf(a[4], b[4], t) * lerpf(1.0, 0.15, _dentro)


func coberto(p: Vector3) -> bool:
	return p.z < 6.0 and p.x > -12.5 and p.x < 13.5


# ---------------------------------------------------------------- a cada quadro

func _process(delta: float) -> void:
	_dentro = move_toward(_dentro, 1.0 if jogador.global_position.z < 3.0 else 0.0, delta * 1.2)
	_aplicar_clima(Estado.minuto)
	var p := jogador.global_position
	exterior.zona(p.z < 2.9, p.z > 60.0)
	recepcao.zona(p.z < 9.0)
	var dentro := coberto(p)
	_chuva.global_position = p + Vector3(0, 7.5, 0)
	if dentro:                                   # de dentro, a chuva cai lá fora
		_chuva.global_position.z = 15.5
	sons.volume("chuva_interior", 2.0 if p.z < 3.0 else (9.0 if dentro else 13.0))
	_lanterna.visible = celular != null and celular.get("lanterna_ligada") == true and jogando
	if not jogando:
		foco_id = ""
		ui.foco = {}
		ui.pontos = []
		return
	_guardar_sempre(delta)
	if jogador.andou - _andou_som > 0.8:
		_andou_som = jogador.andou
		sons.toca("passos_madeira_%d" % (randi() % 4 + 1))
	for id in Estado.dados["lugares"]:
		var a: Array = Estado.dados["lugares"][id]["area"]
		if id != _lugar and p.x > a[0] and p.z > a[1] and p.x < a[2] and p.z < a[3]:
			_lugar = id
			if not Estado.lugares.has(id):
				ui.nome_do_lugar(Estado.dados["lugares"][id]["nome"])
			Estado.visitar(id)
	if celular:
		celular.set("posicao_jogador", p)
		celular.set("rumo", jogador.rotation.y)
	_achar_foco()


# ---------------------------------------------------------------- tocar nas coisas

## ponto: Vector3 fixo ou Callable. usar: o que acontece. vale: quando aparece.
func registrar(id: String, ponto: Variant, nome: String, verbo: String, ao_usar: Callable, alcance := 1.75, vale := Callable()) -> void:
	itens[id] = {"ponto": ponto, "nome": nome, "verbo": verbo, "usar": ao_usar, "alcance": alcance, "vale": vale}


## Uma porta inteira é a porta: o ponto dela é onde você olha (ou põe o dedo), dentro da folha.
func ponto_na_porta(centro: Vector3, normal: Vector3, meia_largura := 0.4) -> Vector3:
	var cam := jogador.camera
	var frente := _dedo if _dedo != Vector3.ZERO else -cam.global_basis.z
	var p := centro
	var fundo := frente.dot(normal)
	var t := (centro - cam.global_position).dot(normal) / fundo if absf(fundo) > 0.05 else -1.0
	if t > 0.0:
		p = cam.global_position + frente * t
	var lado := normal.cross(Vector3.UP)
	return centro + lado * clampf((p - centro).dot(lado), -meia_largura, meia_largura) + Vector3(0, clampf(p.y - centro.y, -0.3, 0.75), 0)


func ponto_de(id: String) -> Vector3:
	var p: Variant = itens[id]["ponto"]
	return p.call() if p is Callable else p


func _vale(id: String) -> bool:
	var v: Callable = itens[id]["vale"]
	return not v.is_valid() or v.call()


func _achar_foco() -> void:
	var cam := jogador.camera
	var frente := -cam.global_basis.z
	var melhor := INF
	foco_id = ""
	var pontos := []
	for id in itens:
		var p := ponto_de(id)
		var d := p - cam.global_position
		if d.length() > LONGE or cam.is_position_behind(p) or not _vale(id) or _parede_no_meio(id, p):
			continue
		if d.length() < 3.0:
			pontos.append({"tela": cam.unproject_position(p), "id": id})
		var ang := frente.angle_to(d.normalized())
		# bem de perto, a mira é mais larga: ninguém precisa olhar para a maçaneta
		if ang < melhor and ang < maxf(CONE, atan(0.42 / d.length())) and _perto(id):
			melhor = ang
			foco_id = id
	ui.pontos = pontos.filter(func(x): return x["id"] != foco_id)
	ui.foco = {}
	if foco_id != "":
		ui.foco = {"tela": cam.unproject_position(ponto_de(foco_id)), "nome": itens[foco_id]["nome"], "verbo": itens[foco_id]["verbo"]}


## Só a parede da frente da casa separa os lugares do trecho 1; o vão da porta passa.
func _parede_no_meio(id: String, p: Vector3) -> bool:
	if id == "porta":
		return false                             # ela É a parede: abre dos dois lados
	var a := jogador.camera.global_position
	if (a.z < 3.07) == (p.z < 3.15):
		return false
	var t := (3.07 - a.z) / (p.z - a.z)
	var x := lerpf(a.x, p.x, t)
	return x < -2.8 or x > -1.6 or not recepcao.porta_aberta


func _perto(id: String) -> bool:
	var p := ponto_de(id)
	return Vector2(p.x - jogador.global_position.x, p.z - jogador.global_position.z).length() < itens[id]["alcance"]


func _toque(pos: Vector2) -> void:
	if not jogando or not jogador.livre:
		return
	var cam := jogador.camera
	_dedo = cam.project_ray_normal(pos)
	var melhor := 100.0
	var id := ""
	for k in itens:
		var p := ponto_de(k)
		if cam.is_position_behind(p) or not _vale(k) or not _perto(k) or _parede_no_meio(k, p):
			continue
		var d := cam.unproject_position(p).distance_to(pos)
		if d < melhor:
			melhor = d
			id = k
	_dedo = Vector3.ZERO
	if id != "":
		usar(id)


func usar(id: String) -> void:
	if not jogando or not jogador.livre:
		return
	ui.aprendeu("tocar")
	if ui.falando() and _ultimo == id and Time.get_ticks_msec() - _ultimo_ms < 600:
		return                                   # dedo nervoso: o mesmo toque duas vezes
	_ultimo = id
	_ultimo_ms = Time.get_ticks_msec()
	sons.toca("examinar")
	itens[id]["usar"].call()


## Pensamento do protagonista, e a pista que ele guarda.
func pensa(texto: String, pista := "") -> void:
	ui.falar([{"quem": "", "texto": texto}])
	if pista != "" and Estado.dar(pista):
		sons.toca("ideia")


# ---------------------------------------------------------------- celular

func _montar_celular() -> void:
	const CAMINHO := "res://scripts/celular/celular.gd"
	if not ResourceLoader.exists(CAMINHO):
		return
	celular = load(CAMINHO).new()
	add_child(celular)
	celular.mostrar_botao(false)
	celular.connect("abriu", func():
		jogador.livre = false
		jogador.soltar_dedos())
	for n in ["mensagem", "digitar", "ligar_ok", "ligar_erro"]:
		sons.por(n)
	celular.connect("som_pedido", sons.toca)
	celular.connect("fechou", func(): jogador.livre = jogando or jogador.sentado)
