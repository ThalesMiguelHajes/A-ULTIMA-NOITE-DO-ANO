class_name Celular
extends CanvasLayer
## O celular do jogador, por cima do 3D. As regras são do Estado; aqui fica só o
## que aparece, o ritmo das mensagens e os toques.
##
## Todo toque é lido em _input e resolvido aqui, sem Button: assim funciona com
## emulate_mouse_from_touch ligado ou desligado, e nada chega ao jogo com a tela aberta.

signal abriu
signal fechou
signal lanterna_mudou(ligada: bool)
signal som_pedido(nome: String)              # mensagem, digitar, ligar_ok, ligar_erro

const Base := preload("base.gd")
const Aparelho := preload("aparelho.gd")
const TelaInicio := preload("tela_inicio.gd")
const TelaMensagens := preload("tela_mensagens.gd")
const TelaPistas := preload("tela_pistas.gd")
const TelaMapa := preload("tela_mapa.gd")

const EM_PE := Vector2(408, 704)
const DEITADO := Vector2(1044, 604)
const RATO := -1                             # "dedo" do mouse
const EMULADO := -100                        # eventos que o Godot cria a partir do outro
const NINGUEM := -999
const FOLGA_TOQUE := 14.0                    # quanto o dedo pode andar e ainda ser toque
const TEMPO_AVISO := 3.4

## Para o mapa: posição do jogador no mundo e rotation.y dele (0 = olhando ao norte).
var posicao_jogador := Vector3.ZERO
var rumo := 0.0
var lanterna_ligada := false
var vibrar := true
var bateria := 0.64:                         # 0..1, só aparência
	set(v):
		bateria = v
		_ap.bateria = v
		_ap._medir()
var margens_teste := Vector4(-1, 0, 0, 0)    # esquerda, topo, direita, base; x < 0 usa o aparelho

var _raiz := Control.new()
var _escuro := ColorRect.new()
var _ap := Aparelho.new()
var _telas := {}
var _app := "inicio"
var _aberto := false
var _mov: Tween                              # sobe, desce ou vira o aparelho
var _virando := false
var _y_fora := 0.0

var _botao: Control
var _botao_ligado := true
var _aviso: Control
var _aviso_id := ""
var _avisos: Array = []
var _tw_aviso: Tween
var _tempo_aviso := 0.0

var _fila := {}                              # contato -> [{espera, digita}] ainda não mostradas
var _novas := {}                             # contato -> ordem de chegada, ainda não lidas
var _recente := {}
var _ordem := 0
var _enviando := ""
var _pistas_novas := {}
var _desenhados := {}                        # lugares que o mapa já mostrou

var _dedo := NINGUEM                         # quem está mexendo no celular
var _meus := {}                              # dedos que começaram aqui; ficam até soltar
var _do_jogo := {}                           # dedos que o jogo está usando -> posição
var _repassando := false
var _alvo: Control
var _rola: Control
var _rolando := false
var _fora := false
var _inicio := Vector2.ZERO
var _ultima := Vector2.ZERO
var _vel := Vector2.ZERO
var _quando := 0
var _mouse_antes := Input.MOUSE_MODE_VISIBLE
var _voltar_sai := true


func _init() -> void:
	layer = 20


func _ready() -> void:
	_raiz.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_raiz)
	_escuro.color = Color(0.01, 0.02, 0.03, 0.42)
	_escuro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_escuro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_escuro.modulate.a = 0.0
	_raiz.add_child(_escuro)
	_raiz.add_child(_ap)
	_ap.visible = false
	_escuro.visible = false
	_botao = Base.desenho(Vector2(76, 76), _desenhar_botao)
	Base.tocavel(_botao, "botao_celular", abrir)
	_raiz.add_child(_botao)
	_telas = {"inicio": TelaInicio.new(), "mensagens": TelaMensagens.new(),
		"pistas": TelaPistas.new(), "mapa": TelaMapa.new()}
	for t in _telas.values():
		t.cel = self
	_desenhados = Estado.lugares.duplicate()
	Estado.mensagem_nova.connect(_ao_receber)
	Estado.pista_nova.connect(_ao_achar_pista)
	Estado.contato_novo.connect(_ao_ter_contato)
	Estado.minuto_mudou.connect(func(_m): _ap.hora_mudou(Estado.hora_texto()))
	Estado.recomecou.connect(_ao_recomecar)
	get_viewport().size_changed.connect(_arrumar)
	_arrumar()


