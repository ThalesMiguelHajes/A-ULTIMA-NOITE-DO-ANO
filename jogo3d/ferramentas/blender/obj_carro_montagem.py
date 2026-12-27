"""Ferramentas do carro: recortar a lataria, projetar frisos na superfície e juntar tudo numa malha
com normais lisas e cor de vértice (cor da peça x sombra de contato x barro)."""
import math

import bpy
import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

from obj_comum import GODOT_PARA_BLENDER, cor, material

CIMA = Vector((0, 1, 0))


def arredondar(poligono, raio, n=4, passo=.5):
    """Polígono com cantos redondos (raio único ou por canto) e lados divididos em trechos de até `passo`."""
    r = []
    q = len(poligono)
    raios = raio if isinstance(raio, (list, tuple)) else [raio] * q
    for i in range(q):
        p, a, b = Vector(poligono[i]), Vector(poligono[i - 1]), Vector(poligono[(i + 1) % q])
        u, w = (a - p).normalized(), (b - p).normalized()
        meio = u.angle(w) / 2
        t = min(raios[i] / math.tan(meio), (a - p).length * .48, (b - p).length * .48)
        ra = t * math.tan(meio)
        c = p + (u + w).normalized() * (ra / math.sin(meio))
        v0, v1 = (p + u * t) - c, (p + w * t) - c
        ang = v0.angle_signed(v1)
        for k in range(n + 1):
            r.append(c + Matrix.Rotation(-ang * k / n, 2) @ v0)
    fim = []
    for i, p in enumerate(r):
        z = r[(i + 1) % len(r)]
        fim.append(tuple(p))
        k = int((z - p).length // passo)
        fim += [tuple(p.lerp(z, (j + 1) / (k + 1))) for j in range(k)]
    return fim


class Vista:
    """Plano de desenho: (u, v) -> ponto no espaço, olhando na direção `mira`."""

    def __init__(self, origem, mira, cima=CIMA):
        self.o, self.d = Vector(origem), Vector(mira).normalized()
        self.dir = self.d.cross(cima).normalized()      # direita de quem olha
        self.sobe = self.dir.cross(self.d).normalized()

    def ponto(self, uv, fundo=0.0):
        return self.o + self.dir * uv[0] + self.sobe * uv[1] + self.d * fundo


def lado(s):
    """Vista lateral em que u = z (para s = +1) ou u = -z; use contorno_lado()."""
    return Vista((s * 2.0, 0, 0), (-s, 0, 0))


def contorno_lado(pts, s):
    """(z, y) -> (u, v) da vista lateral, sempre em sentido anti-horário para quem olha."""
    v = lado(s)
    r = [((0 - v.o.z + z) * v.dir.z, y) for z, y in pts]
    return anti_horario(r)


def anti_horario(pts):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def _objeto(me, nome='tmp'):
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def prisma(vista, contorno, perto, longe):
    bm = bmesh.new()
    a = [bm.verts.new(vista.ponto(p, perto)) for p in contorno]
    b = [bm.verts.new(vista.ponto(p, longe)) for p in contorno]
    n = len(a)
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(n):
        bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('prisma')
    bm.to_mesh(me)
    bm.free()
    return me


def _booleana(me, cortes, operacao):
    """Só devolve faces que vieram da lataria (a casca), nunca as paredes do corte."""
    casca, faca = bpy.data.materials.get('_casca') or bpy.data.materials.new('_casca'), \
        bpy.data.materials.get('_faca') or bpy.data.materials.new('_faca')
    base = me.copy()
    base.materials.clear()
    base.materials.append(casca)
    ob = _objeto(base)
    bm = bmesh.new()
    for c in cortes:
        bm.from_mesh(c)
    jm = bpy.data.meshes.new('cortes')
    bm.to_mesh(jm)
    bm.free()
    jm.materials.append(faca)
    oc = _objeto(jm)
    m = ob.modifiers.new('b', 'BOOLEAN')
    m.object, m.operation, m.solver = oc, operacao, 'EXACT'
    m.material_mode = 'TRANSFER'
    r = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    k = next((i for i, x in enumerate(r.materials) if x and x.name == '_faca'), -1)
    bm = bmesh.new()
    bm.from_mesh(r)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == k], context='FACES')
    for f in bm.faces:
        f.material_index = 0
    bm.to_mesh(r)
    bm.free()
    r.materials.clear()
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(oc)
    return r


def furar(me, cortes):
    return _booleana(me, cortes, 'DIFFERENCE')


def pedaco(me, corte):
    return _booleana(me, [corte], 'INTERSECT')


def reduzir(me, triangulos):
    ob = _objeto(me)
    m = ob.modifiers.new('t', 'TRIANGULATE')
    total = sum(len(p.vertices) - 2 for p in me.polygons)
    m = ob.modifiers.new('d', 'DECIMATE')
    m.ratio = min(1, triangulos / total)
    m.use_symmetry, m.symmetry_axis = True, 'X'
    r = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    return r


