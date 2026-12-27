"""Superfície do carro dos agentes: gaiola de pontos, subdividida (Catmull-Clark).

SUV genérico de 7 lugares, começo dos anos 2000, sem marca. Origem no chão, no centro; frente para -Z.
Por dentro e por fora usam ESTA superfície, então vidros, colunas e capô coincidem.
"""
import math

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

EIXO_F, EIXO_T, RODA, ARCO = -1.43, 1.36, .365, .428
COMP, LARG = 4.70, 1.86

# linhas da lateral, de baixo (0) até a cintura (7): y na frente, na cabine e atrás; x na cabine
LIN_YF = [.290, .345, .465, .580, .650, .815, .935, 1.000]
LIN_YC = [.285, .330, .460, .610, .780, .905, .985, 1.052]
LIN_YT = [.305, .360, .490, .605, .670, .820, .970, 1.060]
LIN_X = [.815, .902, .920, .932, .927, .950, .912, .868]
# perfil da frente e da traseira no centro do carro
LIN_ZF = [-2.215, -2.330, -2.372, -2.368, -2.285, -2.265, -2.225, -2.140]
LIN_ZT = [2.215, 2.320, 2.368, 2.364, 2.285, 2.285, 2.270, 2.235]
ARCO_F = [0, .008, .030, .070, .130, .235]      # quanto cada coluna recua (frente redonda)
ARCO_T = [0, .004, .014, .036, .080, .165]
COL_X = [0, .27, .52, .72, .82, .868]

EST_Z = [None, -1.76, -1.48, -1.25, -1.06, -.46, -.02, .54, 1.06, 1.56, 1.98, None]
EST_LARG = [.885, .962, .990, .998, 1, 1, 1, 1, 1, .998, .985, .925]
MISTURA_F = [1, .85, .42, .08, 0, 0, 0, 0, 0, 0, 0, 0]
MISTURA_T = [0, 0, 0, 0, 0, 0, 0, 0, 0, .15, .60, 1]


def _gaiola():
    """Pontos da metade direita: lado[i][linha] e topo[i][coluna]."""
    n = len(EST_Z)
    lado, topo = [], []
    capo_y = [1.004, 1.060, 1.086, 1.080, 1.058]
    vulto = [.066, .066, .078, .038, .018, 0]              # abaulado do capô, com vinco na coluna 2
    cowl_z = [-1.245, -1.235, -1.205, -1.150, -1.105, -1.06]
    cowl_x = [0, .29, .56, .765, .822, .868]
    for i in range(n):
        f, t, w = MISTURA_F[i], MISTURA_T[i], EST_LARG[i]
        ls = []
        for k in range(8):
            y = LIN_YC[k] * (1 - f - t) + LIN_YF[k] * f + LIN_YT[k] * t
            x = LIN_X[k] * w
            if i == 0:
                z = LIN_ZF[k] + ARCO_F[5]
            elif i == n - 1:
                z = LIN_ZT[k] - ARCO_T[5]
            else:
                z = EST_Z[i]
            ls.append(Vector((x, y, z)))
        if i <= 3:
            ls[7].y = capo_y[i]
            ls[6].y = min(ls[6].y, capo_y[i] - .055)
        lado.append(ls)
    def coluna_teto(i, dados):
        return [Vector(p) for p in dados]
    for i in range(n):
        c5 = lado[i][7]
        if i <= 4:
            cs = []
            for c in range(6):
                u = i / 4
                x = (COL_X[c] * EST_LARG[i]) * (1 - u) + cowl_x[c] * u if i else COL_X[c] * EST_LARG[0]
                z0 = LIN_ZF[7] + ARCO_F[c]
                z = z0 if i == 0 else (cowl_z[c] if i == 4 else z0 + (cowl_z[c] - z0) * ((EST_Z[i] - lado[0][7].z) / (EST_Z[4] - lado[0][7].z)))
                v = vulto[c] * (.62, 1.1, 1.1, .85, .22)[i]          # baixo junto ao vidro, para o capô aparecer de dentro
                cs.append(Vector((x, capo_y[i] + v, z)))
            cs[5] = c5
        elif i == n - 1:
            cs = [Vector((COL_X[c] * EST_LARG[i], 1.060 + [.030, .029, .025, .018, .010, 0][c], LIN_ZT[7] - ARCO_T[c])) for c in range(6)]
            cs[5] = c5
        else:
            yt, xr = {5: (1.706, .660), 6: (1.752, .678), 7: (1.764, .682), 8: (1.760, .680), 9: (1.746, .672), 10: (1.704, .650)}[i]
            z = EST_Z[i]
            dz = [0, 0, 0, 0]
            if i == 5:
                z, dz = -.360, [-.135, -.125, -.085, 0]
            if i == 10:
                dz = [.115, .108, .080, .020]
            cs = [Vector((0, yt, z + dz[0])), Vector((.29, yt - .008, z + dz[1])), Vector((.535, yt - .036, z + dz[2])),
                  Vector((xr, yt - .098, z + dz[3])), Vector((.800 if i < 10 else .785, 1.350, EST_Z[i] + (0 if i != 5 else .0))), c5]
        topo.append(cs)
    return lado, topo


