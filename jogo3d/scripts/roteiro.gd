class_name Roteiro
extends RefCounted
## Lê dados/noite1.txt: a história escrita como roteiro, com escolhas. A gramática está no começo do arquivo.

var cenas := {}                      # id -> {quem, de, ate, se, sempre, passos}
var ordem: Array = []
var erros: Array = []
var _linhas: Array = []              # [recuo, texto, número]
var _i := 0


static func ler(caminho: String) -> Roteiro:
	var r := Roteiro.new()
	var n := 0
	for l in FileAccess.get_file_as_string(caminho).split("\n"):
		n += 1
		var t := l.strip_edges()
		if t != "" and not t.begins_with("#"):
			r._linhas.append([l.length() - l.lstrip("\t").length(), t, n])
	while r._i < r._linhas.size():
		var c: Array = r._linhas[r._i]
		if not str(c[1]).begins_with("== "):
			r.erros.append("linha %d: fora de cena" % c[2])
			r._i += 1
			continue
		r._i += 1
		r._cena(str(c[1]).substr(3))
	return r


## == id | quem | 18h10-18h40 | condição | sempre
func _cena(cabeca: String) -> void:
	var p := Array(cabeca.split("|")).map(func(x): return x.strip_edges())
	while p.size() < 5:
		p.append("")
	var de := 0
	var ate := 9999
	if p[2] != "":
		de = _minuto(p[2].get_slice("-", 0))
		ate = _minuto(p[2].get_slice("-", 1))
	if cenas.has(p[0]):
		erros.append("cena repetida: " + p[0])
	cenas[p[0]] = {"id": p[0], "quem": p[1], "de": de, "ate": ate, "se": p[3], "sempre": p[4] == "sempre", "passos": _bloco(0)}
	ordem.append(p[0])


static func _minuto(t: String) -> int:
	return int(t.get_slice("h", 0)) * 60 + int(t.get_slice("h", 1))


func _bloco(recuo: int) -> Array:
	var passos: Array = []
	while _i < _linhas.size():
		var l: Array = _linhas[_i]
		var t: String = l[1]
		if l[0] < recuo or t.begins_with("== "):
			break
		if l[0] > recuo:
			erros.append("linha %d: recuo a mais" % l[2])
		_i += 1
		var palavra := t.get_slice(" ", 0)
		var resto := t.substr(palavra.length()).strip_edges()
		match palavra:
			"...":                                    # um respiro: muda o assunto, alguém entra
				passos.append({"t": "respiro"})
			"?":                                      # ? [segundos] [frase de cima]
				passos.append({"t": "escolha", "seg": float(resto) if resto != "" else 0.0, "opcoes": _opcoes(l[0])})
			"se":
				var p := {"t": "se", "se": resto, "sim": _bloco(recuo + 1), "nao": []}
				if _i < _linhas.size() and _linhas[_i][0] == recuo and _linhas[_i][1] == "senao":
					_i += 1
					p["nao"] = _bloco(recuo + 1)
				passos.append(p)
			"acao":                                   # acao toque:1.2 desliza-cima:1.5
				var a := {"t": "acao", "lista": Array(resto.split(" ", false)), "sim": [], "nao": []}
				for lado in [["certo", "sim"], ["errou", "nao"]]:
					if _i < _linhas.size() and _linhas[_i][0] == recuo + 1 and _linhas[_i][1] == lado[0]:
						_i += 1
						a[lado[1]] = _bloco(recuo + 2)
				passos.append(a)
			"!": passos.append({"t": "fato", "id": resto})
			"!!": passos.append({"t": "pista", "id": resto})
			"&": passos.append({"t": "laco", "quem": resto.get_slice(" ", 0), "n": int(resto.get_slice(" ", 1))})
			"@": passos.append({"t": "faz", "nome": resto.get_slice(" ", 0), "args": Array(resto.split(" ", false)).slice(1)})
			">": passos.append({"t": "vai", "id": resto})
			"fim": passos.append({"t": "fim"})
			".": passos.append({"t": "fala", "quem": "", "texto": resto})
			_:
				var d := t.find(": ")
				if d < 1 or d > 24:
					erros.append("linha %d: não entendi \"%s\"" % [l[2], t])
				else:
					passos.append({"t": "fala", "quem": t.substr(0, d), "texto": t.substr(d + 2)})
	return passos


## "- texto {condição}" ; "-1" só uma vez por noite ; "-~" o que acontece se o tempo acabar
func _opcoes(recuo: int) -> Array:
	var l: Array = []
	while _i < _linhas.size() and _linhas[_i][0] == recuo and str(_linhas[_i][1]).begins_with("-"):
		var t: String = _linhas[_i][1]
		_i += 1
		var tipo := t.get_slice(" ", 0)
		t = t.substr(tipo.length()).strip_edges()
		var se := ""
		if t.ends_with("}"):
			se = t.get_slice("{", t.get_slice_count("{") - 1).trim_suffix("}")
			t = t.substr(0, t.rfind("{")).strip_edges()
		l.append({"texto": t, "se": se, "uma": "1" in tipo, "calado": "~" in tipo, "passos": _bloco(recuo + 1)})
	if l.is_empty():
		erros.append("escolha sem opção perto da linha %d" % (_linhas[mini(_i, _linhas.size() - 1)][2]))
	return l
