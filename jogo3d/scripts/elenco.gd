class_name Elenco
extends RefCounted
## Clipes de cada pessoa. Todos vêm de modelos/personagens/animacoes.glb, no mesmo esqueleto.

const PESSOAS := {
	"beatriz": {"parado": "parado_f1", "andar": "andar_f1", "falar": "falar_f1", "digitar": "digitar", "sentado": "sentado_f1"},
	"osvaldo": {"parado": "parado_m1", "andar": "andar_m1", "falar": "falar_m1", "acenar": "acenar", "sentado": "sentado_m1"},
	"livia": {"parado": "parado_f2", "andar": "andar_f2", "falar": "falar_f2", "sentado": "sentado_f1"},
	"livia_trabalho": {"parado": "parado_f2", "andar": "andar_f2", "falar": "falar_f2", "sentado": "sentado_f1"},
	"mauro": {"parado": "parado_m2", "andar": "andar_m2", "falar": "falar_m2", "sentado": "sentado_m1"},
	"helena": {"parado": "parado_f3", "andar": "andar_f1", "falar": "falar_f1", "sentado": "sentado_f1"},
	"gustavo": {"parado": "parado_m3", "andar": "andar_m3", "falar": "falar_m3", "sentado": "sentado_m1"},
	"kim": {"parado": "parado_m4", "andar": "andar_m2", "falar": "falar_m2", "sentado": "sentado_m2", "sentado_carro": "carro_m2"},
	"kaio": {"parado": "parado_m5", "andar": "andar_m3", "falar": "falar_m2", "sentado": "sentado_m1", "sentado_carro": "carro_m1", "dirigindo": "dirigindo"},
	"leroy": {"parado": "parado_m3", "andar": "andar_m2", "falar": "falar_m3", "sentado": "sentado_m2", "sentado_carro": "carro_m2"},
	"caio": {"parado": "parado_m2", "andar": "andar_m3", "falar": "falar_m2", "sentado": "sentado_m1", "sentado_carro": "carro_m1"},
	"agnes": {"parado": "parado_f4", "andar": "andar_f2", "falar": "falar_f2", "sentado": "sentado_f1", "sentado_carro": "carro_f1"}}
## sentado: cadeira ou sofá. sentado_carro e dirigindo: o piso do SUV é quase na altura do banco. Nos três, assento a 0,45 m da origem.
## Metros por segundo de cada passo, para o pé não escorregar.
const PASSOS := {"andar_f1": 1.22, "andar_f2": 1.33, "andar_m1": 0.82, "andar_m2": 1.01, "andar_m3": 1.05}
static var _clipes: AnimationLibrary


static func animar(no: Node3D, modelo: String) -> AnimationPlayer:
	if not _clipes:
		var fonte: Node = load("res://modelos/personagens/animacoes.glb").instantiate()
		_clipes = (fonte.find_child("AnimationPlayer", true, false) as AnimationPlayer).get_animation_library("")
		for c in _clipes.get_animation_list():
			_clipes.get_animation(c).loop_mode = Animation.LOOP_NONE if c == "acenar" else Animation.LOOP_LINEAR
		fonte.free()
	var meus := AnimationLibrary.new()
	for c in PESSOAS[modelo]:
		meus.add_animation(c, _clipes.get_animation(PESSOAS[modelo][c]))
	var a := AnimationPlayer.new()
	no.add_child(a)
	a.root_node = NodePath("..")
	a.add_animation_library("", meus)
	return a


static func ritmo(modelo: String, passo: float) -> float:
	return passo / PASSOS[PESSOAS[modelo]["andar"]] if PESSOAS.has(modelo) else 1.0
