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
var comodos: Comodos
var celular: Node
var cenas: Cenas
var noite1: Noite1
var inventario: Inventario
var itens := {}                      # id -> {ponto: Callable, nome, verbo, usar, alcance, vale: Callable}
var pessoas := {}
var foco_id := ""
var jogando := false                 # fora da abertura, do menu e do recomeço

var _env := Environment.new()
var _ceu := DirectionalLight3D.new()
var _chuva := CPUParticles3D.new()           # pela placa de vídeo, fecha o jogo em alguns celulares
var _lanterna := SpotLight3D.new()
var _lugar := ""
var _dentro := 0.0                   # 0 fora, 1 dentro da casa: menos luz do céu e neblina
var _andou_som := 0.0
var _dedo := Vector3.ZERO            # direção do toque, só enquanto ele é resolvido
var _ultimo := ""
var _desde_guardar := 0.0
var _t := 0.0


func _ready() -> void:
	add_child(sons)
	_montar_clima()
	recepcao = Recepcao.new()
	recepcao.mundo = self
	add_child(recepcao)
	comodos = Comodos.new()
	comodos.mundo = self
	add_child(comodos)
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
	inventario = Inventario.new()
	inventario.mundo = self
	add_child(inventario)

	cenas = Cenas.new()
	cenas.mundo = self
	add_child(cenas)
	noite1 = Noite1.new()
	noite1.mundo = self
	add_child(noite1)
	noite1.montar()

	jogador.usar.connect(func(): if not largar() and foco_id != "": usar(foco_id))
	jogador.passou.connect(ui.adiantar)
	jogador.ao_pousar = func() -> bool: return ui.fechar_foto() or jogador.afastar()
	jogador.tocou_na_tela.connect(_toque)
	ui.fala_comecou.connect(func(quem: String):
		for p: Pessoa in pessoas.values():
			p.falando = quem.to_lower().replace("í", "i") == p.id)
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

	if Estado.salvar_ligado and Estado.carregar():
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


## Os primeiros segundos desenhados são onde um celular incompatível fecha: anota até onde chegou.
var _marcos := [[0.0, "desenhar o primeiro quadro"], [0.5, "abertura, primeiros segundos"], [8.0, "abertura, 8 segundos"], [25.0, ""]]

func _anotar_comeco() -> void:
	while not _marcos.is_empty() and _t >= _marcos[0][0]:
		Estado.passo(_marcos.pop_front()[1])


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
	inventario.fechar()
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
	comodos.situar(Estado.hora())
	noite1.situar(Estado.hora())
	parar_chuva(false)
	_dentro = 1.0 if jogador.global_position.z < 3.0 else 0.0
	_aplicar_clima(Estado.minuto)


func _minuto(m: int) -> void:
	for p in pessoas.values():
		p.no_minuto(m)
	exterior.no_minuto(m)
	recepcao.no_minuto(m)
	comodos.no_minuto(m)
	if m == Estado.FIM - 1:
		sons.para("chuva_interior")          # 23h58: silêncio absoluto
		parar_chuva(true)


func _fim_da_noite() -> void:
	jogando = false
	ui.fechar_foto(true)
	jogador.afastar(true)
	jogador.livre = false
	jogador.soltar_dedos()
	inventario.fechar()
	if celular:
		celular.mostrar_botao(false)
		if celular.aberto():
			celular.fechar()
	cenas.cancelar()
	await ui.escurecer(1.0, 0.25 if Estado.noites == 0 else 1.2).finished
	await get_tree().create_timer(2.5).timeout
	if Estado.noites == 0:                       # o caminho que esta noite teve
		var f := Fluxo.new()
		celular.visible = false
		add_child(f)
		await f.acabou
		celular.visible = true
		Estado._anotar("grupo", "outro", "Você não faz mais parte deste grupo.")
	Estado.recomecar_noite()
	sons.toca("chuva_interior")
	abertura(false)


# ---------------------------------------------------------------- pessoas

## A fila da foto, da esquerda para a direita de quem fotografa (ver Comodos.NA_FOTO).
const FILA := [-9.7, -9.2, -8.7, -8.2, -7.7, -7.2, -6.7]
const FILA_Z := -2.5

