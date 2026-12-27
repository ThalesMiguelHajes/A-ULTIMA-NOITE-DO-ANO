class_name Comodos
extends Node3D
## Sala de estar, salão e escritório: portas, móveis, luzes, o que dá para examinar
## e por onde as pessoas andam. Só se desenha o cômodo que dá para ver.

const PASTA := "arquitetura/"
## [modelo, posição, giro, tamanho, meio do vão, lado de fora da folha, quem ela liga, nome]
const PORTAS := {
	"porta_sala": ["porta_dupla", Vector3(-4, 0, 0.4), 90.0, 1.4, Vector3(-4, 0, 0.4), Vector3.RIGHT, ["recepcao", "sala_estar"], "Porta dupla"],
	"porta_salao": ["porta_simples", Vector3(4, 0, 1.55), -90.0, 0.9, Vector3(4, 0, 2.0), Vector3.RIGHT, ["recepcao", "salao"], "Porta do salão"],
	"porta_escritorio": ["porta_simples", Vector3(-3.55, 0, -3), 0.0, 0.9, Vector3(-3.1, 0, -3.07), Vector3.BACK, ["recepcao", "escritorio"], "Porta do escritório"],
	"porta_jogos": ["", Vector3.ZERO, 0.0, 0.9, Vector3(-5.85, 0, -4.07), Vector3.BACK, ["sala_estar", "jogos"], "Porta"],
	"porta_cozinha": ["", Vector3.ZERO, 0.0, 0.9, Vector3(5.65, 0, -4.07), Vector3.BACK, ["salao", "cozinha"], "Porta da cozinha"],
}
## Por onde as pessoas andam. nome: [ponto, vizinhos…]
const CAMINHOS := {
	"r_porta": [Vector3(-2.2, 0, 2.2), "r_oeste", "r_frente"],
	"r_frente": [Vector3(0, 0, 0.6), "r_oeste", "r_leste"],
	"r_oeste": [Vector3(-3.0, 0, 0.4), "r_esc", "s_porta"],
	"r_leste": [Vector3(3.0, 0, 2.0), "l_porta"],
	"r_esc": [Vector3(-3.1, 0, -2.2), "r_balcao", "e_porta"],
	"r_balcao": [Vector3(1.3, 0, -2.0)],
	"s_porta": [Vector3(-5.2, 0, 0.4), "s_leste", "s_sul"],
	"s_leste": [Vector3(-5.25, 0, -1.6), "s_nordeste"],
	"s_nordeste": [Vector3(-5.7, 0, -2.75), "s_lareira", "s_jogos"],
	"s_lareira": [Vector3(-8.2, 0, -2.45), "s_noroeste"],
	"s_noroeste": [Vector3(-10.9, 0, -2.6), "s_oeste"],
	"s_oeste": [Vector3(-11.2, 0, 0.6), "s_sul"],
	"s_sul": [Vector3(-8.2, 0, 1.75)],
	"s_jogos": [Vector3(-5.85, 0, -3.4), "x_jogos"],
	"x_jogos": [Vector3(-5.85, 0, -5.2)],
	"l_porta": [Vector3(5.0, 0, 2.0), "l_sul", "l_oeste"],
	"l_sul": [Vector3(8.7, 0, 1.25), "l_leste"],
	"l_leste": [Vector3(11.2, 0, 0.2), "l_norte"],
	"l_norte": [Vector3(8.7, 0, -2.4), "l_oeste"],
	"l_oeste": [Vector3(5.7, 0, -1.6), "l_cozinha"],
	"l_cozinha": [Vector3(5.65, 0, -3.4), "x_cozinha"],
	"x_cozinha": [Vector3(5.65, 0, -5.2)],
	"e_porta": [Vector3(-3.1, 0, -3.9), "e_meio"],
	"e_meio": [Vector3(-2.75, 0, -5.3)],
	"v_porta": [Vector3(-2.2, 0, 4.3), "r_porta", "v_topo", "v_leste"],
	"v_leste": [Vector3(8.6, 0, 4.7), "v_fim"],
	"v_fim": [Vector3(12.6, 0, 5.2)],
	"v_topo": [Vector3(-2.2, 0, 5.6), "f_escada"],
	"f_escada": [Vector3(-2.2, -0.45, 8.5), "f_patio", "f_carro"],
	"f_carro": [Vector3(-3.4, -0.45, 11.5), "f_portao"],
	"f_portao": [Vector3(0, -0.45, 31)],
	"f_patio": [Vector3(-8, -0.45, 9.4), "f_chales"],
	"f_chales": [Vector3(-13, -0.45, 9)],
}
const SOMBRA := ["sofa", "mesa_centro", "mesa_salao", "cadeira", "escrivaninha", "poltrona", "aparador"]
const GRANDES := ["porta_simples", "tapete_grande", "estante", "lustre", "abajur", "arquivo_metal", "chave_pequena"]
const FOTO := "user://foto.png"

