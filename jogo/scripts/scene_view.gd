extends Control
## Cena em tela cheia, estilo "maquete em corte" (ref.: The Sexy Brutale).
## Tudo é desenhado em código, no espaço de design 720x1280, e escalado.
## Arte PROVISÓRIA: personagem = bola (cabeça) + elipse (corpo), com contorno.
## A cena de cada local vem de noite.json → locais.<id>.cena:
##   props    desenho (formas simples); z=1 desenha na frente dos personagens
##   objetos  áreas tocáveis (Rusty Lake): id, nome, r=[x,y,w,h], texto, zoom
##   saidas   {local: [x,y]} portas/setas
##   lugares  [{p:[x,y], s:escala, z:0|1}] onde os personagens ficam

signal object_tapped(obj: Dictionary)
signal npc_tapped(npc_id: String)
signal exit_tapped(to: String)

const W := 720.0
const H := 1280.0
# caixa do cômodo
const CEIL_Y := 150.0
const WALL_TOP := 222.0
const WALL_BOT := 640.0
const FLOOR_BOT := 1010.0
const IN_L := 100.0
const IN_R := 620.0

var loc_id := ""
var loc: Dictionary = {}
var late := false
var minute := 0
var people: Array = []        # [{id, nome, cor}]
var objects: Array = []       # [{obj, ativo}]
var exits: Dictionary = {}
var selected := ""

var _t := 0.0
var _rain: Array = []
var _hits: Array = []         # [{rect, tipo, valor}] em coordenadas de tela
var _sc := 1.0
var _oy := 0.0
var _font: Font
var _tags: Array = []         # etiquetas de nome, desenhadas por último


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	_font = ThemeDB.fallback_font
	for i in 110:
		_rain.append(Vector3(randf(), randf(), randf()))


func show_scene(id: String, l: Dictionary, p: Array, objs: Array, ex: Dictionary, is_late: bool, m: int) -> void:
	loc_id = id
	loc = l
	people = p
	objects = objs
	exits = ex
	late = is_late
	minute = m
	queue_redraw()


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


# ------------------------------------------------------------------ entrada

func _gui_input(event: InputEvent) -> void:
	var pos := Vector2.INF
	if event is InputEventScreenTouch and event.pressed:
		pos = event.position
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		pos = event.position
	if pos == Vector2.INF:
		return
	# o último desenhado fica por cima: procura de trás para frente
	for i in range(_hits.size() - 1, -1, -1):
		var h: Dictionary = _hits[i]
		if (h["rect"] as Rect2).has_point(pos):
			accept_event()
			match h["tipo"]:
				"obj": object_tapped.emit(h["valor"])
				"npc": npc_tapped.emit(h["valor"])
				"exit": exit_tapped.emit(h["valor"])
			return


# ------------------------------------------------------------------ desenho

func _p(x: float, y: float) -> Vector2:
	return Vector2(x * _sc, y * _sc + _oy)


func _r(r: Array) -> Rect2:
	return Rect2(_p(r[0], r[1]), Vector2(r[2], r[3]) * _sc)