func _montar_pessoas() -> void:
	var c := -0.45
	var fogo := Vector3(-8.2, 0, -3.6)           # para onde se olha na sala
	var foto := Vector3(-8.2, 1, 1.7)            # Helena com a câmera
	var some := {"some": true}
	var R := func(quem: String, modelo: String, etapas: Array, cor := Color.WHITE) -> Pessoa:
		var p := _pessoa(quem, modelo, cor)
		for e: Array in etapas:                  # [minuto, lugar, ponto exato, para onde olha, mais]
			var d := {"as": e[0], "ate": e[1]}
			if e[2] != null:
				d["em"] = e[2]
			if e[3] != null:
				d["olha"] = e[3]
			d.merge(e[4] if e.size() > 4 else {})
			p.rotina.append(d)
		return p

	R.call("beatriz", "beatriz", [
		[1060, "r_balcao", Vector3(1.53, 0, -1.61), Vector3(1.107, 0, -0.70), {"parada": "digitar"}],
		[1100, "e_meio", Vector3(-2.3, 0, -6.1), Vector3(-3.6, 0, -6.66)],
		[1155, "v_fim", null, null, some],
		[1180, "l_norte", Vector3(10.5, 0, -2.6), Vector3(8.7, 0, -0.6)],
		[1213, "e_meio", Vector3(-2.3, 0, -6.1), Vector3(-3.6, 0, -6.66)],
		[1290, "r_balcao", Vector3(1.53, 0, -1.61), Vector3(1.107, 0, -0.70), {"parada": "digitar"}],
		[1324, "e_meio", null, Vector3(-1.4, 0, -5.0)],
		[1363, "r_balcao", null, Vector3(-2.2, 0, 3)],
		[1386, "w_norte", Vector3(12.2, 0, -13.0), Vector3(12.2, 0, -15)]])
	R.call("livia", "livia", [
		[1060, "v_leste", null, Vector3(-2, 0, 4.8), {"modelo": "livia"}],
		[1061, "v_porta", Vector3(-1.2, 0, 4.7), Vector3(-2.2, 0, 3.4)],
		[1070, "r_frente", Vector3(2.7, 0, -0.5), Vector3(0, 0, 1)],
		[1090, "f_chales", null, null, some],
		[1106, "r_frente", Vector3(2.7, 0, -0.5), Vector3(-2.2, 0, 3), {"modelo": "livia_trabalho"}],
		[1155, "v_porta", Vector3(-4.2, 0, 5.0), Vector3(-4, 0, 12)],
		[1178, "k_norte", Vector3(6.5, 0, -8.8), Vector3(6.6, 0, -10)],
		[1230, "r_frente", Vector3(2.7, 0, -0.5), Vector3(-2.2, 0, 3)],
		[1267, "e_meio", Vector3(-2.3, 0, -5.6), Vector3(-1.4, 0, -5.0)],
		[1290, "r_frente", Vector3(2.7, 0, -0.5), Vector3(-2.2, 0, 3)],
		[1368, "w_norte", Vector3(12.2, 0, -12.4), Vector3(12.2, 0, -15)],
		[1386, "x_maquinas", Vector3(10.4, 0, -15.45), Vector3(9.0, 0, -17)]])
	R.call("osvaldo", "osvaldo", [
		[1060, "v_leste", Vector3(3.5, 0, 5.4), Vector3(-2, 0, 20)],
		[1064, "v_porta", Vector3(-0.6, 0, 4.9), Vector3(-1.3, 0, 4.35), {"se": "!tacas-salvas", "cacos": true, "por": [Vector3(1.4, 0, 5.2)]}],
		[1077, "v_fim", Vector3(12.3, 0, 5.0), Vector3(12.9, 0, 4.4), {"se": "!tacas-salvas"}],
		[1084, "r_leste", Vector3(2.5, 0, 0.8), Vector3(0, 0, 0)],
		[1110, "s_noroeste", Vector3(-9.9, 0, -2.7), fogo],
		[1127, "s_lareira", Vector3(FILA[0], 0, FILA_Z), foto],
		[1133, "s_noroeste", Vector3(-9.9, 0, -2.7), fogo],
		[1178, "l_norte", Vector3(8.0, 0, -3.0), Vector3(8.7, 0, -0.6)],
		[1230, "v_leste", Vector3(3.5, 0, 5.4), Vector3(3, 0, 20)],
		[1290, "r_leste", Vector3(2.5, 0, 0.8), Vector3(0, 0, 0)],
		[1337, "f_portao", null, null, some],
		[1363, "r_leste", Vector3(2.5, 0, 0.8), Vector3(0, 0, 0)],
		[1424, "s_noroeste", Vector3(-9.9, 0, -2.7), fogo]])
	R.call("mauro", "mauro", [
		[1060, "m_oeste", Vector3(8.6, 0, -17.2), Vector3(7.7, 0, -17.4)],
		[1090, "w_norte", Vector3(12.2, 0, -11.9), Vector3(11, 0, -11.9)],
		[1100, "v_leste", null, Vector3(8.6, 0, 9)],
		[1178, "k_leste", Vector3(9.3, 0, -6.6), Vector3(7.7, 0, -7.6)],
		[1207, "l_cozinha", Vector3(6.4, 0, -3.1), Vector3(8.7, 0, -0.6)],
		[1215, "m_oeste", Vector3(8.6, 0, -17.2), Vector3(7.7, 0, -17.4)],
		[1230, "w_norte", Vector3(12.2, 0, -9.0), Vector3(12.2, 0, -5)],
		[1285, "v_fim", null, null, some],
		[1320, "r_frente", null, Vector3(0, 0, -2)],
		[1327, "m_oeste", Vector3(8.6, 0, -17.2), Vector3(7.7, 0, -17.4)],
		[1363, "m_oeste", Vector3(8.6, 0, -17.2), null, {"some": true, "ja": true}]])
	R.call("helena", "helena", [
		[1060, "s_lareira", Vector3(-7.0, 0, -2.6), fogo],
		[1070, "r_frente", Vector3(1.6, 0, 0.9), Vector3(-1, 0, 0.6)],
		[1090, "f_chales", null, null, some],
		[1102, "j_sul", Vector3(-8.7, 0, -5.8), Vector3(-9.4, 0, -7.3)],
		[1126, "s_sul", Vector3(-8.2, 0, 1.75), fogo],
		[1155, "k_norte", Vector3(8.7, 0, -8.85), Vector3(8.6, 0, -10)],
		[1178, "l_sul", Vector3(9.14, 0, 0.08), Vector3(9.14, 0, -2), {"parada": "sentado"}],
		[1229, "s_sul", Vector3(-9.0, 0, 1.7), fogo],
		[1290, "v_porta", Vector3(-6.0, 0, 5.2), Vector3(-6, 0, 14)],
		[1363, "s_lareira", Vector3(-7.0, 0, -2.6), fogo]])
	R.call("gustavo", "gustavo", [
		[1060, "f_carro", Vector3(6.6, c, 13.5), Vector3(-6, 0, 15)],
		[1070, "r_frente", Vector3(-1.6, 0, 1.4), Vector3(0.5, 0, -1)],
		[1090, "f_chales", null, null, some],
		[1102, "j_oeste", Vector3(-10.85, 0, -7.0), Vector3(-8.9, 0, -7.2)],
		[1125, "s_lareira", Vector3(FILA[1], 0, FILA_Z), foto],
		[1133, "s_lareira", Vector3(-8.6, 0, -2.5), Vector3(-7, 0, -2.4)],
		[1178, "l_sul", Vector3(8.26, 0, 0.08), Vector3(8.26, 0, -2), {"parada": "sentado"}],
		[1229, "s_lareira", Vector3(-8.6, 0, -2.5), Vector3(-9, 0, 1.7)],
		[1290, "v_porta", Vector3(-4.8, 0, 5.2), Vector3(-6, 0, 5.2)],
		[1363, "f_chales", null, null, some],
		[1424, "s_lareira", Vector3(-8.6, 0, -2.5), fogo]])

	var cores := ["#c98b5e", "#8e9aa8", "#7d9b6a", "#b07aa0", "#d0c27a"]
	var nomes := ["kaio", "leroy", "caio", "agnes", "kim"]
	# na foto; na mesa; na sala depois do jantar
	var cadeiras := [Vector3(7.38, 0, -1.28), Vector3(8.26, 0, -1.28), Vector3(9.14, 0, -1.28), Vector3(10.02, 0, -1.28), Vector3(7.38, 0, 0.08)]
	var na_sala := [[Vector3(-8.9, 0, 0.35), "sentado"], [Vector3(-7.5, 0, 0.35), "sentado"], [Vector3(-10.9, 0, 0.4), "parado"], [Vector3(-5.5, 0, -0.6), "parado"], [Vector3(-7.2, 0, -2.6), "parado"]]
	for i in 5:
		var saida := CARRO + Vector3(-1.5 if i % 2 == 0 else 1.5, 0, 0.9 - i * 0.55)
		var no_balcao := Vector3(-0.9 + i * 0.72, 0, 0.15 + (i % 2) * 0.75)
		var cad: Vector3 = cadeiras[i]
		R.call(nomes[i], nomes[i] if Pecas.existe("personagens/" + nomes[i]) else "agente", [
			[1060, "f_carro", saida, Vector3(-2, 0, 5)],
			[1061 + i / 2, "r_frente", no_balcao, Vector3(0.6, 0, -2)],
			[1091 + i / 2, "f_chales", null, null, {"some": true, "se": "noite>=1"}],
			[1120 + i / 2, "s_lareira", Vector3(FILA[i + 2], 0, FILA_Z), foto],
			[1174 + i / 2, "l_norte" if i < 4 else "l_sul", cad, cad + Vector3(0, 0, 2 if i < 4 else -2), {"parada": "sentado"}],
			[1228 + i / 2, "s_sul" if i < 3 else "s_leste", na_sala[i][0], fogo, {"parada": na_sala[i][1]}],
			[1290 + i / 2, "f_chales", null, null, {"some": true, "se": "noite>=1"}],
			[1420 + i / 2, "s_sul" if i < 3 else "s_leste", na_sala[i][0], fogo, {"parada": na_sala[i][1]}]], Color.WHITE if Pecas.existe("personagens/" + nomes[i]) else Color(cores[i]))
	# Agnes joga sinuca com os dois antes da foto
	pessoas["agnes"].rotina.append({"as": 1103, "ate": "j_leste", "em": Vector3(-7.0, 0, -7.0), "olha": Vector3(-9, 0, -7.3)})