var mundo: Mundo
var portas := {}
var foto: ImageTexture                # a da Helena, tirada de verdade
var _salas := {}                      # cômodo -> Node3D
var _miudos := {}                     # cômodo -> o que não se vê do outro lado da porta
var _grafo := AStar3D.new()
var _nomes := []
var _fogo := OmniLight3D.new()
var _luzes := []                      # as que dependem da tomada
var _telas := []                      # telas que mostram a câmera
var _cam_vp := SubViewport.new()
var _foto_vp: SubViewport
var _polaroide := Node3D.new()
var _chave: Node3D
var _gaveta: Node3D
var _taca_extra: Node3D
var _radio := 0
var _t := 0.0
var _desde_camera := 9.0


func _ready() -> void:
	for n: String in CAMINHOS:
		_nomes.append(n)
		_grafo.add_point(_nomes.size() - 1, CAMINHOS[n][0])
	for n: String in CAMINHOS:
		for v in CAMINHOS[n].slice(1):
			_grafo.connect_points(_nomes.find(n), _nomes.find(v))
	_montar_salas()
	_montar_portas()
	_montar_luz()
	_montar_cameras()
	_montar_sons()
	_registrar()


# ---------------------------------------------------------------- lugares e caminhos

static func de(p: Vector3) -> String:
	if p.z > 3.07:
		return "fora"
	if p.x < -4.0:
		return "sala_estar" if p.z > -4.07 else "jogos"
	if p.x > 4.0:
		return "salao" if p.z > -4.07 else "cozinha"
	return "recepcao" if p.z > -3.07 else "escritorio"


## Pontos de `origem` até o lugar chamado `destino`, pelas portas.
func rota(origem: Vector3, destino: String) -> Array:
	var perto := -1
	var melhor := INF
	for i in _nomes.size():
		var q: Vector3 = CAMINHOS[_nomes[i]][0]
		if de(q) == de(origem) and q.distance_to(origem) < melhor:
			melhor = q.distance_to(origem)
			perto = i
	return Array(_grafo.get_point_path(maxi(perto, 0), _nomes.find(destino)))


## Estou junto de uma porta aberta que dá para `sala`?
func perto_do_vao(sala: String) -> bool:
	var j := mundo.jogador.global_position
	return portas.keys().any(func(id): return sala in PORTAS[id][6] and portas[id]["abertura"] > 0.0 and j.distance_to(PORTAS[id][4]) < 2.2)


## Dá para ver e tocar em `p` de onde a câmera está?
func alcanca(id: String, cam: Vector3, p: Vector3) -> bool:
	var a := de(cam)
	if portas.has(id):
		return a in PORTAS[id][6]
	var b := de(p)
	if a == b:
		return true
	for n: String in portas:
		var d: Dictionary = portas[n]
		if a in PORTAS[n][6] and b in PORTAS[n][6] and d["abertura"] > 0.5:
			var meio: Vector3 = PORTAS[n][4]
			var normal: Vector3 = PORTAS[n][5]
			var c := cam.lerp(p, (meio - cam).dot(normal) / (p - cam).dot(normal))
			return Vector2(c.x - meio.x, c.z - meio.z).length() < PORTAS[n][3] * 0.5
	return false


# ---------------------------------------------------------------- montar

