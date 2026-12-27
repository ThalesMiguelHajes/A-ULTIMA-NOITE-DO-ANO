"""Mede os GLB exportados: triangulos, medidas, materiais, normais, vaos e folgas. Sai com erro se algo falhar."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403
from arq_render import MONTAGEM, b, montar  # noqa: E402

LIMITE = {"recepcao_casca.glb": 15000, "balcao.glb": 3000, "lustre.glb": 5000, "banco.glb": 5000,
          "porta_varanda.glb": 1500, "porta_simples.glb": 1500, "porta_dupla.glb": 3000, "quadro_moldura.glb": 1500}
PERMITIDOS = {"mat_madeira_escura", "mat_madeira_clara", "mat_piso", "mat_parede", "mat_teto", "mat_metal_escuro", "mat_latao",
              "mat_vidro", "mat_papel", "mat_plastico_bege", "mat_ceramica", "mat_tecido", "mat_planta", "mat_tela", "mat_lampada", "mat_preto"}
erros = []


def ok(cond, txt):
    print("  ok  " if cond else "  ERRO", txt)
    if not cond:
        erros.append(txt)


def godot(v):
    return Vector((v.x, v.z, -v.y))


def arquivos():
    for arq, lim in LIMITE.items():
        limpar()
        bpy.ops.import_scene.gltf(filepath=os.path.join(SAIDA, arq))
        print(f"== {arq}")
        total, desenhos = 0, 0
        for o in sorted(bpy.data.objects, key=lambda o: o.name):
            if o.type != "MESH":
                continue
            me = o.data
            me.calc_loop_triangles()
            t = len(me.loop_triangles)
            ps = [godot(o.matrix_world @ v.co) for v in me.vertices]
            lo = [min(p[i] for p in ps) for i in range(3)]
            hi = [max(p[i] for p in ps) for i in range(3)]
            print(f"   {o.name:34s}{t:6d} tri  origem ({', '.join(f'{x:.3f}' for x in godot(o.matrix_world.translation))})  "
                  f"tam {' x '.join(f'{h - l:.3f}' for l, h in zip(lo, hi))}")
            if "convcolonly" in o.name:
                continue
            total += t
            desenhos += len(me.materials)
            ruins = {m.name for m in me.materials} - PERMITIDOS
            ok(not ruins, f"materiais de {o.name}" + (f" {ruins}" if ruins else ""))
            # normal de vertice do mesmo lado da face, e nenhum triangulo degenerado
            inv = sum(1 for lt in me.loop_triangles for l in lt.loops if me.corner_normals[l].vector.dot(lt.normal) < 0.2)
            nulos = sum(1 for lt in me.loop_triangles if lt.area < 1e-9)
            ok(inv == 0 and nulos == 0, f"normais de {o.name} (contra a face: {inv}, degenerados: {nulos})")
            s = o.matrix_world.to_scale()
            ok(all(abs(x - 1) < 1e-4 for x in s) and o.matrix_world.to_euler().to_quaternion().angle < 1e-4, f"transformacao aplicada em {o.name}")
        ok(total <= lim, f"triangulos {total} <= {lim}; superficies desenhadas {desenhos}")


def cenario(so):
    """Arvore de raios, em coordenadas Godot, so com os objetos que passam no filtro."""
    vs, fs, dono = [], [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and so(o):
            k = len(vs)
            vs += [godot(o.matrix_world @ v.co) for v in o.data.vertices]
            fs += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
            dono += [o.name] * len(o.data.polygons)
    return BVHTree.FromPolygons(vs, fs), dono


def raio(p, d, dist, cena):
    """(nome, ponto, normal, distancia) do primeiro objeto atingido, ou None."""
    loc, n, i, t = cena[0].ray_cast(Vector(p), Vector(d).normalized(), dist)
    return None if loc is None else (cena[1][i], loc, n, t)


def sala():
    montar()
    bpy.context.view_layer.update()
    e_casca = lambda o: o.get("arq") == "recepcao_casca.glb"
    e_col = lambda o: "convcolonly" in o.name
    casca = cenario(lambda o: e_casca(o) and not e_col(o))
    col = cenario(lambda o: e_casca(o) and e_col(o))
    print("== vaos medidos na casca (raios de face a face)")
    # nome, centro, direcao ao longo da parede, direcao para fora, largura, altura
    vaos = [("varanda", (-2.2, 0, 3), (1, 0, 0), (0, 0, 1), 1.0, 2.15), ("sala de estar", (-4, 0, 0.4), (0, 0, 1), (-1, 0, 0), 1.4, 2.2),
            ("escritorio", (-3.1, 0, -3), (1, 0, 0), (0, 0, -1), 0.9, 2.1), ("salao", (4, 0, 2.0), (0, 0, 1), (1, 0, 0), 0.9, 2.1)]
    for nome, c, ao, fora, larg, alt in vaos:
        p = Vector(c) + Vector(fora) * 0.02 + Vector((0, 1.0, 0))
        for f, q in (("casca", casca), ("colisao", col)):
            d1, d2 = raio(p, Vector(ao), 3, q), raio(p, -Vector(ao), 3, q)
            h = raio(p, (0, 1, 0), 3, q)
            w = d1[3] + d2[3]
            ok(abs(w - larg) < 0.002 and abs(d1[3] - larg / 2) < 0.002, f"{nome} [{f}] largura {w:.3f} (tabela {larg}), centrado")
            ok(abs(h[3] + 1 - alt) < 0.002, f"{nome} [{f}] altura {h[3] + 1:.3f} (tabela {alt})")
        livre = raio(Vector(c) - Vector(fora) * 1.0 + Vector((0, 1.2, 0)), fora, 2.5, cenario(e_casca))
        ok(livre is None, f"{nome}: passagem aberta" + (f" (bateu em {livre[0]})" if livre else ""))
    p = (1.4 + 0.02, 1.5, 3.02)
    w = [raio(p, d, 3, casca)[3] for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    ok(abs(w[0] + w[1] - 2.2) < 0.002 and abs(w[2] + w[3] - 1.2) < 0.002 and abs(1.5 - w[3] - 0.9) < 0.002,
       f"janela {w[0] + w[1]:.3f} x {w[2] + w[3]:.3f}, peitoril {1.5 - w[3]:.3f}")
    print("== sala")
    parede = cenario(lambda o: o.name == "parede")
    tudo = cenario(lambda o: not e_col(o))
    lx = raio((0, 1.6, -1), (1, 0, 0), 9, parede)[3] + raio((0, 1.6, -1), (-1, 0, 0), 9, parede)[3]
    lz = raio((-0.5, 1.6, 0), (0, 0, 1), 9, parede)[3] + raio((-0.5, 1.6, 0), (0, 0, -1), 9, parede)[3]
    pd = raio((0, 1, 0.6), (0, 1, 0), 9, cenario(lambda o: o.name == "forro"))[3] + 1
    ok(abs(lx - 8) < 0.002 and abs(lz - 6) < 0.002 and abs(pd - 2.9) < 0.01, f"interior {lx:.3f} x {lz:.3f}, pe-direito {pd:.3f}")
    # do meio da sala, nenhum raio pode ver o verso de uma face (normal invertida ou buraco)
    import random
    r = random.Random(1)
    verso, vazou, n = {}, 0, 6000
    for _ in range(n):
        o = (r.uniform(-3.6, 3.6), r.uniform(0.3, 2.5), r.uniform(-0.6, 2.6))
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        h = raio(o, d, 20, tudo)
        if h is None:
            vazou += 1
        elif h[2].dot(d) > 0.01:
            verso[h[0]] = verso.get(h[0], 0) + 1
    ok(vazou <= 6, f"raios que escaparam da sala com portas fechadas: {vazou}/{n}")
    ok(sum(verso.values()) <= 6, f"raios que viram o verso de uma face: {verso}")
    print("== posicao e giro de cada peca (Godot)")
    for a, ls in MONTAGEM.items():
        print("  ", a, ls)


if __name__ == "__main__":
    arquivos()
    sala()
    print("RESULTADO:", "tudo certo" if not erros else f"{len(erros)} erro(s): {erros}")
    sys.exit(bool(erros))