func _pessoa(id: String, modelo: String, cor := Color.WHITE) -> Pessoa:
	var p := Pessoa.nova(self, id, modelo, cor)
	p.mundo = self
	pessoas[id] = p
	return p


func alguem_perto(p: Vector3, raio: float) -> bool:
	return pessoas.values().any(func(x): return x.visible and x.global_position.distance_to(p) < raio)


# ---------------------------------------------------------------- clima

func _montar_clima() -> void:
	_env.background_mode = Environment.BG_COLOR
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED      # em Vulkan, o céu azularia o chão dentro de casa
	_env.fog_enabled = true
	var we := WorldEnvironment.new()
	we.environment = _env
	add_child(we)
	_ceu.rotation_degrees = Vector3(-62, 35, 0)
	_ceu.light_color = Color("#b9c8dc")
	add_child(_ceu)

	_chuva.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_chuva.emission_box_extents = Vector3(9, 0.5, 9)
	_chuva.direction = Vector3(0.08, -1, 0)
	_chuva.spread = 2.0
	_chuva.initial_velocity_min = 11.0
	_chuva.initial_velocity_max = 14.0
	_chuva.gravity = Vector3.ZERO
	var q := QuadMesh.new()
	q.size = Vector2(0.012, 0.42)
	var qm := StandardMaterial3D.new()
	qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qm.albedo_color = Color(0.75, 0.82, 0.92, 0.22)
	qm.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	q.material = qm
	_chuva.mesh = q
	_chuva.amount = 200 if Estado.leve else 500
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