def deslocar(me, forma, d):
    for v in me.vertices:
        v.co = v.co + forma.normal(v.co) * d
    return me


class Montagem:
    """Acumula triângulos com normal, cor e material por canto e entrega um objeto só."""

    escala_uv = {}                     # material -> repetições por metro

    def __init__(self, nome):
        self.nome = nome
        self.v, self.f, self.n, self.c, self.m, self.uv, self.mats = [], [], [], [], [], [], []

    def _mat(self, nome):
        if nome not in self.mats:
            self.mats.append(nome)
        return self.mats.index(nome)

    def face(self, pontos, normais, mat, tom, uvs=None):
        b = len(self.v)
        self.v += [Vector(p) for p in pontos]
        self.f.append(tuple(range(b, b + len(pontos))))
        self.n += [Vector(x) for x in normais]
        self.c += [tom] * len(pontos)
        self.m.append(self._mat(mat))
        if uvs is None:
            n = sum((Vector(x) for x in normais), Vector())
            e = max(range(3), key=lambda k: abs(n[k]))
            uvs = [((p[2], p[1]), (p[0], p[2]), (p[0], p[1]))[e] for p in pontos]
        e = self.escala_uv.get(mat, 1)
        self.uv += [(u * e, v * e) for u, v in uvs]

    def casca(self, me, forma, mat, tom, virar=False, filtro=None):
        """Pedaço de lataria: a normal vem da superfície lisa de alta resolução."""
        cache = {}
        for p in me.polygons:
            if filtro and not filtro(p.center, p.normal):
                continue
            pts = [me.vertices[i].co.copy() for i in p.vertices]
            ns = []
            for i in p.vertices:
                if i not in cache:
                    cache[i] = forma.normal(me.vertices[i].co)
                n = cache[i]
                ns.append(p.normal.copy() if n.dot(p.normal) < .35 else n)
            if virar:
                pts, ns = pts[::-1], [-n for n in ns[::-1]]
            self.face(pts, ns, mat(p.center) if callable(mat) else mat, tom(p.center) if callable(tom) else tom)

    def peca(self, peca, tons, angulo=50):
        """Peça feita com obj_comum.Peca. tons: {material provisório: (material final, cor)}."""
        ob = peca.objeto(angulo=angulo)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        volta = GODOT_PARA_BLENDER.inverted()
        cn = me.corner_normals
        uvl = me.uv_layers.active.data
        for p in me.polygons:
            nome = me.materials[p.material_index].name
            mat, tom = tons[nome]
            self.face([volta @ me.vertices[i].co for i in p.vertices], [volta @ cn[k].vector for k in p.loop_indices], mat, tom,
                      [tuple(uvl[k].uv) for k in p.loop_indices])
        bpy.data.objects.remove(ob)

    def perfil(self, pts, normais, secao, mat, tom, fechado=True):
        """Varre uma seção [(para fora do furo, para fora da lataria)] ao longo de um contorno na superfície.

        O contorno gira em sentido anti-horário visto de fora; a seção começa no fundo do furo e vai para fora."""
        n = len(pts)
        aneis = []
        for i in range(n):
            a = pts[i - 1] if fechado or i else pts[i]
            b = pts[(i + 1) % n] if fechado or i < n - 1 else pts[i]
            t = (b - a).normalized()
            w = t.cross(normais[i]).normalized()
            aneis.append([(pts[i] + w * x + normais[i] * y, w, normais[i]) for x, y in secao])
        for i in range(n if fechado else n - 1):
            A, B = aneis[i], aneis[(i + 1) % n]
            for k in range(len(secao) - 1):
                dx, dy = secao[k + 1][0] - secao[k][0], secao[k + 1][1] - secao[k][1]
                c = math.hypot(dx, dy)
                na = (A[k][2] * dx - A[k][1] * dy) / c
                nb = (B[k][2] * dx - B[k][1] * dy) / c
                q, ns = [A[k][0], B[k][0], B[k + 1][0], A[k + 1][0]], [na, nb, nb, na]
                if (q[1] - q[0]).cross(q[2] - q[0]).dot(na + nb) < 0:
                    q, ns = q[::-1], ns[::-1]
                self.face(q, ns, mat, tom)

    def friso(self, pts, normais, larg, altura, mat, tom, fechado=False):
        """Tira fina colada na superfície (frestas, linhas)."""
        self.perfil(pts, normais, [(-larg / 2, altura), (larg / 2, altura)], mat, tom, fechado)

    def grade(self, f, nu, nv, mat, tom, inverter=False, uv_inteiro=False, tom_f=None):
        """Superfície f(u, v) com normais calculadas por diferença."""
        def nrm(u, v):
            e = 1e-3
            du = Vector(f(min(1, u + e), v)) - Vector(f(max(0, u - e), v))
            dv = Vector(f(u, min(1, v + e))) - Vector(f(u, max(0, v - e)))
            n = du.cross(dv).normalized()
            return -n if inverter else n
        P = [[Vector(f(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
        N = [[nrm(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                if inverter:
                    q.reverse()
                t = tom_f((i + .5) / nu, (j + .5) / nv) if tom_f else tom
                self.face([P[a][b] for a, b in q], [N[a][b] for a, b in q], mat, t,
                          [(b / nu, a / nv) for a, b in q] if uv_inteiro else None)

    # ---- acabamento ----
    def triangulos(self):
        return sum(len(f) - 2 for f in self.f)

    def objeto(self, sombra=None, barro=None, origem=(0, 0, 0)):
        """sombra: função (ponto, normal) -> 0..1. barro: função (ponto, normal, material) -> (0..1, cor)."""
        o = Vector(origem)
        cores, vistos = [], {}
        for f, mi in zip(self.f, self.m):
            for i in f:
                p, n = self.v[i], self.n[i]
                k = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if k not in vistos:
                    vistos[k] = (max(sombra(p, n), .72 if 'metal' in self.mats[mi] else 0) if sombra else 1, barro(p, n, self.mats[mi]) if barro else (0, (0, 0, 0)))
                s, (b, cb) = vistos[k]
                t = self.c[i]
                cores.append((*((a * (1 - b) + c * b) * s for a, c in zip(t[:3], cb)), t[3] if len(t) > 3 else 1))
        # solda cantos iguais (posição) para o arquivo ficar menor; normal, cor e UV ficam por canto
        mapa, verts, faces = {}, [], []
        manter = []
        for q, f in enumerate(self.f):
            g = []
            for i in f:
                p = self.v[i] - o
                k = (round(p.x, 5), round(p.y, 5), round(p.z, 5))
                if k not in mapa:
                    mapa[k] = len(verts)
                    verts.append(GODOT_PARA_BLENDER @ p)
                g.append(mapa[k])
            manter.append(len(set(g)) == len(g))
            faces.append(g)
        me = bpy.data.meshes.new(self.nome)
        ok = [q for q, m in enumerate(manter) if m]
        me.from_pydata(verts, [], [faces[q] for q in ok])
        for m in self.mats:
            me.materials.append(material(m) if not isinstance(m, bpy.types.Material) else m)
        cantos = [i for q in ok for i in self.f[q]]
        me.polygons.foreach_set('material_index', [self.m[q] for q in ok])
        me.polygons.foreach_set('use_smooth', [True] * len(ok))
        uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', [x for i in cantos for x in self.uv[i]])
        ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
        ca.data.foreach_set('color', [x for i in cantos for x in cores[i]])
        me.color_attributes.active_color = ca
        rn = GODOT_PARA_BLENDER.to_3x3()
        me.normals_split_custom_set([rn @ self.n[i] for i in cantos])
        me.update()
        ob = bpy.data.objects.new(self.nome, me)
        ob.location = GODOT_PARA_BLENDER @ o
        bpy.context.scene.collection.objects.link(ob)
        return ob


def bvh_de(*montagens):
    v, f = [], []
    for m in montagens:
        b = len(v)
        v += m.v
        f += [tuple(i + b for i in q) for q in m.f]
    return BVHTree.FromPolygons(v, f)


def sombreador(bvh, alcance=.5, forca=.75, raios=28, chao=None):
    """Sombra de contato por raios (guardada na cor de vértice: custo zero no celular)."""
    dirs = []
    for i in range(raios):
        z = 1 - (i + .5) / raios
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((r * math.cos(a), r * math.sin(a), z)))

    def f(p, n):
        q = n.to_track_quat('Z', 'Y')
        o = p + n * .004
        s = t = 0.0
        for d in dirs:
            w = q @ d
            t += d.z
            h = bvh.ray_cast(o, w, alcance)[3]
            if h is None and chao is not None and w.y < -.05:
                k = (chao - o.y) / w.y
                h = k if k < alcance else None
            if h is not None:
                s += d.z * (1 - h / alcance) ** .7
        return (1 - forca * s / t) * (.76 + .38 * n.y)       # luz do céu: em cima mais claro que embaixo
    return f


def encosto(p, n):
    """Matriz com Z saindo da lataria e Y para cima."""
    z = Vector(n).normalized()
    x = CIMA.cross(z).normalized()
    y = z.cross(x)
    return Matrix((( x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1)))


def tom(hexa, alfa=1.0):
    return (*cor(hexa), alfa)


def ruido(p, escala):
    return .5 + .5 * noise.noise(Vector(p) * escala)