def malha_corpo(nivel, nome='corpo_tmp'):
    """Corpo fechado e subdividido, em coordenadas do Godot. Devolve a malha do Blender."""
    lado, topo = _gaiola()
    n = len(lado)
    bm = bmesh.new()
    mapa = {}

    def v(p, s):
        q = (round(p.x * s, 5) + 0.0, round(p.y, 5), round(p.z, 5))
        if q not in mapa:
            mapa[q] = bm.verts.new(q)
        return mapa[q]

    def quad(a, b, c, d, s):
        vs = [v(p, s) for p in (a, b, c, d)]
        if len(set(vs)) == 4:
            bm.faces.new(vs if s > 0 else vs[::-1])
    fundo = [[Vector((lado[i][0].x * c / 5, lado[i][0].y, (LIN_ZF[0] + ARCO_F[c]) if i == 0 else (LIN_ZT[0] - ARCO_T[c]) if i == n - 1 else lado[i][0].z))
              for c in range(6)] for i in range(n)]
    def tampa(i, zs, arco, sinal, ys):
        g = []
        for k in range(8):
            if k == 0:
                g.append(fundo[i])
            elif k == 7:
                g.append(topo[i])
            else:
                larg = lado[i][k].x
                h = [.022, .021, .018, .011, .005, 0]
                g.append([Vector((larg * COL_X[c] / COL_X[5], ys[k] + (h[c] * (k / 7) ** 2), zs[k] + sinal * arco[c])) for c in range(5)] + [lado[i][k]])
        return g
    frente = tampa(0, LIN_ZF, ARCO_F, 1, [lado[0][k].y for k in range(8)])
    tras = tampa(n - 1, LIN_ZT, ARCO_T, -1, [lado[n - 1][k].y for k in range(8)])
    for s in (1, -1):
        for i in range(n - 1):
            for k in range(7):
                quad(lado[i][k], lado[i][k + 1], lado[i + 1][k + 1], lado[i + 1][k], s)
            for c in range(5):
                quad(topo[i][c], topo[i + 1][c], topo[i + 1][c + 1], topo[i][c + 1], s)
                quad(fundo[i][c], fundo[i][c + 1], fundo[i + 1][c + 1], fundo[i + 1][c], s)
        for k in range(7):
            for c in range(5):
                quad(frente[k][c], frente[k + 1][c], frente[k + 1][c + 1], frente[k][c + 1], s)
                quad(tras[k][c], tras[k][c + 1], tras[k + 1][c + 1], tras[k + 1][c], s)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # vincos: linha de cintura, vinco do capô, base do para-brisa, degrau dos para-choques
    cr = bm.edges.layers.float.new('crease_edge')
    def vincar(a, b, valor):
        for s in (1, -1):
            e = bm.edges.get((v(a, s), v(b, s)))
            if e:
                e[cr] = valor
    for i in range(n - 1):
        vincar(lado[i][5], lado[i + 1][5], .70)
        vincar(lado[i][7], lado[i + 1][7], .30 if i < 4 else .75)
        if i < 4:
            vincar(topo[i][2], topo[i + 1][2], .75)
        if 5 <= i < 10:
            vincar(topo[i][3], topo[i + 1][3], .25)
    for c in range(5):
        vincar(topo[4][c], topo[4][c + 1], .85)
        vincar(topo[0][c], topo[0][c + 1], .35)
        vincar(topo[10][c], topo[10][c + 1], .55)
        vincar(topo[n - 1][c], topo[n - 1][c + 1], .55)
        for g in (frente, tras):
            vincar(g[3][c], g[3][c + 1], .55)
            vincar(g[4][c], g[4][c + 1], .45)
    for i in (4,):
        vincar(topo[4][3], topo[5][3], .35)
        vincar(topo[4][4], topo[5][4], .2)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('s', 'SUBSURF')
    m.levels = m.render_levels = nivel
    m.use_limit_surface = True
    dg = bpy.context.evaluated_depsgraph_get()
    fim = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    return fim


