extends SceneTree
## godot --headless --path . -s res://testes/roteiro.gd
var falhas := 0

func ok(c: bool, t: String) -> void:
	print(("ok   " if c else "FALHA ") + t)
	if not c:
		falhas += 1

func _init() -> void:
	var r := RoteiroParte1.new()
	var efeitos := []
	var ditas := []
	r.efeito.connect(func(e): efeitos.append(e))
	r.falas.connect(func(l): ditas.append_array(l))
	ok(not r.tocar("telefone") and r.passo == "relogio", "telefone cedo não pula a história")
	ok(not r.tocar("porta") and ditas[-1]["texto"] == "Trancada.", "porta trancada antes da hora")
	ok(not r.tocar("luminaria") and not "faisca_luminaria" in efeitos, "luz não responde antes de Beatriz ignorar")
	for p in ["relogio", "computador", "beatriz", "luminaria"]:
		ok(r.passo == p and r.tocar(p), "avança em " + p)
	r.ocupado = true
	ok(not r.tocar("telefone") and r.passo == "telefone", "nada responde durante uma cena")
	r.ocupado = false
	ok(r.tocar("telefone") and r.minuto == 17 * 60 + 43, "telefone leva a 17h43")
	ok(r.tocar("porta") and r.passo == "fim" and "sair" in efeitos, "porta termina a parte")
	ok(not r.tocar("relogio"), "nada depois do fim")
	for p in RoteiroParte1.ORDEM:
		var d: Dictionary = RoteiroParte1.PASSOS[p]
		ok(p == "fim" or (d["intencao"] != "" and not d["ajudas"].is_empty()), "intenção e ajuda em " + p)
	for l in ditas:
		ok(l["texto"].length() <= 80, "fala curta: " + l["texto"])
	print("OK (0 falhas)" if falhas == 0 else "%d FALHA(S)" % falhas)
	quit(falhas)
