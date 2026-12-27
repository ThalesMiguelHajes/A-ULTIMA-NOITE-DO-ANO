"""Pecas soltas do exterior, origem na base: cadeira de balanco, banquinho, vaso de hortensias, luminaria de jardim,
modulo de cerca, caixa de tacas e pinha."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import *  # noqa: E402,F403

ESC, CLA, FERRO = "mat_madeira_escura", "mat_madeira_clara", "mat_metal_escuro"


def viga(m, a, b, l, e, mat, tom=1.0, cima=(0, 1, 0), tampas=True):
    """Barra de secao l x e entre dois pontos."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector(cima)).normalized() * l / 2
    w = u.cross(d).normalized() * e / 2
    vs = [p + s * u + t * w for p in (a, b) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if tampas:
        fs += [(3, 2, 1, 0), (4, 5, 6, 7)]
    n = (vs[1] - vs[0]).cross(vs[4] - vs[0])
    if n.dot((vs[0] + vs[5]) / 2 - (a + b) / 2) < 0:
        fs = [f[::-1] for f in fs]
    m.peca(vs, fs, mat, d, tom, 30)


def salvar(nome, malhas, colis=(), oc=True, pai=False):
    if oc:
        oclusao(malhas, alcance=0.35, forca=0.6, raios=28, chao=0.0)
    for m in malhas:
        m.objeto()
    for c in colis:
        colisao(*c)
    exportar(nome + ".glb")
    resumo(nome + ".glb", malhas)


def cadeira_balanco():
    """Objeto `cadeira`: balanca girando em X, com origem no ponto de apoio dos arcos no chao."""
    m = Malha("cadeira", semente=101)
    for s in (-1, 1):
        x = s * 0.27
        # arco de apoio: raio 1,05
        R = 1.05
        pts = [(x, R - R * math.cos(a) + 0.016, R * math.sin(a)) for a in [(-0.47 + 0.86 * i / 8) for i in range(9)]]
        for a, b in zip(pts, pts[1:]):
            viga(m, a, b, 0.032, 0.034, ESC, 0.85, tampas=False)
        for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            viga(m, Vector(a) + (Vector(a) - Vector(b)) * 0.05, a, 0.032, 0.034, ESC, 0.85)
        # pernas, bracos e montantes do encosto
        viga(m, (x, 0.05, 0.24), (x, 0.64, 0.25), 0.04, 0.04, ESC, 0.95, (0, 0, 1))
        viga(m, (x, 0.05, -0.22), (x, 0.42, -0.21), 0.04, 0.04, ESC, 0.92, (0, 0, 1))
        viga(m, (x, 0.40, -0.21), (x * 0.96, 1.13, -0.43), 0.042, 0.036, ESC, 0.95, (0, 0, 1))
        viga(m, (x * 1.06, 0.655, 0.31), (x * 1.02, 0.665, -0.30), 0.075, 0.024, CLA, 0.95)
    for z, y in ((0.24, 0.20), (-0.215, 0.20), (0.24, 0.38), (-0.21, 0.38)):
        viga(m, (-0.27, y, z), (0.27, y, z), 0.028, 0.04, ESC, 0.85, tampas=False)
    # assento em ripas, com leve concavidade
    for i in range(6):
        z = 0.255 - i * 0.092
        y = 0.415 - 0.05 * (0.255 - z) - 0.018 * math.sin(math.pi * i / 5)
        viga(m, (-0.29, y, z), (0.29, y, z), 0.078, 0.02, CLA, m.tom(0.2))
    # encosto: ripas verticais curvas e duas travessas
    p = lambda t: (0.45 + 0.66 * t, -0.225 - 0.198 * t)
    for t in (0.1, 1.0):
        y, z = p(t)
        viga(m, (-0.265, y, z), (0.265, y, z), 0.03, 0.075 if t < 1 else 0.11, ESC, 0.95)
    for i in range(6):
        x = -0.19 + i * 0.076
        (y0, z0), (y1, z1), (y2, z2) = p(0.1), p(0.5), p(1)
        viga(m, (x, y0, z0), (x, y1, z1 - 0.025), 0.046, 0.013, CLA, m.tom(0.2), (0, 0, 1), False)
        viga(m, (x, y1, z1 - 0.025), (x, y2, z2), 0.046, 0.013, CLA, m.tom(0.2), (0, 0, 1), False)
    salvar("cadeira_balanco", [m], [("col_cadeira", (-0.32, 0.32), (0, 0.9), (-0.45, 0.4))])


def banquinho():
    m = Malha("banquinho", semente=103)
    m.torno((0, 0.42, 0), [(0, 0.032), (0.145, 0.032), (0.16, 0.02), (0.16, 0.006), (0.145, -0.004), (0, -0.004)], CLA, 14, tom=0.95, liso=40)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        m.tubo([(c * 0.09, 0.42, s * 0.09), (c * 0.135, 0.17, s * 0.135), (c * 0.165, 0.0, s * 0.165)], [0.017, 0.021, 0.015], ESC, 6, tom=m.tom(0.1))
    for k, y in enumerate((0.15, 0.20, 0.15, 0.20)):
        a, b = math.pi / 4 + k * math.pi / 2, math.pi / 4 + (k + 1) * math.pi / 2
        r = 0.137
        m.tubo([(math.cos(a) * r, y, math.sin(a) * r), (math.cos(b) * r, y, math.sin(b) * r)], 0.01, ESC, 5, tampas=False, tom=0.9)
    salvar("banquinho", [m], [("col_banquinho", (-0.16, 0.16), (0, 0.45), (-0.16, 0.16))])


def vaso_hortensia():
    m = Malha("vaso_hortensia", semente=105)
    r = m.rnd
    m.torno((0, 0, 0), [(0.0, 0.27), (0.165, 0.27), (0.175, 0.31), (0.205, 0.315), (0.205, 0.27), (0.18, 0.262), (0.13, 0.02), (0.135, 0.0)], "mat_ceramica", 12, liso=40)
    flores = [(0, 0.80, 0, .125), (.21, .68, .06, .115), (-.18, .71, .12, .12), (.05, .66, .23, .115), (-.12, .68, -.19, .115), (.15, .72, -.16, .11), (-.29, .56, -.03, .1), (.27, .54, .2, .095), (-.07, .52, .32, .09)]
    # folhas largas, dobradas na nervura
    for i in range(30):
        a = i * 2.4 + r.uniform(-.3, .3)
        ni = i / 30
        y = 0.34 + 0.36 * ni
        r0, l = 0.05 + 0.06 * (1 - ni), r.uniform(0.19, 0.27) * (1.05 - 0.35 * ni)
        d, w = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        b = d * r0 + Vector((0, y, 0))
        cai = 0.10 + 0.10 * (1 - ni)
        vs = [b, b + d * l * .5 + w * l * .3 + Vector((0, .05, 0)), b + d * l * .5 + Vector((0, .02, 0)), b + d * l * .5 - w * l * .3 + Vector((0, .05, 0)), b + d * l + Vector((0, -cai, 0))]
        m.peca(vs, [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], "mat_planta", tom=r.uniform(0.6, 1.0), liso=80)
    # inflorescencias: bolas facetadas, com variacao de tom
    ts = [r.uniform(.78, 1.0) for _ in range(99)]
    cor = {}
    for i, (x, y, z, q) in enumerate(flores):
        m.tubo([(x * .3, 0.3, z * .3), (x, y - q * .6, z)], 0.008, "mat_planta", 3, tampas=False, tom=0.7)
        k = 8
        an = [(0.0, .92), (.62, .72), (.98, .15), (.85, -.4), (.35, -.72)]
        c = Vector((x, y, z))
        vs = [c + Vector((0, .92 * q, 0))]
        for rr, h in an[1:]:
            for j in range(k):
                a = 6.283 * (j + (0.5 if h in (.72, -.4) else 0)) / k
                e = r.uniform(.88, 1.12)
                vs.append(c + Vector((math.cos(a) * rr * e, h * e, math.sin(a) * rr * e)) * q)
        fs = [(0, 1 + (j + 1) % k, 1 + j) for j in range(k)]
        for t in range(3):
            for j in range(k):
                a, b = 1 + t * k + j, 1 + t * k + (j + 1) % k
                fs += [(a, b, b + k), (a, b + k, a + k)]
        for f in fs:
            m.peca([vs[v] for v in f], [(0, 1, 2)], "mat_cor_hortensia", tom=r.uniform(.72, 1), liso=80, normais_v=[(vs[v] - c) for v in f])
        cor[i] = (Vector((x, y, z)), q, i)
    def tinta(p, mat):
        if mat != "mat_cor_hortensia":
            return (1, 1, 1)
        i = min(cor.values(), key=lambda c: (p - c[0]).length / c[1])[2]
        return ((.82, .92, 1), (1, .82, .95), (.70, .86, 1))[i % 3]
    m.tinta = tinta
    salvar("vaso_hortensia", [m], [("col_vaso", (-0.2, 0.2), (0, 0.6), (-0.2, 0.2))])


def luminaria_jardim():
    m = Malha("luminaria_jardim", semente=107)
    v = Malha("luz")
    m.torno((0, 0, 0), [(0.03, 0.10), (0.05, 0.08), (0.11, 0.03), (0.12, -0.05)], FERRO, 8)
    m.torno((0, 0, 0), [(0.026, 0.62), (0.026, 0.40), (0.042, 0.385), (0.042, 0.355), (0.028, 0.34), (0.03, 0.09)], FERRO, 8)
    m.torno((0, 0, 0), [(0.0, 0.655), (0.075, 0.655), (0.085, 0.64), (0.026, 0.60)], FERRO, 6, liso=30)
    v.torno((0, 0, 0), [(0.082, 0.83), (0.064, 0.655)], "mat_lampada", 6, liso=20)
    for k in range(6):
        a = k * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        m.tubo([(c * .068, .65, s * .068), (c * .087, .835, s * .087)], 0.007, FERRO, 3, tampas=False)
    m.torno((0, 0, 0), [(0, 0.985), (0.014, 0.965), (0.008, 0.945), (0.03, 0.92), (0.125, 0.845), (0.125, 0.828), (0, 0.835)], FERRO, 6, liso=30)
    salvar("luminaria_jardim", [m, v], [("col_luminaria", (-0.07, 0.07), (0, 0.98), (-0.07, 0.07))], oc=False)


def cerca_modulo():
    """3 m: vai de X = -1,5 a 1,5. Mourao em -1,5 e no meio; o modulo seguinte fecha a ponta."""
    m = Malha("cerca_modulo", semente=109)
    r = m.rnd
    for x, h in ((-1.44, 1.22), (0.0, 1.16)):
        rr = 0.075
        inc = r.uniform(-.02, .02)
        m.tubo([(x, -0.35, 0), (x + inc, h * .5, 0), (x + inc * 2, h, 0.01)], [rr * 1.1, rr, rr * .92], ESC, 6, tom=m.tom(0.15), liso=40)
    for k, y in enumerate((0.32, 0.66, 1.0)):   # lascas de araucaria, tortas
        for a, b in ((-1.5, 0.05), (-0.05, 1.5)):
            pts = [(a, y, 0.075), ((a + b) / 2, y + r.uniform(-.035, .035), 0.08 + r.uniform(-.012, .012)), (b, y, 0.075)]
            vs = []
            for i, (x, yy, z) in enumerate(pts):
                h, e = 0.055 + r.uniform(-.008, .008), 0.022
                vs += [(x, yy - h, z - e), (x, yy - h * .8, z + e), (x, yy + h, z + e * .6), (x, yy + h * .9, z - e)]
            fs = [(s * 4 + i, s * 4 + (i + 1) % 4, s * 4 + 4 + (i + 1) % 4, s * 4 + 4 + i)[::-1] for s in range(2) for i in range(4)] + [(3, 2, 1, 0)[::-1], (8, 9, 10, 11)[::-1]]
            n = (Vector(vs[1]) - Vector(vs[0])).cross(Vector(vs[4]) - Vector(vs[0]))
            m.peca(vs, fs, CLA, (1, 0, 0), m.tom(0.35) * 0.82, 40)
    salvar("cerca_modulo", [m], [("col_cerca", (-1.5, 1.5), (-0.3, 1.3), (-0.09, 0.11))])


def taca_perfil():
    return [(0.034, 0.175), (0.040, 0.135), (0.032, 0.095), (0.008, 0.078), (0.0045, 0.06), (0.0045, 0.012), (0.034, 0.003), (0.034, 0.0)]


def caixa_tacas():
    """Caixa de papelao aberta, divisorias, e a `taca` solta (origem no pe)."""
    c = Malha("caixa", semente=111)
    P = "mat_cor_papelao"
    lx, lz, h, e = 0.21, 0.15, 0.24, 0.005
    q4 = [(Quadro((0, 0, lz), (1, 0, 0), (0, 1, 0), (0, 0, 1)), lx), (Quadro((lx, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), lz),
          (Quadro((0, 0, -lz), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), lx), (Quadro((-lx, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), lz)]
    for i, (q, l) in enumerate(q4):
        c.placa(q, -l, l, 0, h, 0, P, passo=0.25, tom=0.95)
        qi = Quadro(q.p(0, 0, -e), -q.a, q.b, -q.c)
        c.placa(qi, -l + e, l - e, 0.004, h, 0, P, tom=0.7)
        # abas abertas, com caimentos diferentes
        ang = (0.35, -0.5, 0.1, -0.15)[i]
        a = 0.145
        d = q.c * math.cos(ang) + Vector((0, 1, 0)) * math.sin(ang)
        vs = [q.p(-l, h, 0), q.p(l, h, 0), q.p(l * .97, h, 0) + d * a, q.p(-l * .97, h, 0) + d * a]
        n = d.cross(q.a) * e
        c.peca(vs, [(0, 1, 2, 3)], P, q.a, 0.98)
        c.peca([v + (vs[1] - vs[0]).cross(vs[3] - vs[0]).normalized() * -e * .6 for v in vs], [(3, 2, 1, 0)], P, q.a, 0.8)
    baixo = Quadro((0, 0.006, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    c.placa(baixo, -lx, lx, -lz, lz, 0, P, tom=0.6)
    for x in (-lx / 3, lx / 3):
        for s in (1, -1):
            c.placa(Quadro((x, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0)), -lz + e, lz - e, 0.01, 0.17, 0.001, P, tom=0.75)
    for s in (1, -1):
        c.placa(Quadro((0, 0, 0), (s, 0, 0), (0, 1, 0), (0, 0, s)), -lx + e, lx - e, 0.01, 0.17, 0.001, P, tom=0.75)
    # fita adesiva
    c.placa(Quadro((0, 0, lz), (1, 0, 0), (0, 1, 0), (0, 0, 1)), -0.028, 0.028, 0.0, h - 0.002, 0.0012, "mat_papel", tom=0.8)
    vid = Malha("tacas_dentro")
    for i, x in enumerate((-lx * 2 / 3, 0, lx * 2 / 3)):
        for z in (-lz / 2, lz / 2):
            if (i, z > 0) == (1, True):
                continue
            vid.torno((x, 0.012, z), [p for p in taca_perfil() if p[1] > 0.09], "mat_vidro", 8)
    o = (0, 0.012, lz / 2)
    t = Malha("taca", o)
    p = taca_perfil()
    t.torno(o, p, "mat_vidro", 12)
    t.torno(o, [(0.0, 0.088), (0.030, 0.099), (0.038, 0.135), (0.0325, 0.175)], "mat_vidro", 12)
    oclusao([c], alcance=0.2, forca=0.6, chao=0.0)
    for m in (c, vid, t):
        m.objeto()
    colisao("col_caixa", (-lx, lx), (0, h), (-lz, lz))
    exportar("caixa_tacas.glb")
    resumo("caixa_tacas.glb", [c, vid, t])


def pinha():
    """Pinha de araucaria: bola de 17 cm, escamas em espiral com pontas viradas para cima."""
    m = Malha("pinha", semente=113)
    R, cy = 0.074, 0.076
    m.torno((0, cy, 0), [(0, R * .9), (R * .62, R * .68), (R * .93, 0), (R * .62, -R * .68), (0, -R * .9)], "mat_cor_pinha", 10, tom=0.45, liso=80)
    n = 96
    for i in range(n):
        h = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        d = Vector((math.sqrt(1 - h * h) * math.cos(a), h * .94, math.sqrt(1 - h * h) * math.sin(a)))
        u = Vector((0, 1, 0)).cross(d)
        u = u.normalized() if u.length > .1 else Vector((1, 0, 0))
        w = d.cross(u)
        c = Vector((0, cy, 0)) + d * R * .9
        l = 0.0125
        vs = [c + u * l, c + w * l * .8, c - u * l, c - w * l * .9, c + d * 0.012 + w * 0.006]
        m.peca(vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "mat_cor_pinha", tom=m.tom(0.35), liso=20)
    m.tubo([(0, cy + R * .85, 0), (0.006, cy + R + 0.03, 0.004)], 0.008, ESC, 5)
    salvar("pinha", [m])


if __name__ == "__main__":
    so = sys.argv[1:]
    for f in (cadeira_balanco, banquinho, vaso_hortensia, luminaria_jardim, cerca_modulo, caixa_tacas, pinha):
        if so and f.__name__ not in so:
            continue
        limpar()
        f()
