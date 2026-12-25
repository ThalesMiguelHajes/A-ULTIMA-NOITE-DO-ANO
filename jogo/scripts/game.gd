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
var feed: Array = []          # entradas da narração desta noite (BBCode)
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

func start_night() -> void:
	minute = START
	flags = {}
	fired = {}
	location = data["inicio"]["local"]
	feed = []
	_say("[color=#8a93a6]Noite %s · 19 de dezembro[/color]" % _fmt_night(night))
	_describe_location()
	_fire_due(START)
	changed.emit()


func _end_night(text: String) -> void:
	night += 1
	_save()
	start_night()
	feed.insert(1, "[color=#c25b4a]%s[/color]" % text)
	changed.emit()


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

func actions_here() -> Array:
	var out: Array = []
	for a in data["acoes"]:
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


func exits() -> Dictionary:
	return loc().get("liga", {})


func do_action(a: Dictionary) -> void:
	flags["feito:" + a["id"]] = true
	_say(a["texto"])
	for f in a.get("define", []):
		flags[f] = true
	for r in a.get("da", []):
		_give(r)
	advance(int(a.get("custo", 5)))


func travel(to: String) -> void:
	var cost: int = int(exits().get(to, 5))
	advance(cost, to)


func wait(mins: int) -> void:
	# esperas seguidas viram uma linha só
	var line := "[color=#8a93a6]Você espera%s.[/color]"
	if feed.size() > 0 and str(feed[-1]).begins_with("[color=#8a93a6]Você espera"):
		feed[-1] = line % "…"
	else:
		_say(line % "")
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
		_say("[b][color=#e0b056]%s · %s[/color][/b]\n%s" % [e["hora"], v["titulo"], v["texto"]])
		for r in v.get("da", []):
			_give(r)
	elif str(v.get("longe", "")) != "":
		_say("[color=#8a93a6]%s · %s[/color]" % [e["hora"], v["longe"]])


func _describe_location() -> void:
	var l := loc()
	var text: String = l.get("texto_noite", l["texto"]) if is_late() else l["texto"]
	_say("[b]%s[/b]\n%s" % [l["nome"], text])


func _give(r: String) -> void:
	if registros.has(r):
		return
	registros.append(r)
	_say("[color=#9fc7c0]▣ Novo registro: %s[/color]" % registro(r)["titulo"])
	_save()


func _say(text: String) -> void:
	feed.append(text)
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