func _montar_salas() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://modelos/arquitetura/montagem_trecho2.json"))
	for sala: String in d:
		var no := Node3D.new()
		no.name = sala
		add_child(no)
		_salas[sala] = no
		_miudos[sala] = []
		_sem_sombra(Pecas.por(no, PASTA + sala, Vector3.ZERO))
		for modelo: String in d[sala]:
			var nome := modelo.get_slice("/", 1)
			for l: Array in d[sala][modelo]:
				var p := Pecas.por(no, modelo, Vector3(l[0], l[1], l[2]), l[3])
				p.scale = Vector3.ONE * float(l[4])
				p.name = nome
				if not nome in SOMBRA:
					_sem_sombra(p)
					if not nome in GRANDES:
						_miudos[sala].append(p)
				if nome == "porta_simples":
					portas["porta_jogos" if sala == "sala_estar" else "porta_cozinha"] = {"folhas": [p.find_child("porta_simples", true, false)]}
				elif nome == "chave_pequena":
					_chave = p
				elif nome == "escrivaninha":
					_gaveta = p.find_child("gaveta_trancada", true, false)
	_montar_chamas()
	# o lugar a mais, que ninguém pôs
	_taca_extra = Pecas.por(_salas["salao"], PASTA + "lugar_posto", Vector3(10.52, 0.7605, -0.6), 90)
	_sem_sombra(_taca_extra)
	# a foto fica na mesa de centro
	_salas["sala_estar"].add_child(_polaroide)
	_polaroide.position = Vector3(-8.0, 0.452, -1.02)
	_polaroide.rotation_degrees.y = 14
	_quadro(_polaroide, Vector2(0.105, 0.125), Color("#e9e4d6"), 0.0)
	_quadro(_polaroide, Vector2(0.09, 0.085), Color.WHITE, 0.001).name = "imagem"
	_polaroide.get_node("imagem").position.z = -0.012


func _montar_chamas() -> void:
	var r := FastNoiseLite.new()
	r.frequency = 0.022
	r.fractal_octaves = 3
	var tex := NoiseTexture2D.new()
	tex.width = 128
	tex.height = 128
	tex.seamless = true
	tex.noise = r
	var m := ShaderMaterial.new()
	m.shader = load("res://scripts/chama.gdshader")
	m.set_shader_parameter("ruido", tex)
	for f in [[-0.26, 0.0, 0.42, 0.44], [0.02, 0.05, 0.50, 0.62], [0.27, -0.02, 0.38, 0.40]]:
		var c := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(f[2], f[3])
		q.center_offset.y = f[3] / 2
		q.material = m
		c.mesh = q
		c.position = Vector3(-8.2 + f[0], 0.26, -3.62 + f[1])
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_salas["sala_estar"].add_child(c)