func _exit_tree() -> void:
	for t in _telas.values():
		if t.get_parent() == null:
			t.free()
	_telas = {}


# ---------------------------------------------------------------- abrir e fechar

func aberto() -> bool:
	return _aberto


## Volta para onde estava; se chegou mensagem, vai para o início, onde ela aparece.
func abrir() -> void:
	abrir_em("inicio" if ultima_nao_lida() != "" else _app)


## "inicio", "mensagens", "pistas", "mapa" ou "lanterna" (que fica no início).
func abrir_em(app: String) -> void:
	if app == "lanterna":
		app = "inicio"
	if not _telas.has(app):
		push_error("Celular não tem o app: " + app)
		return
	if _aberto:
		if app != _app:
			if app == "mensagens":
				_telas["mensagens"].contato = ""
			_trocar(app)
		return
	_aberto = true
	_soltar_dedos_do_jogo.call_deferred()
	_mouse_antes = Input.mouse_mode
	if _mouse_antes != Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_voltar_sai = get_tree().quit_on_go_back
	get_tree().quit_on_go_back = false
	_tirar_aviso()
	_avisos.clear()
	_botao.visible = false
	_ap.visible = true
	_escuro.visible = true
	_ap.hora_mudou(Estado.hora_texto())
	_por_app(app)
	var m := _medida(_ap.deitado)
	var tw := _novo_mov()
	tw.set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(t: float) -> void:
		_por_aparelho(m[0] + Vector2(-30.0 * t, (get_viewport().get_visible_rect().size.y * 0.75) * t), m[1], 0.16 * t),
		1.0, 0.0, 0.34)
	tw.tween_property(_escuro, "modulate:a", 1.0, 0.25)
	abriu.emit()


func fechar() -> void:
	if not _aberto:
		return
	_aberto = false
	_largar_dedo()
	get_tree().quit_on_go_back = _voltar_sai
	if _mouse_antes != Input.MOUSE_MODE_VISIBLE:
		Input.mouse_mode = _mouse_antes
	_botao.visible = _botao_ligado
	_botao.queue_redraw()
	var m := _medida(_ap.deitado)
	var tw := _novo_mov()
	tw.set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_method(func(t: float) -> void:
		_por_aparelho(m[0] + Vector2(-30.0 * t, (get_viewport().get_visible_rect().size.y * 0.95) * t), m[1], 0.12 * t),
		0.0, 1.0, 0.22)
	tw.tween_property(_escuro, "modulate:a", 0.0, 0.22)
	tw.chain().tween_callback(func() -> void:
		_ap.visible = false
		_escuro.visible = false
		_telas[_app].limpar())
	fechou.emit()


## Um passo para trás: conversa → lista → início → fecha.
func voltar() -> void:
	if not _aberto or _virando:
		return
	if _telas[_app].voltar():
		return
	if _app == "inicio":
		fechar()
	else:
		_trocar("inicio")


## Some com o botão do canto e com o atalho TAB (para cenas). abrir() continua valendo.
func mostrar_botao(mostra: bool) -> void:
	_botao_ligado = mostra
	_botao.visible = mostra and not _aberto


func lanterna(ligar: bool) -> void:
	if ligar and not Estado.tem("lanterna"):
		return
	if ligar != lanterna_ligada:
		lanterna_ligada = ligar
		lanterna_mudou.emit(ligar)


func som(nome: String) -> void:
	som_pedido.emit(nome)


func _novo_mov() -> Tween:
	if _mov:
		_mov.kill()
	_virando = false
	_ap.area.modulate.a = 1.0
	_ap.mostrar_barra(1.0)
	_mov = create_tween()
	return _mov


func _por_app(app: String) -> void:
	for c in _ap.area.get_children():
		_ap.area.remove_child(c)
		c.limpar()
	_app = app
	var t: Control = _telas[app]
	_ap.deitado = t.deitada
	var m := _medida(t.deitada)
	_por_aparelho(m[0], m[1], 0.0)
	_ap._medir()
	t.size = _ap.tamanho_da_tela(m[1])
	_ap.area.add_child(t)
	t.montar()


