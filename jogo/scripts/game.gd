extends Node
## Estado e regras do loop (autoload "Game").
## Tudo que é de uma noite (hora, local, flags) zera às 23h59.
## Os REGISTROS (conhecimento) sobrevivem e ficam salvos em disco.

signal changed

const START := 17 * 60 + 40
const END := 23 * 60 + 59
const NIGHT_TIME := 20 * 60
const FIRST_NIGHT := 1847
const SAVE_PATH := "user://registros.json"
const DATA_PATH := "res://data/noite.json"

var data: Dictionary = {}
var minute: int = START
var night: int = FIRST_NIGHT
var location: String = ""
var flags: Dictionary = {}
var registros: Array = []
var fired: Dictionary = {}
var feed: Array = []          # entradas da narração desta noite: {n, tipo, titulo, texto, hora}
var feed_seq := 0             # contador global: a interface mostra só o que é novo
var save_enabled := true

var _events: Array = []


func _ready() -> void:
	setup()


func setup(use_save: bool = true) -> void:
	save_enabled = use_save
	_load_data()
	registros = []
	night = FIRST_NIGHT
	if save_enabled:
		_load_save()
	for r in data["inicio"]["registros"]:
		if not registros.has(r):
			registros.append(r)
	start_night()


# ---------------------------------------------------------------- dados

func _load_data() -> void:
	var f := FileAccess.open(DATA_PATH, FileAccess.READ)
	assert(f != null, "Não achei %s" % DATA_PATH)
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	assert(parsed is Dictionary, "noite.json inválido")
	data = parsed
	_events = data["eventos"].duplicate()
	_events.sort_custom(func(a, b): return parse_time(a["hora"]) < parse_time(b["hora"]))


static func parse_time(s: String) -> int:
	var p := s.split("h")
	return int(p[0]) * 60 + int(p[1])


static func fmt_time(m: int) -> String:
	return "%02dh%02d" % [m / 60, m % 60]


func loc(id: String = "") -> Dictionary:
	return data["locais"].get(id if id != "" else location, {})


func registro(id: String) -> Dictionary:
	return data["registros"].get(id, {"titulo": id, "texto": ""})


# ---------------------------------------------------------------- noite

func start_night(reset_text: String = "") -> void:
	minute = START
	flags = {}
	fired = {}
	location = data["inicio"]["local"]
	feed = []
	if reset_text != "":
		_say({"tipo": "reinicio", "texto": reset_text})
	_say({"tipo": "sistema", "titulo": "Noite " + _fmt_night(night), "texto": "19 de dezembro · 17h40"})
	_describe_location()
	_fire_due(START)
	changed.emit()


func _end_night(text: String) -> void:
	night += 1
	_save()
	start_night(text)


func _fmt_night(n: int) -> String:
	var s := str(n)
	return s.substr(0, s.length() - 3) + "." + s.substr(s.length() - 3) if n >= 1000 else s


func night_label() -> String:
	return "noite " + _fmt_night(night)


func is_late() -> bool:
	return minute >= NIGHT_TIME


# ---------------------------------------------------------------- NPCs

func npc_location(npc: String) -> String:
	if flags.has("sumiu:" + npc):
		return ""
	var where := ""
	for stop in data["rotinas"].get(npc, []):
		if parse_time(stop[0]) <= minute:
			where = stop[1]
		else:
			break
	return where


func npcs_here() -> Array:
	var out: Array = []
	for npc in data["npcs"].keys():
		if npc_location(npc) == location:
			out.append(npc)
	return out


# ---------------------------------------------------------------- ações

## Ações que viram botão no local. As que têm `ferramenta` (ex.: rádio)
## não aparecem aqui: só a própria ferramenta as dispara.
func actions_here() -> Array:
	var out: Array = []
	for a in data["acoes"]:
		if a.has("ferramenta"):
			continue
		if a["local"] == location and _action_ok(a):
			out.append(a)
	return out


func _action_ok(a: Dictionary) -> bool:
	if flags.has("feito:" + a["id"]):
		return false
	if a.has("de") and minute < parse_time(a["de"]):
		return false
	if a.has("ate") and minute > parse_time(a["ate"]):
		return false
	for r in a.get("requer", []):
		if not registros.has(r):
			return false
	if a.has("npc_ausente") and npc_location(a["npc_ausente"]) == location:
		return false
	if a.has("npc_presente") and npc_location(a["npc_presente"]) != location:
		return false
	return true


# ---------------------------------------------------------------- rádio
# O dial aceita qualquer valor da faixa. Girar não custa nada; OUVIR uma
# estação custa `radio.custo` minutos na primeira vez de cada noite.

