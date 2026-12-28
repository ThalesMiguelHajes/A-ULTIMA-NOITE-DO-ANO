class_name Comodos
extends Node3D
## Os cômodos além da recepção: portas, móveis, luzes, o que dá para examinar
## e por onde as pessoas andam. Só se desenha o cômodo que dá para ver.

const PASTA := "arquitetura/"
## [modelo, posição, giro, tamanho, meio do vão, lado de fora da folha, quem ela liga, nome]
const PORTAS := {
	"porta_sala": ["porta_dupla", Vector3(-4, 0, 0.4), 90.0, 1.4, Vector3(-4, 0, 0.4), Vector3.RIGHT, ["recepcao", "sala_estar"], "Porta dupla"],
	"porta_salao": ["porta_simples", Vector3(4, 0, 1.55), -90.0, 0.9, Vector3(4, 0, 2.0), Vector3.RIGHT, ["recepcao", "salao"], "Porta do salão"],
	"porta_escritorio": ["porta_simples", Vector3(-3.55, 0, -3), 0.0, 0.9, Vector3(-3.1, 0, -3.07), Vector3.BACK, ["recepcao", "escritorio"], "Porta do escritório"],
	"porta_jogos": ["", Vector3.ZERO, 0.0, 0.9, Vector3(-5.85, 0, -4.07), Vector3.BACK, ["sala_estar", "jogos"], "Porta da sala de jogos"],
	"porta_cozinha": ["", Vector3.ZERO, 0.0, 0.9, Vector3(5.65, 0, -4.07), Vector3.BACK, ["salao", "cozinha"], "Porta da cozinha"],
	"porta_servico": ["", Vector3.ZERO, 0.0, 0.9, Vector3(11.04, 0, -6.05), Vector3.RIGHT, ["cozinha", "servico"], "Porta de serviço"],
	"porta_maquinas": ["", Vector3.ZERO, 0.0, 0.9, Vector3(12.2, 0, -14.07), Vector3.BACK, ["servico", "maquinas"], "Porta de metal"],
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
	"x_jogos": [Vector3(-5.85, 0, -5.2), "j_sul", "j_leste"],
	"j_leste": [Vector3(-6.6, 0, -7.3)],
	"j_sul": [Vector3(-8.9, 0, -5.6), "j_oeste"],
	"j_oeste": [Vector3(-11.1, 0, -6.0)],
	"l_porta": [Vector3(5.0, 0, 2.0), "l_sul", "l_oeste"],
	"l_sul": [Vector3(8.7, 0, 1.25), "l_leste"],
	"l_leste": [Vector3(11.2, 0, 0.2), "l_norte"],
	"l_norte": [Vector3(8.7, 0, -2.4), "l_oeste"],
	"l_oeste": [Vector3(5.7, 0, -1.6), "l_cozinha"],
	"l_cozinha": [Vector3(5.65, 0, -3.4), "x_cozinha"],
	"x_cozinha": [Vector3(5.65, 0, -5.2), "k_oeste", "k_sul"],
	"k_oeste": [Vector3(5.7, 0, -7.2), "k_norte"],
	"k_norte": [Vector3(7.7, 0, -8.5)],
	"k_sul": [Vector3(7.7, 0, -5.8), "k_leste"],
	"k_leste": [Vector3(9.5, 0, -6.05), "w_porta"],
	"w_porta": [Vector3(12.2, 0, -6.05), "w_norte"],
	"w_norte": [Vector3(12.2, 0, -13.2), "x_maquinas"],
	"x_maquinas": [Vector3(12.2, 0, -14.9), "m_oeste"],
	"m_oeste": [Vector3(8.8, 0, -15.4)],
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
const SOMBRA := ["sofa", "mesa_centro", "mesa_salao", "cadeira", "escrivaninha", "poltrona", "aparador", "mesa_sinuca", "mesa_preparo", "mesa_bistro"]
const GRANDES := ["porta_simples", "tapete_grande", "estante", "lustre", "abajur", "arquivo_metal", "chave_pequena", "luminaria_sinuca", "luminaria_fluorescente", "panelas_penduradas", "bolas_sinuca", "geladeira", "gerador", "varal"]
const APELIDO := {"sala_jogos": "jogos"}      # nome no arquivo de montagem -> cômodo
const TACADA := {"bola_branca": Vector2(0.10, 0.10), "bola_8": Vector2(1.04, 0.0)}   # onde as bolas param
const QUEDA := 1363                          # 22h43
const FOTO := "user://foto.png"

static var SOMBRAS := not OS.has_feature("mobile")      # cada luz com sombra desenha a sala mais seis vezes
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
var _branco := 87.9                   # onde está o ponteiro do rádio da cozinha
var _casas := {}                      # peça que se mexe -> transformação de quando está quieta
var _gota := MeshInstance3D.new()
var _luz_geladeira: OmniLight3D
var _placar_novo := Node3D.new()
var maquinas := Maquinas.new()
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
	maquinas.mundo = mundo
	maquinas.comodos = self
	add_child(maquinas)
	maquinas.montar()


# ---------------------------------------------------------------- lugares e caminhos

static func de(p: Vector3) -> String:
	if p.z > 3.07:
		return "fora"
	if p.x > 4.0 and p.z < -14.07:
		return "maquinas"
	if p.x > 11.07 and p.z < -4.07:
		return "servico"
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


## De um ponto qualquer a outro, pelos caminhos da casa.
func rota_ate(origem: Vector3, alvo: Vector3) -> Array:
	if de(origem) == de(alvo) and origem.distance_to(alvo) < 5.0:
		return [origem.lerp(alvo, 0.65)]
	var nome := ""
	var melhor := INF
	for n: String in _nomes:
		var q: Vector3 = CAMINHOS[n][0]
		if de(q) == de(alvo) and q.distance_to(alvo) < melhor:
			melhor = q.distance_to(alvo)
			nome = n
	return rota(origem, nome)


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
	for chave: String in d:
		var sala: String = APELIDO.get(chave, chave)
		var no := Node3D.new()
		no.name = sala
		add_child(no)
		_salas[sala] = no
		_miudos[sala] = []
		_sem_sombra(Pecas.por(no, PASTA + chave, Vector3.ZERO))
		for modelo: String in d[chave]:
			var nome := modelo.get_slice("/", 1)
			for l: Array in d[chave][modelo]:
				var p := Pecas.por(no, modelo, Vector3(l[0], l[1], l[2]), l[3])
				p.scale = Vector3.ONE * float(l[4])
				p.name = nome
				if not nome in SOMBRA:
					_sem_sombra(p)
					if not nome in GRANDES:
						_miudos[sala].append(p)
				if nome.begins_with("porta_"):           # a porta é dos dois lados: não some com o cômodo
					_miudos[sala].erase(p)
					p.reparent(self)
				if nome in ["porta_servico", "porta_maquinas"]:
					for b in p.find_children("*", "StaticBody3D", true, false):
						b.free()
					portas[nome] = {"folhas": [p.find_child("folha", true, false)]}
				elif nome == "porta_simples":
					portas["porta_jogos" if sala == "sala_estar" else "porta_cozinha"] = {"folhas": [p.find_child("porta_simples", true, false)]}
				elif nome == "chave_pequena":
					_chave = p
				elif nome == "escrivaninha":
					_gaveta = p.find_child("gaveta_trancada", true, false)
	_montar_chamas()
	_montar_cozinha_e_jogos()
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
		d["fresta"] = _tapar_frestas(d["folhas"], c, ao_longo_x)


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
	l.shadow_enabled = sombra and SOMBRAS
	l.omni_shadow_mode = OmniLight3D.SHADOW_CUBE     # o outro modo não existe neste renderizador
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
	_luz("cozinha", Vector3(6.02, 2.55, -7.4), "#eaf3ff", 0.85, 6.0, true)
	_luz("cozinha", Vector3(9.78, 2.55, -7.4), "#eaf3ff", 0.75, 5.5)
	_luz_geladeira = _luz("cozinha", Vector3(4.86, 1.5, -9.0), "#f2f8ff", 0.0, 2.6, false, false)
	_luz("jogos", Vector3(-8.9, 1.62, -7.3), "#ffd59a", 1.25, 5.8, true)
	_luz("escritorio", Vector3(-3.3, 1.5, -6.2), "#7fb4d8", 0.35, 2.6, false, false)


func _montar_sons() -> void:
	var s := mundo.sons
	s.por("lareira", Vector3(-8.2, 0.5, -3.4), 2, true, 2.4)
	s.toca("lareira")
	s.por("radio_chiado", Vector3(-8.55, 0.7, 2.6), 0, false, 2.0)
	s.por("camera_flash", Vector3(-8.2, 1.4, 1.7), 2, false, 4.0)
	s.por("gaveta", Vector3(-1.12, 0.55, -5.66), 0, false, 2.0)
	s.por("viola", Vector3(10.42, 1.0, -9.6), -4, true, 1.1)
	s.por("geladeira", Vector3(4.86, 0.8, -9.6), 0, true, 0.9)
	s.por("pingo", Vector3(6.62, 0.75, -9.7), -2, false, 1.6)
	s.por("bolas", Vector3(-8.6, 0.8, -7.2), 0, false, 2.6)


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
	elif Estado.noites == 0:                     # na primeira noite você só sai na foto se estiver nela
		onde = Vector3(0, -50, 0)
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
	for i in 2:                                      # sem tela (testes) o desenho nunca termina
		if DisplayServer.get_name() == "headless":
			await get_tree().process_frame
		else:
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
	m.registrar("janela", Vector3(-12.2, 1.5, -0.3), "Janela", "Olhar", func(): m.pensa("O lago deve estar lá, atrás da neblina. No vidro aparece a sala inteira. Menos eu." if Estado.noites > 0 else "O lago deve estar lá, atrás da neblina. O meu reflexo demora um segundo a mais para se mexer."), 2.0)
	m.registrar("presentes", Vector3(-9.95, 0.35, 2.45), "Presentes", "Olhar", func(): _olhar_presentes())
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

	# cozinha
	m.registrar("geladeira", Vector3(4.86, 1.15, -9.25), "Geladeira", "Abrir", _abrir_geladeira)
	m.registrar("radio_b", Vector3(10.42, 1.0, -9.65), "Rádio branco", "Tocar", _mexer_radio_branco)
	m.registrar("utensilios", Vector3(9.63, 0.77, -9.32), "Gaveta", "Abrir", _abrir_utensilios)
	m.registrar("limpeza", Vector3(6.62, 0.5, -9.33), "Armário da pia", "Abrir", _abrir_limpeza)
	m.registrar("torneira", Vector3(6.62, 1.05, -9.74), "Torneira", "Olhar", _olhar_torneira)
	m.registrar("escala", Vector3(4.17, 1.64, -7.3), "Escala de funcionários", "Ler", _olhar_quadro_funcionarios, 2.0)
	m.registrar("panela", Vector3(8.76, 1.0, -9.47), "Panela", "Olhar", func(): m.pensa("Entrevero, no fogo baixo. A colher ficou dentro." if Estado.noites == 0 else "A mesma colher, esquecida na mesma panela."))
	m.registrar("tomada_cozinha", Vector3(9.75, 1.18, -9.97), "Tomada", "Carregar", _carregar.bind("cozinha"))

	# sala de jogos
	m.registrar("sinuca", Vector3(-8.9, 0.8, -6.75), "Mesa de sinuca", "Olhar", func():
		m.pensa("O pano está gasto no meio. A bola 8 está na mesa." if Estado.noites < 2 else "Eu já vi esta mesa. Bola por bola."), 1.9)
	m.registrar("placar", Vector3(-12.25, 1.68, -7.3), "Placar", "Ler", func():
		m.jogador.olhar_de_perto(Vector3(-12.3, 1.68, -7.3), 34.0, 3.2)
		if Estado.noites > 1:
			m.pensa("Os nomes deles, com pontos. Eles ainda não jogaram. A última linha está em branco.", "p-placar")
		else:
			m.pensa("Neusa, Seu Ivo, Cláudio, Tânia. Gente que passou por aqui."), 2.0)
	m.registrar("alvo", Vector3(-12.25, 1.73, -5.35), func(): return "Alvo de dardos" if _peca("jogos", "alvo").visible else "Buraco na parede", "Mexer", _tirar_alvo, 1.9)
	m.registrar("memoria", Vector3(-10.73, 1.2, -9.55), "Jogo da memória", "Abrir", func(): m.pensa("Tem cartas a mais. São fotos da pousada. Uma é de dentro de um quarto, e o chaveiro na cama diz 06.", "p-cartas"))
	m.registrar("armario_j", Vector3(-10.95, 0.45, -9.54), "Armário", "Abrir", _abrir_armario_jogos)
	m.registrar("caixa_som", Vector3(-6.06, 1.1, -9.04), "Caixa de som", "Tocar", func():
		# tem bateria: me sente mesmo sem luz
		m.sons.toca("luminaria_falha")
		m.ui.falar([{"quem": "Gravação", "texto": "Tá gravando? …Tá."}, {"quem": "Gravação", "texto": "Depois do Ano-Novo eu saio. Ainda não sei como contar pra eles."},
			{"quem": "Gravação", "texto": "Não é medo. É que eu não quero perder mais ninguém."}])
		_achar("p-gravacao"))
	m.registrar("vitorias", Vector3(-8.3, 1.7, -9.95), "Fotografias", "Olhar", func(): m.pensa("Hóspedes comemorando. Troféus de plástico."), 2.0)
	m.registrar("tomada_jogos", Vector3(-5.03, 0.35, -6.2), "Tomada", "Carregar", _carregar.bind("jogos"))


func _abrir(id: String) -> void:
	var aqui := de(mundo.jogador.position)
	match id:
		"porta_escritorio":
			if aqui == "recepcao" and not Estado.tem("atalho-escritorio"):
				mundo.pensa("Trancada. Só abre por dentro.")
				return
			if Estado.dar("atalho-escritorio"):
				mundo.sons.toca("porta_destranca")
				mundo.pensa("Destranquei por dentro.")
		"porta_maquinas":
			var mauro: Pessoa = mundo.pessoas["mauro"]
			var la_dentro := mauro.visible and de(mauro.position) == "maquinas"
			if aqui == "servico" and not la_dentro and not Estado.tem("atalho-maquinas"):
				mundo.pensa("Trancada. Cheiro de diesel. O chão vibra.")
				return
			if aqui == "maquinas" and Estado.dar("atalho-maquinas"):
				mundo.sons.toca("porta_destranca")
				mundo.pensa("Tirei o trinco por dentro. Agora abre dos dois lados.")
	portas[id]["pedida"] = 4.0


func _olhar_presentes() -> void:
	if Estado.noites == 0:
		mundo.pensa("Amigo secreto. Cada pacote tem um nome. Tem um com o meu." if not Estado.fatos.has("ganhou-caneca") else "Papel rasgado e fita. A festa foi boa.")
	elif Estado.tem("p-caneca-nome"):
		mundo.pensa("Todos os pacotes têm nome. O que ontem era meu está com a etiqueta em branco.", "p-presente")
	else:
		mundo.pensa("Amigo secreto. Todos os pacotes têm nome. Um tem a etiqueta em branco.", "p-presente")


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
	if not (mundo.recepcao.energia or (onde in Maquinas.SALAS and maquinas.girando)):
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
	if Estado.noites > 0:
		mundo.pensa("Sete pessoas na frente da lareira. Eu conto oito.", "p-foto")
	elif Estado.fatos.has("foto-sem") or Estado.fatos.has("foto-tirou"):
		mundo.pensa("Todo mundo. Menos eu.")
	else:
		mundo.pensa("Todo mundo saiu nítido. Eu saí como um borrão escuro.", "p-borrao")


# ---------------------------------------------------------------- cozinha e sala de jogos

func _peca(sala: String, nome: String) -> Node3D:
	return _salas[sala].find_child(nome, true, false)


func _montar_cozinha_e_jogos() -> void:
	for x in [["cozinha", ["porta_limpeza", "gaveta_utensilios", "ponteiro"]], ["jogos", ["bola_branca", "bola_8"]]]:
		for n: String in x[1]:
			var no := _peca(x[0], n)
			_casas[no] = no.transform
	for x in [["cozinha", "geladeira"], ["jogos", "estante_jogos"]]:
		for lado in ["porta_e", "porta_d"]:
			var no: Node3D = _peca(x[0], x[1]).find_child(lado, true, false)
			_casas[no] = no.transform
	var e := SphereMesh.new()
	e.radius = 0.006
	e.height = 0.016
	e.radial_segments = 6
	e.rings = 3
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#cfe2ee")
	m.roughness = 0.1
	e.material = m
	_gota.mesh = e
	_gota.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_salas["cozinha"].add_child(_gota)
	# a lousa de quem ainda não jogou
	_salas["jogos"].add_child(_placar_novo)
	_placar_novo.position = Vector3(-12.232, 1.68, -7.3)
	_placar_novo.rotation_degrees.y = 90
	var fundo := _quadro(_placar_novo, Vector2(0.94, 0.35), Color("#26332c"), 0.0)
	fundo.rotation_degrees.x = 90
	var l := Label3D.new()
	l.font = load("res://scripts/celular/fontes/PatrickHand-Regular.ttf")
	l.text = "Kaio  2      Agnes  5\nLeroy  1     Kim  4\nCaio  3      ______"
	l.font_size = 48
	l.outline_size = 0
	l.shaded = true
	l.pixel_size = 0.0019
	l.modulate = Color("#dfe6df")
	l.position.z = 0.004
	_placar_novo.add_child(l)


## Portas de móvel: abrem juntas e fecham sozinhas.
func _abre_portas(movel: Node3D, seg: float) -> void:
	for x in [["porta_e", -100.0], ["porta_d", 100.0]]:
		var no: Node3D = movel.find_child(x[0], true, false)
		var tw := create_tween().set_trans(Tween.TRANS_SINE)
		tw.tween_property(no, "rotation:y", deg_to_rad(x[1]), 0.6)
		tw.tween_interval(seg)
		tw.tween_property(no, "rotation:y", 0.0, 0.7)


func _abrir_geladeira() -> void:
	var g := _peca("cozinha", "geladeira")
	if g.has_meta("aberta"):
		return
	g.set_meta("aberta", true)
	var dentro := _peca("cozinha", "interior")
	dentro.visible = true
	_luz_geladeira.light_energy = 0.22 if mundo.recepcao.energia else 0.0
	_abre_portas(g, 4.5)
	if Estado.noites > 1:
		mundo.pensa("Dois potes da mesma compra. Um está fresco. O outro apodreceu há muito tempo.", "p-potes")
	else:
		mundo.pensa("Comida, gelo, sobremesas. Dá para uma semana.")
	await get_tree().create_timer(5.9).timeout
	g.remove_meta("aberta")
	dentro.visible = false
	_luz_geladeira.light_energy = 0.0


func _abrir_limpeza() -> void:
	var dentro := _peca("cozinha", "limpeza")
	var porta := _peca("cozinha", "porta_limpeza")
	if dentro.visible:
		return
	dentro.visible = true
	mundo.pensa("Produtos, panos, luvas de borracha.")
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(porta, "rotation:y", deg_to_rad(-100), 0.6)
	tw.tween_interval(3.5)
	tw.tween_property(porta, "rotation:y", 0.0, 0.6)
	tw.tween_callback(func(): dentro.visible = false)


func _abrir_utensilios() -> void:
	var g := _peca("cozinha", "gaveta_utensilios")
	var aberta: bool = g.position.z > _casas[g].origin.z + 0.1
	mundo.sons.toca("gaveta")
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(g, "position:z", _casas[g].origin.z + (0.0 if aberta else 0.34), 0.6)
	if not aberta:
		mundo.pensa("Facas, tesouras, abridores.")


func _olhar_quadro_funcionarios() -> void:
	mundo.jogador.olhar_de_perto(Vector3(4.17, 1.64, -7.3), 36.0, 3.4)
	if Estado.noites > 2:
		mundo.pensa("Os mesmos turnos, na mesma data, escritos por mãos diferentes.", "p-turnos")
	else:
		mundo.pensa("Os horários de Lívia, Mauro e Beatriz. Sexta: jantar às 19h40, oito pessoas.", "p-escala")


func _mexer_radio_branco() -> void:
	if not mundo.recepcao.energia:
		_branco = 101.37
		mundo.sons.toca("radio_chiado")
		mundo.ui.falar([{"quem": "101.37", "texto": "…interferência nos aparelhos próximos à linha da antena."},
			{"quem": "", "texto": "Acabou a luz. Este rádio não percebeu."}])
		_achar("p-radio-branco")
		return
	if not Estado.tem("p-frequencias"):
		mundo.pensa("87.90. Uma viola, baixinho.")
		return
	mundo.sons.toca("radio_chiado")
	if _branco < 90.0:
		_branco = 101.37
		mundo.sons.para("viola")
		mundo.ui.falar([{"quem": "101.37", "texto": "…dezessete. O intervalo entre as repetições permanece estável."},
			{"quem": "101.37", "texto": "Seis horas e dezenove minutos."}])
		_achar("p-10137")
	else:
		_branco = 87.9
		mundo.sons.toca("viola")
		mundo.pensa("87.90. A viola continua do ponto onde estava.")


func _olhar_torneira() -> void:
	if Estado.noites > 1:
		mundo.pensa("As gotas sobem. Saem da pia e entram na torneira.", "p-gotas")
	else:
		mundo.pensa("Pinga sempre no mesmo intervalo.")


func _pingar(delta: float) -> void:
	const CICLO := 2.4
	var antes := fmod(_t - delta, CICLO)
	var agora := fmod(_t, CICLO)
	var volta := Estado.noites > 1
	var t := agora if not volta else 0.286 - agora         # 40 cm de queda
	_gota.visible = agora < 0.286
	_gota.position = Vector3(6.62, 1.10 - 4.9 * t * t, -9.735)
	if antes < 0.286 and agora >= 0.286:
		mundo.sons.toca("pingo")


## 0 = bola no lugar de antes, 1 = onde ela parou depois da tacada
func _por_bola(nome: String, f: float) -> void:
	var no := _peca("jogos", nome)
	var casa: Vector3 = _casas[no].origin
	var p := casa.lerp(Vector3(TACADA[nome].x, casa.y, TACADA[nome].y), f)
	no.position = p
	no.basis = _casas[no].basis
	var rumo := Vector3(p.x - casa.x, 0, p.z - casa.z)
	if rumo.length() > 0.001:
		no.basis = Basis(Vector3.UP.cross(rumo).normalized(), rumo.length() / 0.0286) * no.basis


## A partida das 18h30. Da terceira noite em diante, as bolas voltam sozinhas.
func _tacada(primeira: bool) -> void:
	var aqui := de(mundo.jogador.position)
	if aqui in ["jogos", "sala_estar"]:
		mundo.sons.toca("bolas")
	if not primeira:
		for n: String in TACADA:                      # alguém arrumou a mesa e jogou de novo
			_por_bola(n, 0.0)
		return
	var tw := create_tween()
	tw.tween_method(func(f: float): _por_bola("bola_branca", f), 0.0, 1.0, 0.42)
	tw.tween_method(func(f: float): _por_bola("bola_8", f), 0.0, 1.0, 1.5).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	if Estado.noites > 1:
		tw.tween_interval(2.5)
		tw.tween_method(func(f: float):
			_por_bola("bola_8", f)
			_por_bola("bola_branca", f), 1.0, 0.0, 4.0).set_trans(Tween.TRANS_SINE)
		tw.tween_callback(func():
			if de(mundo.jogador.position) == "jogos":
				mundo.pensa("As bolas voltaram. Sozinhas, devagar, cada uma para onde estava.", "p-bolas"))


func _tirar_alvo() -> void:
	var alvo := _peca("jogos", "alvo")
	if alvo.visible:
		alvo.visible = false
		mundo.pensa("Atrás do alvo há um buraco na parede. Cabos velhos, grossos. Todos descem.", "p-cabos")
	else:
		alvo.visible = true
		mundo.pensa("De volta no prego.")


func _abrir_armario_jogos() -> void:
	var g := _peca("jogos", "estante_jogos")
	if absf((g.find_child("porta_e", true, false) as Node3D).rotation.y) < 0.01:
		_abre_portas(g, 3.5)
		mundo.pensa("Uma lanterna e pilhas.")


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
	for no: Node3D in _casas:
		no.transform = _casas[no]
	for n in ["interior", "limpeza"]:
		_peca("cozinha", n).visible = false
	_peca("jogos", "alvo").visible = true
	_luz_geladeira.light_energy = 0.0
	_branco = 87.9
	for n: String in TACADA:
		if minuto >= 1112 and minuto < 1119:
			_por_bola(n, 1.0)
	_placar_novo.visible = Estado.noites > 1
	maquinas.situar(minuto)
	_energia(minuto < QUEDA)


func no_minuto(minuto: int) -> void:
	maquinas.no_minuto(minuto)
	match minuto:
		1130:
			if Estado.noites > 0:
				_tirar_foto()
		1131:
			_polaroide.visible = _polaroide.visible or Estado.noites > 0
		1112, 1119:
			_tacada(minuto == 1112)
		QUEDA:
			_energia(false)
	for c: Dictionary in Estado.dados["cenas"]:
		if int(c["as"]) == minuto and Estado.vale(c.get("se", "")) and _presentes(c["falas"]) and Estado.noites >= int(c.get("desde", 0)) and Estado.noites <= int(c.get("ultima", 999)) and de(mundo.jogador.position) == c["onde"]:
			mundo.ui.falar(c["falas"])


## Só se ouve uma conversa se quem fala está mesmo por ali (rádio e gravação falam de qualquer jeito).
func _presentes(falas: Array) -> bool:
	return falas.all(func(f):
		var p: Pessoa = mundo.pessoas.get(str(f["quem"]).to_lower().replace("í", "i"))
		return p == null or p.visible and p.position.distance_to(mundo.jogador.position) < 11.0)


func _energia(ligada: bool) -> void:
	for l: OmniLight3D in _luzes:
		l.light_energy = l.get_meta("base") if ligada else 0.0
	for n in ["viola", "geladeira"]:
		if ligada:
			mundo.sons.toca(n)
		else:
			mundo.sons.para(n)
	if not ligada:
		_luz_geladeira.light_energy = 0.0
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
		var quer: bool = passa or d["pedida"] > 0.0 or (d["aberta"] and Vector2(j.x - meio.x, j.z - meio.z).length() < 1.0)
		if quer != d["aberta"]:
			d["aberta"] = quer
			mundo.sons.toca("porta_abre")
			d["col"].collision_layer = 0 if quer else 1
		if d["abertura"] != (1.0 if quer else 0.0):
			d["abertura"] = move_toward(d["abertura"], 1.0 if quer else 0.0, 1.8 * delta)
			for i in d["folhas"].size():
				d["folhas"][i].rotation.y = d["abertura"] * deg_to_rad(95.0) * (-1.0 if i == 1 else 1.0)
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
	if _salas["cozinha"].visible:
		_pingar(delta)
	# a câmera grava uma vez por segundo, e só com alguém olhando para a tela
	_desde_camera += delta
	if _desde_camera > 1.0 and ((aqui == "sala_estar" and _telas[0].get_shader_parameter("ligada") > 0.5) or aqui == "escritorio"):
		_desde_camera = 0.0
		_filmar()


func _ponteiros() -> void:
	if _salas["cozinha"].visible:
		var pr := _peca("cozinha", "ponteiro")
		pr.position.x = move_toward(pr.position.x, 0.128 * (_branco - 87.5) / 20.5, 0.002)
	var r: Node = _salas["salao"]
	if not r.visible:
		return
	var h := Estado.minuto if Estado.hora() < 1411 else Estado.minuto - sin(_t * 0.5) * 160.0
	var pm: Node3D = r.find_child("ponteiro_minuto", true, false)
	var ph: Node3D = r.find_child("ponteiro_hora", true, false)
	if pm and ph:
		pm.rotation.z = -TAU * fmod(h, 60.0) / 60.0
		ph.rotation.z = -TAU * fmod(h, 720.0) / 720.0