func _draw() -> void:
	if loc.is_empty():
		return
	_sc = size.x / W
	_oy = (size.y - H * _sc) / 2.0
	_hits.clear()
	_tags.clear()
	draw_rect(Rect2(Vector2.ZERO, size), Color("#07090c"))

	var wall := Color(loc.get("ceu", "#2a2a2a"))
	var floor_c := Color(loc.get("chao", "#151515"))
	var light := Color(loc.get("luz", "#e0b056"))
	var exterior: bool = loc.get("tipo", "") == "exterior"
	var cena: Dictionary = loc.get("cena", {})

	if exterior:
		_draw_exterior(wall, floor_c, light)
	else:
		_draw_room(wall, floor_c, light)

	# props do fundo
	for pr in cena.get("props", []):
		if int(pr.get("z", 0)) == 0:
			_draw_prop(pr, light)
	if cena.get("props", []).is_empty():
		_draw_default_props(light)

	# personagens atrás do balcão / na frente
	var spots := _spots(cena)
	var order: Array = []
	for i in people.size():
		var sp: Dictionary = spots[min(i, spots.size() - 1)]
		order.append({"i": i, "sp": sp})
	for o in order:
		if int(o["sp"].get("z", 1)) == 0:
			_draw_person_at(people[o["i"]], o["sp"], o["i"])
	for pr in cena.get("props", []):
		if int(pr.get("z", 0)) == 1:
			_draw_prop(pr, light)
	order.sort_custom(func(a, b): return a["sp"]["p"][1] < b["sp"]["p"][1])
	for o in order:
		if int(o["sp"].get("z", 1)) == 1:
			_draw_person_at(people[o["i"]], o["sp"], o["i"])

	# o protagonista: quase invisível, tremendo
	var a := 0.16 + 0.07 * sin(_t * 1.7) + (0.08 if randf() < 0.02 else 0.0)
	_draw_ghost(_p(640 + sin(_t * 0.8) * 3.0, 985), a)

	# brilho dos objetos tocáveis
	var objs_layout := _objects_layout(cena)
	for ob in objs_layout:
		_draw_glint(ob)

	_draw_slab(floor_c)
	_draw_tags()
	_draw_exits()
	_draw_rain_overlay(exterior)

	# noite / perto do fim
	if late:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.05, 0.14, 0.32))
	if minute >= 23 * 60:
		var f := 0.05 + 0.04 * sin(_t * 6.0)
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.5, 0.05, 0.05, f))
	_draw_vignette()


func _draw_room(wall: Color, floor_c: Color, light: Color) -> void:
	var tl := _p(0, CEIL_Y)
	var tr := _p(W, CEIL_Y)
	var bl := _p(0, FLOOR_BOT)
	var br := _p(W, FLOOR_BOT)
	var wtl := _p(IN_L, WALL_TOP)
	var wtr := _p(IN_R, WALL_TOP)
	var wbl := _p(IN_L, WALL_BOT)
	var wbr := _p(IN_R, WALL_BOT)
	# teto, paredes laterais, fundo, chão
	draw_colored_polygon(PackedVector2Array([tl, tr, wtr, wtl]), wall.darkened(0.55))
	draw_colored_polygon(PackedVector2Array([tl, wtl, wbl, bl]), wall.darkened(0.3))
	draw_colored_polygon(PackedVector2Array([tr, br, wbr, wtr]), wall.darkened(0.38))
	draw_rect(Rect2(wtl, wbr - wtl), wall)
	draw_colored_polygon(PackedVector2Array([wbl, wbr, br, bl]), floor_c)
	# tábuas do chão em perspectiva
	for i in range(1, 12):
		var fx := float(i) / 12.0
		draw_line(wbl.lerp(wbr, fx), bl.lerp(br, fx), floor_c.darkened(0.25), 2.0)
	for j in range(1, 6):
		var fy := pow(float(j) / 6.0, 1.6)
		draw_line(wbl.lerp(bl, fy), wbr.lerp(br, fy), floor_c.darkened(0.18), 1.5)
	# arestas
	var edge := wall.darkened(0.7)
	for seg in [[tl, wtl], [tr, wtr], [bl, wbl], [br, wbr]]:
		draw_line(seg[0], seg[1], edge, 2.0)
	draw_rect(Rect2(wtl, wbr - wtl), edge, false, 2.0)
	# luz quente no centro
	var c := _p(360, 520)
	for k in 6:
		draw_circle(c, (360 - k * 50) * _sc, Color(light, 0.025))