func _quadro(pai: Node3D, tam: Vector2, cor: Color, y: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = tam
	var mat := StandardMaterial3D.new()
	mat.albedo_color = cor
	q.material = mat
	m.mesh = q
	m.position.y = y
	pai.add_child(m)
	return m


static func _sem_sombra(no: Node) -> void:
	for g: GeometryInstance3D in no.find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _montar_portas() -> void:
	for id: String in PORTAS:
		var c: Array = PORTAS[id]
		var d: Dictionary = portas.get(id, {})
		if c[0] != "":
			var no := Pecas.por(self, PASTA + c[0], c[1], c[2], Vector3(c[3], 2.1, 0.06))
			_sem_sombra(no)
			d["folhas"] = [no.find_child("porta_simples", true, false)] if c[0] == "porta_simples" else [no.find_child("folha_e", true, false), no.find_child("folha_d", true, false)]
		for f: Node3D in d["folhas"]:
			for b in f.find_children("*", "StaticBody3D", true, false):
				b.queue_free()                       # a folha girando não pode empurrar ninguém
		var ao_longo_x: bool = absf(c[5].z) > 0.5
		d["col"] = Pecas.colisao(self, c[4] + Vector3(0, 1.05, 0), Vector3(c[3], 2.1, 0.12) if ao_longo_x else Vector3(0.12, 2.1, c[3]))
		d["abertura"] = 0.0
		d["aberta"] = false
		d["pedida"] = 0.0
		portas[id] = d
		if c[0] != "":
			d["fresta"] = _tapar_frestas(d["folhas"], c, ao_longo_x)
		if id in ["porta_jogos", "porta_cozinha"]:      # do outro lado ainda não há nada: escuro
			var vao := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(c[3], 2.1)
			var preto := StandardMaterial3D.new()
			preto.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			preto.albedo_color = Color("#0d0805")
			q.material = preto
			vao.mesh = q
			vao.position = c[4] + Vector3(0, 1.05, -0.10)
			d["folhas"][0].get_parent().get_parent().add_child(vao)
			vao.global_position = c[4] + Vector3(0, 1.05, -0.10)


## Porta fechada não deixa ver o vazio pelas frestas: um miolo escuro dentro da folha.
func _tapar_frestas(folhas: Array, c: Array, ao_longo_x: bool) -> MeshInstance3D:
	var meio := Vector3.ZERO
	for f: MeshInstance3D in folhas:
		meio += (f.global_transform * f.get_aabb()).get_center() / folhas.size()
	var m := Pecas.caixa(self, Vector3.ZERO, Vector3(c[3] + 0.07, 2.2, 0.006) if ao_longo_x else Vector3(0.006, 2.2, c[3] + 0.07), "mat_fresta")
	m.position = Vector3(c[4].x if ao_longo_x else meio.x, 1.1, meio.z if ao_longo_x else c[4].z)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


func _luz(sala: String, p: Vector3, cor: String, energia: float, alcance: float, sombra := false, tomada := true) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = p
	l.light_color = Color(cor)
	l.light_energy = energia
	l.omni_range = alcance
	l.shadow_enabled = sombra
	l.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
	l.shadow_opacity = 0.75
	l.set_meta("base", energia)
	_salas[sala].add_child(l)
	if tomada:
		_luzes.append(l)
	return l


func _montar_luz() -> void:
	_fogo = _luz("sala_estar", Vector3(-8.2, 0.75, -2.75), "#ff8a3c", 1.5, 7.5, true, false)
	_luz("sala_estar", Vector3(-6.78, 1.25, 0.42), "#ffc98a", 0.5, 4.5)
	_luz("sala_estar", Vector3(-10.45, 1.25, -0.55), "#ffc98a", 0.42, 4.0)
	_luz("salao", Vector3(8.7, 2.15, -0.5), "#ffc37c", 0.95, 8.0, true)
	_luz("salao", Vector3(8.74, 1.25, -3.35), "#ff9a4a", 0.35, 2.6, false, false)
	_luz("escritorio", Vector3(-1.5, 1.3, -4.45), "#ffd08a", 0.75, 4.8, true)
	_luz("escritorio", Vector3(-3.3, 1.5, -6.2), "#7fb4d8", 0.35, 2.6, false, false)


func _montar_sons() -> void:
	var s := mundo.sons
	s.por("lareira", Vector3(-8.2, 0.5, -3.4), 2, true, 2.4)
	s.toca("lareira")
	s.por("radio_chiado", Vector3(-8.55, 0.7, 2.6), 0, false, 2.0)
	s.por("camera_flash", Vector3(-8.2, 1.4, 1.7), 2, false, 4.0)
	s.por("gaveta", Vector3(-1.12, 0.55, -5.66), 0, false, 2.0)


# ---------------------------------------------------------------- câmeras de verdade

## A câmera da recepção, para a TV e o monitor. Só grava quando alguém está olhando.
func _montar_cameras() -> void:
	_cam_vp.size = Vector2i(256, 192)
	_cam_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_cam_vp)
	var c := Camera3D.new()
	_cam_vp.add_child(c)
	c.fov = 78
	c.far = 14
	c.cull_mask = 1
	c.look_at_from_position(Vector3(3.6, 2.55, 2.6), Vector3(-0.4, 0.6, -0.9))
	var sh: Shader = load("res://scripts/tela_camera.gdshader")
	for t in [["sala_estar", "tv_tubo"], ["escritorio", "monitor_seguranca"]]:
		var no: Node = _salas[t[0]].find_child(t[1], true, false)
		var tela: MeshInstance3D = no.find_child("tela", true, false)
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("imagem", _cam_vp.get_texture())
		m.set_shader_parameter("ligada", 1.0 if t[1] == "monitor_seguranca" else 0.0)
		tela.material_override = m
		_telas.append(m)


func _filmar() -> void:
	mundo.recepcao.visible = true                # escondida para nós, não para a câmera
	for q: Pessoa in mundo.pessoas.values():
		if de(q.position) == "recepcao":
			q.desenhar(true)
	_cam_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