const RADIO_EPS := 0.0001


func radio_band() -> Vector2:
	var faixa: Array = data.get("radio", {}).get("faixa", [88.0, 108.0])
	return Vector2(float(faixa[0]), float(faixa[1]))


func radio_tolerance() -> float:
	return float(data.get("radio", {}).get("tolerancia", 0.05))


func _station_ok(st: Dictionary) -> bool:
	var where: String = st.get("local", "*")
	if where != "*" and where != location:
		return false
	if st.has("de") and minute < parse_time(st["de"]):
		return false
	if st.has("ate") and minute > parse_time(st["ate"]):
		return false
	for r in st.get("requer", []):
		if not registros.has(r):
			return false
	return true


## O que se ouve agora, aqui, em `freq`, SEM efeitos (para a tela ir
## mostrando enquanto o dial gira). Devolve:
## {frequencia, sintonizado, estacao (ou {}), titulo, texto, sinal 0..1,
##  distancia, ouvida (já ouvida nesta noite), transmitir (ação ou {})}
func radio_peek(freq: float) -> Dictionary:
	var band := radio_band()
	freq = clampf(snappedf(freq, 0.01), band.x, band.y)
	var tol := radio_tolerance()
	var best: Dictionary = {}
	var best_d := INF
	for st in data.get("radio", {}).get("estacoes", []):
		if not _station_ok(st):
			continue
		var d := absf(float(st["frequencia"]) - freq)
		if d < best_d - RADIO_EPS:
			best = st
			best_d = d
	var out := {
		"frequencia": freq, "sintonizado": false, "estacao": {}, "titulo": "",
		"texto": "", "sinal": 0.0, "distancia": best_d, "ouvida": false,
		"transmitir": radio_transmit_action(freq),
	}
	if not best.is_empty():
		out["sinal"] = clampf(1.0 - best_d / (tol * 4.0), 0.0, 1.0)
	if not best.is_empty() and best_d <= tol + RADIO_EPS:
		out["sintonizado"] = true
		out["estacao"] = best
		out["titulo"] = best.get("titulo", "")
		out["texto"] = best["texto"]
		out["ouvida"] = flags.has("ouvido:" + best["id"])
	elif not best.is_empty() and best_d <= tol * 3.0 + RADIO_EPS:
		out["texto"] = data["radio"].get("quase", "")
	else:
		var est: Array = data.get("radio", {}).get("estatica", ["Chiado."])
		out["texto"] = est[int(freq * 2.0) % est.size()]
	return out


## Sintoniza e ESCUTA: se houver estação, a primeira escuta da noite
## custa tempo e dá os registros dela. Devolve o mesmo que radio_peek.
func radio_tune(freq: float) -> Dictionary:
	var r := radio_peek(freq)
	if not r["sintonizado"] or r["ouvida"]:
		return r
	var st: Dictionary = r["estacao"]
	flags["ouvido:" + st["id"]] = true
	r["ouvida"] = true
	_say({"tipo": "radio", "titulo": st.get("titulo", ""), "texto": "%.2f" % float(st["frequencia"])})
	for reg in st.get("da", []):
		_give(reg)
	advance(int(data["radio"].get("custo", 2)))
	return r


## A ação de ferramenta "radio" que pode ser transmitida em `freq`,
## aqui e agora ({} se nenhuma).
func radio_transmit_action(freq: float) -> Dictionary:
	var tol := radio_tolerance()
	for a in data["acoes"]:
		if a.get("ferramenta", "") != "radio":
			continue
		if absf(float(a["frequencia"]) - freq) > tol + RADIO_EPS:
			continue
		if a["local"] != "*" and a["local"] != location:
			continue
		if _action_ok(a):
			return a
	return {}


## Transmite em `freq`. Só funciona se houver uma ação de rádio cujas
## condições (local, janela, requer, npc_presente…) estão cumpridas.
func radio_transmit(freq: float) -> bool:
	var a := radio_transmit_action(freq)
	if a.is_empty():
		return false
	do_action(a)
	return true


## Ações disponíveis num objeto da cena (campo "objeto" da ação).
func actions_for(obj_id: String) -> Array:
	return actions_here().filter(func(a): return a.get("objeto", "") == obj_id)


## Ações do local que não pertencem a nenhum objeto desenhado na cena.
func loose_actions() -> Array:
	var ids := {}
	for o in loc().get("cena", {}).get("objetos", []):
		ids[o["id"]] = true
	return actions_here().filter(func(a): return not ids.has(a.get("objeto", "")))


# ---------------------------------------------------------------- mural
# Ligar duas pistas pode gerar uma CONCLUSÃO (um registro com "conclusao").
# Conclusões liberam ações e conversas novas.