func _draw_exterior(sky: Color, ground: Color, light: Color) -> void:
	var horizon := 560.0
	draw_polygon(
		PackedVector2Array([_p(0, CEIL_Y), _p(W, CEIL_Y), _p(W, horizon), _p(0, horizon)]),
		PackedColorArray([sky.darkened(0.5), sky.darkened(0.5), sky.lightened(0.05), sky.lightened(0.05)]))
	# morros
	var hill := sky.darkened(0.45)
	draw_colored_polygon(PackedVector2Array([_p(0, horizon), _p(0, 420), _p(160, 360), _p(330, 430), _p(480, 340), _p(720, 410), _p(W, horizon)]), hill)
	# araucárias
	for i in 7:
		var x := 40.0 + i * 108.0
		var h := 150.0 + 40.0 * (i % 3)
		var col := sky.darkened(0.7)
		draw_rect(Rect2(_p(x - 3, horizon - h), Vector2(6, h) * _sc), col)
		for k in 3:
			var y := horizon - h + k * 22.0
			var wdt := 70.0 - k * 14.0
			draw_colored_polygon(PackedVector2Array([_p(x - wdt / 2, y + 12), _p(x, y), _p(x + wdt / 2, y + 12)]), col)
	# chão
	draw_colored_polygon(PackedVector2Array([_p(0, horizon), _p(W, horizon), _p(W, FLOOR_BOT), _p(0, FLOOR_BOT)]), ground)
	for j in range(1, 7):
		var fy := horizon + (FLOOR_BOT - horizon) * pow(float(j) / 7.0, 1.5)
		draw_line(_p(0, fy), _p(W, fy), ground.darkened(0.15), 1.5)
	# luminárias
	for i in 3:
		var p := _p(150 + i * 210, 760)
		for k in 4:
			draw_circle(p, (90 - k * 20) * _sc, Color(light, 0.05))
		draw_rect(Rect2(p - Vector2(2, 70) * _sc, Vector2(4, 70) * _sc), Color("#1a1a1a"))
		draw_circle(p - Vector2(0, 72) * _sc, 7 * _sc, light)


func _draw_slab(floor_c: Color) -> void:
	# a "base da maquete": corte do chão
	var y := FLOOR_BOT
	draw_rect(Rect2(_p(0, y), Vector2(W, 34) * _sc), floor_c.darkened(0.55))
	draw_line(_p(0, y), _p(W, y), floor_c.lightened(0.25), 2.0)
	draw_rect(Rect2(_p(0, y + 34), Vector2(W, 10) * _sc), Color(0, 0, 0, 0.5))