## 18h50: Helena tira a foto. Ela sai com quem estava lá, e com quem ninguém viu.
func _tirar_foto() -> void:
	if _foto_vp:
		_foto_vp.queue_free()
	_foto_vp = SubViewport.new()
	_foto_vp.size = Vector2i(480, 440)
	_foto_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(_foto_vp)
	var c := Camera3D.new()
	_foto_vp.add_child(c)
	c.fov = 60
	c.far = 20
	c.cull_mask = 3
	c.look_at_from_position(Vector3(-8.2, 1.6, 0.95), Vector3(-8.2, 1.0, -2.6))
	var luz := OmniLight3D.new()
	luz.light_energy = 1.3
	luz.light_color = Color("#fff4e2")
	luz.omni_range = 9
	luz.position = Vector3(-8.2, 1.75, 0.9)
	add_child(luz)
	# a silhueta: no lugar onde você estava, ou na ponta da fila
	var j := mundo.jogador.position
	var onde := Vector3(-9.42, 0, -2.7)
	if de(j) == "sala_estar" and j.z < -1.9:
		onde = Vector3(j.x, 0, j.z)
	var s := Sprite3D.new()
	s.texture = load("res://texturas/silhueta.png")
	s.pixel_size = 1.75 / 512.0
	s.position = onde + Vector3(0, 0.875, 0)
	s.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	s.layers = 2
	add_child(s)
	for p: Node3D in _salas.values():
		if p.name == "sala_estar":
			p.visible = true
	for q: Pessoa in mundo.pessoas.values():
		if de(q.position) == "sala_estar":
			q.desenhar(true)
	mundo.sons.toca("camera_flash")
	if de(j) == "sala_estar":
		mundo.ui.clarao()
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	if is_instance_valid(_foto_vp):
		var img := _foto_vp.get_texture().get_image()
		if img:                                      # sem tela (testes) não há imagem
			_revelar(img)
			if Estado.salvar_ligado:
				img.save_png(FOTO)
		_foto_vp.queue_free()
		_foto_vp = null
	s.queue_free()
	luz.queue_free()


func _revelar(img: Image) -> void:
	foto = ImageTexture.create_from_image(img)
	var m: StandardMaterial3D = (_polaroide.get_node("imagem") as MeshInstance3D).mesh.surface_get_material(0)
	m.albedo_texture = foto


# ---------------------------------------------------------------- examinar

