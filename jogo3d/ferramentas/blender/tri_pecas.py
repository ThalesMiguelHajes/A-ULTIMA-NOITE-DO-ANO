"""Pecas do trecho 5. As que tem "no lugar" ja saem em coordenadas do mundo; as outras tem a origem na base.
uso: python tri_pecas.py [nome ...]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_folhagem import *  # noqa: E402,F403
import ext_base as EB  # noqa: E402
from ext_pecas import viga  # noqa: E402
import tri_relevo as R  # noqa: E402
from tri_texturas import L as LP, RECORTES as PAPEIS  # noqa: E402

DEST = os.path.normpath(os.path.join(AQUI, "..", "..", "modelos", "trilha"))
EB.SAIDA = DEST
ESC, CLA, FERRO, CASCA = "mat_madeira_escura", "mat_madeira_clara", "mat_metal_escuro", "mat_cor_casca"
PAP, CON, TELA, ZINCO, PEDRA = "mat_tri_papeis", "mat_concreto", "mat_alambrado", "mat_cor_zinco", "mat_cor_pedra"
PINT, AGUA, OSSO = "mat_cor_tri", "mat_tri_agua", "mat_tri_brilho"
EB.MATERIAIS.update({PAP: ((1, 1, 1), .85, 0, "duplo"), CON: ((.62, .62, .59), .95, 0, None), TELA: ((.6, .6, .58), .6, 0, "duplo"),
                     PINT: ((1, 1, 1), .75, 0, None), AGUA: ((.05, .07, .08), .05, 0, None), OSSO: ((.9, .5, .2), .5, 0, None)})
FEITOS = {}


def peca(f):
    FEITOS[f.__name__] = f
    return f


def y(x, z):
    return float(R.altura(x, z))


def local(x, z, giro=0, alt=None):
    """quadro com a base no chao, C para a frente (giro 0 = +Z)"""
    g = math.radians(giro)
    a, c = Vector((math.cos(g), 0, -math.sin(g))), Vector((math.sin(g), 0, math.cos(g)))
    return Quadro((x, y(x, z) if alt is None else alt, z), a, (0, 1, 0), c)


def papel(m, q, nome, a, b, c, larg, alt, tom=1.0, costas=False):
    """recorte da folha de papeis no plano A, B, virado para +C (ou -C)"""
    x, yy, w, h = PAPEIS[nome]
    u0, u1, v0, v1 = (x + 2) / LP, (x + w - 2) / LP, 1 - (yy + h - 2) / LP, 1 - (yy + 2) / LP
    p = [q.p(a - larg / 2, b - alt / 2, c), q.p(a + larg / 2, b - alt / 2, c), q.p(a + larg / 2, b + alt / 2, c), q.p(a - larg / 2, b + alt / 2, c)]
    uv_ = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    if costas:
        p, uv_ = [p[1], p[0], p[3], p[2]], uv_
    m.peca(p, [(0, 1, 2, 3)], PAP, uv=uv_, tom=tom)


def pedra(m, c, r, sem, achata=.7, k=7, mat=PEDRA, tom=.8):
    """pedra: esfera de poucos lados, torta"""
    vs, c = [], Vector(c)
    aneis = [(-.5, .8), (0, 1.0), (.5, .82), (.86, .42)]
    for h, w in aneis:
        for i in range(k):
            a = 6.283 * i / k + h
            f = 1 + .28 * ruido(math.cos(a) * 1.3 + sem * 3.1, h * 1.5, math.sin(a) * 1.3)
            vs.append(c + Vector((math.cos(a) * w * r * f, h * r * achata * f, math.sin(a) * w * r * f)))
    vs.append(c + Vector((0, r * achata * .98, 0)))
    fs = []
    for j in range(len(aneis) - 1):
        for i in range(k):
            fs.append((j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k))
    t = (len(aneis) - 1) * k
    fs += [(t + i, len(vs) - 1, t + (i + 1) % k) for i in range(k)]
    m.peca(vs, fs, mat, tom=tom, liso=60)


def fechar(nome, malhas, colis=(), oc=True, alcance=.4, forca=.55, atlas=False):
    if oc:
        oclusao([m for m in malhas if not isinstance(m, Folhas)], alcance=alcance, forca=forca, raios=20)
    for m in malhas:
        if m.f:
            m.objeto()
    for i, c in enumerate(colis):
        if len(c) == 2:                          # (verts, faces) convexa
            colisao_malha("col_%d" % i, c[0], c[1], convexa=True)
        else:
            colisao("col_%d" % i, *c)
    exportar(nome + ".glb")
    if atlas:
        ligar_atlas(os.path.join(DEST, nome + ".glb"))
    print("%-16s %5d tri, desenhos %d" % (nome, sum(m.triangulos() for m in malhas), sum(len(set(m.m)) for m in malhas)))


def barra(a, b, l, h):
    """colisao: caixa entre dois pontos, com o topo em cima deles"""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = Vector((-d.z, 0, d.x)).normalized() * l / 2
    vs = [p + s * u + Vector((0, t, 0)) for p in (a, b) for s, t in ((-1, -h), (1, -h), (1, 0), (-1, 0))]
    return vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


# ---------------------------------------------------------------- mata

@peca
def arvore():
    """arvore de mata fechada: tronco torto e copa de ramos, em dois objetos para MultiMesh"""
    m, f = Malha("arvore_tronco", semente=5), Folhas("arvore_copa", semente=6)
    r = m.rnd
    eixo = [(0, -.4, 0), (.02, .3, 0), (.10, 1.8, .06), (-.02, 3.6, .16), (.22, 5.6, .05), (.18, 7.2, -.1)]
    m.tubo(eixo, [.26, .17, .135, .12, .085, .04], CASCA, 6, tampas=False, tom=.72)
    for i, (h, c) in enumerate(((3.1, 1.7), (4.0, 2.0), (4.9, 1.8), (5.8, 1.5), (6.6, 1.0))):
        a = i * 2.4 + .5
        d = Vector((math.cos(a), 0, math.sin(a)))
        b = Vector((.08, h, .08))
        p = b + d * c + Vector((0, .75, 0))
        m.tubo([b, b + d * c * .5 + Vector((0, .25, 0)), p], [.05, .035, .015], CASCA, 3, tampas=False, tom=.65)
        for k in range(3):
            o = (math.cos(a + 1.05 * k + .4), math.sin(a + 1.05 * k + .4))
            cartao(f, "ramo", p - Vector((0, 1.0 - .25 * k, 0)) - d * (.1 + .35 * k), 2.6 - .3 * k, 2.2 - .3 * k, o, 0, 1, .15 + .2 * k, r.uniform(.6, .8), .7, (.85, .95, .85))
    fechar("arvore", [m, f], oc=False, atlas=True)


@peca
def marcos():
    """no lugar: pedra da primeira bifurcacao, tronco caido, raizes, pedras do vau"""
    m, f, col = Malha("marcos", semente=11), Folhas("marcos_folhas", semente=12), []
    r = m.rnd
    # a pedra que parece um bicho deitado, bem na bifurcacao
    x, z = -26.2, -30.6
    for dx, dz, t, s in ((0, 0, 1.35, 1), (1.3, -.7, .95, 2), (-1.25, -.5, .8, 3), (.3, .95, .45, 4)):
        h = y(x + dx, z + dz)
        pedra(m, (x + dx, h + t * .15, z + dz), t, s, .85)
        col.append(((x + dx - t * .75, x + dx + t * .75), (h - .5, h + t * .8), (z + dz - t * .75, z + dz + t * .75)))
        samambaia(f, (x + dx + t * .5, h + t * .55, z + dz + t * .2), .55, 5, .85)
    # araucaria caida ao lado do caminho do guarda-chuva
    a, b = Vector((-23.2, 0, -33.2)), Vector((-22.6, 0, -39.4))
    a.y, b.y = y(a.x, a.z) + .42, y(b.x, b.z) + .5
    m.tubo([a, (a + b) / 2 + Vector((0, .05, 0)), b], [.42, .36, .28], CASCA, 9, tom=.6)
    for i in range(7):
        g = i * .9
        m.tubo([a, a + Vector((math.cos(g) * .55, math.sin(g) * .55, .25)), a + Vector((math.cos(g) * 1.1, math.sin(g) * 1.05, .5 + .2 * (i % 2)))], [.13, .08, .02], CASCA, 4, tampas=False, tom=.5)
    for i in range(5):
        p = a.lerp(b, .15 + i * .17) + Vector((0, .3, 0))
        samambaia(f, p, .45, 5, .8)
    # raizes atravessando o caminho
    for n, (px, pz, g, c) in enumerate(((-29.2, -19.5, .2, 1.6), (-31.2, -34.4, .1, 1.5), (-20.2, -33.5, .6, 1.5), (-23.9, -44.6, .1, 1.5), (-14.6, -43.0, 1.2, 1.4), (-35.6, -28.7, 1.35, 1.5), (-47.6, -46.6, .8, 1.5), (18.0, -31.5, .1, 1.5), (18.9, -20.5, .1, 1.5), (-9.2, -37.5, .1, 1.4), (-41.8, -53.0, .9, 1.5))):
        for k in range(3):
            pts, w = [], g + (k - 1) * .42
            for i in range(6):
                t = (i / 5 - .5) * 2 * c
                q = (px + math.cos(w) * t + .16 * math.sin(i * 2.1 + k + n), pz + (k - 1) * .34 + math.sin(w) * t + .16 * math.cos(i * 1.7 + k))
                pts.append((q[0], y(*q) + .035 - .03 * abs(i - 2.5), q[1]))
            m.tubo(pts, [.05, .075, .06, .07, .05, .03], CASCA, 5, tampas=False, tom=.5 + .1 * k)
    # pedras chatas no vau, na margem
    for i, (px, pz) in enumerate(((-50.6, -12.6), (-49.8, -13.3), (-50.2, -14.1), (-49.6, -14.9), (-50.3, -15.6))):
        pedra(m, (px, y(px, pz) + .03, pz), .42, i + 9, .32, 7)
    # pedras e troncos soltos na beira
    for i in range(34):
        k = r.choice(list(R.CAMINHOS))
        pts = R.CAMINHOS[k]
        j = r.randrange(len(pts) - 1)
        t = r.random()
        p = [pts[j][q] + (pts[j + 1][q] - pts[j][q]) * t for q in range(4)]
        g = r.uniform(0, 6.28)
        px, pz = p[0] + math.cos(g) * (p[3] + .25), p[1] + math.sin(g) * (p[3] + .25)
        if .05 < float(R.folga(px, pz)) < 1.2 and not (px > -46 and pz > -14.5) and float(R.lago(px, pz)) < -.8:
            pedra(m, (px, y(px, pz) + .02, pz), r.uniform(.18, .42), i + 20, .6, 6)
    fechar("marcos", [m, f], col, atlas=True)


@peca
def tronco():
    """no lugar: a arvore caida por cima do riacho, com o topo gasto de tanto passarem"""
    m, f = Malha("tronco", semente=21), Folhas("tronco_folhas", semente=22)
    (ax, az), (bx, bz) = R.TRONCO
    a, b = Vector((ax, y(ax, az) + .02, az)), Vector((bx, y(bx, bz) + .02, bz))
    d = (b - a).normalized()
    raio, k, vs, fs = .34, 9, [], []
    u = Vector((-d.z, 0, d.x)).normalized()
    n = 8
    for i in range(n + 1):
        t = i / n
        c = a.lerp(b, t) - Vector((0, raio * .80, 0))
        for j in range(k):
            g = 6.283 * j / k
            e = raio * (1 - .15 * t) * (1 + .06 * ruido(i * .9, j * 1.3, 2))
            vs.append(c + u * math.cos(g) * e + Vector((0, min(math.sin(g), .80) * raio + .02 * ruido(i, j, 5), 0)))
    for i in range(n):
        for j in range(k):
            fs.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    m.peca(vs, [q[::-1] for q in fs], CASCA, d, 1.0, 50)
    m.peca([vs[j] for j in range(k)], [tuple(range(k))], CLA, tom=.55)
    m.peca([vs[n * k + j] for j in range(k)], [tuple(reversed(range(k)))], CLA, tom=.55)
    for t, s in ((.22, 1), (.55, -1), (.8, 1)):             # tocos de galho
        p = a.lerp(b, t) - Vector((0, .2, 0))
        m.tubo([p, p + u * s * .45 + Vector((0, .12, 0)), p + u * s * .8 + Vector((0, .34, 0))], [.07, .05, .03], CASCA, 5, tom=.5)
    for t, s in ((.12, 1), (.35, -1), (.68, 1), (.9, -1)):
        samambaia(f, a.lerp(b, t) + u * s * .28 - Vector((0, .16, 0)), .4, 4, .8)
    fechar("tronco", [m, f], [barra(a + Vector((0, .02, 0)), b + Vector((0, .02, 0)), .62, .5)], atlas=True)


@peca
def cabos():
    """no lugar: o cabo grosso que sai do poste e vai ate a antena, e o outro, ate a obra"""
    m = Malha("cabos", semente=31)
    def corre(pts, lado, raio, tom, enterra=.0):
        l = []
        for a, b in zip(pts, pts[1:]):
            n = max(2, int(math.dist(a, b) / 1.0))
            for i in range(n):
                t = i / n
                x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                x, z = x + .16 * math.sin(len(l) * 1.1 + lado), z + .16 * math.cos(len(l) * .9 + lado)
                l.append((x, y(x, z) + raio * .5 - enterra * max(0, math.sin(len(l) * .7)), z))
        m.tubo(l, raio, FERRO, 5, tampas=False, tom=tom)
    ant = [(-26.3, -43.4), (-24, -43.6), (-17.6, -45.5), (-10.9, -42.0), (-5.2, -44.4), (-1.4, -44.9), (1.2, -45.8)]
    corre(ant, 0, .045, .5, .06)
    corre([(p[0] + .1, p[1] + .14) for p in ant], 2, .032, .75, .05)
    corre([(-26.3, -43.6), (-24.5, -45.8), (-26.4, -48.8), (-27.0, -50.9), (-27.2, -54.4)], 1, .045, .5, .06)
    fechar("cabos", [m], oc=False)


@peca
def poste():
    m = Malha("poste", semente=33)
    m.tubo([(0, -.4, 0), (.03, 3.2, 0), (.10, 6.6, .04)], [.14, .12, .10], ESC, 8, tom=.62)
    viga(m, (-.8, 6.1, .12), (.95, 6.0, .12), .10, .10, ESC, .6)
    for x in (-.65, -.2, .5, .85):
        m.torno((x, 6.12, .12), [(0, .16), (.045, .14), (.035, .07), (.05, .03), (.03, 0)], "mat_ceramica", 6, tom=.9)
    for i, x in enumerate((-.09, 0, .09)):                  # os fios descem e somem na terra
        m.tubo([(-.65 + i * .55, 6.2, .12), (-.3 + i * .2, 5.6, .17), (x, 4.9, .16), (x * .9, 2.4, .16), (x, .3, .16), (x * 1.6, -.05, .30 + .05 * i)], .022, FERRO, 4, tampas=False, tom=.6)
    for h in (1.0, 2.6, 4.2):
        viga(m, (-.13, h, .185), (.13, h, .185), .04, .012, ZINCO, .7)
    q = Quadro((0, 0, .15), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    papel(m, q, "perigo", 0, 1.75, .05, .30, .30)
    fechar("poste", [m], [((-.16, .16), (-.3, 3), (-.16, .16))])


def _placa(nome, frente, verso, larg, alt, h, torta):
    m = Malha(nome, semente=41)
    m.tubo([(0, -.3, 0), (torta * .5, h + alt * .6, 0)], .035, FERRO, 6, tom=.7)
    q = Quadro((torta * .4, 0, .045), (math.cos(torta), math.sin(torta), 0), (-math.sin(torta), math.cos(torta), 0), (0, 0, 1))
    papel(m, q, frente, 0, h, 0, larg, alt)
    papel(m, q, verso, 0, h, -.006, larg, alt, 1, True)
    fechar(nome, [m], [((-.05, .05), (-.2, h + alt / 2), (-.05, .05))])


@peca
def placa_estacao():
    _placa("placa_estacao", "estacao", "ferrugem", 1.15, .575, 1.45, .10)


@peca
def placa_nadar():
    _placa("placa_nadar", "nadar", "nadar_verso", .64, .48, 1.35, -.07)


@peca
def fitas():
    """no lugar: fita zebrada em estacas, do cruzamento ate a obra"""
    m = Malha("fitas", semente=43)
    x0, y0, w, h = PAPEIS["fita"]
    grupos = [[(-22.6, -44.1), (-21.9, -45.9), (-22.0, -47.6)], [(-27.4, -47.2), (-28.9, -48.3)]]
    for g in grupos:
        topo = []
        for x, z in g:
            b = Vector((x, y(x, z), z))
            t = b + Vector((.05, 1.0, .03))
            viga(m, b - Vector((0, .2, 0)), t, .045, .045, CLA, .7)
            topo.append(t - Vector((0, .10, 0)))
        for a, b in zip(topo, topo[1:]):
            c = math.dist(a, b)
            vs, uvs, n = [], [], 6
            for i in range(n + 1):
                t = i / n
                p = a.lerp(b, t) - Vector((0, .22 * math.sin(math.pi * t), 0))
                for s in (0, 1):
                    vs.append(p + Vector((0, .07 * s, .015 * math.sin(i * 2 + s))))
                    uvs.append(((x0 + t * min(1, c / 3) * w) / LP, 1 - (y0 + h - 3 - s * (h - 6)) / LP))
            m.peca(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], PAP, uv=uvs)
        p = topo[-1]                                         # a ponta solta
        m.peca([p, p + Vector((.05, -.35, .10)), p + Vector((.11, -.34, .08)), p + Vector((.06, .02, 0))], [(0, 1, 2, 3)], PAP,
               uv=[((x0 + q) / LP, 1 - (y0 + s) / LP) for q, s in ((0, 60), (120, 60), (120, 4), (0, 4))])
    fechar("fitas", [m], oc=False)


@peca
def mochila():
    m, f = Malha("mochila", semente=45), Folhas("mochila_folhas", semente=46)
    def almofada(c, t, mat, tom, k=10):
        """caixa mole: superelipse em camadas"""
        vs, n = [], 5
        for j in range(n + 1):
            h = j / n
            w = (1 - abs(2 * h - 1) ** 3.2) ** .5 * .35 + .65 if 0 < j < n else .55
            for i in range(k):
                a = 6.283 * i / k
                e = 2 / 3.4
                vs.append(Vector(c) + Vector((math.copysign(abs(math.cos(a)) ** e, math.cos(a)) * t[0] * w / 2, t[1] * h + .012 * math.sin(i * 2.2 + j), math.copysign(abs(math.sin(a)) ** e, math.sin(a)) * t[2] * w / 2)))
        fs = [(j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k) for j in range(n) for i in range(k)]
        fs += [tuple(range(k)), tuple(reversed(range(n * k, n * k + k)))]
        m.peca(vs, fs, mat, tom=tom, liso=70)
    verde, couro = (.17, .20, .13), (.26, .17, .10)
    almofada((0, 0, 0), (.36, .46, .22), PINT, verde)
    almofada((0, .04, .13), (.27, .22, .10), PINT, tuple(c * .85 for c in verde))
    m.peca([(-.17, .44, -.09), (.17, .44, -.09), (.175, .47, .06), (-.175, .47, .06), (.15, .33, .135), (-.15, .33, .135)], [(1, 0, 3, 2), (2, 3, 5, 4)], PINT, tom=tuple(c * 1.15 for c in verde))
    for x in (-.09, .09):
        viga(m, (x, .47, .055), (x, .22, .19), .025, .006, PINT, couro, (0, 0, 1))
        m.tubo([(x, .42, -.11), (x * 1.5, .34, -.2), (x * 1.5, .12, -.2), (x, .04, -.12)], .014, PINT, 4, tampas=False, tom=couro)
    q = Quadro((.30, .012, .16), (.95, 0, -.312), (.312 * .04, 1, .95 * .04), (.312, 0, .95))
    papel(m, Quadro((.33, .02, .22), (.94, 0, .342), (.342, 0, -.94), (0, 1, 0)), "ficha", 0, 0, 0, .165, .22)
    r = f.rnd
    for i in range(9):
        a = r.uniform(0, 6.3)
        cartao(f, "folha", (math.cos(a) * .22, r.uniform(.0, .02), math.sin(a) * .2), .09, .12, (math.cos(a), math.sin(a)), 0, 1, 1.35, .7, .8, (1.0, .72, .45))
    for i in range(3):
        cartao(f, "folha", (-.1 + i * .1, .475, -.02 + .03 * i), .08, .10, (math.cos(i * 2), math.sin(i * 2)), 0, 1, 1.45, .75, .8, (1.0, .72, .45))
    fechar("mochila", [m, f], [((-.2, .2), (0, .46), (-.14, .18))], atlas=True)


# ---------------------------------------------------------------- lago

@peca
def agua():
    """no lugar: a lamina do lago (mais fina perto do deque) e o fio do riacho"""
    m = Malha("agua_lago")
    vs, fs, k = [(R.LAGO[0], R.AGUA, R.LAGO[1])], [], 56
    for raio in (.35, .7, 1.0, 1.16):
        for i in range(k):
            a = 6.283 * i / k
            vs.append((R.LAGO[0] + math.cos(a) * R.LAGO[2] * raio, R.AGUA, R.LAGO[1] + math.sin(a) * R.LAGO[3] * raio))
    fs += [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)]
    for j in range(3):
        for i in range(k):
            p, q = 1 + j * k + i, 1 + j * k + (i + 1) % k
            fs.append((p, q, q + k, p + k))
    # so onde a terra esta mais baixa: a agua nao aparece em cima do barranco
    m.peca(vs, fs, AGUA, uv=[(v[0], v[2]) for v in vs], normais_v=[(0, 1, 0)] * len(vs))
    n = Malha("agua_riacho")
    pts, l = R.RIACHO, []
    for a, b in zip(pts, pts[1:]):
        for i in range(8):
            t = i / 8
            l.append([a[q] + (b[q] - a[q]) * t for q in range(4)])
    vs, fs = [], []
    for i, p in enumerate(l):
        s = l[min(i + 1, len(l) - 1)]
        o = l[max(i - 1, 0)]
        d = Vector((s[0] - o[0], 0, s[1] - o[1])).normalized()
        u = Vector((-d.z, 0, d.x)) * p[3] * .62
        h = y(p[0], p[1]) + p[2] * .22
        vs += [Vector((p[0], h, p[1])) + u, Vector((p[0], h, p[1])) - u]
    for i in range(len(l) - 2, -1, -1):                       # a agua so desce
        for q in (0, 1):
            vs[2 * i + q].y = max(vs[2 * i + q].y, vs[2 * i + 2 + q].y)
    fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(l) - 1)]
    n.peca(vs, fs, AGUA, uv=[(v.x, v.z) for v in vs], normais_v=[(0, 1, 0)] * len(vs))
    if n.n[0][0].dot(Vector((0, 1, 0))) < 0 or (vs[2] - vs[0]).cross(vs[3] - vs[2]).y < 0:
        n.f = [f[::-1] for f in n.f]
        n.uv = [u[::-1] for u in n.uv]
        n.n = [u[::-1] for u in n.n]
    fechar("agua", [m, n], oc=False)


@peca
def deque():
    """no lugar: o deque, o banco da ponta, a corda e o entalhe"""
    m = Malha("deque", semente=51)
    x0, x1, z, w = R.DEQUE
    h = R.DEQUE_Y
    r = m.rnd
    x = x0 + .5
    while x > x1:
        if not (-56.05 < x < -55.92):                         # uma tabua que falta
            t = r.uniform(.55, .85)
            e = r.uniform(-.012, .012)
            m.caixa(GLOBAL, (x - .145, x), (h - .035, h), (z - w - .05 + e, z + w + .05 + e), CLA, .006, eixo="c", tom=t)
        x -= .162
    for s in (-1, 1):
        m.caixa(GLOBAL, (x1, x0 + .4), (h - .17, h - .036), (z + s * .75 - .05, z + s * .75 + .05), ESC, tom=.5)
        for i in range(6):
            px = x0 - .4 - i * 1.86
            alto = .85 if i % 1 == 0 else .3
            m.tubo([(px, -2.4, z + s * (w + .02)), (px + .02, h + alto, z + s * (w + .02))], .062, ESC, 7, tom=.55)
        for i in range(5):                                     # corda entre as estacas
            a, b = x0 - .4 - i * 1.86, x0 - .4 - (i + 1) * 1.86
            if s < 0 and i == 3:
                continue                                       # aqui a corda arrebentou: e onde o barco encosta
            m.tubo([(a + (b - a) * t / 4, h + .74 - .16 * math.sin(math.pi * t / 4), z + s * (w + .02)) for t in range(5)], .014, "mat_tecido", 4, tampas=False, tom=.85)
    m.tubo([(x1 + .02, h + .74, z - w), (x1 + .02, h + .60, z), (x1 + .02, h + .74, z + w)], .014, "mat_tecido", 4, tampas=False, tom=.85)
    # rampa da margem
    m.caixa(GLOBAL, (x0 + .38, x0 + .55), (h - .12, h - .005), (z - w, z + w), CLA, .01, eixo="c", tom=.6)
    # banco virado para o lago
    b = Quadro((x1 + 1.05, h, z + .42), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    for i in range(3):
        m.caixa(b, (-.55, .55), (.42, .45), (-.16 + i * .12, -.06 + i * .12), CLA, .006, tom=.62 + .06 * i)
    for a in (-.42, .42):
        m.caixa(b, (a - .03, a + .03), (0, .42), (-.14, .16), ESC, .004, eixo="b", tom=.6)
    for i, a in enumerate((-.12, .16)):                        # restos de fita adesiva
        m.caixa(b, (a - .025, a + .025), (.450, .4515), (-.13, .12), PINT, tom=(.62, .58, .46))
    papel(m, Quadro((x1 + 1.05, h + .002, z - .45), (0, 0, 1), (1, 0, 0), (0, 1, 0)), "entalhe", 0, .1, .001, .74, .37, 1.0)
    fechar("deque", [m], [((x1, x0 + .1), (h - .2, h), (z - w, z + w)), ((x1 + .85, x1 + 1.25), (h, h + .45), (z - .15, z + .98)),
                          barra((x0 + .1, h, z), (x0 + 1.1, h - .12, z), 2 * w, .2)])


@peca
def barco():
    """bote de madeira com agua de chuva dentro; origem na linha d'agua, proa em -X"""
    m = Malha("barco", semente=53)
    n, perfil, vs = 9, [(-1, .36), (-.86, .10), (-.55, -.16), (0, -.20), (.55, -.16), (.86, .10), (1, .36)], []
    for i in range(n + 1):
        t = i / n
        larg = .62 * math.sin(math.pi * (.10 + .80 * t) ** .75) ** .8 * (1 if t > .08 else .55)
        px = -1.65 + 3.2 * t
        sobe = .22 * (1 - t) ** 3 + .05 * t ** 4
        for a, b in perfil:
            vs.append(Vector((px, b + sobe * (.5 + b), a * larg)))
    k = len(perfil)
    fs = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)]
    azul = (.16, .27, .30)
    m.peca(vs, fs, PINT, (1, 0, 0), azul, 60)
    m.peca([v * .965 for v in vs], [f[::-1] for f in fs], PINT, (1, 0, 0), (.34, .30, .24), 60)
    m.peca([vs[j] for j in range(k)], [tuple(reversed(range(k)))], PINT, tom=azul)
    m.peca([vs[n * k + j] for j in range(k)], [tuple(range(k))], PINT, tom=azul)
    for s in (0, k - 1):
        m.tubo([vs[i * k + s] for i in range(n + 1)], .022, CLA, 5, tom=.6)
    for px in (-.75, .1, .95):
        l = .56 if px < 1 else .5
        m.caixa(GLOBAL, (px - .11, px + .11), (.20, .225), (-l, l), CLA, .005, eixo="c", tom=.62)
    m.tubo([(-.9, .27, -.30), (1.25, .30, -.24)], .02, CLA, 5, tom=.8)
    m.caixa(GLOBAL, (1.2, 1.62), (.285, .305), (-.31, -.17), CLA, .006, tom=.8)
    q = Malha("barco_agua")
    q.peca([(-1.3, .06, -.28), (-1.3, .06, .28), (1.4, .06, .46), (1.4, .06, -.46), (.1, .06, .52), (.1, .06, -.52)], [(0, 1, 4, 5), (5, 4, 2, 3)], AGUA, uv=[(0, 0), (0, .5), (3, 1), (3, 0), (1.5, 1), (1.5, 0)], normais_v=[(0, 1, 0)] * 6)
    fechar("barco", [m, q], oc=True, alcance=.3)