func _draw_prop(pr: Dictionary, light: Color) -> void:
	var c := Color(pr.get("c", "#444444"))
	match pr["f"]:
		"rect":
			draw_rect(_r(pr["r"]), c)
		"tabuas":
			var r := _r(pr["r"])
			var passo: float = float(pr.get("passo", 40)) * _sc
			var x := r.position.x + passo
			while x < r.end.x:
				draw_line(Vector2(x, r.position.y), Vector2(x, r.end.y), c, 2.0)
				x += passo
		"porta":
			var r := _r(pr["r"])
			draw_rect(r, c)
			draw_rect(r, Color(pr.get("moldura", "#333")), false, 5.0 * _sc)
			draw_circle(r.position + Vector2(r.size.x * 0.82, r.size.y * 0.55), 4 * _sc, Color("#b08a5a"))
		"porta_dir":
			var pts := PackedVector2Array([_p(650, 640), _p(690, 610), _p(690, 900), _p(650, 860)])
			draw_colored_polygon(pts, c)
			draw_polyline(pts + PackedVector2Array([pts[0]]), Color(pr.get("moldura", "#333")), 4.0)
		"janela_esq":
			var pts := PackedVector2Array([_p(30, 330), _p(80, 345), _p(80, 520), _p(30, 545)])
			draw_colored_polygon(pts, c)
			# chuva na janela
			for d in _rain.slice(0, 20):
				var yy: float = fmod(d.y * 200.0 + _t * 300.0, 200.0)
				var xx: float = 34.0 + d.x * 42.0
				draw_line(_p(xx, 340 + yy), _p(xx - 1, 350 + yy), Color(0.7, 0.8, 1, 0.3), 1.0)
			draw_polyline(pts + PackedVector2Array([pts[0]]), Color(pr.get("moldura", "#333")), 4.0)
		"quadro":
			var r := _r(pr["r"])
			draw_rect(r.grow(5 * _sc), Color(pr.get("moldura", "#333")))
			draw_rect(r, c)
			draw_colored_polygon(PackedVector2Array([r.position + Vector2(0, r.size.y), r.position + Vector2(r.size.x * 0.35, r.size.y * 0.4), r.position + Vector2(r.size.x * 0.6, r.size.y * 0.75), r.position + Vector2(r.size.x * 0.8, r.size.y * 0.5), r.end]), c.darkened(0.35))
			draw_rect(Rect2(r.position + r.size * Vector2(0.65, 0.55), r.size * Vector2(0.18, 0.2)), Color("#9a9a8a"))
		"relogio":
			_draw_wall_clock(_r(pr["r"]), c)
		"luminaria":
			var p := _p(pr["p"][0], pr["p"][1])
			draw_line(_p(pr["p"][0], CEIL_Y + 10), p, Color("#111"), 2.0)
			var lc := Color(pr.get("c", "#f0c070"))
			for k in 5:
				draw_circle(p + Vector2(0, 30) * _sc, (150 - k * 28) * _sc, Color(lc, 0.035 + 0.005 * sin(_t * 3.0)))
			draw_colored_polygon(PackedVector2Array([p + Vector2(-26, 22) * _sc, p + Vector2(-10, 0), p + Vector2(10, 0), p + Vector2(26, 22) * _sc]), Color("#2a1c12"))
			draw_circle(p + Vector2(0, 22) * _sc, 7 * _sc, lc)
		"tela":
			var r := _r(pr["r"])
			var flick := 0.85 + 0.15 * sin(_t * 11.0)
			draw_rect(r, Color(c, flick))
			for k in 4:
				draw_rect(Rect2(r.position + Vector2(6, 8 + k * 11) * _sc, Vector2(r.size.x * (0.4 + 0.12 * k) / _sc, 4) * _sc), Color(1, 1, 1, 0.35))
			for k in 6:
				draw_circle(r.get_center(), (60 - k * 9) * _sc, Color(c, 0.04))
		"balcao":
			var r := _r(pr["r"])
			var top := Color(pr.get("topo", "#7a5536"))
			draw_colored_polygon(PackedVector2Array([r.position + Vector2(20, 0) * _sc, Vector2(r.end.x - 20 * _sc, r.position.y), Vector2(r.end.x, r.position.y + 34 * _sc), r.position + Vector2(0, 34) * _sc]), top)
			var face := Rect2(r.position + Vector2(0, 34) * _sc, Vector2(r.size.x, r.size.y - 34 * _sc))
			draw_rect(face, c)
			for k in 4:
				var pr2 := Rect2(face.position + Vector2(18 + k * (face.size.x / _sc - 36) / 4.0, 18) * _sc, Vector2((face.size.x / _sc - 36) / 4.0 - 14, face.size.y / _sc - 36) * _sc)
				draw_rect(pr2, c.darkened(0.2), false, 3.0 * _sc)
			draw_line(face.position, Vector2(face.end.x, face.position.y), top.lightened(0.2), 2.0)
		"vaso":
			var p := _p(pr["p"][0], pr["p"][1])
			draw_rect(Rect2(p + Vector2(-12, -44) * _sc, Vector2(24, 44) * _sc), c)
			var fc := Color(pr.get("flor", "#b89a68"))
			for k in 7:
				var ang := -PI / 2 + (k - 3) * 0.28
				var q := p + Vector2(0, -44) * _sc + Vector2(cos(ang), sin(ang)) * 26 * _sc
				draw_line(p + Vector2(0, -44) * _sc, q, fc.darkened(0.4), 2.0)
				draw_circle(q, 7 * _sc, fc.darkened(0.08 * (k % 3)))