func _registrar() -> void:
	var m := mundo
	for id: String in PORTAS:
		var c: Array = PORTAS[id]
		m.registrar(id, func(): return m.ponto_na_porta(c[4] + Vector3(0, 1.05, 0), c[5], c[3] * 0.42), c[7], "Abrir", func(): _abrir(id), 1.7,
			func(): return not portas[id]["aberta"])

	# sala de estar
	m.registrar("lareira", Vector3(-8.2, 0.45, -3.3), "Lareira", "Olhar", func(): m.pensa("Entre as cinzas, um pedaço de papel que não queimou inteiro. Dá para ler: PÊNDULO.", "p-lareira"), 1.9)
	m.registrar("manual", Vector3(-10.89, 1.4, -3.6), "Livro na estante", "Ler", func(): m.pensa("Manual de eletrônica. As margens estão cheias de frequências e horários, a lápis.", "p-manual"))
	m.registrar("sofa", Vector3(-7.95, 0.5, 0.25), "Sofá", "Olhar", _olhar_sofa, 1.9)
	m.registrar("molduras", Vector3(-4.2, 1.6, 2.1), "Fotografias", "Olhar", func(): m.pensa("A pousada sendo construída. Numa delas, uma porta de metal no barranco. Na seguinte, a porta sumiu atrás dos tijolos.", "p-molduras"))
	m.registrar("janela", Vector3(-12.2, 1.5, -0.3), "Janela", "Olhar", func(): m.pensa("O lago deve estar lá, atrás da neblina. No vidro aparece a sala inteira. Menos eu."), 2.0)
	m.registrar("presentes", Vector3(-9.95, 0.35, 2.45), "Presentes", "Olhar", func(): m.pensa("Amigo secreto. Todos os pacotes têm nome. Um tem a etiqueta em branco.", "p-presente"))
	m.registrar("tv", Vector3(-4.6, 0.85, -2.2), "Televisão", "Tocar", _ligar_tv)
	m.registrar("radio", Vector3(-8.55, 0.72, 2.6), "Rádio", "Tocar", _ligar_radio)
	m.registrar("tomada_sala", Vector3(-4.2, 0.35, -1.05), "Tomada", "Carregar", _carregar.bind("sala_estar"))
	m.registrar("fotografia", func(): return _polaroide.global_position, "Fotografia", "Pegar", _ver_foto, 1.9, func(): return _polaroide.visible)

	# salão
	m.registrar("mesa", Vector3(8.7, 0.85, -0.5), "Mesa posta", "Olhar", func():
		if Estado.noites > 0:
			m.pensa("Nove pratos. Da outra vez eram oito.", "p-nove")
		else:
			m.pensa("Oito pratos, oito taças. Tudo alinhado."), 2.3)
	m.registrar("vinho", Vector3(8.18, 1.05, -3.65), "Garrafas de vinho", "Tocar", func(): m.pensa("O salão está quente. Uma das garrafas está coberta de gelo.", "p-vinho"))
	m.registrar("romano", Vector3(8.7, 1.85, -3.9), "Relógio do salão", "Olhar", func():
		m.jogador.olhar_de_perto(Vector3(8.7, 1.8, -3.95), 32.0, 2.4)
		m.pensa("%s. Não bate com o da recepção." % Estado.hora_texto().replace(":", "h"), "p-romano"), 2.2)
	m.registrar("aparador", Vector3(9.0, 0.6, -3.5), "Aparador", "Abrir", func(): m.pensa("Velas, fósforos, panos de mesa."))
	m.registrar("avisos", Vector3(6.98, 1.58, -3.9), "Quadro de avisos", "Ler", func():
		m.jogador.olhar_de_perto(Vector3(6.98, 1.58, -4.0), 38.0, 3.4)
		if Estado.noites > 1:
			m.pensa("Tem um papel novo, escrito à mão: \"Não permita que o jantar termine.\"", "p-aviso")
		else:
			var novo := Estado.dar("helena")
			m.pensa("18h30, sinuca. 18h50, foto. 19h40, jantar. 20h30, amigo secreto.%s" % (" E o telefone da Helena." if novo else ""), "p-programa"), 2.0)
	m.registrar("retrato_vale", Vector3(9.28, 1.02, -3.65), "Porta-retratos", "Olhar", func(): m.pensa("O vale antes da pousada. Onde ficam os chalés havia uma torre de metal.", "p-torre"))

	# escritório
	m.registrar("computador_b", Vector3(-1.45, 1.0, -5.5), "Computador", "Olhar", func():
		if m.recepcao.energia:
			m.pensa("Contas de luz. Em todo dezembro o consumo dobra, com a pousada vazia.", "p-contas")
		else:
			m.pensa("Apagado."))
	m.registrar("gaveta_e", Vector3(-1.1, 0.55, -5.66), "Gaveta com fechadura", "Abrir", _abrir_gaveta)
	m.registrar("meninas", Vector3(-1.6, 0.86, -4.75), "Fotografia", "Olhar", func(): m.pensa("Duas garotas rindo na beira de um lago. Uma delas trabalha no balcão.", "p-meninas"))
	m.registrar("pasta", Vector3(-1.31, 0.8, -5.02), "Pasta de documentos", "Ler", func(): m.pensa("O terreno foi comprado do governo em 1998. \"Sem uso desde 1991.\"", "p-terreno"))
	m.registrar("monitor", Vector3(-3.5, 1.45, -6.45), "Monitor de segurança", "Olhar", func():
		m.jogador.olhar_de_perto(Vector3(-3.55, 1.45, -6.6), 34.0, 3.0)
		m.pensa("A câmera da recepção, ao vivo. A data no canto é 20 de dezembro.", "p-cameras"), 2.0)
	m.registrar("arquivo_e", Vector3(-3.62, 0.8, -6.35), "Arquivo de metal", "Abrir", func(): m.pensa("Reservas antigas, por ano. As de dezembro foram arrancadas."))