@peca
def caixa_pesca():
    m = Malha("caixa_pesca", semente=55)
    v = (.20, .27, .20)
    m.caixa(GLOBAL, (-.19, .19), (0, .15), (-.10, .10), PINT, .01, tom=v)
    q = Quadro((0, .15, -.10), (1, 0, 0), (0, math.cos(1.9), -math.sin(1.9)), (0, math.sin(1.9), math.cos(1.9)))
    m.caixa(q, (-.19, .19), (-.02, .19), (0, .025), PINT, .006, tom=tuple(c * 1.1 for c in v))
    m.placa(Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -.17, .17, -.085, .085, .151, "mat_preto")
    for i in range(3):
        m.torno((-.10 + i * .09, .155, .02 * (i - 1)), [(0, .03), (.03, .028), (.034, .012), (.03, 0)], ("mat_latao", PINT, "mat_madeira_clara")[i], 8, tom=((1, 1, 1), (.6, .12, .08), (.8, .8, .8))[i])
    m.tubo([(-.10, .19, 0), (-.05, .21, .06), (.03, .20, .12), (.06, .10, .14), (.12, .01, .20)], .0025, "mat_papel", 3, tampas=False)
    fechar("caixa_pesca", [m], [((-.2, .2), (0, .2), (-.12, .12))])


