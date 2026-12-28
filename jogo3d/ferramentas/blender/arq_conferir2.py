"""Confere os GLBs do trecho 2: triangulos, desenhos, faces degeneradas e, nas cascas, raios de dentro para fora
(verso de face visto por dentro e buracos fora das portas e janelas)."""
import glob, json, math, os, random, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "modelos", "arquitetura"))
usados = {"sala_estar", "salao", "escritorio", "cozinha", "sala_jogos", "servico", "maquinas", "lugar_posto"} | {k.split("/")[1] for c in json.load(open(D + "/montagem_trecho2.json")).values() for k in c if k.startswith("arquitetura/")}
CASCAS = {"sala_estar": (-12.3, -4.15, -4, 3), "salao": (4.15, 13.3, -4, 3), "escritorio": (-4, 0, -7, -3.15), "cozinha": (4.15, 11, -10, -4.15), "sala_jogos": (-12.3, -5, -10, -4.15), "servico": (11.155, 13.3, -14, -4.16), "maquinas": (7.3, 13.3, -19.8, -14.155)}
for n in sys.argv[1:] or sorted(usados):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"{D}/{n}.glb")
    tri = des = deg = 0; vs, fs, donos = [], [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or "-col" in o.name or o.name.startswith("col_"): continue
        me = o.data; me.calc_loop_triangles(); tri += len(me.loop_triangles); des += len(me.materials)
        b = len(vs); vs += [o.matrix_world @ v.co for v in me.vertices]
        for t in me.loop_triangles:
            deg += t.area < 1e-9
            fs.append([b + i for i in t.vertices]); donos.append(o.name)
    extra = ""
    if n in CASCAS:
        x0, x1, z0, z1 = CASCAS[n]; bvh = BVHTree.FromPolygons(vs, fs); r = random.Random(3); verso, furo, N = {}, {}, 60000
        for i in range(N):
            p = Vector((r.uniform(x0 + .3, x1 - .3), -r.uniform(z0 + 1.2, z1 - .4), r.uniform(.3, 2.4)))
            u = r.uniform(-1, 1); a = r.uniform(0, 2 * math.pi); s = math.sqrt(1 - u * u); d = Vector((s * math.cos(a), s * math.sin(a), u))
            h, nn, k, _ = bvh.ray_cast(p, d)
            if h is None:
                # onde o raio sai da caixa do comodo
                t = min((((x1 if d.x > 0 else x0) - p.x) / d.x if d.x else 9e9), (((-z0 if d.y > 0 else -z1) - p.y) / d.y if d.y else 9e9))
                q = p + d * t; c = (round(q.x, 0), round(-q.y, 0), round(q.z, 0)); furo[c] = furo.get(c, 0) + 1
            elif nn.dot(d) > 0: verso[donos[k]] = verso.get(donos[k], 0) + 1
        extra = f"  versos {verso}  buracos {sum(furo.values())} em {sorted(furo.items(), key=lambda x: -x[1])[:14]}"
    lim = 9000 if n in CASCAS else 1500
    print(f"@ {n:20s} {tri:5d} tri {des:2d} desenhos  degeneradas {deg}{'  ACIMA' if tri > lim else ''}{extra}")