class Forma:
    """Corpo em alta resolução para consultar pontos e normais."""

    def __init__(self):
        me = malha_corpo(4, 'corpo_alta')
        # acerta comprimento, largura e altura finais
        xs, ys, zs = zip(*(v.co for v in me.vertices))
        self.ajuste = Matrix.Diagonal((LARG / (max(xs) - min(xs)), 1.735 / max(ys), COMP / (max(zs) - min(zs)), 1)) @ \
            Matrix.Translation((0, 0, -(max(zs) + min(zs)) / 2))
        me.transform(self.ajuste)
        self.alta = me
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.normal_update()
        self.bvh = BVHTree.FromBMesh(bm)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        self.verts = [v.co.copy() for v in bm.verts]
        self.normais_v = [v.normal.copy() for v in bm.verts]
        bm.faces.ensure_lookup_table()
        self.tris = [[v.index for v in f.verts] for f in bm.faces]
        self.bvh_tri = BVHTree.FromPolygons(self.verts, self.tris)
        bm.free()

    def malha(self, nivel):
        me = malha_corpo(nivel, 'corpo_baixa')
        me.transform(self.ajuste)
        return me

    def normal(self, p):
        """Normal suave no ponto da superfície mais próximo."""
        from mathutils.interpolate import poly_3d_calc
        q, _, i, _ = self.bvh_tri.find_nearest(p)
        t = self.tris[i]
        w = poly_3d_calc([self.verts[k] for k in t], q)
        return sum((self.normais_v[k] * a for k, a in zip(t, w)), Vector()).normalized()

    def raio(self, origem, direcao):
        p, n, _, _ = self.bvh_tri.ray_cast(Vector(origem), Vector(direcao).normalized())
        return p

    def lateral(self, z, y, s=1):
        """Ponto da lataria visto de lado (s = +1 direita, -1 esquerda)."""
        return self.raio((3 * s, y, z), (-s, 0, 0))

    def frente(self, x, y):
        return self.raio((x, y, -5), (0, 0, 1))

    def tras(self, x, y):
        return self.raio((x, y, 5), (0, 0, -1))

    def cima(self, x, z):
        return self.raio((x, 4, z), (0, -1, 0))


if __name__ == '__main__':
    from obj_comum import nova_cena
    nova_cena()
    f = Forma()
    xs, ys, zs = zip(*f.verts)
    print('medidas', max(xs) - min(xs), max(ys), min(ys), min(zs), max(zs), len(f.tris))