# ---------------------------------------------------------------- antena

ANT = (2.0, -46.8)
CERCA = (-1.7, 5.7, -50.3, -43.0)
PLATAFORMA = 5.2


def alambrado(m, a, b, base_a, base_b, alt=2.1, esticador=True):
    """pano de tela entre dois pontos do chao"""
    a, b = Vector((a[0], base_a, a[1])), Vector((b[0], base_b, b[1]))
    c = math.dist(a, b)
    n = (b - a).cross(Vector((0, 1, 0)))
    vs = [a, b, b + Vector((0, alt, 0)), a + Vector((0, alt, 0))]
    e = .32
    m.peca(vs, [(0, 1, 2, 3)], TELA, uv=[(0, 0), (c / e, 0), (c / e, alt / e), (0, alt / e)], normais_v=[n] * 4, tom=.75)
    if esticador:
        m.tubo([vs[3], vs[2]], .018, ZINCO, 5, tampas=False, tom=.6)
        for h in (.12, .24):
            m.tubo([vs[3] + Vector((0, h, 0)), vs[2] + Vector((0, h, 0))], .005, FERRO, 3, tampas=False)


def mourao(m, x, z, h0, alt=2.4):
    m.tubo([(x, h0 - .3, z), (x, h0 + alt, z)], .032, ZINCO, 7, tom=.62)