func link(a: String, b: String) -> Dictionary:
	for l in data.get("ligacoes", []):
		var pair: Array = [l["a"], l["b"]]
		if pair.has(a) and pair.has(b) and a != b:
			var nova := not registros.has(l["da"])
			_give(l["da"])
			return {"ok": true, "nova": nova, "id": l["da"], "texto": l.get("texto", "")}
	return {"ok": false}


# ---------------------------------------------------------------- conversas
# O protagonista não fala com ninguém em voz alta: conversa pelo que é
# elétrico (o portal, um rádio). Cada conversa acontece uma vez por noite.

func conversations_for(obj_id: String) -> Array:
	var out: Array = []
	for c in data.get("conversas", []):
		if c.get("objeto", "") == obj_id and c["local"] == location and _action_ok(c):
			out.append(c)
	return out


func choose(conv: Dictionary, opt: Dictionary) -> void:
	flags["feito:" + conv["id"]] = true
	for f in opt.get("define", []):
		flags[f] = true
	for r in opt.get("da", []):
		_give(r)
	advance(int(opt.get("custo", conv.get("custo", 5))))


func npc_info(npc: String) -> Dictionary:
	return data["npcs"].get(npc, {})


func exits() -> Dictionary:
	return loc().get("liga", {})


func do_action(a: Dictionary) -> void:
	flags["feito:" + a["id"]] = true
	_say({"tipo": "texto", "titulo": a.get("rotulo", ""), "texto": a["texto"]})
	for f in a.get("define", []):
		flags[f] = true
	for r in a.get("da", []):
		_give(r)
	advance(int(a.get("custo", 5)))


func travel(to: String) -> void:
	var cost: int = int(exits().get(to, 5))
	advance(cost, to)


func wait(mins: int) -> void:
	_say({"tipo": "espera"})
	advance(mins)


## Avança o relógio disparando, em ordem, os eventos do intervalo.
## Se `to` vier preenchido, a mudança de local acontece ao fim do trajeto.
func advance(mins: int, to: String = "") -> void:
	var target := mini(minute + mins, END)
	var ended := false
	if to != "":
		# no caminho você não está em lugar nenhum: eventos locais viram "longe"
		location = "__caminho__"
		ended = _fire_due(target - 1)
		if not ended:
			location = to
			minute = target
			_describe_location()
	if not ended:
		ended = _fire_due(target)
	if not ended:
		minute = target
	changed.emit()


## Dispara os eventos até `target`. Devolve true se a noite acabou.
func _fire_due(target: int) -> bool:
	for e in _events:
		var t := parse_time(e["hora"])
		if t > target:
			break
		if fired.has(e["id"]):
			continue
		fired[e["id"]] = true
		minute = t
		_fire(e)
		if e.get("fim", false):
			_end_night(e["texto"])
			return true
	return false


func _fire(e: Dictionary) -> void:
	var v := e.duplicate()
	for variant in e.get("variantes", []):
		if flags.has(variant["se"]):
			# a variante substitui os efeitos do evento base
			v.erase("da")
			v.erase("define")
			for k in variant.keys():
				if k != "se":
					v[k] = variant[k]
			break
	for f in v.get("define", []):
		flags[f] = true
	if v.get("fim", false):
		return
	var here: bool = v["local"] == "*" or v["local"] == location
	if here:
		_say({"tipo": "evento", "hora": e["hora"], "titulo": v["titulo"], "texto": v["texto"]})
		for r in v.get("da", []):
			_give(r)
	elif str(v.get("longe", "")) != "":
		_say({"tipo": "longe", "hora": e["hora"], "texto": v["longe"]})


func _describe_location() -> void:
	var l := loc()
	var text: String = l.get("texto_noite", l["texto"]) if is_late() else l["texto"]
	_say({"tipo": "local", "titulo": l["nome"], "texto": text})


func _give(r: String) -> void:
	if registros.has(r):
		return
	registros.append(r)
	_say({"tipo": "registro", "titulo": registro(r)["titulo"], "id": r, "conclusao": registro(r).get("conclusao", false)})
	_save()


func _say(entry: Dictionary) -> void:
	feed_seq += 1
	entry["n"] = feed_seq
	feed.append(entry)
	if feed.size() > 60:
		feed.pop_front()


# ---------------------------------------------------------------- save

func _save() -> void:
	if not save_enabled:
		return
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"noite": night, "registros": registros}))


func _load_save() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if parsed is Dictionary:
		night = int(parsed.get("noite", FIRST_NIGHT))
		registros = parsed.get("registros", [])


func reset_all() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))
	setup(save_enabled)
