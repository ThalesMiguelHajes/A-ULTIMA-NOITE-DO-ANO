"""Base dos modelos de arquitetura (casca, portas, balcao, lustre, banco, moldura).

Tudo e descrito em coordenadas do GODOT (X direita, Y cima, Z para o sul), em metros, e so
vira coordenada do Blender na hora de criar a malha: (x, y, z) -> (x, -z, y).

UV em metros, com o VEIO DA MADEIRA sempre no sentido V.
Cor de vertice (COLOR_0) = variacao de tom por tabua x sombra de contato (oclusao). Serve para dar
profundidade sem custo no celular; o material final pode usar (vertex_color_use_as_albedo) ou ignorar.
"""
import math
import os
import random

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.normpath(os.path.join(AQUI, "..", "..", "modelos", "arquitetura"))

# nome: (cor sRGB, rugosidade, metalico, extra)
MATERIAIS = {
    "mat_madeira_escura": ((0.43, 0.27, 0.16), 0.55, 0.0, None),
    "mat_madeira_clara": ((0.66, 0.45, 0.27), 0.6, 0.0, None),
    "mat_piso": ((0.54, 0.36, 0.22), 0.45, 0.0, None),
    "mat_parede": ((0.88, 0.81, 0.68), 0.92, 0.0, None),
    "mat_teto": ((0.80, 0.69, 0.53), 0.8, 0.0, None),
    "mat_metal_escuro": ((0.16, 0.15, 0.145), 0.5, 0.8, None),
    "mat_latao": ((0.72, 0.55, 0.28), 0.35, 0.9, None),
    "mat_vidro": ((0.78, 0.88, 0.90), 0.05, 0.0, "vidro"),
    "mat_papel": ((0.90, 0.86, 0.74), 0.9, 0.0, None),
    "mat_ceramica": ((0.92, 0.88, 0.78), 0.4, 0.0, None),
    "mat_tecido": ((0.56, 0.27, 0.20), 0.95, 0.0, None),
    "mat_preto": ((0.03, 0.03, 0.03), 0.6, 0.0, None),
    "mat_lampada": ((1.0, 0.86, 0.62), 0.4, 0.0, "luz"),
    # trecho 2. `mat_cor_tinta` e `mat_cor_brilho` sao brancos: a cor vem do vertice (um desenho so por objeto)
    "mat_cor_tinta": ((1.0, 1.0, 1.0), 0.75, 0.0, None),
    "mat_cor_brilho": ((1.0, 1.0, 1.0), 0.28, 0.0, None),
    "mat_cor_pedra": ((0.52, 0.51, 0.48), 0.85, 0.0, None),
    "mat_cor_couro": ((0.36, 0.21, 0.13), 0.42, 0.0, None),
    "mat_cor_toalha": ((0.87, 0.83, 0.74), 0.9, 0.0, None),
    "mat_cor_inox": ((0.70, 0.70, 0.68), 0.3, 0.8, None),
    "mat_cor_brasa": ((1.0, 0.36, 0.10), 0.9, 0.0, "fogo"),   # nao apaga na queda de energia
    "mat_cor_tela_apagada": ((0.055, 0.065, 0.06), 0.15, 0.0, None),
    "mat_tela": ((0.35, 0.62, 0.75), 0.3, 0.0, "luz"),
    "mat_ext_avisos": ((1.0, 1.0, 1.0), 0.9, 0.0, "avisos.jpg"),
    # cozinha e sala de jogos. Metal quase sem metalico: sem reflexo de ceu no celular, metal puro fica preto
    "mat_cor_aco": ((0.74, 0.75, 0.75), 0.32, 0.15, None),
    "mat_cor_feltro": ((0.13, 0.36, 0.22), 0.95, 0.0, None),
    "mat_cor_tubo_frio": ((0.90, 0.97, 1.0), 0.4, 0.0, "tubo"),     # apaga na queda de energia: por em ELETRICOS
    "mat_cor_gas": ((0.25, 0.50, 1.0), 0.5, 0.0, "fogo"),            # chama do fogao
    "mat_cor_led": ((0.15, 0.45, 1.0), 0.4, 0.0, "luz"),             # LED da caixa de som (bateria)
    "mat_ext_azulejo": ((1.0, 1.0, 1.0), 0.30, 0.0, "azulejo.jpg"),
    "mat_ext_ladrilho": ((1.0, 1.0, 1.0), 0.42, 0.0, "ladrilho.jpg"),
    "mat_ext_jogos": ((1.0, 1.0, 1.0), 0.7, 0.0, "jogos.jpg"),
    "mat_ext_escala": ((1.0, 1.0, 1.0), 0.35, 0.0, "escala.jpg"),
    "mat_ext_cimento": ((1.0, 1.0, 1.0), 0.55, 0.0, "cimento.jpg"),
    "mat_ext_papeis": ((1.0, 1.0, 1.0), 0.85, 0.0, "papeis.jpg"),
    "mat_ext_fotos": ((1.0, 1.0, 1.0), 0.45, 0.0, "fotos.jpg"),
}