@peca
def antena():
    """no lugar: torre treliçada, escada com plataforma, receptor, painel de ponteiros, cerca e portao"""
    cx, cz = ANT
    h0 = 2.5
    base_, torre, det, grade_ = Malha("antena_base", semente=61), Malha("antena_torre", semente=62), Malha("antena_aparelhos", semente=63), Malha("antena_cerca", semente=64)
    for dx in (-1, 1):
        for dz in (-1, 1):
            base_.caixa(Quadro((cx + dx * .95, h0, cz + dz * .95), (1, 0, 0), (0, 1, 0), (0, 0, 1)), (-.28, .28), (-.4, .22), (-.28, .28), CON, .03, eixo="b", tom=.8)
    altura_t = 26.0
    meia = lambda h: .95 - .78 * min(1, h / 20)
    niveis = [.2] + [2.0 * k for k in range(1, 10)] + [21, 24, altura_t]
    canto = lambda i, h: Vector((cx + (-1, 1, 1, -1)[i] * meia(h), h0 + h, cz + (-1, -1, 1, 1)[i] * meia(h)))
    for i in range(4):
        torre.tubo([canto(i, h) for h in (.2, 8, 20, altura_t)], [.05, .042, .03, .025], FERRO, 5, tom=1.0)
    for k, (a, b) in enumerate(zip(niveis, niveis[1:])):
        for i in range(4):
            j = (i + 1) % 4
            if i == 2 and a < PLATAFORMA < b + 2 and a > 2:
                continue
            viga(torre, canto(i, a), canto(j, b), .035, .012, FERRO, .9, tampas=False)
            if a < 14:
                viga(torre, canto(j, a), canto(i, b), .035, .012, FERRO, .8, tampas=False)
            viga(torre, canto(i, b), canto(j, b), .04, .012, FERRO, .9, tampas=False)
    for g, h in ((.6, 17.5), (2.7, 19.2), (4.6, 21.8)):           # antenas de painel e hastes
        d = Vector((math.cos(g), 0, math.sin(g)))
        p = Vector((cx, h0 + h, cz)) + d * .55
        torre.caixa(Quadro(p, (d.z, 0, -d.x), (0, 1, 0), d), (-.13, .13), (-.75, .75), (0, .09), "mat_plastico_bege" if "mat_plastico_bege" in EB.MATERIAIS else ZINCO, .02, eixo="b", tom=.8)
    torre.tubo([(cx, h0 + altura_t - .6, cz), (cx, h0 + altura_t + 3.0, cz)], [.03, .012], FERRO, 5)
    for i in range(4):                                             # estais
        g = math.pi / 4 + i * math.pi / 2
        f = Vector((cx + math.cos(g) * 10.5, 0, cz + math.sin(g) * 10.5))
        f.y = y(f.x, f.z)
        for h in (12, 20):
            torre.tubo([canto((i + 2) % 4, h), f], .008, FERRO, 3, tampas=False, tom=.8)
    # cabos frouxos que balancam e descem ate a caixa
    for i in range(3):
        torre.tubo([(cx + .3 + i * .06, h0 + 16 - i, cz + .4), (cx + .62, h0 + 9, cz + .75 + .1 * i), (cx + .5 + .1 * i, h0 + 3, cz + 1.0), (cx - .3 + .3 * i, h0 + .1, cz + 1.15)], .02, FERRO, 4, tampas=False, tom=.5)
    # escada de marinheiro na face sul, por fora
    ez = cz + 1.14
    for x in (-.21, .21):
        torre.tubo([(cx + x, h0 + .1, ez + .05), (cx + x, h0 + PLATAFORMA + 1.1, ez + .05)], .02, ZINCO, 5, tom=.7)
    for k in range(18):
        torre.tubo([(cx - .21, h0 + .35 + k * .29, ez + .05), (cx + .21, h0 + .35 + k * .29, ez + .05)], .012, ZINCO, 4, tampas=False, tom=.8)
    # plataforma de manutencao: grade em volta do lado sul e leste
    p0 = h0 + PLATAFORMA
    q = Quadro((cx, p0, cz), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for i in range(17):
        torre.caixa(q, (-1.3, 1.3), (-.03, 0), (-1.3 + i * .16, -1.3 + i * .16 + .035), ZINCO, tom=.5)
    for a, b in (((-1.3, -1.3), (1.3, -1.3)), ((1.3, -1.3), (1.3, 1.3)), ((1.3, 1.3), (.35, 1.3)), ((-.35, 1.3), (-1.3, 1.3)), ((-1.3, 1.3), (-1.3, -1.3))):
        for h in (.55, 1.05):
            torre.tubo([(cx + a[0], p0 + h, cz + a[1]), (cx + b[0], p0 + h, cz + b[1])], .018, ZINCO, 5, tampas=False, tom=.7)
        for c in (a, b):
            torre.tubo([(cx + c[0], p0 - .05, cz + c[1]), (cx + c[0], p0 + 1.05, cz + c[1])], .02, ZINCO, 5, tom=.7)
    for i in range(5):
        torre.caixa(q, (-1.32 + i * .66 - .02, -1.32 + i * .66 + .02), (-.09, -.03), (-1.3, 1.3), FERRO, tom=.6)
    # aparelhos presos na torre, na altura do peito: receptor (oeste) e painel (leste)
    s = Quadro((cx, h0, cz + .97), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    det.caixa(s, (-1.02, -.34), (1.12, 1.52), (.0, .20), PINT, .012, tom=(.20, .23, .22))
    papel(det, s, "dial", -.68, 1.36, .202, .60, .20)
    for i in range(8):
        det.caixa(s, (-.96 + i * .07, -.92 + i * .07), (1.155, 1.225), (.199, .2025), "mat_preto")
    det.caixa(s, (.34, .98), (1.05, 1.69), (.0, .16), PINT, .012, tom=(.24, .28, .26))
    papel(det, s, "relogios", .66, 1.37, .162, .58, .58)
    papel(det, s, "pendulo", .66, .70, .06, .60, .30)
    det.caixa(s, (.34, .98), (.53, .87), (.03, .055), ZINCO, .004, tom=.5)
    for x, h in ((-.68, 1.12), (.66, 1.05)):
        det.tubo([(cx + x, h0 + h, cz + 1.05), (cx + x * .8, h0 + .5, cz + 1.1), (cx + x * .5, h0 + .05, cz + 1.2)], .018, FERRO, 4, tampas=False, tom=.5)
    # cerca
    x0, x1, z0, z1 = CERCA
    ps = [(x0, z1), (cx - .62, z1)], [(cx + .62, z1), (x1, z1)], [(x1, z1), (x1, z0)], [(x1, z0), (x0, z0)], [(x0, z0), (x0, z1)]
    for a, b in ps:
        alambrado(grade_, a, b, h0, h0)
        n = max(1, round(math.dist(a, b) / 2.4))
        for i in range(n + 1):
            mourao(grade_, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, h0)
    papel(grade_, Quadro((cx - 1.6, h0, z1 + .03), (1, 0, 0), (0, 1, 0), (0, 0, 1)), "perigo", 0, 1.5, .01, .42, .42)
    grade_.caixa(Quadro((cx + .62, h0, z1), (1, 0, 0), (0, 1, 0), (0, 0, 1)), (-.02, .06), (.92, 1.12), (-.05, .05), FERRO, .006, eixo="b")
    col = [((x0 - .05, cx - .6), (h0 - .5, h0 + 2.4), (z1 - .05, z1 + .05)), ((cx + .6, x1 + .05), (h0 - .5, h0 + 2.4), (z1 - .05, z1 + .05)),
           ((x1 - .05, x1 + .05), (h0 - .5, h0 + 2.4), (z0, z1)), ((x0 - .05, x0 + .05), (h0 - .5, h0 + 2.4), (z0, z1)), ((x0, x1), (h0 - .5, h0 + 2.4), (z0 - .05, z0 + .05)),
           ((cx - 1.05, cx + 1.05), (h0 - .4, h0 + 3.2), (cz - 1.05, cz + 1.18)),
           ((cx - 1.35, cx + 1.35), (p0 - .15, p0), (cz - 1.35, cz + 1.35)),
           ((cx - 1.40, cx + 1.40), (p0, p0 + 1.9), (cz - 1.40, cz - 1.30)), ((cx - 1.40, cx + 1.40), (p0, p0 + 1.9), (cz + 1.30, cz + 1.40)),
           ((cx - 1.40, cx - 1.30), (p0, p0 + 1.9), (cz - 1.4, cz + 1.4)), ((cx + 1.30, cx + 1.40), (p0, p0 + 1.9), (cz - 1.4, cz + 1.4)),
           ((cx - .30, cx + .30), (p0, p0 + 1.9), (cz - .30, cz + .30))]
    farol = Malha("antena_farol", (cx, h0 + 20.3, cz))
    farol.torno((cx, h0 + 20.2, cz), [(0, .34), (.10, .30), (.13, .12), (.11, 0), (0, 0)], OSSO, 8, tom=(1, .12, .06))
    fechar("antena", [base_, torre, det, grade_, farol], col, alcance=.3)


@peca
def portao_tela():
    """folha de tela de 1,2 m; origem na dobradica, no chao"""
    m = Malha("folha", semente=65)
    for a, b in (((0, .06), (1.2, .06)), ((1.2, .06), (1.2, 2.05)), ((1.2, 2.05), (0, 2.05)), ((0, 2.05), (0, .06)), ((0, 1.05), (1.2, 1.05))):
        m.tubo([(a[0], a[1], 0), (b[0], b[1], 0)], .022, ZINCO, 6, tom=.66)
    alambrado(m, (.0, 0), (1.2, 0), .06, .06, 1.99, False)
    m.caixa(GLOBAL, (1.02, 1.17), (.98, 1.12), (-.035, .035), FERRO, .006, tom=.9)
    m.tubo([(1.0, 1.05, .05), (1.26, 1.05, .05)], .012, "mat_latao", 5, tom=.7)
    fechar("portao_tela", [m])


@peca
def caixa_forca():
    """poste curto com a caixa de forca da antena; frente em +Z"""
    m, t = Malha("caixa", semente=66), Malha("tampa", (-.24, 1.2, .16), semente=67)
    c = (.30, .34, .31)
    m.tubo([(0, -.3, 0), (0, 1.75, 0)], .05, ZINCO, 7, tom=.6)
    m.caixa(GLOBAL, (-.25, .25), (.88, 1.52), (.05, .14), PINT, .008, tom=c)
    m.placa(GLOBAL, -.22, .22, .91, 1.49, .1405, "mat_preto")
    for i in range(3):
        m.caixa(GLOBAL, (-.16 + i * .12, -.10 + i * .12), (1.22, 1.38), (.14, .165), PINT, .004, tom=(.10, .10, .10))
        m.caixa(GLOBAL, (-.145 + i * .12, -.115 + i * .12), (1.30, 1.35), (.165, .185), PINT, .003, tom=((.62, .13, .08), (.70, .66, .55), (.70, .66, .55))[i])
    m.tubo([(-.1, 1.22, .15), (-.12, 1.08, .165), (.02, .98, .16), (.12, 1.06, .165), (.14, 1.22, .15)], .008, PINT, 4, tampas=False, tom=(.5, .1, .06))
    t.caixa(GLOBAL, (-.25, .25), (.88, 1.52), (.145, .165), PINT, .006, tom=c)
    papel(t, GLOBAL, "perigo", 0, 1.24, .167, .26, .26)
    fechar("caixa_forca", [m, t], [((-.26, .26), (0, 1.6), (-.06, .18))])


# ---------------------------------------------------------------- atalhos

@peca
def prancha():
    """prancha de obra com sarrafos, que vira rampa; origem na ponta de cima, desce para +Z (4,1 m)"""
    m = Malha("prancha", semente=71)
    for s in (-1, 1):
        m.caixa(GLOBAL, (s * .22 - .2, s * .22 + .2), (-.045, 0), (0, 4.1), CLA, .006, eixo="c", tom=.62 + .06 * s)
    for i in range(12):
        m.caixa(GLOBAL, (-.38, .38), (0, .022), (.25 + i * .32, .29 + i * .32), CLA, .004, tom=.52)
    fechar("prancha", [m], [((-.42, .42), (-.05, .008), (0, 4.1))])


@peca
def fundos_casa():
    """no lugar: a casa por fora vista da mata (parede norte, ala de servico e casa de maquinas), com duas janelas acesas"""
    m, a = Malha("fundos", semente=73), Malha("fundos_acesas", semente=74)
    creme = "mat_cor_creme"
    def pano(q, l, b0, b1, janelas=()):
        m.placa(q, 0, l, b0, b1, 0, creme, passo=2.4, tom=.72, furos=[(j[0], j[0] + j[2], j[1], j[1] + j[3]) for j in janelas])
        m.caixa(q, (0, l), (b0, b0 + .5), (0, .05), PEDRA, .01, tom=.6)
        for j in janelas:
            w = (j[0], j[0] + j[2], j[1], j[1] + j[3])
            m.moldura(q, w[0] - .08, w[1] + .08, w[2] - .08, w[3] + .08, [(0, 0), (0, .05), (.08, .05), (.08, -.06)], ESC, tom=.8)
            (a if j[4] else m).placa(q, w[0], w[1], w[2], w[3], -.05, "mat_janela_acesa" if j[4] else "mat_preto")
            for k in (1, 2):
                x = w[0] + (w[1] - w[0]) * k / 3
                m.caixa(q, (x - .015, x + .015), (w[2], w[3]), (-.05, .02), ESC, eixo="b", tom=.7)
    norte = Quadro((3.95, 0, -10.14), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    pano(norte, 16.5, -.6, 3.2, [(1.6, 1.0, 1.2, 1.1, False), (4.4, 1.0, 1.2, 1.1, False), (10.4, 1.0, 1.4, 1.1, True), (13.4, 1.0, 1.2, 1.1, False)])
    # ala de servico e deposito (x 4 a 13,45, z -14,2 a -10) e casa de maquinas (x 7,2 a 13,45, z -19,95 a -14,2)
    leste = Quadro((13.5, 0, -4.0), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    pano(leste, 15.98, -.6, 3.0, [(3.2, 1.5, .9, .6, False), (12.6, 1.7, 1.0, .55, True)])
    pano(Quadro((13.5, 0, -19.98), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), 6.4, -.6, 3.7, [(2.2, 1.7, 1.0, .55, False)])
    pano(Quadro((7.1, 0, -19.98), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), 5.7, -.6, 3.7)
    pano(Quadro((7.1, 0, -14.28), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), 3.15, -.6, 3.2)
    pano(Quadro((3.95, 0, -14.28), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), 4.15, -.6, 3.2)
    def agua_(p):
        m.peca(p, [(0, 1, 2, 3)], ZINCO, (0, 0, 1), .62)
        m.peca([Vector(v) - Vector((0, .06, 0)) for v in p], [(3, 2, 1, 0)], ZINCO, (0, 0, 1), .3)
    agua_([(3.6, 3.05, -14.6), (14.0, 2.75, -14.6), (14.0, 3.05, -3.9), (3.6, 3.35, -3.9)][::-1])
    agua_([(6.75, 3.55, -20.4), (14.0, 3.55, -20.4), (14.0, 4.15, -14.1), (6.75, 4.15, -14.1)][::-1])
    m.placa(Quadro((13.5, 0, -14.1), (0, 0, -1), (0, 1, 0), (1, 0, 0)), 0, 5.88, 2.9, 4.05, .0, creme, tom=.6)
    m.tubo([(12.0, 3.4, -18.6), (12.0, 5.1, -18.6)], .09, FERRO, 8, tom=.6)
    fechar("fundos_casa", [m, a], [((13.42, 13.55), (-1, 4), (-20, -3.9)), ((7.0, 13.5), (-1, 4), (-20.05, -19.92)), ((7.0, 7.15), (-1, 4), (-20, -14.2)), ((3.9, 7.2), (-1, 4), (-14.35, -14.22)),
                                   ((3.85, 4.0), (-1, 4), (-14.3, -10)), ((-12.6, 4), (-1, 4), (-10.2, -10.08))], oc=False)


if __name__ == "__main__":
    sys.modules["tri_pecas"] = sys.modules["__main__"]
    import tri_obra  # noqa: F401  registra a obra
    for n in sys.argv[1:] or list(FEITOS):
        limpar()
        FEITOS[n]()