func _trocar(app: String) -> void:
	if _virando:
		return
	_largar_dedo()
	var antes := _ap.deitado
	var depois: bool = _telas[app].deitada
	var tw := _novo_mov()
	_virando = true
	tw.tween_property(_ap.area, "modulate:a", 0.0, 0.09)
	if antes != depois:
		var de := _medida(antes)
		var ate := _medida(depois)
		var vira := -PI / 2 if depois else PI / 2
		var fim := Vector2(ate[1].y, ate[1].x)
		tw.parallel().tween_method(_ap.mostrar_barra, 1.0, 0.0, 0.09)
		tw.tween_method(func(t: float) -> void:
			_por_aparelho(de[0].lerp(ate[0], t), de[1].lerp(fim, t), vira * t),
			0.0, 1.0, 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(func() -> void:
		_virando = false
		_por_app(app))
	tw.tween_property(_ap.area, "modulate:a", 1.0, 0.14)
	tw.parallel().tween_method(_ap.mostrar_barra, 0.0 if antes != depois else 1.0, 1.0, 0.14)


# ---------------------------------------------------------------- medidas

## Recuo seguro de cada lado (entalhe, cantos), em unidades da interface.
static func recuos(segura: Rect2, janela: Vector2, tela: Vector2) -> Vector4:
	if janela.x <= 0 or janela.y <= 0 or segura.size.x <= 0 or segura.size.y <= 0:
		return Vector4.ZERO
	var e := tela / janela
	return Vector4(maxf(0, segura.position.x) * e.x, maxf(0, segura.position.y) * e.y,
		maxf(0, janela.x - segura.end.x) * e.x, maxf(0, janela.y - segura.end.y) * e.y)


func _livre() -> Rect2:
	var s := get_viewport().get_visible_rect().size
	var r := Vector4.ZERO
	if margens_teste.x >= 0:
		r = margens_teste
	elif OS.has_feature("mobile"):
		r = recuos(Rect2(DisplayServer.get_display_safe_area()), Vector2(DisplayServer.window_get_size()), s)
	return Rect2(r.x, r.y, s.x - r.x - r.z, s.y - r.y - r.w)


## [centro, tamanho] do aparelho. Em pé fica à direita, para sobrar o jogo à esquerda.
func _medida(deitado: bool) -> Array:
	var l := _livre()
	if deitado:
		return [l.get_center().round(), Vector2(minf(DEITADO.x, l.size.x - 40), minf(DEITADO.y, l.size.y - 24))]
	var t := Vector2(EM_PE.x, minf(EM_PE.y, l.size.y - 12))
	return [Vector2(l.end.x - t.x / 2 - maxf(30, l.size.x * 0.07), l.get_center().y).round(), t]


func _por_aparelho(centro: Vector2, tam: Vector2, giro: float) -> void:
	_ap.size = tam.round()
	_ap.pivot_offset = _ap.size / 2
	_ap.position = (centro - _ap.size / 2).round()
	_ap.rotation = giro


func _arrumar() -> void:
	var l := _livre()
	_botao.position = Vector2(l.end.x - _botao.size.x - 12, l.position.y + 10)
	if _aberto:
		_novo_mov()
		_escuro.modulate.a = 1.0
		_por_app(_app)


# ---------------------------------------------------------------- mensagens

func contatos_em_ordem() -> Array:
	var l: Array = Estado.contatos()
	l.sort_custom(func(a, b):
		var ra: int = _recente.get(a, -1)
		var rb: int = _recente.get(b, -1)
		return ra > rb if ra != rb else Estado.marcas.get(a, 0) < Estado.marcas.get(b, 0))
	return l


## Quantas mensagens da conversa já "chegaram" na tela.
func visiveis(c: String) -> int:
	return maxi(0, Estado.historico.get(c, []).size() - _fila.get(c, []).size())


func respondendo(c: String) -> bool:
	return _fila.has(c)


func digitando(c: String) -> bool:
	return _fila.has(c) and _fila[c][0]["espera"] <= 0.0 and _fila[c][0]["digita"] > 0.0


func nao_lida(c: String) -> bool:
	return _novas.has(c) or (Estado.nao_lidas.has(c) and not _fila.has(c))


func ultima_nao_lida() -> String:
	for c in contatos_em_ordem():
		if nao_lida(c):
			return c
	return ""


func ultimo_texto(c: String) -> String:
	var h: Array = Estado.historico.get(c, [])
	for i in range(visiveis(c) - 1, -1, -1):
		if h[i]["de"] != "data":
			return ("Você: " if h[i]["de"] == "eu" else "") + str(h[i]["texto"])
	return sobre(c, -1)


## "sobre" vem como "número · onde foi achado": 0 é a primeira parte, -1 a última.
func sobre(c: String, parte: int) -> String:
	return str(Estado.dados["contatos"][c]["sobre"]).split(" · ")[parte]


func tem_novidade(app: String) -> bool:
	match app:
		"mensagens": return ultima_nao_lida() != ""
		"pistas": return not _pistas_novas.is_empty()
	return false


func abrir_conversa(c: String) -> void:
	_telas["mensagens"].contato = c
	_ler(c)
	if not _aberto:
		abrir_em("mensagens")
	elif _app == "mensagens":
		_telas["mensagens"].montar()
	else:
		_trocar("mensagens")


func enviar(c: String, id: String) -> void:
	if respondendo(c):
		return
	var antes: int = Estado.historico.get(c, []).size()
	_enviando = c
	Estado.enviar(c, id)
	_enviando = ""
	var h: Array = Estado.historico.get(c, [])
	if h.size() <= antes:
		return
	_ordem += 1
	_recente[c] = _ordem
	som("digitar")
	for i in range(antes + 1, h.size()):
		_enfileirar(c, h[i]["texto"], 0.9 if i == antes + 1 else 0.45)
	_ler(c)
	_mudou()


func _enfileirar(c: String, texto: String, espera: float) -> void:
	if not _fila.has(c):
		_fila[c] = []
	if "automática" in str(Estado.dados["contatos"][c]["sobre"]):
		_fila[c].append({"espera": espera, "digita": 0.0})
		return
	var d := clampf(0.7 + 0.045 * texto.length(), 1.0, 3.4)
	if texto == "…":
		d = 2.4                              # escreveu e apagou
	_fila[c].append({"espera": espera, "digita": d})


func _ao_receber(c: String) -> void:
	if c == _enviando:
		return                               # enviar() já põe tudo na fila
	var h: Array = Estado.historico[c]
	var n := 0
	for m in Estado.dados["recebidas"]:      # qual foi: a que bate com o fim da conversa
		var t: Array = m["textos"]
		if m["contato"] == c and Estado.tem(m["id"]) and h.size() >= t.size() \
				and range(t.size()).all(func(i): return h[h.size() - t.size() + i]["texto"] == t[i]):
			n = maxi(n, t.size())
	for i in n:
		_enfileirar(c, h[h.size() - n + i]["texto"], 0.25 if i == 0 else 1.5)
	_mudou()


func _lendo(c: String) -> bool:
	return _aberto and _app == "mensagens" and not _virando and _telas["mensagens"].contato == c


func _ler(c: String) -> void:
	_novas.erase(c)
	Estado.ler(c)
	_botao.queue_redraw()


func _passar_fila(delta: float) -> void:
	for c in _fila.keys():
		var m: Dictionary = _fila[c][0]
		if m["espera"] > 0.0:
			m["espera"] -= delta
			if m["espera"] <= 0.0 and m["digita"] > 0.0:
				_mudou()
		else:
			m["digita"] -= delta
		if m["espera"] <= 0.0 and m["digita"] <= 0.0:
			_fila[c].pop_front()
			if _fila[c].is_empty():
				_fila.erase(c)
			_chegou(c)


func _chegou(c: String) -> void:
	_ordem += 1
	_recente[c] = _ordem
	if _lendo(c):
		Estado.ler(c)
	else:
		_novas[c] = _ordem
	som("mensagem")
	if not _aberto:
		if vibrar:
			Input.vibrate_handheld(70)
		_avisar("mensagem", c, Estado.dados["contatos"][c]["nome"], ultimo_texto(c))
	_botao.queue_redraw()
	_mudou()


func _mudou() -> void:
	if _aberto and not _virando:
		_telas[_app].atualizar()


func _ao_recomecar() -> void:
	_fila.clear()
	_avisos.clear()
	_tirar_aviso()
	_telas["mensagens"].contato = ""
	_app = "inicio" if not _aberto else _app
	fechar()
	lanterna(false)


# ---------------------------------------------------------------- pistas e mapa

func _ao_achar_pista(id: String) -> void:
	_pistas_novas[id] = true
	if not _aberto:
		_avisar("pista", id, Estado.dados["pistas"][id]["titulo"], "")
	_mudou()


func _ao_ter_contato(id: String) -> void:
	if not _aberto and not Estado.historico.has(id):
		if id != "grupo":
			_avisar("contato", id, Estado.dados["contatos"][id]["nome"], "Número salvo")
	_mudou()


func pistas_vistas() -> void:
	_pistas_novas.clear()


func lugares_por_desenhar() -> Array:
	return Estado.lugares.keys().filter(func(l): return not _desenhados.has(l) and Estado.dados["lugares"].has(l))


func mapa_desenhado() -> void:
	_desenhados = Estado.lugares.duplicate()


# ---------------------------------------------------------------- aviso na borda

func _avisar(tipo: String, id: String, titulo: String, texto: String) -> void:
	if _aviso and _aviso_id == tipo + id:    # mais uma da mesma pessoa: troca o texto
		_mostrar_aviso([tipo, id, titulo, texto], false)
		return
	for a in _avisos:
		if a[0] == tipo and a[1] == id:
			a[3] = texto
			return
	_avisos.append([tipo, id, titulo, texto])
	if _aviso:
		_tempo_aviso = minf(_tempo_aviso, 1.3)
	else:
		_mostrar_aviso(_avisos.pop_front(), true)


func _mostrar_aviso(a: Array, entra: bool) -> void:
	_tirar_aviso()
	var tipo: String = a[0]
	var id: String = a[1]
	var so_titulo: bool = a[3] == ""
	var fonte: Font = Base.MAO_F if tipo == "pista" else Base.FORTE_F
	var tam := 28 if tipo == "pista" else 22
	var larg := fonte.get_string_size(a[2], HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	larg = clampf(maxf(larg, Base.TEXTO_F.get_string_size(a[3], HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x) + 4, 90, 330)
	_aviso_id = tipo + id
	_tempo_aviso = TEMPO_AVISO
	_aviso = Base.placa(Vector2(larg + 104, 76), Base.caixa(Color(0.045, 0.07, 0.085, 0.86), 24, 1, Color(1, 1, 1, 0.1)))
	_aviso.add_child(Base.desenho(Vector2(78, 76), func(ci: Control) -> void:
		var c := Vector2(43, 38)
		if tipo == "pista":
			ci.draw_set_transform(c, -0.1)
			ci.draw_style_box(Base.caixa(Color("#e4dfd2"), 2), Rect2(-20, -23, 40, 46))
			ci.draw_rect(Rect2(-16, -18, 32, 27), Color("#24323a"))
			Base.luz(ci, Vector2(-2, -6), Vector2(13, 11), Color(1, 0.8, 0.5, 0.6))
			ci.draw_set_transform(Vector2.ZERO)
			Base.alfinete(ci, c + Vector2(-2, -22))
		else:
			Base.avatar(ci, c, 25, id, a[2])))
	var t := Base.linha(a[2], larg, tam, Color("#f1e6cd") if tipo == "pista" else Base.TEXTO, fonte)
	t.position = Vector2(82, (76 - t.size.y) / 2 if so_titulo else 11.0)
	_aviso.add_child(t)
	if not so_titulo:
		var p := Base.linha(a[3], larg, 22, Base.FRACO)
		p.position = Vector2(82, 38)
		_aviso.add_child(p)
	Base.tocavel(_aviso, "aviso", _tocou_aviso.bind(tipo, id))
	_raiz.add_child(_aviso)
	var l := _livre()
	var x := (_botao.position.x - 6 if _botao_ligado else l.end.x - 16) - _aviso.size.x
	_aviso.position = Vector2(x, l.position.y + 10)
	if entra:
		_aviso.position.x = x + 60
		_aviso.modulate.a = 0.0
		_tw_aviso = _aviso.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_tw_aviso.tween_property(_aviso, "position:x", x, 0.3)
		_tw_aviso.tween_property(_aviso, "modulate:a", 1.0, 0.2)


func _tirar_aviso() -> void:
	if _aviso:
		_raiz.remove_child(_aviso)
		_aviso.queue_free()
		_aviso = null
		_aviso_id = ""


func _tocou_aviso(tipo: String, id: String) -> void:
	if tipo == "pista":
		abrir_em("pistas")
	else:
		abrir_conversa(id)


func _passar_aviso(delta: float) -> void:
	if _aviso == null:
		return
	_tempo_aviso -= delta
	if _tempo_aviso > 0.0:
		if _tempo_aviso < 0.3:
			_aviso.modulate.a = _tempo_aviso / 0.3
		return
	_tirar_aviso()
	if not _avisos.is_empty():
		_mostrar_aviso(_avisos.pop_front(), true)


func _desenhar_botao(ci: Control) -> void:
	var c := ci.size / 2
	ci.draw_circle(c, 27, Color(0.04, 0.06, 0.08, 0.5), true, -1.0, true)
	ci.draw_circle(c, 27, Color(1, 1, 1, 0.16), false, 1.5, true)
	Base.icone(ci, "celular", c, 18, Color(Base.TEXTO, 0.85))
	if ultima_nao_lida() != "":
		var p := c + Vector2(19, -19)
		Base.luz(ci, p, Vector2(20, 20), Color(Base.AMBAR, 0.55))
		ci.draw_circle(p, 7, Base.AMBAR, true, -1.0, true)


func _process(delta: float) -> void:
	_passar_fila(delta)
	_passar_aviso(delta)


# ---------------------------------------------------------------- toques

func _notification(o_que: int) -> void:
	if o_que == NOTIFICATION_WM_GO_BACK_REQUEST:
		voltar()


func _input(ev: InputEvent) -> void:
	if _repassando:
		return
	var meu := false
	var emulado := ev.device == InputEvent.DEVICE_ID_EMULATION
	if ev is InputEventKey:
		meu = _tecla(ev)
	elif ev is InputEventScreenTouch:
		meu = _dedo_muda(EMULADO if emulado else ev.index, ev.position, ev.pressed, ev.canceled)
	elif ev is InputEventScreenDrag:
		meu = _dedo_anda(EMULADO if emulado else ev.index, ev.position)
	elif ev is InputEventMouseMotion:
		meu = _dedo_anda(EMULADO if emulado else RATO, ev.position)
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			meu = _dedo_muda(EMULADO if emulado else RATO, ev.position, ev.pressed, ev.canceled)
		else:
			meu = _aberto
			if _aberto and ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
				var r := _rolagem_de(_achar(_ap.area, ev.position))
				if r:
					r.roda(-90.0 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else 90.0)
	elif ev is InputEventGesture:
		meu = _aberto
	if meu:
		get_viewport().set_input_as_handled()


func _tecla(ev: InputEventKey) -> bool:
	if not ev.pressed:
		return false                         # soltar uma tecla nunca se esconde do jogo
	var k := ev.physical_keycode if ev.physical_keycode != KEY_NONE else ev.keycode
	if not _aberto:
		if k == KEY_TAB and _botao_ligado and not ev.echo:
			abrir()
			return true
		return false
	if k in [KEY_TAB, KEY_ESCAPE] and not ev.echo:
		fechar()
	return true


## true: o toque é do celular e o jogo não deve ver.
func _dedo_muda(id: int, pos: Vector2, desceu: bool, cancelado: bool) -> bool:
	if desceu:
		var alvo: Control = null
		if not _aberto:
			if id == RATO and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
				return false
			for c in [_aviso if _botao_ligado else null, _botao]:
				if c and alvo == null:
					alvo = _achar(c, pos)
			if alvo == null:
				_do_jogo[id] = pos
				return false
		_meus[id] = true
		if id != EMULADO and _dedo == NINGUEM:
			_dedo = id
			_comecar(alvo, pos)
		return true
	if _meus.has(id):
		_meus.erase(id)
		if id == _dedo:
			_terminar(cancelado)
		return true
	_do_jogo.erase(id)
	return _aberto


func _dedo_anda(id: int, pos: Vector2) -> bool:
	if not _meus.has(id):
		if _do_jogo.has(id):
			_do_jogo[id] = pos
		return _aberto
	if id != _dedo:
		return true
	var d := pos - _ultima
	var agora := Time.get_ticks_msec()
	_vel = _vel.lerp(d / maxf(0.004, (agora - _quando) / 1000.0), 0.6)
	_quando = agora
	_ultima = pos
	if not _rolando and pos.distance_to(_inicio) > FOLGA_TOQUE:
		_rolando = true
		_apertar(false)
		_alvo = null
	if _rolando and is_instance_valid(_rola):
		_rola.arrastar(d)
	return true


func _comecar(alvo: Control, pos: Vector2) -> void:
	_inicio = pos
	_ultima = pos
	_vel = Vector2.ZERO
	_quando = Time.get_ticks_msec()
	_rolando = false
	_rola = null
	_fora = _aberto and not _ap.get_rect().grow(8).has_point(pos)
	if _aberto and not _fora and not _virando:
		var achou := _achar(_ap.area, pos)
		_rola = _rolagem_de(achou)
		alvo = achou if achou and achou.has_meta("toque") else null
	_alvo = alvo
	_apertar(true)


func _terminar(cancelado: bool) -> void:
	var alvo := _alvo
	var rola := _rola
	var rolou := _rolando
	var fora := _fora
	_apertar(false)
	_largar_dedo()
	if rolou:
		if is_instance_valid(rola):
			rola.soltar(_vel if Time.get_ticks_msec() - _quando < 90 else Vector2.ZERO)
	elif cancelado:
		pass
	elif fora:
		fechar()
	elif is_instance_valid(alvo) and alvo.is_inside_tree() and alvo.has_meta("toque"):
		alvo.get_meta("toque").call()


func _largar_dedo() -> void:
	_dedo = NINGUEM
	_alvo = null
	_rola = null
	_rolando = false
	_fora = false


func _apertar(sim: bool) -> void:
	if is_instance_valid(_alvo) and not str(_alvo.name) in ["fundo_pista", "conclusao"]:
		_alvo.self_modulate = Color(1.35, 1.35, 1.35) if sim else Color.WHITE


## O controle mais à frente que aceita toque ou rolagem naquele ponto. Alvo pequeno
## ganha folga até os 72 px.
func _achar(no: Control, pos: Vector2) -> Control:
	if not no.visible or no.modulate.a < 0.05:
		return null
	var p := no.get_global_transform().affine_inverse() * pos
	var r := Rect2(Vector2.ZERO, no.size)
	if no.clip_contents and not r.has_point(p):
		return null
	for i in range(no.get_child_count() - 1, -1, -1):
		var f := no.get_child(i) as Control
		if f:
			var a := _achar(f, pos)
			if a:
				return a
	if no.has_meta("toque"):
		var falta := (Vector2(Base.MINIMO, Base.MINIMO) - r.size).max(Vector2.ZERO) / 2
		return no if r.grow_individual(falta.x, falta.y, falta.x, falta.y).has_point(p) else null
	return no if no.has_method("arrastar") and r.has_point(p) else null


func _rolagem_de(no: Node) -> Control:
	while no and no != _ap:
		if no.has_method("arrastar"):
			return no
		no = no.get_parent()
	return null


## Quem andava com o polegar quando o celular abriu: o jogo recebe um "soltou",
## para o direcional não ficar preso.
func _soltar_dedos_do_jogo() -> void:
	_repassando = true
	for id in _do_jogo:
		var ev: InputEvent
		if id >= 0:
			ev = InputEventScreenTouch.new()
			ev.index = id
		else:
			ev = InputEventMouseButton.new()
			ev.button_index = MOUSE_BUTTON_LEFT
		ev.position = _do_jogo[id]
		ev.canceled = true
		get_viewport().push_input(ev, true)
	_do_jogo.clear()
	_repassando = false
