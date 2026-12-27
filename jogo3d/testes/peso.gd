extends Node
## Quanto pesa cada coisa: godot --headless --path . res://testes/peso.tscn
func _ready() -> void:
	Estado.salvar_ligado = false
	var m: Mundo = load("res://cenas/mundo.tscn").instantiate()
	add_child(m)
	await get_tree().create_timer(0.5).timeout
	var tot := {}
	for g: GeometryInstance3D in m.find_children("*", "GeometryInstance3D", true, false):
		var malha: Mesh = g.mesh if g is MeshInstance3D else (g.multimesh.mesh if g is MultiMeshInstance3D else null)
		if malha == null:
			continue
		var vezes: int = g.multimesh.instance_count if g is MultiMeshInstance3D else 1
		var tri := 0
		for s in malha.get_surface_count():
			var a := malha.surface_get_arrays(s)
			tri += (a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] else a[Mesh.ARRAY_VERTEX].size()) / 3
		var topo: Node = g
		while not topo.get_parent() in [m, m.recepcao, m.exterior, m.exterior.get("_estrada_longe")]:
			topo = topo.get_parent()
		var k := "%s/%s" % [topo.get_parent().get_script().get_global_name() if topo.get_parent().get_script() else "estrada", topo.scene_file_path.get_file() if topo.scene_file_path else topo.name]
		if g is MultiMeshInstance3D:
			k = "MM %s" % malha.resource_name
		if not tot.has(k):
			tot[k] = [0, 0, 0]
		tot[k][0] += malha.get_surface_count()
		tot[k][1] += tri * vezes
		tot[k][2] += malha.get_surface_count() if g.cast_shadow != 0 else 0
	var ks := tot.keys()
	ks.sort_custom(func(a, b): return tot[a][1] > tot[b][1])
	print("%-46s %6s %8s %6s" % ["", "des.", "tri", "sombra"])
	for k in ks:
		print("%-46s %6d %8d %6d" % [k, tot[k][0], tot[k][1], tot[k][2]])
	get_tree().quit()