func parar_chuva(sim: bool) -> void:
	_chuva.emitting = not sim
	_chuva.visible = not sim


func coberto(p: Vector3) -> bool:
	return p.z < 6.0 and p.x > -12.5 and p.x < 13.5


# ---------------------------------------------------------------- a cada quadro

func _process(delta: float) -> void:
	_anotar_comeco()
	_t += delta
	_dentro = move_toward(_dentro, 1.0 if jogador.global_position.z < 3.0 else 0.0, delta * 1.2)
	_aplicar_clima(Estado.minuto)
	var p := jogador.global_position
	exterior.zona(p.z < 2.9, p.z > 60.0)
	recepcao.zona(p.z < 9.0 and (Comodos.de(p) in ["recepcao", "fora"] or comodos.perto_do_vao("recepcao")))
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
func registrar(id: String, ponto: Variant, nome: Variant, verbo: String, ao_usar: Callable, alcance := 1.75, vale := Callable()) -> void:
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


## Uma coisa de cada vez: com alguém falando ou um pensamento na tela, nada mais se oferece ao toque.
func atento() -> bool:
	return not ui.falando() and not cenas.ocupada()


func _achar_foco() -> void:
	var cam := jogador.camera
	var frente := -cam.global_basis.z
	var melhor := INF
	foco_id = ""
	ui.foco = {}
	ui.pontos = []
	if not atento():
		return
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
	if foco_id != "":
		ui.foco = {"tela": cam.unproject_position(ponto_de(foco_id)), "nome": itens[foco_id]["nome"].call() if itens[foco_id]["nome"] is Callable else itens[foco_id]["nome"], "verbo": itens[foco_id]["verbo"]}