# metros cobertos por uma repeticao das texturas que vao dentro do GLB
ESCALA_UV = {"mat_ext_azulejo": 1.2, "mat_ext_ladrilho": 1.6, "mat_ext_cimento": 2.0}


def linear(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def cor_linear(nome):
    return linear(MATERIAIS[nome][0])


def material(nome):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    cor, rug, metal, extra = MATERIAIS[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.use_backface_culling = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*linear(cor), 1.0)
    p.inputs["Base Color"].default_value = c
    p.inputs["Roughness"].default_value = rug
    p.inputs["Metallic"].default_value = metal
    m.diffuse_color = c
    if extra == "vidro":
        p.inputs["Alpha"].default_value = 0.22
        m.surface_render_method = "BLENDED"
    if extra and extra.endswith(".jpg"):
        import arq_texturas
        tx = m.node_tree.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(arq_texturas.arquivo(extra))
        m.node_tree.links.new(tx.outputs[0], p.inputs["Base Color"])
    if extra == "fogo":
        p.inputs["Emission Color"].default_value = c
        p.inputs["Emission Strength"].default_value = 0.85
    if extra == "tubo":
        p.inputs["Emission Color"].default_value = c
        p.inputs["Emission Strength"].default_value = 1.0
    if extra == "luz":
        p.inputs["Emission Color"].default_value = c
        p.inputs["Emission Strength"].default_value = 3.0
    return m


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def cor(hexa, tom=1.0):
    """Cor de vertice a partir de #rrggbb, para mat_cor_tinta e mat_cor_brilho.
    Vai em sRGB de proposito: o renderizador Compatibility le a cor de vertice como sRGB (medido no 4.5.1).
    Em outro renderizador seria preciso ligar vertex_color_is_srgb."""
    return tuple(int(hexa[i:i + 2], 16) / 255 * tom for i in (1, 3, 5))


class Quadro:
    """Sistema local destro (A, B, C). Em paredes: A ao longo, B altura, C para dentro da sala."""

    def __init__(self, o=(0, 0, 0), a=(1, 0, 0), b=(0, 1, 0), c=(0, 0, 1)):
        self.o, self.a, self.b, self.c = map(Vector, (o, a, b, c))
        assert self.a.cross(self.b).dot(self.c) > 0.99, "quadro precisa ser destro"

    def p(self, a, b, c):
        return self.o + self.a * a + self.b * b + self.c * c


GLOBAL = Quadro()


def ret(x0, x1, y0, y1, ch=0.0):
    """Retangulo anti-horario com cantos cortados. ch: numero ou (x0y0, x1y0, x1y1, x0y1)."""
    if not isinstance(ch, (tuple, list)):
        ch = (ch,) * 4
    r = []
    for (x, y, dx, dy, primeiro_x), c in zip(
        ((x0, y0, 1, 1, False), (x1, y0, -1, 1, True), (x1, y1, -1, -1, False), (x0, y1, 1, -1, True)), ch
    ):
        if c <= 0:
            r.append((x, y))
        elif primeiro_x:
            r += [(x + dx * c, y), (x, y + dy * c)]
        else:
            r += [(x, y + dy * c), (x + dx * c, y)]
    return r


class Malha:
    def __init__(self, nome, origem=(0, 0, 0), semente=7):
        self.nome, self.origem = nome, Vector(origem)
        self.v, self.f, self.n, self.uv, self.m, self.t = [], [], [], [], [], []
        self.rnd = random.Random(semente)

    # ---------------------------------------------------------------- nucleo
    def peca(self, verts, faces, mat, veio=(0, 1, 0), tom=1.0, liso=50, desl=0.0, uv=None):
        """verts: pontos Godot; faces: indices anti-horarios vistos de fora. uv: opcional, um par por vertice."""
        verts = [Vector(p) for p in verts]
        # face de dois lados: o verso ganha vertices proprios (o Blender descarta faces repetidas)
        frente, verso, vistos = [], [], set()
        for f in faces:
            k = tuple(sorted(f))
            (verso if k in vistos else frente).append(f)
            vistos.add(k)
        if verso:
            self.peca(verts, verso, mat, veio, tom, liso, desl, uv)
            faces = frente
        veio = Vector(veio).normalized()
        normais, areas, ok = [], [], []
        for fc in faces:
            n = Vector()
            for i in range(len(fc)):
                n += verts[fc[i]].cross(verts[fc[(i + 1) % len(fc)]])
            ar = n.length / 2
            if ar < 1e-9:
                continue
            ok.append(fc)
            normais.append(n.normalized())
            areas.append(ar)
        viz = {}
        for k, fc in enumerate(ok):
            for i in fc:
                viz.setdefault(i, []).append(k)
        lim = math.cos(math.radians(liso))
        es = ESCALA_UV.get(mat, 1.0)
        base = len(self.v)
        self.v += verts
        for k, fc in enumerate(ok):
            nf = normais[k]
            g = veio if abs(nf.dot(veio)) < 0.8 else (
                Vector((1, 0, 0)) if abs(nf.x) < 0.6 else Vector((0, 0, 1)))
            g = (g - nf * g.dot(nf)).normalized()
            u = g.cross(nf)
            ns, uvs = [], []
            for i in fc:
                s = Vector()
                for j in viz[i]:
                    if normais[j].dot(nf) >= lim:
                        s += normais[j] * areas[j]  # face grande manda: chanfro fica macio
                ns.append(s.normalized())
                uvs.append(uv[i] if uv else ((verts[i].dot(u)) / es, (verts[i].dot(g) + desl) / es))
            self.f.append(tuple(base + i for i in fc))
            self.n.append(ns)
            self.uv.append(uvs)
            self.m.append(mat)
            self.t.append(tom)

    def tom(self, d=0.1):
        return 1.0 - self.rnd.random() * d

    # ------------------------------------------------------------ primitivas
    def placa(self, q, a0, a1, b0, b1, c, mat, passo=99, veio=None, tom=1.0, cortes_a=(), cortes_b=(), furos=()):
        """Plano voltado para +C, subdividido, pulando os furos (a0, a1, b0, b1)."""
        def linhas(x0, x1, extra, lado):
            pts = {round(x0, 5), round(x1, 5)} | {round(e, 5) for e in extra if x0 < e < x1}
            for f in furos:
                pts |= {round(e, 5) for e in f[lado:lado + 2] if x0 < e < x1}
            pts = sorted(pts)
            r = [pts[0]]
            for p in pts[1:]:
                k = max(1, math.ceil((p - r[-1]) / passo - 1e-6))
                i = r[-1]
                r += [i + (p - i) * j / k for j in range(1, k + 1)]
            return r
        la, lb = linhas(a0, a1, cortes_a, 0), linhas(b0, b1, cortes_b, 2)
        vs = [q.p(a, b, c) for b in lb for a in la]
        fs, w = [], len(la)
        for j in range(len(lb) - 1):
            for i in range(w - 1):
                ma, mb = (la[i] + la[i + 1]) / 2, (lb[j] + lb[j + 1]) / 2
                if any(f[0] < ma < f[1] and f[2] < mb < f[3] for f in furos):
                    continue
                k = j * w + i
                fs.append((k, k + 1, k + 1 + w, k + w))
        self.peca(vs, fs, mat, veio or q.b, tom)

    def ext(self, q, eixo, perfil, t0, t1, mat, segs=1, tampas="", fechado=True, tom=1.0, liso=50, desl=0.0, veio=None):
        """Extrusao no eixo 'a' (perfil b,c), 'b' (perfil c,a) ou 'c' (perfil a,b).
        Fechado: anti-horario. Aberto: o lado de fora fica a DIREITA do sentido do perfil.
        tampas: '-', '+' ou '-+'."""
        def pt(x, y, t):
            return q.p(*{"a": (t, x, y), "b": (y, t, x), "c": (x, y, t)}[eixo])
        n = len(perfil)
        if fechado:
            ar = sum(perfil[i][0] * perfil[(i + 1) % n][1] - perfil[(i + 1) % n][0] * perfil[i][1] for i in range(n))
            if ar < 0:
                perfil = perfil[::-1]
        vs = [pt(x, y, t0 + (t1 - t0) * s / segs) for s in range(segs + 1) for x, y in perfil]
        fs = []
        for s in range(segs):
            for i in range(n if fechado else n - 1):
                j = (i + 1) % n
                fs.append((s * n + i, s * n + j, (s + 1) * n + j, (s + 1) * n + i))
        z = segs * n
        if "-" in tampas:
            fs += [(0, i + 1, i) for i in range(1, n - 1)]
        if "+" in tampas:
            fs += [(z, z + i, z + i + 1) for i in range(1, n - 1)]
        self.peca(vs, fs, mat, veio or {"a": q.a, "b": q.b, "c": q.c}[eixo], tom, liso, desl)

    def caixa(self, q, a, b, c, mat, ch=0.0, eixo="a", segs=1, tampas="-+", tom=1.0, desl=0.0, topo=True):
        """Tabua chanfrada; `eixo` e o comprimento (e o veio). topo=True chanfra tambem as pontas."""
        ch = min(ch, 0.33 * min(a[1] - a[0], b[1] - b[0], c[1] - c[0]))
        t, p = {"a": (a, ret(*b, *c, ch)), "b": (b, ret(*c, *a, ch)), "c": (c, ret(*a, *b, ch))}[eixo]
        if not (topo and ch > 0 and tampas == "-+"):
            return self.ext(q, eixo, p, *t, mat, segs, tampas, tom=tom, desl=desl)
        r = {"a": (b, c), "b": (c, a), "c": (a, b)}[eixo]
        p2 = ret(r[0][0] + ch, r[0][1] - ch, r[1][0] + ch, r[1][1] - ch, ch * 0.42)
        p1 = ret(*r[0], *r[1], ch)
        aneis = [(p2, t[0])] + [(p1, t[0] + ch + (t[1] - t[0] - 2 * ch) * s / segs) for s in range(segs + 1)] + [(p2, t[1])]
        def pt(x, y, k):
            return q.p(*{"a": (k, x, y), "b": (y, k, x), "c": (x, y, k)}[eixo])
        vs = [pt(x, y, k) for pr, k in aneis for x, y in pr]
        n, fs = 8, []
        for s in range(len(aneis) - 1):
            for i in range(n):
                j = (i + 1) % n
                fs.append((s * n + i, s * n + j, (s + 1) * n + j, (s + 1) * n + i))
        z = (len(aneis) - 1) * n
        fs += [(0, i + 1, i) for i in range(1, n - 1)] + [(z, z + i, z + i + 1) for i in range(1, n - 1)]
        self.peca(vs, fs, mat, {"a": q.a, "b": q.b, "c": q.c}[eixo], tom, 50, desl)

    def moldura(self, q, a0, a1, b0, b1, perfil, mat, lados="besd", tom=1.0, liso=50):
        """Anel retangular com cantos em meia-esquadria. perfil = [(para dentro, profundidade C)].
        Andar para dentro com C constante da normal +C. lados: b(aixo) d(ireita) s(uperior) e(squerda)."""
        for lado, (i, j) in {"b": (0, 1), "d": (1, 2), "s": (2, 3), "e": (3, 0)}.items():
            if lado not in lados:
                continue
            vs = []
            for w, c in perfil:
                k = ((a0 + w, b0 + w), (a1 - w, b0 + w), (a1 - w, b1 - w), (a0 + w, b1 - w))
                vs += [q.p(*k[i], c), q.p(*k[j], c)]
            fs = [(2 * s, 2 * s + 1, 2 * s + 3, 2 * s + 2) for s in range(len(perfil) - 1)]
            self.peca(vs, fs, mat, q.a if lado in "bs" else q.b, tom, liso)

    def torno(self, centro, perfil, mat, lados=10, eixo=(0, 1, 0), liso=60, tom=1.0, fase=0.0):
        """Peca de torno. perfil = [(raio, altura)] de cima para baixo ao longo de `eixo`."""
        o, y = Vector(centro), Vector(eixo).normalized()
        x = Vector((1, 0, 0)) if abs(y.x) < 0.9 else Vector((0, 0, 1))
        x = (x - y * x.dot(y)).normalized()
        z = x.cross(y)
        vs, ini = [], []
        for r, h in perfil:
            ini.append((len(vs), r < 1e-6))
            for i in range(1 if r < 1e-6 else lados):
                w = 2 * math.pi * i / lados + fase
                vs.append(o + y * h + (x * math.cos(w) + z * math.sin(w)) * r)
        fs = []
        for (a, pa), (b, pb) in zip(ini, ini[1:]):
            for i in range(lados):
                j = (i + 1) % lados
                if pa and pb:
                    continue
                if pa:
                    fs.append((a, b + j, b + i))
                elif pb:
                    fs.append((a + i, a + j, b))
                else:
                    fs.append((a + i, a + j, b + j, b + i))
        # garante normal para fora (z = x cross y deixa o giro no sentido certo ou nao, conforme o eixo)
        fc = next(f for f in fs if len(f) >= 3)
        n = (vs[fc[1]] - vs[fc[0]]).cross(vs[fc[2]] - vs[fc[1]])
        k = next(i for i in range(len(perfil) - 1) if perfil[i][0] > 1e-6 or perfil[i + 1][0] > 1e-6)
        (r0, h0), (r1, h1) = perfil[k], perfil[k + 1]
        meio = sum((vs[i] for i in fc), Vector()) / len(fc) - o
        rad = meio - y * meio.dot(y)
        fora = rad.normalized() * (h0 - h1) + y * (r1 - r0)
        if n.dot(fora) < 0:
            fs = [f[::-1] for f in fs]
        self.peca(vs, fs, mat, eixo, tom, liso)

    def tubo(self, pts, raio, mat, lados=6, tampas=True, liso=75, fechado=False, tom=1.0):
        pts = [Vector(p) for p in pts]
        n = len(pts)
        raios = raio if isinstance(raio, (list, tuple)) else [raio] * n
        dirs = []
        for i in range(n):
            a = pts[(i - 1) % n] if fechado or i else pts[0]
            b = pts[(i + 1) % n] if fechado or i < n - 1 else pts[-1]
            dirs.append((b - a).normalized())
        ref = Vector((0, 1, 0)) if abs(dirs[0].y) < 0.9 else Vector((1, 0, 0))
        u = (ref - dirs[0] * ref.dot(dirs[0])).normalized()
        vs = []
        for p, d, r in zip(pts, dirs, raios):
            u = (u - d * u.dot(d)).normalized()
            w = d.cross(u)
            for k in range(lados):
                t = 2 * math.pi * k / lados
                vs.append(p + (u * math.cos(t) + w * math.sin(t)) * r)
        fs = []
        for s in range(n if fechado else n - 1):
            s2 = (s + 1) % n
            for k in range(lados):
                j = (k + 1) % lados
                fs.append((s * lados + k, s * lados + j, s2 * lados + j, s2 * lados + k))
        if tampas and not fechado:
            z = (n - 1) * lados
            fs += [tuple(range(lados))[::-1], tuple(range(z, z + lados))]
        self.peca(vs, fs, mat, dirs[0], tom, liso)

    # ------------------------------------------------------------- saida
    def triangulos(self):
        return sum(len(f) - 2 for f in self.f)

    def objeto(self, pai=None):
        nomes = sorted(set(self.m))
        me = bpy.data.meshes.new(self.nome)
        b = lambda p: (p.x, -p.z, p.y)
        me.from_pydata([b(p - self.origem) for p in self.v], [], self.f)
        for nm in nomes:
            me.materials.append(material(nm))
        uv = me.uv_layers.new(name="UVMap")
        cor = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        ln = []
        for poly in me.polygons:
            k = poly.index
            poly.material_index = nomes.index(self.m[k])
            poly.use_smooth = True
            for i, li in enumerate(poly.loop_indices):
                uv.data[li].uv = self.uv[k][i]
                s = self.ao[k][i] if hasattr(self, "ao") else 1.0
                t = self.t[k] if isinstance(self.t[k], tuple) else (self.t[k],) * 3
                s = s if isinstance(s, tuple) else (s,) * 3
                cor.data[li].color = (*(max(0.0, min(1.0, x * y)) for x, y in zip(t, s)), 1.0)
                ln.append(b(self.n[k][i]))
        me.normals_split_custom_set(ln)
        me.color_attributes.active_color = cor
        me.validate()
        o = bpy.data.objects.new(self.nome, me)
        bpy.context.scene.collection.objects.link(o)
        rel = self.origem - (Vector(pai["origem"]) if pai else Vector())
        o.location = b(rel)
        o["origem"] = tuple(self.origem)
        if pai:
            o.parent = pai
        return o


def oclusao(malhas, chao=False, alcance=0.7, forca=0.6, raios=28):
    """Sombra de contato por vertice, com raios curtos contra todas as malhas da peca."""
    vs, fs = [], []
    for m in malhas:
        base = len(vs)
        vs += m.v
        fs += [tuple(base + i for i in f) for f, mt in zip(m.f, m.m) if mt not in ("mat_vidro", "mat_lampada", "mat_cor_brasa")]
    if chao:
        b = len(vs)
        vs += [Vector(p) for p in ((-9, 0, -9), (-9, 0, 9), (9, 0, 9), (9, 0, -9))]
        fs.append((b, b + 1, b + 2, b + 3))
    arv = BVHTree.FromPolygons(vs, fs)
    ang = math.pi * (3 - math.sqrt(5))
    disco = [(math.sqrt((i + 0.5) / raios), i * ang) for i in range(raios)]
    for m in malhas:
        cache, m.ao = {}, []
        for f, ns in zip(m.f, m.n):
            c = sum((m.v[i] for i in f), Vector()) / len(f)
            linha = []
            for i, n in zip(f, ns):
                k = (i, round(n.x, 2), round(n.y, 2), round(n.z, 2))
                if k not in cache:
                    # recua um pouco para dentro da face, para o canto exato nao ficar preto
                    p = m.v[i] + (c - m.v[i]).normalized() * min(0.03, (c - m.v[i]).length * 0.3) + n * 0.006
                    x = n.orthogonal().normalized()
                    y = n.cross(x)
                    oc = 0.0
                    for r, w in disco:
                        d = x * (r * math.cos(w)) + y * (r * math.sin(w)) + n * math.sqrt(max(0, 1 - r * r))
                        dist = arv.ray_cast(p, d, alcance)[3]
                        if dist is not None:
                            oc += 1 - dist / alcance
                    cache[k] = 1 - forca * min(1.0, oc / raios * 1.25)
                linha.append(cache[k])
            m.ao.append(linha)


def sujar(m, f):
    """Depois da oclusao: multiplica a cor de cada vertice por f(ponto) -> (r, g, b), sem emenda entre faces."""
    memo = {}
    for k, fc in enumerate(m.f):
        for i, v in enumerate(fc):
            if v not in memo:
                memo[v] = f(m.v[v])
            s = m.ao[k][i]
            m.ao[k][i] = tuple(x * s for x in memo[v])


def colisao(nome, a, b, c, pai=None):
    """Caixa simples. O sufixo faz o Godot criar o corpo estatico e jogar a malha fora."""
    m = Malha(nome + "-convcolonly", pai["origem"] if pai else (0, 0, 0))
    m.ext(GLOBAL, "a", ret(*b, *c), *a, "mat_parede", tampas="-+")
    o = m.objeto(pai)
    o.data.materials.clear()
    o.data.color_attributes.remove(o.data.color_attributes[0])
    return o


def vazio(nome, pos, pai=None):
    """No vazio (ponto de encaixe) em coordenadas do Godot."""
    o = bpy.data.objects.new(nome, None)
    bpy.context.scene.collection.objects.link(o)
    p = Vector(pos) - (Vector(pai["origem"]) if pai else Vector())
    o.location = (p.x, -p.z, p.y)
    o["origem"] = tuple(pos)
    if pai:
        o.parent = pai
    return o


def exportar(arquivo):
    os.makedirs(SAIDA, exist_ok=True)
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if "origem" in o:
            del o["origem"]
    alvo = os.path.join(SAIDA, arquivo)
    bpy.ops.export_scene.gltf(
        filepath=alvo, export_format="GLB", export_yup=True, export_apply=True,
        export_image_format="JPEG", export_image_quality=86, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False,
        export_skins=False, export_morph=False, export_cameras=False, export_lights=False)
    print("OK", alvo, os.path.getsize(alvo) // 1024, "KB")