func _draw_default_props(light: Color) -> void:
	# locais ainda sem cena desenhada
	pass


func _draw_wall_clock(r: Rect2, c: Color) -> void:
	draw_rect(r, c)
	draw_rect(r, c.darkened(0.45), false, 3.0 * _sc)
	var face_c := Vector2(r.get_center().x, r.position.y + 42 * _sc)
	draw_circle(face_c, 27 * _sc, Color("#e8dcc0"))
	draw_arc(face_c, 27 * _sc, 0, TAU, 32, c.darkened(0.5), 2.0)
	# ponteiros: SETE MINUTOS ATRÁS
	var m := minute - 7
	var ang_m := TAU * float(m % 60) / 60.0 - PI / 2
	var ang_h := TAU * float((m / 60) % 12 + (m % 60) / 60.0) / 12.0 - PI / 2
	draw_line(face_c, face_c + Vector2(cos(ang_h), sin(ang_h)) * 14 * _sc, Color("#1a1a1a"), 3.0)
	draw_line(face_c, face_c + Vector2(cos(ang_m), sin(ang_m)) * 21 * _sc, Color("#1a1a1a"), 2.0)
	# pêndulo
	var win := Rect2(r.position + Vector2(14, 82) * _sc, Vector2(r.size.x / _sc - 28, 100) * _sc)
	draw_rect(win, Color("#1c120a"))
	var pivot := Vector2(win.get_center().x, win.position.y + 4 * _sc)
	var sw := sin(_t * PI) * 0.35
	var bob := pivot + Vector2(sin(sw), cos(sw)) * 74 * _sc
	draw_line(pivot, bob, Color("#c9a36a"), 2.0)
	draw_circle(bob, 9 * _sc, Color("#c9a36a"))


func _spots(cena: Dictionary) -> Array:
	var sp: Array = cena.get("lugares", [])
	if not sp.is_empty():
		return sp
	var out: Array = []
	var n: int = max(people.size(), 1)
	for i in n:
		var row := i % 2
		var cols: int = int(ceil(n / 2.0))
		var col := i / 2
		var x := 120.0 + (480.0 * (float(col) + 0.5 + row * 0.5) / float(max(cols, 1)))
		out.append({"p": [clampf(x, 90, 630), 900.0 + row * 80.0], "s": 0.9 + row * 0.1, "z": 1})
	return out


func _draw_person_at(person: Dictionary, sp: Dictionary, idx: int) -> void:
	var s: float = float(sp.get("s", 1.0)) * (0.86 if people.size() > 6 else 1.0)
	var feet := _p(float(sp["p"][0]), float(sp["p"][1]))
	var col := Color(person["cor"])
	var breathe := sin(_t * 2.2 + idx * 1.3)
	var bh := (128.0 + breathe * 2.0) * s * _sc
	var bw := 66.0 * s * _sc
	var hr := 25.0 * s * _sc
	var outline := col.darkened(0.6)
	# sombra
	_ellipse(feet + Vector2(0, 2), Vector2(bw * 0.62, 9 * _sc * s), Color(0, 0, 0, 0.4))
	# corpo
	var bc := feet - Vector2(0, bh / 2)
	_ellipse(bc, Vector2(bw / 2 + 3 * _sc, bh / 2 + 3 * _sc), outline)
	_ellipse(bc, Vector2(bw / 2, bh / 2), col)
	_ellipse(bc + Vector2(-bw * 0.16, -bh * 0.18), Vector2(bw * 0.14, bh * 0.22), Color(1, 1, 1, 0.12))
	# cabeça
	var hc := bc - Vector2(0, bh / 2 + hr * 0.85)
	draw_circle(hc, hr + 3 * _sc, outline)
	draw_circle(hc, hr, col.lightened(0.18))
	# olhos (piscam às vezes)
	var blink := fmod(_t + idx * 0.7, 4.0) < 0.12
	var look := Vector2(sin(_t * 0.5 + idx) * 3.0, 0) * _sc * s
	for sx in [-1.0, 1.0]:
		var e := hc + Vector2(sx * hr * 0.36, -hr * 0.05) + look
		if blink:
			draw_line(e - Vector2(4, 0) * _sc * s, e + Vector2(4, 0) * _sc * s, outline, 2.0)
		else:
			draw_circle(e, 4.2 * _sc * s, Color("#f4efe4"))
			draw_circle(e + look * 0.4, 2.2 * _sc * s, Color("#1a1a1a"))
	_tags.append({"nome": person["nome"], "feet": feet, "sel": selected == person["id"]})
	var hit := Rect2(hc - Vector2(bw / 2 + 6, hr + 6), Vector2(bw + 12, bh + hr * 2 + 20))
	_hits.append({"rect": hit, "tipo": "npc", "valor": person["id"]})