## Uma parede no caminho? Entre cômodos só passa pelo vão de uma porta aberta.
func _parede_no_meio(id: String, p: Vector3) -> bool:
	if id == "porta":
		return not Comodos.de(jogador.camera.global_position) in ["fora", "recepcao"]
	var a := jogador.camera.global_position
	var salas := [Comodos.de(a), Comodos.de(p)]
	if "fora" in salas and salas[0] != salas[1]:
		if not "recepcao" in salas or not recepcao.porta_aberta:
			return true
		var x := lerpf(a.x, p.x, (3.07 - a.z) / (p.z - a.z))
		return x < -2.8 or x > -1.6
	return not comodos.alcanca(id, a, p)


func _perto(id: String) -> bool:
	var p := ponto_de(id)
	return Vector2(p.x - jogador.global_position.x, p.z - jogador.global_position.z).length() < itens[id]["alcance"]


## Já viu, já leu: E, clique ou toque larga de uma vez a foto, a aproximação e a frase da tela.
## Se havia o que largar, o mesmo aperto não escolhe mais nada.
func largar() -> bool:
	var havia := ui.foto_aberta != null or jogador.de_perto() or ui.falando()
	ui.fechar_foto()
	jogador.afastar()
	ui.adiantar()
	return havia


func _toque(pos: Vector2) -> void:
	if not jogando or not (jogador.livre or jogador.de_perto() or ui.foto_aberta):
		return
	if largar() or not atento():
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
	if not jogando or not jogador.livre or not atento():
		return
	ui.aprendeu("tocar")
	_ultimo = id
	sons.toca("examinar")
	itens[id]["usar"].call()


## Pensamento do protagonista, e a pista que ele guarda.
func pensa(texto: String, pista := "") -> void:
	ui.falar([{"quem": "", "texto": texto}])
	if pista != "" and Estado.dar(pista):
		sons.toca("ideia")


## Pôr no bolso e tirar. Vale até a noite recomeçar; quem mostra e avisa é o inventário (catálogo em dados/itens.json).
func pegar(id: String) -> void:
	Estado.fatos["leva-" + id] = true
	Estado.mudou = true


func deixar(id: String) -> void:
	Estado.fatos.erase("leva-" + id)
	Estado.mudou = true


# ---------------------------------------------------------------- celular

func _montar_celular() -> void:
	const CAMINHO := "res://scripts/celular/celular.gd"
	if not ResourceLoader.exists(CAMINHO):
		return
	celular = load(CAMINHO).new()
	add_child(celular)
	celular.mostrar_botao(false)
	celular.connect("abriu", func():
		ui.fechar_foto(true)
		jogador.afastar(true)
		jogador.livre = false
		jogador.soltar_dedos())
	for n in ["mensagem", "digitar", "ligar_ok", "ligar_erro"]:
		sons.por(n)
	celular.connect("som_pedido", sons.toca)
	celular.connect("fechou", func(): jogador.livre = jogando or jogador.sentado)
