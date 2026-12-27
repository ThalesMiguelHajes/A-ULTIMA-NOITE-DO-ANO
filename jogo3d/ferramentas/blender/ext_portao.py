"""portao.glb: pilares de pedra, portico de madeira com a araucaria entalhada, duas lanternas, folhas de ferro e corrente."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import *  # noqa: E402,F403
from ext_relevo import altura  # noqa: E402

ESC, CLA, PEDRA, FERRO = "mat_madeira_escura", "mat_madeira_clara", "mat_cor_pedra", "mat_metal_escuro"
Z = 34.0
Y0 = round(altura(0, Z), 3)          # cota do chao no portao
XP, L = 2.435, 0.36                   # eixo e meia largura do pilar: vao livre de -2 a 2 ja contando a pedra do topo
YV = Y0 + 3.75                       # face de baixo da viga
XL = 3.02                            # lanternas penduradas nas pontas da viga


def pilares():
    m = Malha("portao_pilares", semente=71)
    for s in (-1, 1):
        x = s * XP
        y = Y0 - 0.25
        for i, h in enumerate((0.5, 0.36, 0.34, 0.38, 0.32)):
            e = L + (0.03 if i == 0 else m.rnd.uniform(-0.012, 0.0))
            for k in range(4):
                q = [Quadro((x, 0, Z), (1, 0, 0), (0, 1, 0), (0, 0, 1)), Quadro((x, 0, Z), (0, 0, -1), (0, 1, 0), (1, 0, 0)),
                     Quadro((x, 0, Z), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), Quadro((x, 0, Z), (0, 0, 1), (0, 1, 0), (-1, 0, 0))][k]
                c = m.rnd.uniform(-0.2, 0.2) * e
                for a0, a1 in ((-e, c), (c, e)):
                    m.placa(q, a0, a1, y, y + h, e, PEDRA, tom=m.tom(0.42))
            y += h
        m.caixa(GLOBAL, (x - L - 0.07, x + L + 0.07), (y, y + 0.11), (Z - L - 0.07, Z + L + 0.07), PEDRA, 0.025, tom=0.95)
        y += 0.11
        # esteio, com mao-francesa curva para dentro
        m.caixa(GLOBAL, (x - 0.12, x + 0.12), (y - 0.02, YV + 0.02), (Z - 0.12, Z + 0.12), ESC, 0.02, eixo="b", topo=False, tampas="", tom=m.tom(0.1))
        for d in (-s, s):
            r = 0.75 if d == -s else 0.4
            pts = [(x + d * (0.1 + (r - 0.1) * math.sin(t)), YV - r + r * (1 - math.cos(t)) + 0.02, Z) for t in (0, 0.5, 1.0, math.pi / 2)]
            m.tubo(pts, 0.062, ESC, 4, tampas=False, liso=30, tom=0.9)
    # viga dupla
    m.caixa(GLOBAL, (-3.35, 3.35), (YV, YV + 0.24), (Z - 0.13, Z + 0.13), ESC, 0.025, segs=4, tom=0.95)
    m.caixa(GLOBAL, (-2.9, 2.9), (YV + 0.24, YV + 0.36), (Z - 0.09, Z + 0.09), ESC, 0.015, segs=2, tom=0.85)
    # telhadinho de tabuinhas
    yc, ya, meia = YV + 0.72, YV + 0.3, 0.52
    for s in (-1, 1):
        for i in range(3):
            d1, d0 = meia * (3 - i) / 3, meia * (2 - i) / 3
            y1, y0 = yc - (yc - ya) * d1 / meia, yc - (yc - ya) * d0 / meia
            n = 9
            for k in range(n):
                a, b = -3.55 + 7.1 * k / n, -3.55 + 7.1 * (k + 1) / n
                v = [(a, y1 + 0.03, Z + s * d1), (b, y1 + 0.03, Z + s * d1), (b, y0, Z + s * d0), (a, y0, Z + s * d0)]
                m.peca(v, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], "mat_cor_telha", (0, 1, -s), m.tom(0.35))
            v = [(-3.55, y1 - 0.01, Z + s * d1), (3.55, y1 - 0.01, Z + s * d1), (3.55, y1 + 0.03, Z + s * d1), (-3.55, y1 + 0.03, Z + s * d1)]
            m.peca(v, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], "mat_cor_telha", (0, 1, 0), 0.4)
    m.peca([(-3.55, ya - 0.01, Z - meia), (3.55, ya - 0.01, Z - meia), (3.55, ya - 0.01, Z + meia), (-3.55, ya - 0.01, Z + meia)], [(0, 1, 2, 3)], ESC, (1, 0, 0), 0.5)
    for s in (-1, 1):
        x = 3.55 * s
        v = [(x, ya - 0.01, Z - meia), (x, ya - 0.01, Z + meia), (x, yc + 0.02, Z)]
        m.peca(v, [(0, 2, 1) if s > 0 else (0, 1, 2)], ESC, tom=0.8)
    # ganchos das lanternas
    for s in (-1, 1):
        m.tubo([(s * XL, YV + 0.01, Z), (s * XL, YV - 0.1, Z)], 0.012, FERRO, 4)
    return m


def placa():
    """Tabua pendurada com a araucaria em relevo, dos dois lados. Sem texto."""
    m = Malha("portao_placa", (0, YV, Z), semente=73)
    w, h, yc = 0.62, 0.44, YV - 0.62
    cont = [(-w, -h * .72), (-w * .82, -h), (w * .82, -h), (w, -h * .72), (w, h * .55), (w * .72, h * .86), (w * .3, h), (-w * .3, h), (-w * .72, h * .86), (-w, h * .55)]
    m.ext(Quadro((0, yc, Z), (1, 0, 0), (0, 1, 0), (0, 0, 1)), "c", cont, -0.035, 0.035, CLA, tampas="-+", tom=0.86, liso=30, veio=(1, 0, 0))
    for x in (-0.42, 0.42):
        for i in range(4):
            y = YV - 0.02 - i * 0.055
            dx, dz = ((0.012, 0.0) if i % 2 else (0.0, 0.012))
            m.tubo([(x - dx, y, Z - dz), (x + dx, y, Z + dz), (x + dx, y - 0.06, Z + dz), (x - dx, y - 0.06, Z - dz)], 0.004, FERRO, 3, fechado=True)
    for s in (1, -1):
        q = Quadro((0, yc, Z), (s, 0, 0), (0, 1, 0), (0, 0, s))
        # moldura em relevo
        fora, dent = [(a * 0.95, b * 0.94) for a, b in cont], [(a * 0.87, b * 0.84) for a, b in cont]
        n = len(cont)
        vs = [q.p(*p, 0.036) for p in fora] + [q.p(a * .985, b * .985, 0.05) for a, b in fora] + [q.p(*p, 0.05) for p in dent] + [q.p(a * .98, b * .98, 0.036) for a, b in dent]
        fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)]
        m.peca(vs, fs, ESC, (1, 0, 0), 0.9, 25)
        def relevo(p, mat, tom, c=0.058):
            k = len(p)
            ce = (sum(a for a, _ in p) / k, sum(b for _, b in p) / k)
            vs = [q.p(a, b, 0.034) for a, b in p] + [q.p(ce[0] + (a - ce[0]) * .9, ce[1] + (b - ce[1]) * .9, c) for a, b in p]
            m.peca(vs, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k, 2 * k))], mat, (0, 1, 0), tom, 25)
        relevo([(-0.035, -0.30), (0.035, -0.30), (0.02, 0.24), (-0.02, 0.24)], ESC, 0.75, 0.066)
        # copa em taca: bracos que sobem, com tufos na ponta
        for y, larg, sobe in ((0.02, 0.30, 0.13), (0.10, 0.36, 0.12), (0.17, 0.27, 0.10)):
            for d in (-1, 1):
                p = [(d * 0.015, y - 0.014), (d * larg * .6, y + sobe * .35 - 0.016), (d * larg, y + sobe * .8), (d * larg * .55, y + sobe * .35 + 0.02), (d * 0.015, y + 0.022)]
                relevo(p if d > 0 else p[::-1], ESC, 0.75, 0.055)
        for x, y, r in ((0, 0.285, .06), (.15, .275, .055), (-.15, .275, .055), (.27, .25, .055), (-.27, .25, .055), (.37, .21, .055), (-.37, .21, .055), (.31, .14, .045), (-.31, .14, .045)):
            relevo([(x + r * 1.25 * math.cos(t), y + r * 0.62 * math.sin(t)) for t in (0.3, 1.57, 2.84, 3.9, 5.5)], ESC, 0.62, 0.062)
        relevo([(-0.42, -0.30), (0.42, -0.30), (0.3, -0.27), (0.1, -0.255), (-0.12, -0.262), (-0.3, -0.28)], ESC, 0.7, 0.05)
    return m


def lanterna(nome, x):
    """Origem no gancho: balanca girando em X ou Z."""
    o = (x, YV - 0.1, Z)
    m = Malha(nome, o)
    y = o[1]
    m.torno((x, y - 0.03, Z), [(0.012, 0.035), (0.03, 0.02), (0.012, 0.0)], FERRO, 6)
    f = math.pi / 4
    m.torno((x, y, Z), [(0.02, -0.03), (0.035, -0.09), (0.16, -0.2), (0.175, -0.2), (0.175, -0.225), (0.0, -0.225)], FERRO, 4, fase=f, liso=20)
    # vidro aceso, mais estreito embaixo, e a armacao
    m.torno((x, y, Z), [(0.142, -0.225), (0.105, -0.53)], "mat_lampada", 4, fase=f, liso=20)
    for k in range(4):
        a = f + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        m.tubo([(x + c * 0.15, y - 0.215, Z + s * 0.15), (x + c * 0.112, y - 0.54, Z + s * 0.112)], 0.013, FERRO, 3, tampas=False)
        b = a + math.pi / 4
        c, s = math.cos(b), math.sin(b)
        m.tubo([(x + c * 0.104, y - 0.225, Z + s * 0.104), (x + c * 0.078, y - 0.535, Z + s * 0.078)], 0.006, FERRO, 3, tampas=False)
    m.torno((x, y, Z), [(0.135, -0.53), (0.135, -0.56), (0.05, -0.59), (0.02, -0.64), (0, -0.65)], FERRO, 4, fase=f, liso=20)
    return m


def folha(nome, s):
    """Folha de ferro aberta para dentro do patio. Origem na dobradica."""
    o = (s * (XP - L + 0.02), Y0, Z - L + 0.02)
    m = Malha(nome, o)
    ang = math.radians(96 if s > 0 else 101)
    # fechada, a folha iria de o para o centro (X = 0); aberta, aponta para o norte
    d = Vector((-s * math.cos(ang), 0, -math.sin(ang)))
    c = d.cross(Vector((0, 1, 0)))
    q = Quadro((o[0], Y0, o[2]), d, (0, 1, 0), c)
    alt = lambda a: 1.62 + 0.33 * (1 - math.cos(math.pi * a / 1.9)) / 2
    r = 0.022
    for a in (0.04, 1.9):
        m.ext(q, "b", ret(-r, r, a - r, a + r), 0.07, alt(a) + 0.02, FERRO, tampas="+")
    for y in (0.12, 0.62):
        m.ext(q, "a", ret(y - 0.02, y + 0.02, -0.012, 0.012), 0.04, 1.9, FERRO, tampas="")
    p = [(0.04 + 1.86 * i / 6) for i in range(7)]
    for lado in (1, -1):
        vs = [q.p(a, alt(a) - 0.05 + dy, lado * 0.012) for a in p for dy in (0, 0.045)]
        m.peca(vs, [((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) if lado > 0 else (2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i)) for i in range(6)], FERRO, d)
    for i in range(1, 11):
        a = 0.04 + 1.86 * i / 11
        t = alt(a) + (0.1 if i % 2 else 0.04)
        m.tubo([q.p(a, 0.12, 0), q.p(a, t - 0.07, 0), q.p(a, t, 0)], [0.011, 0.011, 0.001], FERRO, 3, tampas=False)
    # travessa em diagonal e dobradicas
    m.tubo([q.p(0.06, 0.62, 0), q.p(1.88, 0.14, 0)], 0.012, FERRO, 3, tampas=False)
    for y in (0.3, 1.4):
        m.torno(q.p(0.0, y, 0), [(0, 0.06), (0.03, 0.06), (0.03, -0.06), (0, -0.06)], FERRO, 6)
    return m


def corrente():
    """Enrolada no pilar da direita de quem chega, prendendo a folha aberta."""
    m = Malha("portao_corrente", semente=77)
    x, e = XP, L + 0.035
    volta = [(-e, e), (e, e), (e, -e), (-e, -e)]
    pts = []
    for v in range(2):
        for i in range(4):
            a, b = volta[i], volta[(i + 1) % 4]
            for k in range(5):
                t = k / 5
                pts.append((x + a[0] + (b[0] - a[0]) * t, Y0 + 0.98 + 0.1 * (v + (i + t) / 4) - 0.025 * math.sin(math.pi * t), Z + a[1] + (b[1] - a[1]) * t))
    pts += [(x - e, Y0 + 1.15 - 0.09 * k, Z + e + 0.01) for k in range(5)]
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        d = (b - a)
        n = max(1, round(d.length / 0.09))
        for k in range(n):
            p, w = a + d * k / n, a + d * (k + 1.25) / n
            u = d.normalized().cross(Vector((0, 1, 0)) if abs(d.normalized().y) < 0.8 else Vector((1, 0, 0))).normalized()
            l = u.cross(d.normalized())
            lado = (u if (i + k) % 2 else l) * 0.021
            v = [p - lado * .5, p + lado * .5, w + lado * .5, w - lado * .5]
            t = (l if (i + k) % 2 else u) * 0.008
            # elo achatado: barato e le como corrente
            m.peca([c + t for c in v] + [c - t for c in v], [(0, 1, 2, 3), (7, 6, 5, 4)], FERRO, d, m.tom(0.4))
    return m


def colisoes():
    for i, s in enumerate((-1, 1)):
        a = sorted((s * (XP - L), s * (XP + L)))
        colisao(f"col_portao_pilar_{i}", a, (Y0 - 0.3, Y0 + 3.6), (Z - L, Z + L))
        x = s * (XP - L + 0.02)
        a = sorted((x - s * 0.02, x + s * 0.42))
        colisao(f"col_portao_folha_{i}", a, (Y0 - 0.2, Y0 + 1.9), (Z - L - 1.9, Z - L))


if __name__ == "__main__":
    limpar()
    ms = [pilares(), placa(), folha("portao_folha_e", -1), folha("portao_folha_d", 1), corrente()]
    oclusao(ms[:2], alcance=0.8, forca=0.4, raios=24, chao=Y0)
    ls = [lanterna("lanterna_e", -XL), lanterna("lanterna_d", XL)]
    for m in ms + ls:
        m.objeto()
    colisoes()
    exportar("portao.glb")
    resumo("portao.glb", ms + ls)