func _draw_tags() -> void:
	var fs := int(15 * _sc)
	var placed: Array = []
	for t in _tags:
		var nome: String = t["nome"]
		var tw := _font.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var tag := Rect2(t["feet"] + Vector2(-tw / 2 - 7 * _sc, 6 * _sc), Vector2(tw + 14 * _sc, 22 * _sc))
		# empurra para baixo enquanto encostar em outra etiqueta
		for _i in 4:
			var bump := false
			for q in placed:
				if (q as Rect2).grow(2).intersects(tag):
					tag.position.y = q.end.y + 2
					bump = true
			if not bump:
				break
		placed.append(tag)
		draw_rect(tag, Color(0, 0, 0, 0.62 if not t["sel"] else 0.9))
		if t["sel"]:
			draw_rect(tag, Color("#e0b056"), false, 2.0)
		draw_string(_font, tag.position + Vector2(7 * _sc, 16 * _sc), nome, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 1, 1, 0.92))


func _draw_ghost(feet: Vector2, a: float) -> void:
	var col := Color(0.82, 0.9, 1.0, a)
	_ellipse(feet - Vector2(0, 60 * _sc), Vector2(30, 62) * _sc, col)
	draw_circle(feet - Vector2(0, 145 * _sc), 22 * _sc, col)
	# rastro de "fora de fase": cópia deslocada
	_ellipse(feet - Vector2(7, 60) * _sc, Vector2(30, 62) * _sc, Color(col, a * 0.35))


func _objects_layout(cena: Dictionary) -> Array:
	var out: Array = []
	for ob in objects:
		var o: Dictionary = ob["obj"]
		var r: Rect2
		if o.has("r"):
			r = _r(o["r"])
		else:
			# ação sem objeto desenhado: ponto genérico na parede do fundo
			var i := out.size()
			r = _r([110 + (i % 3) * 190, 660 + (i / 3) * 130, 120, 110])
		out.append({"obj": o, "rect": r, "ativo": ob["ativo"], "generico": not o.has("r")})
	return out


func _draw_glint(ob: Dictionary) -> void:
	var r: Rect2 = ob["rect"]
	var c := r.get_center()
	var ativo: bool = ob["ativo"]
	var col := Color("#f0c070") if ativo else Color("#c8c8c8")
	var ph := fmod(_t * 0.8 + c.x * 0.01, 1.0)
	if ob["generico"]:
		draw_circle(c, 34 * _sc, Color(0, 0, 0, 0.45))
		draw_arc(c, 34 * _sc, 0, TAU, 32, col, 2.0)
		var nm: String = ob["obj"].get("nome", "?")
		var fw := _font.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, int(16 * _sc)).x
		draw_rect(Rect2(c + Vector2(-fw / 2 - 6 * _sc, 42 * _sc), Vector2(fw + 12 * _sc, 24 * _sc)), Color(0, 0, 0, 0.6))
		draw_string(_font, c + Vector2(-fw / 2, 60 * _sc), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, int(16 * _sc), Color(1, 1, 1, 0.9))
	draw_arc(c, (8 + ph * 26) * _sc, 0, TAU, 24, Color(col, (1.0 - ph) * (0.7 if ativo else 0.35)), 2.0)
	draw_circle(c, (4.5 if ativo else 3.0) * _sc, Color(col, 0.9 if ativo else 0.5))
	_hits.append({"rect": r, "tipo": "obj", "valor": ob["obj"]})