func _abrir(id: String) -> void:
	var aqui := de(mundo.jogador.position)
	match id:
		"porta_jogos":
			mundo.pensa("Trancada. Bolas de sinuca batendo do outro lado." if Estado.hora() >= 1109 and Estado.hora() < 1129 else "Trancada.")
			return
		"porta_cozinha":
			mundo.pensa("Trancada. Cheiro de pinhão cozido.")
			return
		"porta_escritorio":
			if aqui == "recepcao" and not Estado.tem("atalho-escritorio"):
				mundo.pensa("Trancada. Só abre por dentro.")
				return
			if Estado.dar("atalho-escritorio"):
				mundo.sons.toca("porta_destranca")
				mundo.pensa("Destranquei por dentro.")
	portas[id]["pedida"] = 4.0


func _olhar_sofa() -> void:
	if Estado.tem("p-chave"):
		mundo.pensa("Couro velho. Uma caneca pela metade no braço.")
		return
	mundo.pensa("Uma chave pequena entre as almofadas. Pequena demais para uma porta.", "p-chave")
	_chave.visible = false


func _abrir_gaveta() -> void:
	if not Estado.tem("p-chave"):
		mundo.pensa("Trancada. A fechadura é pequena.")
		return
	mundo.sons.toca("gaveta")
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(_gaveta, "position", _gaveta.get_meta("fechada") + Vector3(0, 0, 0.24), 0.7)
	mundo.pensa("A chave do sofá serve. Folhas datilografadas, 1987: PROJETO PÊNDULO. O resto está riscado.", "p-pendulo")


func _carregar(onde: String) -> void:
	if not mundo.recepcao.energia:
		mundo.pensa("Sem energia.")
		return
	Estado.salvar(onde)
	mundo.guardar()
	mundo.ui.salvou()


func _ligar_tv() -> void:
	if not mundo.recepcao.energia:
		mundo.pensa("Nada. Sem energia.")
		return
	var liga: bool = _telas[0].get_shader_parameter("ligada") < 0.5
	_telas[0].set_shader_parameter("ligada", 1.0 if liga else 0.0)
	_desde_camera = 9.0
	mundo.sons.toca("luminaria_falha")
	if liga:
		mundo.pensa("Não tem antena, nem cabo. E mostra a recepção, agora.", "p-tv")


func _ligar_radio() -> void:
	if not mundo.recepcao.energia:
		mundo.pensa("Nada. Sem energia.")
		return
	mundo.sons.toca("radio_chiado")
	if not Estado.tem("p-frequencias"):
		mundo.pensa("Só chiado. Preciso saber onde parar o ponteiro.")
		return
	_radio += 1
	if _radio % 2 == 1:
		mundo.ui.falar([{"quem": "96.45", "texto": "Mauro? Tá me ouvindo? O gerador auxiliar voltou a funcionar."},
			{"quem": "96.45", "texto": "Mas tem alguma coisa puxando energia lá debaixo."},
			{"quem": "96.45", "texto": "Eu já desliguei todos os disjuntores daqui. Todos."}])
		_achar("p-9645")
	else:
		mundo.ui.falar([{"quem": "101.37", "texto": "Registro experimental número dezessete."},
			{"quem": "101.37", "texto": "O intervalo entre as repetições permanece estável."},
			{"quem": "101.37", "texto": "Seis horas e dezenove minutos."}])
		_achar("p-10137")


func _achar(pista: String) -> void:
	if Estado.dar(pista):
		mundo.sons.toca("ideia")


func _ver_foto() -> void:
	mundo.ui.mostrar_foto(foto)
	mundo.pensa("Sete pessoas na frente da lareira. Eu conto oito.", "p-foto")


# ---------------------------------------------------------------- a noite passa

func situar(minuto: int) -> void:
	if not _gaveta.has_meta("fechada"):
		_gaveta.set_meta("fechada", _gaveta.position)
	_gaveta.position = _gaveta.get_meta("fechada")
	_chave.visible = not Estado.tem("p-chave")
	_taca_extra.visible = Estado.noites > 0
	if minuto < 1130:
		foto = null
	elif foto == null and Estado.salvar_ligado and FileAccess.file_exists(FOTO):
		_revelar(Image.load_from_file(FOTO))
	_polaroide.visible = minuto >= 1131
	_telas[0].set_shader_parameter("ligada", 0.0)
	for id in portas:
		portas[id]["pedida"] = 0.0
		portas[id]["aberta"] = false
		portas[id]["abertura"] = 0.0
	_energia(minuto < 1363)