func _draw_exits() -> void:
	var pos: Dictionary = loc.get("cena", {}).get("saidas", {})
	var cursor := Vector2(12 * _sc, _p(0, FLOOR_BOT + 50).y)
	for to in exits.keys():
		var nome: String = str(exits[to]["nome"])
		var mins: int = int(exits[to]["min"])
		var fs := int(16 * _sc)
		var label := "%s · %d min" % [nome, mins]
		var tw := _font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var r: Rect2
		if pos.has(to):
			var p := _p(pos[to][0], pos[to][1])
			r = Rect2(p - Vector2(tw / 2 + 30 * _sc, 18 * _sc), Vector2(tw + 44 * _sc, 36 * _sc))
		else:
			r = Rect2(cursor, Vector2(tw + 44 * _sc, 36 * _sc))
			if r.end.x > size.x - 12 * _sc:
				cursor = Vector2(12 * _sc, cursor.y + 44 * _sc)
				r.position = cursor
			cursor.x = r.end.x + 8 * _sc
		r.position.x = clampf(r.position.x, 6, size.x - r.size.x - 6)
		draw_rect(r, Color(0.04, 0.05, 0.07, 0.82))
		draw_rect(r, Color("#9fc7c0", 0.7), false, 2.0)
		var arrow := r.position + Vector2(16, 18) * _sc
		var bounce := sin(_t * 3.0) * 2.0 * _sc
		draw_colored_polygon(PackedVector2Array([arrow + Vector2(-6 + bounce, -7) * 1.0, arrow + Vector2(6 + bounce, 0), arrow + Vector2(-6 + bounce, 7)]), Color("#9fc7c0"))
		draw_string(_font, r.position + Vector2(30, 24) * _sc, label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#d8e8e4"))
		_hits.append({"rect": r.grow(8), "tipo": "exit", "valor": to})


func _draw_rain_overlay(exterior: bool) -> void:
	if not exterior:
		return
	for d in _rain:
		var x: float = fmod(d.x * W + _t * 25.0, W)
		var y: float = CEIL_Y + fmod(d.y * (FLOOR_BOT - CEIL_Y) + _t * 520.0 * (0.7 + d.z * 0.6), FLOOR_BOT - CEIL_Y)
		draw_line(_p(x, y), _p(x - 2, y + 16), Color(0.75, 0.85, 1.0, 0.22 + d.z * 0.15), 1.5)


func _draw_vignette() -> void:
	var c := Color(0, 0, 0, 0.0)
	var e := Color(0, 0, 0, 0.55)
	var w := size.x
	var h := size.y
	var m := 140.0 * _sc
	draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(m, 0), Vector2(m, h), Vector2(0, h)]), PackedColorArray([e, c, c, e]))
	draw_polygon(PackedVector2Array([Vector2(w - m, 0), Vector2(w, 0), Vector2(w, h), Vector2(w - m, h)]), PackedColorArray([c, e, e, c]))
	for i in 30:
		draw_rect(Rect2(randf() * w, randf() * h, 2, 2), Color(1, 1, 1, 0.035))


func _ellipse(c: Vector2, r: Vector2, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 32:
		var ang := TAU * i / 32.0
		pts.append(c + Vector2(cos(ang) * r.x, sin(ang) * r.y))
	draw_colored_polygon(pts, col)