func no_minuto(minuto: int) -> void:
	match minuto:
		1130:
			_tirar_foto()
		1131:
			_polaroide.visible = true
		1363:
			_energia(false)
	for c: Dictionary in Estado.dados["cenas"]:
		if int(c["as"]) == minuto and de(mundo.jogador.position) == c["onde"]:
			mundo.ui.falar(c["falas"])


func _energia(ligada: bool) -> void:
	for l: OmniLight3D in _luzes:
		l.light_energy = l.get_meta("base") if ligada else 0.0
	if not ligada:
		_telas[0].set_shader_parameter("ligada", 0.0)


func _process(delta: float) -> void:
	_t += delta
	var j := mundo.jogador.global_position
	var aqui := de(j)
	# o que dá para ver daqui
	var vistos := {aqui: true}
	for id: String in portas:
		var d: Dictionary = portas[id]
		var meio: Vector3 = PORTAS[id][4]
		var passa: bool = mundo.pessoas.values().any(func(x): return x.visible and x.andando() and x.global_position.distance_to(meio) < 1.25)
		d["pedida"] -= delta
		var quer: bool = passa or d["pedida"] > 0.0 or (d["aberta"] and Vector2(j.x - meio.x, j.z - meio.z).length() < 1.0 and not id in ["porta_jogos", "porta_cozinha"])
		if quer != d["aberta"]:
			d["aberta"] = quer
			mundo.sons.toca("porta_abre")
			if not id in ["porta_jogos", "porta_cozinha"]:
				d["col"].collision_layer = 0 if quer else 1
		if d["abertura"] != (1.0 if quer else 0.0):
			d["abertura"] = move_toward(d["abertura"], 1.0 if quer else 0.0, 1.8 * delta)
			for i in d["folhas"].size():
				d["folhas"][i].rotation.y = d["abertura"] * deg_to_rad(95.0) * (-1.0 if i == 1 else 1.0)
		if d.has("fresta"):
			d["fresta"].visible = d["abertura"] == 0.0
		if d["abertura"] > 0.0 and aqui in PORTAS[id][6]:
			for s in PORTAS[id][6]:
				vistos[s] = true
	for s: String in _salas:
		_salas[s].visible = vistos.has(s)
		var perto := aqui == s or perto_do_vao(s)
		if _miudos[s][0].visible != perto:
			for n: Node3D in _miudos[s]:
				n.visible = perto
	var na_frente := aqui == "fora" and j.z < 40.0
	mundo.recepcao.visible = vistos.has("recepcao") or na_frente
	for q: Pessoa in mundo.pessoas.values():
		var onde := de(q.position)
		q.desenhar(vistos.has(onde) or (na_frente and onde == "recepcao") or (onde == "fora" and q.position.distance_to(j) < 30.0))
	if vistos.has("sala_estar"):
		_fogo.light_energy = 1.45 + sin(_t * 9.0) * 0.10 + sin(_t * 23.0 + 1.0) * 0.08 + sin(_t * 3.1) * 0.10
	_ponteiros()
	# a câmera grava uma vez por segundo, e só com alguém olhando para a tela
	_desde_camera += delta
	if _desde_camera > 1.0 and ((aqui == "sala_estar" and _telas[0].get_shader_parameter("ligada") > 0.5) or aqui == "escritorio"):
		_desde_camera = 0.0
		_filmar()


func _ponteiros() -> void:
	var r: Node = _salas["salao"]
	if not r.visible:
		return
	var h := Estado.minuto if Estado.hora() < 1411 else Estado.minuto - sin(_t * 0.5) * 160.0
	var pm: Node3D = r.find_child("ponteiro_minuto", true, false)
	var ph: Node3D = r.find_child("ponteiro_hora", true, false)
	if pm and ph:
		pm.rotation.z = -TAU * fmod(h, 60.0) / 60.0
		ph.rotation.z = -TAU * fmod(h, 720.0) / 720.0
