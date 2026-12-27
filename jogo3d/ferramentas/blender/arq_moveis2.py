"""Moveis e objetos da cozinha e da sala de jogos. Uso: python arq_moveis2.py [nome ...]

Mesmas convencoes de arq_moveis.py: origem no chao (ou na base; no teto para o que fica pendurado; na face de tras
para o que vai na parede), frente em +Z, pecas moveis em nos separados com a origem no eixo ou no trilho.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arq_moveis as M  # noqa: E402
from arq_moveis import *  # noqa: E402,F403
from arq_portas import FOLGA, PISO, E, almofada  # noqa: E402

M.FEITOS.clear()
ACO, FEL, TUBO, GAS, LED, JOG = "mat_cor_aco", "mat_cor_feltro", "mat_cor_tubo_frio", "mat_cor_gas", "mat_cor_led", "mat_ext_jogos"
COBRE, ESMALTE = cor("#b5653c"), cor("#e6e2d6")


def tampo(m, x, z0, z1, y, mat=ACO, esp=0.035, furos=()):
    """Tampo de aco dobrado, com furo opcional (x0, x1, z0, z1)."""
    q = Quadro((0, y, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    m.placa(q, -x, x, -z1, -z0, 0, mat, passo=0.6, furos=[(a, b, -d, -c) for a, b, c, d in furos])
    m.ext(G, "a", [(y - esp, z1 - 0.012), (y - esp, z1), (y - 0.004, z1), (y, z1 - 0.004)][::-1], -x, x, mat, segs=2, fechado=False, tom=0.92)
    for s in (-1, 1):
        ql = Quadro((s * x, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0))
        m.placa(ql, *sorted((-s * z0, -s * z1)), y - esp, y, 0, mat, tom=0.88)


def pes_tubo(m, x, z, y, mat=ACO, r=0.018):
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.torno((sx * x, 0, sz * z), [(r, y), (r, 0.03), (r * 1.25, 0.03), (r * 1.25, 0)], mat, 7, tom=0.85)


# ================================================================== cozinha

@movel("geladeira")
def geladeira():
    """Inox de duas portas. `porta_e` gira em Y negativo e `porta_d` em Y positivo; `interior` so aparece aberta."""
    m, i = Malha("geladeira", semente=201), Malha("interior", (0, 1.0, 0), 202)
    l, h, zt, zf = 0.60, 1.98, -0.36, 0.29
    for s in (-1, 1):
        q = Quadro((s * l, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0))
        m.placa(q, *sorted((-s * zt, -s * zf)), 0.10, h, 0, ACO, passo=0.7, tom=0.9)
    m.placa(Quadro((0, h, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -l, l, -zf, -zt, 0, ACO, tom=0.85)
    q = Quadro((0, 0, zf))
    m.placa(q, -l, l, 0.10, h, 0, ACO, tom=0.8, furos=[(-l + 0.05, l - 0.05, 0.22, h - 0.07)])
    m.placa(Quadro((0, 0, zf - 0.03)), -l, l, 0.0, 0.10, 0, BRI, tom=cor("#1d1f20"))
    for k in range(3):
        m.ext(q, "a", ret(0.125 + 0.028 * k, 0.137 + 0.028 * k, 0, 0.006), -0.42, 0.42, BRI, fechado=True, tom=cor("#55595b"))
    m.placa(Quadro((0, 0, zf + 0.0605)), -0.055, 0.055, h - 0.055, h - 0.02, -0.06, BRI, tom=cor("#1b2a22"))
    # por dentro: caixa clara, prateleiras e comida
    a0, a1, b0, b1, c0, c1 = -l + 0.05, l - 0.05, 0.22, h - 0.07, zt + 0.05, zf
    cl = cor("#dfe4e4")
    p = [(x, y, z) for x in (a0, a1) for y in (b0, b1) for z in (c0, c1)]
    i.peca(p, [(0, 4, 6, 2), (0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3)], BRI, tom=cl)
    i.placa(Quadro((0, b1 - 0.004, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -0.22, 0.22, c1 - 0.14, c1 - 0.08, 0, TUBO)
    r = i.rnd
    ys = (0.22, 0.62, 0.98, 1.34, 1.64)
    for y in ys[1:]:
        i.ext(G, "a", ret(y - 0.010, y, c0 + 0.01, c1 - 0.05), a0 + 0.002, a1 - 0.002, BRI, tom=cor("#aab2b4"))
    for n, y in enumerate(ys):
        x = a0 + 0.05
        while x < a1 - 0.14:
            t = r.random()
            if t < 0.34:                         # pote com tampa
                w, k = r.uniform(0.13, 0.20), r.uniform(0.07, 0.13)
                simples(i, (x, x + w), (y, y + k), (-0.14, 0.12), BRI, cor(r.choice(("#c9d3cf", "#d8c9a4", "#b9584a"))), "y- z-")
                simples(i, (x - 0.004, x + w + 0.004), (y + k, y + k + 0.014), (-0.145, 0.125), BRI, cor(r.choice(("#3d6b8c", "#b63a31", "#e6e2d6"))), "y- z-")
            elif t < 0.6:                        # garrafas
                w = 0.09
                i.torno((x + 0.04, y, 0.04), [(0, 0.27), (0.016, 0.27), (0.016, 0.21), (0.038, 0.16), (0.038, 0)], BRI, 7, tom=cor(r.choice(("#e9e6da", "#9c5a22", "#2d5a37"))))
            elif t < 0.82:                       # tigela de sobremesa
                w = 0.19
                i.torno((x + 0.09, y, 0.0), [(0, 0.075), (0.082, 0.07), (0.085, 0.078), (0.05, 0)], BRI, 9, tom=cor(r.choice(("#e7d9b0", "#7a4326", "#c75b56"))))
            else:                                # verdura
                w = 0.16
                fofo(i, (x, x + 0.14), (y, y + 0.11), (-0.08, 0.09), 0.05, BRI, tom=cor(r.choice(("#4e7a37", "#c0392b", "#d98a2b"))), n=(4, 4, 4))
            x += w + r.uniform(0.02, 0.07)
    portas = []
    for nome, s in (("porta_e", -1), ("porta_d", 1)):
        d = Malha(nome, (s * l, 0.18, zf), 203)
        a = sorted((s * l, s * 0.004))
        d.caixa(G, a, (0.21, h - 0.06), (zf + 0.004, zf + 0.060), ACO, 0.008, eixo="b", segs=3)
        x = s * 0.055
        d.tubo([(x, 0.86, zf + 0.06), (x, 0.88, zf + 0.10), (x, 1.36, zf + 0.10), (x, 1.38, zf + 0.06)], 0.011, ACO, 6, tom=0.75)
        for y in (0.30, h - 0.15):
            simples(d, sorted((s * (l + 0.006), s * (l - 0.05))), (y - 0.03, y + 0.03), (zf + 0.05, zf + 0.066), ACO, 0.6, "z-")
        portas.append(d)
    return [m, i] + portas, [((-l, l), (0, h), (zt, zf + 0.06))], [("luz_geladeira", (0, 1.75, 0.15))]


@movel("bancada_pia")
def pia():
    """Pia de metal com torneira (vazios `gota` e `ralo`), escorredor de pratos e armario de limpeza embaixo."""
    m = Malha("bancada_pia", semente=205)
    X, Z, H = 1.10, 0.325, 0.90
    tampo(m, X, -Z, Z, H, furos=[(-0.34, 0.34, -0.19, 0.20)])
    m.ext(G, "a", [(H, -Z + 0.014), (H + 0.11, -Z + 0.014), (H + 0.115, -Z)], -X, X, ACO, segs=3, fechado=False, tom=0.95)
    # cuba
    t, b = [(-0.34, 0.20), (0.34, 0.20), (0.34, -0.19), (-0.34, -0.19)], [(-0.30, 0.165), (0.30, 0.165), (0.30, -0.155), (-0.30, -0.155)]
    vs = [(x, H, z) for x, z in t] + [(x, H - 0.20, z) for x, z in b]
    m.peca(vs, [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)] + [(4, 5, 6, 7)], ACO, (0, 1, 0), 0.72)
    m.torno((0, H - 0.1985, 0), [(0, 0.0), (0.035, 0.001)], ACO, 8, tom=0.15)
    # corpo: armario fechado no meio, prateleiras abertas dos lados
    q = Quadro((0, 0, Z - 0.03))
    c = cor("#8d9a92")
    F = (-0.43, 0.43, 0.12, 0.83)
    m.placa(q, -0.48, 0.48, 0.08, H - 0.035, 0, TIN, furos=[F], tom=c)
    for s in (-1, 1):
        m.placa(Quadro((s * 0.48, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0)), *sorted((-s * -Z, -s * (Z - 0.03))), 0.08, H - 0.035, 0, TIN, tom=tuple(v * 0.8 for v in c))
        m.placa(Quadro((s * 0.44, 0, 0), (0, 0, s), (0, 1, 0), (-s, 0, 0)), *sorted((s * -Z, s * (Z - 0.03))), 0.10, 0.70, 0, TIN, tom=tuple(v * 0.5 for v in c))
        for y in (0.30,):
            m.ext(G, "a", ret(y, y + 0.02, -Z + 0.02, Z - 0.03), *sorted((s * 0.48, s * (X - 0.02))), ACO, tampas="-+", tom=0.8)
        for z in (-Z + 0.04, Z - 0.04):
            m.torno((s * (X - 0.04), 0, z), [(0.018, H - 0.03), (0.018, 0.0)], ACO, 7, tom=0.85)
    m.placa(Quadro((0, 0, -Z + 0.02)), -0.44, 0.44, 0.10, 0.70, 0, TIN, tom=tuple(v * 0.35 for v in c))
    m.placa(Quadro((0, 0.12, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -0.44, 0.44, -Z + 0.03, Z - 0.02, 0, TIN, tom=tuple(v * 0.5 for v in c))
    # panelas e bacias nas prateleiras de baixo
    for x, r, h, k in ((-0.80, 0.17, 0.16, ACO), (0.68, 0.13, 0.20, ACO), (0.94, 0.11, 0.13, ACO)):
        m.torno((x, 0.32, 0), [(0, h + 0.012), (r * 0.9, h + 0.006), (r, h), (r, 0)], k, 10, tom=0.8)
        m.torno((x, 0.32, 0), [(0, h + 0.045), (0.018, h + 0.04), (0.012, h + 0.01)], BRI, 6, tom=cor("#1f1f1f"))
    # escorredor com pratos em pe
    for z in (-0.12, 0.14):
        m.ext(G, "a", ret(H + 0.02, H + 0.026, z - 0.003, z + 0.003), 0.52, 0.98, ACO, tampas="-+", tom=0.7)
    for k in range(6):
        x = 0.57 + 0.055 * k
        m.torno((x, H + 0.135, 0.01), [(0, 0.010), (0.115, 0.004), (0.115, 0), (0, 0.0)], BRI, 11, (1, 0, 0.12), tom=cor("#ece6d6"), liso=30)
    # torneira de bica alta
    w = Malha("torneira", (0, H, -0.255), 206)
    w.torno((0, H, -0.255), [(0.017, 0.07), (0.022, 0.06), (0.022, 0.008), (0.034, 0.006), (0.036, 0)], ACO, 9, tom=0.95)
    arco = [(0, H + 0.06, -0.255), (0, H + 0.24, -0.255)] + [(0, H + 0.24 + 0.085 * math.sin(a), -0.17 - 0.085 * math.cos(a)) for a in (0.6, 1.2, 1.9, 2.6, 3.14)] + [(0, H + 0.20, -0.085)]
    w.tubo(arco, 0.0115, ACO, 7)
    for s in (-1, 1):
        w.tubo([(s * 0.012, H + 0.045, -0.255), (s * 0.055, H + 0.050, -0.255)], 0.007, ACO, 5)
        w.torno((s * 0.058, H + 0.05, -0.255), [(0, 0.012), (0.020, 0.010), (0.020, -0.010), (0, -0.012)], ACO, 8, (1, 0, 0), tom=0.85)
    # porta e produtos de limpeza
    d = Malha("porta_limpeza", (-0.43, 0.12, Z - 0.03), 207)
    d.caixa(G, (-0.427, 0.427), (0.123, 0.827), (Z - 0.045, Z - 0.012), TIN, 0.005, eixo="b", tom=tuple(v * 1.08 for v in c))
    d.tubo([(0.37, 0.52, Z - 0.012), (0.37, 0.53, Z + 0.012), (0.37, 0.63, Z + 0.012), (0.37, 0.64, Z - 0.012)], 0.006, ACO, 5, tom=0.8)
    p = Malha("limpeza", (0, 0.12, 0.1), 208)
    for x, k, h, r in ((-0.33, "#3b7fae", 0.27, 0.042), (-0.22, "#d8c23a", 0.24, 0.045), (-0.10, "#e8e6de", 0.31, 0.05), (0.02, "#4f8f4a", 0.22, 0.04)):
        p.torno((x, 0.121, 0.08), [(0, h), (0.016, h), (0.016, h - 0.035), (r, h - 0.08), (r, 0)], BRI, 8, tom=cor(k))
        p.torno((x, 0.121, 0.08), [(r + 0.0006, h - 0.10), (r + 0.0006, 0.05)], BRI, 8, tom=cor("#f0eee4"))
    fofo(p, (0.12, 0.34), (0.121, 0.17), (0.0, 0.18), 0.018, BRI, tom=cor("#c96f5b"), n=(4, 4, 4))
    fofo(p, (0.13, 0.33), (0.170, 0.21), (0.01, 0.17), 0.018, BRI, tom=cor("#d9d4c2"), n=(4, 4, 4))
    for s, x in ((-1, 0.19), (1, 0.27)):       # luvas
        fofo(p, (x - 0.035, x + 0.035), (0.21, 0.226), (0.02, 0.17), 0.007, BRI, tom=cor("#e0b93c"), n=(4, 4, 4))
    return [m, w, d, p], [((-X, X), (0, H), (-Z, Z))], [("gota", (0, H + 0.198, -0.085)), ("ralo", (0, H - 0.197, -0.085))]


BOCAS = [(x, z) for z in (-0.14, 0.16) for x in (-0.38, 0.0, 0.38)]


@movel("fogao")
def fogao():
    """Fogao industrial de seis bocas. `forno` baixa em X; `chama` e a boca acesa (azul)."""
    m = Malha("fogao", semente=211)
    X, Z, H = 0.60, 0.35, 0.88
    pr = cor("#242628")
    m.ext(G, "a", [(0.12, -Z), (0.12, Z - 0.02), (0.72, Z - 0.02), (0.74, Z + 0.015), (0.85, Z + 0.015), (H - 0.03, Z - 0.005), (H - 0.03, -Z)], -X, X, ACO, segs=2, tampas="-+", liso=25, tom=0.92)
    m.placa(Quadro((0, H - 0.028, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -X + 0.02, X - 0.02, -Z + 0.03, Z - 0.03, 0, BRI, tom=pr)
    m.caixa(G, (-X, X), (H - 0.03, H + 0.12), (-Z, -Z + 0.03), ACO, 0.005, tom=0.9)
    for x, z in BOCAS:
        m.torno((x, H - 0.028, z), [(0, 0.016), (0.045, 0.014), (0.052, 0.0)], BRI, 8, tom=cor("#4a4642"))
        for a, b, c, d in ((x - 0.17, x + 0.17, z - 0.006, z + 0.006), (x - 0.006, x + 0.006, z - 0.135, z + 0.135)):
            simples(m, (a, b), (H - 0.004, H + 0.010), (c, d), BRI, pr, "y-")
        for s in (-1, 1):
            simples(m, sorted((x + s * 0.17, x + s * 0.182)), (H - 0.028, H + 0.010), (z - 0.142, z + 0.142), BRI, pr, "y-")
            simples(m, (x - 0.17, x + 0.17), (H - 0.028, H + 0.010), sorted((z + s * 0.130, z + s * 0.142)), BRI, pr, "y- x- x+")
    for k in range(7):
        m.torno((-0.48 + 0.16 * k, 0.795, Z + 0.015), [(0, 0.032), (0.017, 0.030), (0.022, 0.006), (0.026, 0.0)], BRI, 8, (0, 0, 1), tom=cor("#1c1c1c") if k != 3 else cor("#8d2a22"))
    pes_tubo(m, X - 0.05, Z - 0.07, 0.13)
    q = Quadro((0, 0, Z - 0.0192))            # boca do forno, atras da porta: fundo escuro e duas grelhas
    m.placa(q, -0.46, 0.46, 0.22, 0.64, 0, BRI, tom=cor("#100d0b"))
    m.moldura(q, -0.48, 0.48, 0.20, 0.66, [(0, 0.0002), (0.02, 0.0004)], BRI, tom=cor("#3a3836"))
    for y in (0.36, 0.50):
        m.placa(q, -0.46, 0.46, y, y + 0.008, 0.0004, BRI, tom=cor("#8a8c8c"))
    f = Malha("forno", (0, 0.16, Z - 0.02), 212)
    f.caixa(G, (-0.52, 0.52), (0.16, 0.68), (Z - 0.018, Z + 0.012), ACO, 0.006, segs=2, tom=1.0)
    f.moldura(Quadro((0, 0, Z + 0.0125)), -0.34, 0.34, 0.26, 0.54, [(0, 0), (0.004, 0.005), (0.016, 0.005), (0.020, 0)], ACO, tom=0.7)
    f.placa(Quadro((0, 0, Z + 0.0125)), -0.325, 0.325, 0.275, 0.525, 0.001, BRI, tom=cor("#17130f"))
    f.tubo([(-0.44, 0.625, Z + 0.012), (-0.44, 0.625, Z + 0.05), (0.44, 0.625, Z + 0.05), (0.44, 0.625, Z + 0.012)], 0.010, ACO, 6, tom=0.8)
    c = Malha("chama", (0.38, H - 0.014, 0.16), 213)
    x, z = BOCAS[5]
    for k in range(12):
        a, a1 = k * math.tau / 12, (k + 0.75) * math.tau / 12
        P = lambda t, r, y: (x + r * math.cos(t), y, z + r * math.sin(t))
        c.peca([P(a, 0.050, H - 0.015), P(a1, 0.050, H - 0.015), P((a + a1) / 2, 0.078, H + 0.006)], [(0, 1, 2), (2, 1, 0)], GAS)
    return [m, f, c], [((-X, X), (0, H), (-Z, Z + 0.02))], []


@movel("panelas_fogao", False, 0.15)
def panelas():
    """Em cima do fogao (origem = centro do fogao, na altura da grade): entrevero com a colher de pau e pinhao cozinhando."""
    m, c = Malha("panelas_fogao", semente=214), Malha("colher", (0.38, 0.05, 0.16), 214)
    r = m.rnd
    x, z = BOCAS[5]
    fe = cor("#23211f")
    m.torno((x, 0, z), [(0.158, 0.082), (0.170, 0.086), (0.165, 0.02), (0.145, 0)], BRI, 14, tom=fe)
    m.torno((x, 0, z), [(0, 0.064), (0.161, 0.060), (0.160, 0.083)], BRI, 14, tom=cor("#6a4120"), liso=30)
    for s in (-1, 1):
        m.tubo([(x + s * 0.165, 0.062, z - 0.035), (x + s * 0.205, 0.066, z - 0.025), (x + s * 0.205, 0.066, z + 0.025), (x + s * 0.165, 0.062, z + 0.035)], 0.007, BRI, 4, tom=fe)
    for _ in range(24):
        a, d, e, g = r.uniform(0, 6.3), 0.135 * math.sqrt(r.random()), r.uniform(0.010, 0.017), r.uniform(0, 1.5)
        q = Quadro((x + d * math.cos(a), 0.058, z + d * math.sin(a)), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.ext(q, "b", ret(-e, e, -e * 0.8, e * 0.8), 0, r.uniform(0.012, 0.022), BRI, tampas="+", tom=cor(r.choice(("#8c4a2a", "#5a2f1c", "#b5502a", "#4f6a30", "#c98f4a"))))
    c.tubo([(x - 0.02, 0.055, z + 0.02), (x + 0.09, 0.115, z + 0.10), (x + 0.20, 0.175, z + 0.18)], [0.008, 0.007, 0.009], TIN, 6, tom=cor("#a87a48"))
    # caldeirao de pinhao
    x, z = BOCAS[1]
    m.torno((x, 0, z), [(0.143, 0.235), (0.150, 0.235), (0.152, 0.228), (0.150, 0.0)], ACO, 14, tom=0.9)
    m.torno((x, 0, z), [(0, 0.20), (0.144, 0.20), (0.143, 0.236)], BRI, 14, tom=cor("#5b3a26"), liso=30)
    for _ in range(12):
        a, d, g = r.uniform(0, 6.3), 0.125 * math.sqrt(r.random()), r.uniform(0, 6.3)
        q = Quadro((x + d * math.cos(a), 0.199, z + d * math.sin(a)), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.peca([q.p(-0.022, 0, 0), q.p(0, 0, 0.009), q.p(0.018, 0, 0), q.p(0, 0, -0.009), q.p(0.004, 0.012, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], BRI, tom=cor("#9a5228"))
    for s in (-1, 1):
        m.tubo([(x + s * 0.148, 0.18, z - 0.035), (x + s * 0.185, 0.185, z - 0.028), (x + s * 0.185, 0.185, z + 0.028), (x + s * 0.148, 0.18, z + 0.035)], 0.006, ACO, 4, tom=0.7)
    return [m, c]


@movel("coifa", False)
def coifa():
    """Coifa de aco ate o forro (origem no chao, na parede)."""
    m = Malha("coifa", semente=215)
    a, b = (0.68, 0.74), (0.20, 0.36)
    y0, y1, y2 = 1.86, 2.02, 2.38
    P = lambda s, y: [(-s[0], y, s[1]), (s[0], y, s[1]), (s[0], y, 0.0), (-s[0], y, 0.0)]
    vs = P(a, y0) + P(a, y1) + P(b, y2) + P(b, 2.9)
    m.peca(vs, [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(3) for i in (0, 1, 3)], ACO, (0, 1, 0), 1.0, 20)
    i = [(x * 0.94, y0 + 0.10, 0.02 + z * 0.93) for x, z in ((-a[0], a[1]), (a[0], a[1]), (a[0], 0), (-a[0], 0))]
    m.peca(P(a, y0) + i, [(k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4) for k in range(4)] + [(4, 7, 6, 5)], ACO, (0, 1, 0), 0.34, 20)
    m.ext(G, "a", ret(y0 + 0.06, y0 + 0.09, a[1], a[1] + 0.012, 0.004), -0.60, 0.60, ACO, tampas="-+", tom=0.7)
    return m


@movel("bancada_gaveta")
def bancada():
    """Bancada ao lado do fogao: `gaveta_utensilios` larga (facas, tesoura, abridor) e `gaveta_2`; caixotes embaixo."""
    m = Malha("bancada_gaveta", semente=217)
    X, Z, H = 0.90, 0.325, 0.90
    tampo(m, X, -Z, Z, H)
    m.ext(G, "a", [(H, -Z + 0.014), (H + 0.11, -Z + 0.014), (H + 0.115, -Z)], -X, X, ACO, segs=2, fechado=False, tom=0.95)
    q = Quadro((0, 0, Z - 0.02))
    g1, g2 = (-0.80, 0.18, 0.70, 0.84), (0.24, 0.80, 0.70, 0.84)
    m.placa(q, -X + 0.02, X - 0.02, 0.68, H - 0.035, 0, ESC, furos=[g1, g2])
    for g in (g1, g2):
        m.moldura(q, *g, [(0, 0), (0, -0.02)], ESC, tom=0.6)
    for s in (-1, 1):
        ql = Quadro((s * (X - 0.02), 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0))
        m.placa(ql, *sorted((-s * -Z, -s * (Z - 0.02))), 0.68, H - 0.035, 0, ESC, tom=0.9)
        for z in (-Z + 0.03, Z - 0.055):
            m.ext(G, "b", ret(z - 0.025, z + 0.035, *sorted((s * (X - 0.02), s * (X - 0.08))), 0.005), 0, 0.68, ESC, tom=m.tom(0.1))
    m.ext(G, "a", ret(0.20, 0.225, -Z + 0.01, Z - 0.03), -X + 0.03, X - 0.03, ESC, segs=2)
    m.placa(Quadro((0, 0.68, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -X + 0.03, X - 0.03, -Z, Z - 0.02, 0, ESC, tom=0.4)
    # embaixo: panela grande, bacia e caixote com cebolas
    m.torno((-0.58, 0.226, 0), [(0, 0.27), (0.17, 0.262), (0.185, 0.25), (0.185, 0)], ACO, 12, tom=0.8)
    m.torno((-0.58, 0.226, 0), [(0, 0.31), (0.02, 0.305), (0.014, 0.265)], BRI, 6, tom=cor("#1f1f1f"))
    m.torno((-0.13, 0.226, 0), [(0.150, 0.14), (0.20, 0.15), (0.205, 0.143), (0.13, 0.0)], BRI, 12, tom=ESMALTE)
    m.torno((-0.13, 0.226, 0), [(0, 0.03), (0.13, 0.03), (0.198, 0.149)], BRI, 12, tom=cor("#c9c6ba"), liso=40)
    for k in range(3):
        y = 0.23 + 0.075 * k
        m.ext(G, "a", ret(y, y + 0.06, 0.18, 0.192), 0.25, 0.75, CLA, tampas="-+", tom=m.tom(0.2))
        for s in (0.25, 0.738):
            m.ext(G, "c", ret(s, s + 0.012, y, y + 0.06), -0.18, 0.18, CLA, tom=m.tom(0.2))
    for i in range(9):
        a, b = 0.31 + 0.145 * (i % 3) + m.rnd.uniform(-0.02, 0.02), -0.11 + 0.115 * (i // 3)
        m.torno((a, 0.385 + m.rnd.uniform(0, 0.03), b), [(0.004, 0.095), (0.012, 0.070), (0.044, 0.042), (0.038, 0.012), (0, 0)], BRI, 7, tom=cor(m.rnd.choice(("#b8742c", "#a9622a", "#c98a3e"))))
    m.placa(Quadro((0, 0.36, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), 0.26, 0.74, -0.18, 0.18, 0, CLA, tom=0.25)
    a = gaveta("gaveta_utensilios", g1, Z - 0.02, 0.50, 218, "concha")
    b = gaveta("gaveta_2", g2, Z - 0.02, 0.50, 219, "concha")
    y, z0 = 0.712, Z - 0.06
    pl = lambda pts, c, h=0.0: a.peca([(x, y + h, z) for x, z in pts], [tuple(range(len(pts)))], BRI, tom=cor(c))
    metal = "#c3c7c8"
    for k in range(4):                 # facas: cabo e lamina
        x, L = -0.74 + 0.055 * k, 0.17 + 0.025 * k
        simples(a, (x - 0.010, x + 0.010), (y, y + 0.016), (z0 - 0.11, z0), BRI, cor("#2a1b14"), "y-")
        pl([(x - 0.012, z0 - 0.11), (x + 0.012, z0 - 0.11), (x + 0.010, z0 - 0.11 - L * 0.8), (x - 0.012, z0 - 0.11 - L)], metal, 0.006)
    for s in (-1, 1):                  # tesoura
        x = -0.44
        a.tubo([(x + s * 0.022 + 0.018 * math.cos(t * math.tau / 6), y + 0.006, z0 - 0.04 + 0.026 * math.sin(t * math.tau / 6)) for t in range(6)], 0.0045, BRI, 4, fechado=True, tom=cor("#a8322a"))
        pl(sorted_ccw([(x + s * 0.014, z0 - 0.065), (x - s * 0.002, z0 - 0.065), (x - s * 0.018, z0 - 0.21), (x - s * 0.010, z0 - 0.14)]), metal, 0.006 + 0.002 * s)
    simples(a, (-0.355, -0.338), (y, y + 0.012), (z0 - 0.18, z0 - 0.03), BRI, cor("#3a5f3a"), "y-")       # abridor
    pl([(-0.362, z0 - 0.18), (-0.331, z0 - 0.18), (-0.335, z0 - 0.225), (-0.358, z0 - 0.225)], metal, 0.006)
    for k, h in enumerate(("#a87a48", "#8c6236", "#a87a48")):     # colheres de pau
        x = -0.27 + 0.06 * k
        simples(a, (x - 0.006, x + 0.006), (y, y + 0.010), (z0 - 0.24, z0 - 0.02), BRI, cor(h), "y-")
        a.torno((x, y, z0 - 0.27), [(0, 0.014), (0.024, 0.008), (0.020, 0)], BRI, 7, tom=cor(h))
    simples(a, (-0.09, 0.13), (y, y + 0.03), (z0 - 0.26, z0 - 0.04), BRI, cor("#c9c2ae"), "y-")            # panos dobrados
    simples(a, (-0.085, 0.125), (y + 0.03, y + 0.05), (z0 - 0.255, z0 - 0.045), BRI, cor("#9c4a3e"), "y-")
    return [m, a, b], [((-X, X), (0, H), (-Z, Z))], []


def sorted_ccw(p):
    """ordem anti-horaria vista de cima (X para a direita, Z para baixo)"""
    cx, cz = sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)
    return sorted(p, key=lambda v: -math.atan2(v[1] - cz, v[0] - cx))


RX0, RX1 = 0.000, 0.128                    # escala do radio: 87,5 a 108 MHz


@movel("radio_branco", False, 0.06)
def radio_branco():
    """Radio de plastico branco. `ponteiro` anda em X: x = 0,128 * (MHz - 87,5) / 20,5 (nasce em 87,90)."""
    m, d = Malha("radio_branco", semente=221), Malha("mostrador", (0.064, 0.150, 0.055), 221)
    br, cz = cor("#e4dfd0"), cor("#b9b2a0")
    m.caixa(G, (-0.165, 0.165), (0.008, 0.205), (-0.05, 0.05), BRI, 0.014, tom=br)
    for s in (-1, 1):
        simples(m, sorted((s * 0.13, s * 0.10)), (0, 0.012), (-0.04, 0.04), BRI, cor("#2b2b2b"), "y+")
    q = Quadro((0, 0, 0.0502))
    # alto-falante: disco escuro com aros
    m.torno(q.p(-0.085, 0.108, 0), [(0, 0.0004), (0.060, 0.0006)], BRI, 16, q.c, tom=cor("#3a3835"))
    for r in (0.018, 0.034, 0.050):
        m.torno(q.p(-0.085, 0.108, 0), [(r - 0.003, 0.0012), (r + 0.003, 0.0012)], BRI, 16, q.c, tom=cz)
    m.torno(q.p(-0.085, 0.108, 0), [(0.058, 0.0008), (0.061, 0.005), (0.067, 0.004), (0.069, 0)], BRI, 16, q.c, tom=cz)
    # mostrador
    m.moldura(q, RX0 - 0.012, RX1 + 0.012, 0.126, 0.176, [(0, 0), (0.001, 0.004), (0.005, 0.004), (0.006, 0.0004)], BRI, tom=cor("#8f897b"))
    d.placa(q, RX0 - 0.006, RX1 + 0.006, 0.132, 0.170, 0.0012, "mat_lampada", tom=0.8)
    for k in range(11):
        x = RX0 + (RX1 - RX0) * (0.5 + 2 * k) / 20.5
        m.placa(q, x - 0.0007, x + 0.0007, 0.151, 0.151 + (0.012 if k % 2 == 0 else 0.007), 0.0018, BRI, tom=cor("#17120f"))
    m.placa(q, RX0, RX1, 0.1500, 0.1510, 0.0018, BRI, tom=cor("#17120f"))
    px = RX0 + (RX1 - RX0) * 0.4 / 20.5
    p = Malha("ponteiro", (px, 0.133, 0.0525))
    p.placa(q, px - 0.0012, px + 0.0012, 0.134, 0.169, 0.0024, BRI, tom=cor("#b3231a"))
    bs = []
    for n, x in (("botao_volume", 0.025), ("botao_sintonia", 0.103)):
        b = Malha(n, (x, 0.075, 0.05))
        b.torno((x, 0.075, 0.05), [(0, 0.017), (0.017, 0.016), (0.020, 0.003), (0.020, 0)], BRI, 10, (0, 0, 1), tom=cor("#cfc8b6"))
        b.placa(Quadro((x, 0.075, 0.0673)), -0.0013, 0.0013, 0.004, 0.015, 0, BRI, tom=cor("#a3221a"))
        bs.append(b)
    for k in range(4):                     # teclas
        simples(m, (0.012 + 0.030 * k, 0.034 + 0.030 * k), (0.030, 0.042), (0.05, 0.055), BRI, cz, "z-")
    m.tubo([(-0.12, 0.20, 0), (-0.12, 0.232, 0), (-0.10, 0.243, 0), (0.10, 0.243, 0), (0.12, 0.232, 0), (0.12, 0.20, 0)], 0.007, BRI, 6, tom=cz)
    m.tubo([(0.145, 0.19, -0.044), (0.215, 0.44, -0.050)], [0.0028, 0.0016], ACO, 5, tom=0.9)
    # gordura e uma lasca: e velho
    m.placa(q, -0.162, -0.150, 0.186, 0.198, 0.0003, BRI, tom=cor("#a79a78"))
    return [m, d, p] + bs


@movel("mesa_preparo")
def mesa_preparo():
    m = Malha("mesa_preparo", semente=223)
    X, Z, H = 0.95, 0.42, 0.90
    n = 6
    for k in range(n):
        z0 = -Z + 2 * Z * k / n
        m.caixa(G, (-X, X), (H - 0.055, H), (z0 + 0.0008, z0 + 2 * Z / n - 0.0008), CLA, 0.004, segs=2, tom=m.tom(0.22), desl=k * 0.37)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.ext(G, "b", ret(*sorted((sz * (Z - 0.03), sz * (Z - 0.11))), *sorted((sx * (X - 0.04), sx * (X - 0.12))), 0.008), 0, H - 0.055, ESC, tom=m.tom(0.1))
        m.ext(G, "a", ret(H - 0.17, H - 0.055, *sorted((sx * (Z - 0.05), sx * (Z - 0.075)))), -X + 0.1, X - 0.1, ESC)
        m.ext(G, "c", ret(*sorted((sx * (X - 0.06), sx * (X - 0.085))), H - 0.17, H - 0.055), -Z + 0.1, Z - 0.1, ESC)
    m.ext(G, "a", ret(0.20, 0.225, -Z + 0.05, Z - 0.05), -X + 0.06, X - 0.06, ESC, segs=2, tom=0.9)
    for x, z, r, h, c in ((-0.60, 0.05, 0.16, 0.12, "#d8d2c2"), (-0.60, 0.05, 0.13, 0.17, "#b7533f"), (-0.15, -0.05, 0.15, 0.20, "#3e4d5c"), (0.62, 0.0, 0.17, 0.10, "#d8d2c2")):
        m.torno((x, 0.226, z), [(r * 0.9, h), (r, h), (r, h - 0.012), (r * 0.62, 0)], BRI, 11, tom=cor(c))
        m.torno((x, 0.226, z), [(0, h * 0.35), (r * 0.6, h * 0.35), (r * 0.92, h)], BRI, 11, tom=cor(c, 0.6), liso=40)
    fofo(m, (0.14, 0.42), (0.226, 0.42), (-0.16, 0.14), 0.07, TIN, (0.02, 0.02, 0.02), cor("#c2ab80"), n=(4, 4, 4))
    return m, [((-X, X), (0, H), (-Z, Z))], []


@movel("preparo", False, 0.08)
def preparo():
    """Tabua com cebola e alho, manteiga, pano e a bacia de pinhao."""
    m = Malha("preparo", semente=224)
    r = m.rnd
    m.caixa(G, (-0.24, 0.20), (0, 0.022), (-0.13, 0.15), CLA, 0.005, tom=0.85)
    for x, z in ((-0.17, -0.06), (-0.08, -0.08)):
        m.torno((x, 0.022, z), [(0.004, 0.098), (0.010, 0.074), (0.042, 0.044), (0.036, 0.012), (0, 0)], BRI, 9, tom=cor("#b8742c"))
    m.torno((-0.145, 0.022, 0.055), [(0, 0.034), (0.020, 0.030), (0.040, 0.0)], BRI, 10, tom=cor("#eadfc4"))   # meia cebola
    for k in range(5):
        m.torno((-0.055 + 0.018 * k, 0.022, 0.06 + r.uniform(-0.01, 0.01)), [(0, 0.004), (0.030 - 0.002 * k, 0.003), (0.030 - 0.002 * k, 0)], BRI, 9, tom=cor("#e9e0c9"))
    simples(m, (0.075, 0.095), (0.022, 0.038), (0.00, 0.12), BRI, cor("#2a1b14"), "y-")
    m.peca([(0.072, 0.029, 0.0), (0.097, 0.029, 0.0), (0.095, 0.029, -0.14), (0.074, 0.029, -0.185)], [(0, 1, 2, 3)], ACO)
    for x, z in ((0.27, -0.10), (0.33, -0.05), (0.29, 0.0), (0.36, -0.12)):       # alhos
        m.torno((x, 0, z), [(0.003, 0.066), (0.007, 0.046), (0.026, 0.024), (0.022, 0.005), (0, 0)], BRI, 7, tom=cor("#e6ddcb"))
    simples(m, (-0.52, -0.36), (0, 0.012), (-0.08, 0.02), BRI, ESMALTE, "y-")
    simples(m, (-0.50, -0.40), (0.012, 0.050), (-0.06, 0.0), BRI, cor("#e9cf6a"), "y-")
    fofo(m, (-0.60, -0.34), (0, 0.016), (0.12, 0.30), 0.007, TIN, tom=cor("#c9c4b2"), n=(4, 4, 4))
    for s in (0.15, 0.19, 0.25):
        m.placa(Quadro((0, 0.0163, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -0.592, -0.348, -s - 0.008, -s, 0, TIN, tom=cor("#8d3a30"))
    x0 = 0.62
    m.torno((x0, 0, 0.02), [(0.155, 0.105), (0.165, 0.108), (0.162, 0.09), (0.10, 0.0)], BRI, 13, tom=cor("#8a4a2e"))
    m.torno((x0, 0, 0.02), [(0, 0.115), (0.09, 0.106), (0.157, 0.090)], BRI, 13, tom=cor("#4a2615"))
    for _ in range(20):
        a, d, g = r.uniform(0, 6.3), 0.135 * math.sqrt(r.random()), r.uniform(0, 6.3)
        q = Quadro((x0 + d * math.cos(a), 0.112 - d * 0.12, 0.02 + d * math.sin(a)), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.peca([q.p(-0.024, 0.004, 0), q.p(0, 0.002, 0.010), q.p(0.020, 0.004, 0), q.p(0, 0.002, -0.010), q.p(0.004, 0.018, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], BRI, tom=cor(r.choice(("#8a4522", "#a45a2c", "#6d3418"))))
    return m


@movel("panelas_penduradas", False, 0.12)
def penduradas():
    """Origem no forro (Y = 0). Grade de ferro a 2,20 m; a panela mais baixa para em 1,76 m do chao."""
    m = Malha("panelas_penduradas", semente=226)
    Y = -0.70
    X, Z = 0.70, 0.24
    for s in (-1, 1):
        m.ext(G, "a", ret(Y - 0.012, Y + 0.012, s * Z - 0.005, s * Z + 0.005), -X, X, FER, tampas="-+")
        m.ext(G, "c", ret(s * X - 0.005, s * X + 0.005, Y - 0.012, Y + 0.012), -Z, Z, FER)
        for sx in (-1, 1):
            m.tubo([(sx * 0.62, Y, s * Z), (sx * 0.56, 0, s * 0.14)], 0.006, FER, 4, tampas=False)
            m.torno((sx * 0.56, 0, s * 0.14), [(0.022, 0), (0.018, -0.014), (0, -0.016)], FER, 7)
    m.ext(G, "a", ret(Y - 0.008, Y + 0.008, -0.005, 0.005), -X, X, FER)
    r = m.rnd
    for x, z, R, h, c, cabo in ((-0.55, 0.24, 0.125, 0.04, COBRE, 0.17), (-0.22, 0.24, 0.095, 0.10, cor("#c3c7c8"), 0.15), (0.12, 0.24, 0.115, 0.045, cor("#23211f"), 0.17), (0.46, 0.24, 0.10, 0.11, COBRE, 0.16),
                                (-0.40, -0.24, 0.10, 0.10, COBRE, 0.15), (0.02, -0.24, 0.13, 0.04, cor("#c3c7c8"), 0.17), (0.38, -0.24, 0.11, 0.045, cor("#23211f"), 0.16)):
        s = 1 if z > 0 else -1
        zz = z + s * 0.014
        m.tubo([(x, Y + 0.014, z), (x, Y + 0.018, zz), (x, Y - 0.035, zz + s * 0.004)], 0.003, FER, 4)
        yc = Y - 0.03 - cabo - R
        m.ext(Quadro((x, 0, zz)), "b", ret(-0.003, 0.003, -0.011, 0.011), yc + R * 0.95, Y - 0.028, BRI, tampas="-+", tom=cor("#3a3632"))
        a = r.uniform(-0.12, 0.12)
        ax = Vector((a, 0.0, s)).normalized()
        # fundo virado para fora, boca para dentro
        m.torno((x, yc, zz), [(0, 0.012), (R * 0.86, 0.012), (R * 0.93, 0.004), (R, 0.012 - h)], BRI, 13, ax, tom=c)
        inv = [(0, -0.006), (R * 0.88, -0.006), (R * 0.985, -h + 0.012)]
        m.torno((x, yc, zz), [(rr, -b) for rr, b in inv], BRI, 13, -ax, tom=tuple(v * 0.45 for v in c), liso=40)
    return m


@movel("prateleira_temperos", False, 0.10)
def temperos():
    """Prateleira de parede com dois andares de potes (origem no centro da face de tras, base da peca)."""
    m = Malha("prateleira_temperos", semente=228)
    X, P = 0.75, 0.17
    for y in (0.03, 0.30):
        m.caixa(G, (-X, X), (y, y + 0.024), (0, P), ESC, 0.004, segs=2, tom=m.tom(0.1))
        m.ext(G, "a", ret(y + 0.055, y + 0.068, P - 0.014, P - 0.006), -X + 0.01, X - 0.01, ESC, tom=0.9)
    for s in (-1, 1):
        m.ext(Quadro(), "a", [(0, 0), (0, 0.04), (0.10, P), (0.36, P), (0.40, 0.10), (0.42, 0)], *sorted((s * X, s * (X - 0.02))), ESC, tampas="-+", tom=0.9, liso=30)
    r = m.rnd
    pal = ("#8c2f1c", "#b8742c", "#5d6b34", "#6b4a2a", "#d6b24a", "#3d3a30", "#c9b48a")
    for y in (0.054, 0.324):
        x = -X + 0.08
        while x < X - 0.07:
            R, h = r.uniform(0.032, 0.042), r.uniform(0.09, 0.14)
            c = cor(r.choice(pal))
            m.torno((x, y, 0.085), [(R, h * 0.98), (R, 0.0)], BRI, 8, tom=c)
            m.torno((x, y, 0.085), [(0, h + 0.022), (R * 0.95, h + 0.020), (R * 0.97, h * 0.98)], BRI, 8, tom=cor(r.choice(("#8f7a4a", "#9a9c9c", "#7a2f27"))))
            m.placa(Quadro((x, 0, 0.085 + R + 0.0008)), -0.018, 0.018, y + h * 0.3, y + h * 0.68, 0, TIN, tom=cor("#e4dcc4"))
            x += R * 2 + r.uniform(0.012, 0.05)
    return m


@movel("quadro_funcionarios", False, 0.05)
def escala():
    m = Malha("quadro_funcionarios", semente=229)
    m.moldura(G, -0.44, 0.44, -0.31, 0.31, [(0, 0), (0, 0.016), (0.004, 0.018), (0.020, 0.018), (0.022, 0.008)], ACO, tom=0.8, liso=30)
    m.peca([(-0.42, -0.29, 0.009), (0.42, -0.29, 0.009), (0.42, 0.29, 0.009), (-0.42, 0.29, 0.009)], [(0, 1, 2, 3)], "mat_ext_escala", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    m.ext(G, "a", [(-0.31, 0), (-0.31, 0.05), (-0.30, 0.052), (-0.302, 0.0)], -0.25, 0.25, ACO, tampas="-+", tom=0.7)
    for x, c in ((-0.14, "#22347a"), (0.02, "#a02622")):
        m.torno((x, -0.292, 0.032), [(0, 0.06), (0.008, 0.06), (0.008, -0.06), (0, -0.06)], BRI, 6, (1, 0, 0), tom=cor(c))
    simples(m, (0.12, 0.20), (-0.302, -0.268), (0.012, 0.046), BRI, cor("#3a3a3a"), "y- z-")
    return m


@movel("estante_mantimentos")
def mantimentos():
    m = Malha("estante_mantimentos", semente=231)
    X, P, H = 0.65, 0.21, 1.90
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.ext(G, "b", ret(*sorted((sz * P, sz * (P - 0.03))), *sorted((sx * X, sx * (X - 0.03)))), 0, H, FER, segs=2)
    ys = (0.14, 0.58, 1.00, 1.42, 1.80)
    for y in ys:
        m.ext(G, "a", ret(y, y + 0.022, -P + 0.004, P - 0.004), -X + 0.005, X - 0.005, FER, tampas="-+", tom=1.4)
    r = m.rnd
    for x, w, h, c in ((-0.42, 0.34, 0.36, "#c9b48a"), (-0.04, 0.32, 0.32, "#d8d0ba"), (0.36, 0.36, 0.30, "#b59a6a")):   # sacos no chao da estante
        fofo(m, (x - w / 2, x + w / 2), (0.162, 0.162 + h), (-0.16, 0.16), 0.07, TIN, (0.01, 0.02, 0.025), cor(c), (0, 1, 0), (4, 4, 4))
        m.placa(Quadro((x, 0, 0.188)), -0.075, 0.075, 0.25, 0.36, 0, TIN, tom=cor(r.choice(("#8d3a30", "#3f6a4a"))))
    x = -X + 0.10                                                                   # latas
    while x < X - 0.09:
        R, h = r.choice(((0.050, 0.115), (0.042, 0.14), (0.065, 0.17)))
        c = r.choice(("#a8322a", "#c98a2e", "#3f6a4a", "#33507a"))
        for k in range(r.choice((1, 2)) if h < 0.15 else 1):
            m.torno((x, 0.602 + k * h, 0.03), [(0, h), (R, h), (R, 0)], BRI, 9, tom=cor("#a9adad"))
            m.torno((x, 0.602 + k * h, 0.03), [(R + 0.0006, h * 0.88), (R + 0.0006, h * 0.12)], TIN, 9, tom=cor(c))
        x += 2 * R + r.uniform(0.012, 0.04)
    for y, alt in ((1.022, 0.36), (1.442, 0.32)):                                   # caixas e pacotes
        x = -X + 0.05
        while x < X - 0.16:
            w, h = r.uniform(0.09, 0.24), alt * r.uniform(0.45, 0.92)
            if x + w > X - 0.04:
                break
            c = r.choice(("#c8b07a", "#b9563f", "#e1d8bf", "#4f7a66", "#d9a03c", "#7d6a52"))
            simples(m, (x, x + w), (y, y + h), (-0.14, 0.12 + r.uniform(0, 0.05)), TIN, cor(c), "y- z-")
            m.placa(Quadro((x + w / 2, 0, 0.1705)), -w * 0.32, w * 0.32, y + h * 0.35, y + h * 0.70, 0, TIN, tom=cor("#eee6d0"))
            x += w + r.uniform(0.008, 0.04)
    simples(m, (-0.50, -0.02), (1.822, 1.99), (-0.17, 0.17), TIN, cor("#a5814f"), "y-")
    m.torno((0.30, 1.822, 0), [(0.150, 0.13), (0.158, 0.132), (0.10, 0)], ACO, 12, tom=0.8)
    m.torno((0.30, 1.822, 0), [(0, 0.03), (0.10, 0.03), (0.152, 0.131)], ACO, 12, tom=0.5)
    return m, [((-X, X), (0, H), (-P, P))], []


@movel("luminaria_fluorescente", False, 0.05)
def fluorescente():
    """Calha de dois tubos, origem no forro. `tubos` separado, para piscar."""
    m, t = Malha("luminaria_fluorescente", semente=233), Malha("tubos", (0, -0.075, 0), 233)
    b = cor("#d5d6d0")
    m.ext(G, "a", [(0, -0.075), (0, 0.075), (-0.035, 0.075), (-0.060, 0.11), (-0.056, 0.114), (-0.030, 0.070), (-0.030, -0.070), (-0.056, -0.114), (-0.060, -0.11), (-0.035, -0.075)], -0.63, 0.63, BRI, tampas="", tom=b, liso=20)
    for s in (-1, 1):
        simples(m, sorted((s * 0.63, s * 0.64)), (-0.075, 0), (-0.08, 0.08), BRI, b)
        for z in (-0.045, 0.045):
            simples(m, sorted((s * 0.63, s * 0.595)), (-0.082, -0.03), (z - 0.014, z + 0.014), BRI, cor("#8d8f8c"), "y+")
            if s > 0:
                t.tubo([(-0.595, -0.062, z), (0.595, -0.062, z)], 0.013, TUBO, 6, tampas=False)
    return [m, t]


@movel("porta_servico", False, 0.09, 0.55)
def servico():
    """Porta pesada pintada, com chapa de aco, barra e mola aerea. Mesma origem e medida da porta_simples (0,9 x 2,1)."""
    m = Malha("porta_servico", semente=235)
    c = cor("#7c8a84")
    f, L, h = FOLGA, 0.9, 2.1
    m.caixa(G, (f, L - f), (PISO, h - f), (-E, 0), TIN, 0.004, eixo="b", segs=4, tom=c)
    for q in (G, Quadro((L, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1))):
        m.moldura(q, 0.10, 0.80, 1.18, 1.98, [(0, 0.0005), (0.006, 0.006), (0.020, 0.006), (0.026, 0.0005)], TIN, tom=tuple(v * 0.9 for v in c), liso=20)
        m.moldura(q, 0.10, 0.80, 0.36, 1.00, [(0, 0.0005), (0.006, 0.006), (0.020, 0.006), (0.026, 0.0005)], TIN, tom=tuple(v * 0.9 for v in c), liso=20)
        m.placa(q, 0.03, 0.87, 0.03, 0.28, 0.0012, ACO, passo=0.5, tom=0.8)
    m.tubo([(0.10, 1.05, 0), (0.10, 1.05, 0.055), (0.80, 1.05, 0.055), (0.80, 1.05, 0)], 0.012, ACO, 7)
    m.caixa(G, (0.80, 0.845), (0.90, 1.12), (0, 0.006), ACO, 0.002, eixo="b", tom=0.7)
    m.torno((0.822, 0.945, 0.006), [(0, 0.001), (0.009, 0.001)], BRI, 7, (0, 0, 1), tom=cor("#141414"))
    # mola aerea
    m.caixa(G, (0.10, 0.36), (1.995, 2.055), (0.002, 0.052), ACO, 0.006, tom=0.6)
    m.tubo([(0.22, 2.062, 0.027), (0.42, 2.066, 0.13), (0.55, 2.070, 0.02)], 0.008, ACO, 5, tom=0.55)
    for y in (0.24, 1.08, 1.88):
        m.torno((0.002, y, 0.005), [(0, 0.056), (0.0075, 0.047), (0.0075, -0.047), (0, -0.056)], FER, 7)
    return m, [((f, L - f), (PISO, h - f), (-E, 0))], []


@movel("limpeza_canto")
def limpeza_canto():
    """Lixeira de pedal, vassoura e balde no canto da porta de servico."""
    m = Malha("limpeza_canto", semente=237)
    m.torno((0.26, 0, 0.02), [(0, 0.57), (0.10, 0.56), (0.165, 0.52), (0.168, 0.50), (0.155, 0.03), (0.155, 0)], ACO, 14, tom=0.9)
    simples(m, (0.21, 0.31), (0.01, 0.025), (0.15, 0.22), BRI, cor("#1f1f1f"), "")
    m.torno((-0.14, 0, 0.06), [(0.125, 0.25), (0.138, 0.255), (0.138, 0.245), (0.10, 0)], BRI, 12, tom=cor("#3f6a8c"))
    m.torno((-0.14, 0, 0.06), [(0, 0.03), (0.098, 0.03), (0.126, 0.25)], BRI, 12, tom=cor("#27455c"), liso=40)
    m.tubo([(-0.27, 0.24, 0.06), (-0.235, 0.12, 0.13), (-0.14, 0.085, 0.19), (-0.045, 0.12, 0.13), (-0.01, 0.24, 0.06)], 0.004, FER, 4)
    m.tubo([(-0.34, 0.17, 0.02), (-0.33, 1.40, -0.145)], 0.0115, TIN, 6, tom=cor("#a87a48"))
    vs = [(-0.34 + sx * a, y, 0.03 + sz * b) for y, a, b in ((0, 0.17, 0.045), (0.13, 0.13, 0.025), (0.19, 0.03, 0.02)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    m.peca(vs, [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(2) for i in range(4)], TIN, (0, 1, 0), cor("#c09a4c"), 30)
    return m, [((-0.45, 0.43), (0, 0.55), (-0.15, 0.2))], []


# ============================================================ sala de jogos

SX, SZ = 1.12, 0.55                          # meia area de jogo
PX, PZ, SY, ST = 1.32, 0.75, 0.765, 0.805     # meia medida de fora, altura do pano e da borda
BURACOS = [(x, z) for z in (-SZ, SZ) for x in (-SX, 0, SX)]


@movel("mesa_sinuca", True, 0.30, 0.45)
def mesa_sinuca():
    m = Malha("mesa_sinuca", semente=241)
    pr = cor("#0b0a09")
    ql = Quadro((0, SY, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    nx, nz = 10, 5
    for i in range(nx):                       # pano gasto no meio e na linha de saida
        for j in range(nz):
            a0, b0 = -SX - 0.02 + 2 * (SX + 0.02) * i / nx, -SZ - 0.02 + 2 * (SZ + 0.02) * j / nz
            u, v = abs(i - 4.5) / 5, abs(j - 2) / 2.5
            k = 1.0 + 0.16 * (1 - u) * (1 - v) + m.rnd.uniform(-0.03, 0.03) + (0.10 if i == 2 else 0)
            m.placa(ql, a0, a0 + 2 * (SX + 0.02) / nx, b0, b0 + 2 * (SZ + 0.02) / nz, 0, FEL, tom=min(1, 0.80 * k))
    m.placa(ql, -SX * 0.5 - 0.002, -SX * 0.5 + 0.002, -SZ, SZ, 0.0008, TIN, tom=cor("#b9c4b4"))
    # tabelas de borracha: seis trechos, com folga nas cacapas
    c = 0.075
    prf = [(SY - 0.001, 0.0), (SY + 0.022, 0.0), (ST - 0.006, 0.012), (ST - 0.004, 0.055)]
    for q, lados in ((Quadro((0, 0, SZ), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), ((-SX + c, -0.062), (0.062, SX - c))), (Quadro((0, 0, -SZ)), ((-SX + c, -0.062), (0.062, SX - c))),
                     (Quadro((SX, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), ((-SZ + c, SZ - c),)), (Quadro((-SX, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), ((-SZ + c, SZ - c),))):
        for a0, a1 in lados:
            # c local negativo = para fora do campo; pontas em angulo
            vs = [q.p(a + s * d * 0.7, y, -d) for a, s in ((a0, -1), (a1, 1)) for y, d in prf]
            n = len(prf)
            m.peca(vs, [(k, k + n, k + n + 1, k + 1) for k in range(n - 1)], FEL, q.a, 0.62, 30)
            m.peca([vs[k] for k in range(n)] + [q.p(a0 - 0.055 * 0.7, SY, -0.055)], [(4, 0, 1, 2, 3)], FEL, tom=0.5)
            m.peca([vs[k + n] for k in range(n)] + [q.p(a1 + 0.055 * 0.7, SY, -0.055)], [(4, 3, 2, 1, 0)], FEL, tom=0.5)
    # borda de madeira
    b = 0.05
    m.moldura(ql, -PX, PX, -PZ, PZ, [(0, ST - SY - 0.13), (0, ST - SY - 0.012), (0.012, ST - SY), (PX - SX - b, ST - SY), (PX - SX - b, 0)], ESC, liso=35)
    # cacapas: disco preto no pano e meia-lua na borda, com aro de latao
    for x, z in BURACOS:
        dx, dz = (math.copysign(1, x) if x else 0), math.copysign(1, z)
        o = (x + dx * 0.022, z + dz * (0.022 if x else 0.038))
        R = 0.062
        ang = math.atan2(dz, dx)
        ab = 1.92 if x else 1.45
        arco = [ang - ab + 2 * ab * k / 9 for k in range(10)]
        m.torno((o[0], SY + 0.0012, o[1]), [(0, 0), (R, 0.0)], BRI, 14, tom=pr)
        P = lambda t, r, y: (o[0] + r * math.cos(t), y, o[1] + r * math.sin(t))
        m.peca([P(ang, 0, ST + 0.0008)] + [P(t, R, ST + 0.0008) for t in arco], [(0, k + 2, k + 1) for k in range(9)], BRI, tom=pr)
        m.tubo([P(t, R + 0.004, ST + 0.002) for t in arco], 0.0065, LAT, 5)
        dv = Vector((dx, 0, dz)).normalized()
        lado = Vector((-dv.z, 0, dv.x))
        for s in ((-1, 1) if x else (0,)):
            pass
    # marcas nas tabelas
    for s in (-1, 1):
        for x in (-0.84, -0.56, -0.28, 0.28, 0.56, 0.84):
            m.torno((x, ST + 0.0006, s * (SZ + 0.13)), [(0, 0), (0.007, 0)], BRI, 6, tom=ESMALTE)
        for z in (-0.275, 0, 0.275):
            m.torno((s * (SX + 0.13), ST + 0.0006, z), [(0, 0), (0.007, 0)], BRI, 6, tom=ESMALTE)
    # corpo
    for s in (-1, 1):
        q = Quadro((0, 0, s * (PZ - 0.05)), (s, 0, 0), (0, 1, 0), (0, 0, s))
        m.placa(q, -PX + 0.05, PX - 0.05, 0.50, ST - 0.13, 0, ESC, passo=0.9, tom=0.85, furos=[(-1.10, -0.06, 0.53, 0.65), (0.06, 1.10, 0.53, 0.65)])
        for a in ((-1.10, -0.06), (0.06, 1.10)):
            almofada(m, q, *a, 0.53, 0.65, 0.95)
        q = Quadro((s * (PX - 0.05), 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0))
        m.placa(q, -PZ + 0.05, PZ - 0.05, 0.50, ST - 0.13, 0, ESC, tom=0.85, furos=[(-0.60, 0.60, 0.53, 0.65)])
        almofada(m, q, -0.60, 0.60, 0.53, 0.65, 0.95)
    m.placa(Quadro((0, ST - 0.13, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -PX, PX, -PZ, PZ, 0, ESC, passo=1.4, tom=0.5)
    m.placa(Quadro((0, 0.50, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -PX + 0.05, PX - 0.05, -PZ + 0.05, PZ - 0.05, 0, ESC, passo=1.4, tom=0.3)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.torno((sx * 1.10, 0, sz * 0.54), [(0.085, 0.50), (0.085, 0.42), (0.055, 0.40), (0.085, 0.33), (0.090, 0.25), (0.045, 0.09), (0.040, 0.07), (0.065, 0.05), (0.065, 0)], ESC, 9, liso=45)
    return m, [((-PX, PX), (0, ST), (-PZ, PZ))], []


BOLAS = {"branca": (-0.62, 0.17, "#ece7d6"), "1": (0.38, -0.22, "#d9a520"), "3": (0.79, 0.30, "#b3291f"), "5": (-0.12, 0.38, "#c8641e"), "6": (0.62, -0.05, "#1f6a42"),
         "8": (0.16, 0.09, "#141414"), "9": (-0.36, -0.30, "#d9a520"), "11": (0.93, -0.36, "#b3291f"), "12": (0.24, 0.42, "#5a3478"), "14": (-0.92, -0.14, "#1f6a42")}


@movel("bolas_sinuca", False, 0.05, 0.4)
def bolas():
    """Bolas da ultima jogada, um no por bola (`bola_branca`, `bola_8`...), origem do no no centro da bola.
    Origem do arquivo: centro da mesa, na altura do pano."""
    R, r = 0.0286, []
    for n, (x, z, k) in BOLAS.items():
        b = Malha("bola_" + n, (x, R, z), 250)
        lados, an = 10, 7
        listra = n in ("9", "11", "12", "14")
        ax = Vector((b.rnd.uniform(-1, 1) + len(n) * 0.3, b.rnd.uniform(-0.6, 0.6), 1.0 if x > 0 else -0.7)).normalized()
        P = lambda i: (R * math.sin(math.pi * i / an) if 0 < i < an else 0, R * math.cos(math.pi * i / an))
        c, w = cor(k), cor("#ece7d6")
        for i in range(an):
            b.torno((x, R, z), [P(i), P(i + 1)], BRI, lados, ax, tom=w if listra and not 2 <= i <= 4 else c, liso=80)
        # normais de esfera, para a emenda dos aneis nao aparecer
        o = Vector((x, R, z))
        b.n = [[(b.v[i] - o).normalized() for i in f] for f in b.f]
        if n != "branca":                    # circulo do numero, virado para cima
            for s, rr, cc in ((1.004, 0.36, w), (1.010, 0.13, cor("#141414"))):
                m_ = Quadro(o + Vector((0.25, 0.95, 0.18)).normalized() * R * s)
                nn = Vector((0.25, 0.95, 0.18)).normalized()
                b.torno(m_.o - nn * R * (1 - math.sqrt(1 - rr * rr)) * 0.4, [(0, 0.0012), (R * rr, 0)], BRI, 7, nn, tom=cc)
        r.append(b)
    return r


@movel("giz", False, 0.02)
def giz():
    m = Malha("giz", semente=251)
    m.caixa(G, (-0.011, 0.011), (0, 0.021), (-0.011, 0.011), TIN, 0.0015, tom=cor("#3a6ea5"))
    m.torno((0, 0.0212, 0), [(0, 0.0), (0.007, 0.0002)], TIN, 7, tom=cor("#274f7a"))
    return m


def um_taco(m, p0, p1, tom):
    """Taco de 1,42 m: cabo escuro, anel, haste clara e ponta azul."""
    a, b = Vector(p0), Vector(p1)
    P = lambda t: a + (b - a) * t
    m.tubo([P(0), P(0.01), P(0.42)], [0.011, 0.0145, 0.0115], BRI, 7, tom=cor(tom))
    m.tubo([P(0.42), P(0.43)], 0.0118, BRI, 7, tampas=False, tom=cor("#d9c9a0"))
    m.tubo([P(0.43), P(0.985)], [0.0112, 0.0066], BRI, 7, tampas=False, tom=cor("#c79a5c"))
    m.tubo([P(0.985), P(1)], [0.0068, 0.0060], BRI, 7, tom=cor("#dfe3e0"))


@movel("taco", False, 0.03)
def taco():
    """Um taco deitado ao longo de X (origem no meio)."""
    m = Malha("taco", semente=252)
    um_taco(m, (-0.71, 0.0145, 0), (0.71, 0.0075, 0), "#4a1f16")
    return m


@movel("taqueira", False, 0.10)
def taqueira():
    """Suporte de parede com cinco tacos; um lugar vazio (o do taco que esta na mesa). Origem no chao, na parede."""
    m = Malha("taqueira", semente=253)
    m.caixa(G, (-0.30, 0.30), (0.28, 0.335), (0, 0.11), ESC, 0.006)
    m.caixa(G, (-0.30, 0.30), (1.28, 1.33), (0, 0.085), ESC, 0.006)
    m.caixa(G, (-0.27, 0.27), (0.335, 1.28), (0, 0.016), ESC, 0.004, eixo="b", segs=2, tom=0.8)
    for i, c in enumerate(("#4a1f16", "#1f2b3a", "#4a1f16", None, "#2b2118", "#3b1a2a")):
        x = -0.225 + 0.09 * i
        m.torno((x, 0.336, 0.062), [(0, 0.0004), (0.019, 0.0004)], BRI, 8, tom=cor("#17100c"))
        if c:
            um_taco(m, (x, 0.337, 0.064), (x, 1.755, 0.050), c)
    simples(m, (-0.27, -0.21), (1.33, 1.345), (0.02, 0.07), BRI, cor("#2a2a2a"), "y-")
    return m


@movel("luminaria_sinuca", False, 0.10, 0.35)
def luminaria_sinuca():
    """Origem no forro. Barra de latao com tres cupulas verdes; a borda de baixo fica a 1,72 m do chao."""
    m, l = Malha("luminaria_sinuca", semente=255), Malha("lampadas", (0, -1.12, 0), 255)
    Y = -0.93
    m.tubo([(-0.88, Y, 0), (0.88, Y, 0)], 0.013, LAT, 7)
    for s in (-1, 1):
        m.torno((s * 0.88, Y, 0), [(0, 0.026), (0.020, 0.014), (0.022, 0), (0.012, -0.014)], LAT, 7, (s, 0, 0))
        m.tubo([(s * 0.44, Y, 0), (s * 0.44, -0.02, 0)], 0.006, LAT, 5, tampas=False)
        m.torno((s * 0.44, 0, 0), [(0.045, 0), (0.040, -0.018), (0, -0.024)], LAT, 9)
    vd = cor("#1f5a3c")
    for x in (-0.66, 0, 0.66):
        m.torno((x, Y, 0), [(0.012, 0.0), (0.030, -0.02), (0.034, -0.05)], LAT, 8)
        pf = [(0.034, -0.05), (0.085, -0.075), (0.155, -0.15), (0.185, -0.235), (0.190, -0.25)]
        m.torno((x, Y, 0), pf, BRI, 14, tom=vd)
        n = len(pf)
        k = [(r - 0.004, y - 0.002) for r, y in pf]
        dentro = Malha("x")
        dentro.torno((x, Y, 0), k, BRI, 14)
        m.peca(dentro.v, [f[::-1] for f in dentro.f], BRI, tom=cor("#efe9d2"), liso=60)
        l.torno((x, Y, 0), [(0, -0.09), (0.030, -0.11), (0.045, -0.155), (0.032, -0.195), (0, -0.21)], "mat_lampada", 9)
    return [m, l]


@movel("alvo_dardos", False, 0.05, 0.4)
def alvo():
    """Alvo de cortica com dardos. O no `alvo` sai da parede e descobre `passagem` (buraco com cabos)."""
    a, p = Malha("alvo", (0, 0, 0), 257), Malha("passagem", (0, 0, 0), 258)
    p.placa(G, -0.12, 0.12, -0.13, 0.11, 0.0008, TIN, tom=cor("#0c0a08"))
    for (x0, x1, y0, y1) in ((-0.135, 0.13, 0.105, 0.125), (-0.13, 0.14, -0.15, -0.125), (-0.14, -0.115, -0.14, 0.12), (0.115, 0.135, -0.135, 0.115)):
        p.caixa(G, (x0, x1), (y0, y1), (0, 0.006), TIN, 0.002, tom=cor("#8a7a62"))
    for x, c, r in ((-0.06, "#2a2a2c", 0.011), (-0.025, "#5a2320", 0.009), (0.012, "#2a2a2c", 0.013), (0.05, "#8a8478", 0.008)):
        p.tubo([(x, 0.105, 0.002), (x + 0.012, 0.03, 0.010), (x - 0.006, -0.05, 0.009), (x + 0.004, -0.128, 0.002)], r * 0.8, TIN, 5, tampas=False, tom=cor(c))
    n = 20                                    # furos de dardo em volta
    for _ in range(26):
        t, d = p.rnd.uniform(0, math.tau), p.rnd.uniform(0.29, 0.50)
        x, y, r = d * math.cos(t), d * math.sin(t), p.rnd.uniform(0.0022, 0.0040)
        p.placa(G, x - r, x + r, y - r, y + r, 0.0008, TIN, tom=cor("#5a4c3a"))
    z = 0.042
    a.torno((0, 0, 0), [(0.215, z), (0.232, z - 0.004), (0.232, 0.012), (0.225, 0.007)], TIN, 28, (0, 0, 1), tom=cor("#1a1715"))
    P = lambda r, t: (r * math.cos(t), r * math.sin(t), z)
    pr, cr, vm, vd = cor("#1b1916"), cor("#d8c8a0"), cor("#a5302a"), cor("#2c6a48")
    for i in range(n):
        t0, t1 = (i - 0.5) * math.tau / n, (i + 0.5) * math.tau / n
        for r0, r1, c in ((0.170, 0.215, cor("#211d1a")), (0.162, 0.170, vm if i % 2 else vd), (0.107, 0.162, pr if i % 2 else cr), (0.099, 0.107, vm if i % 2 else vd), (0.016, 0.099, pr if i % 2 else cr)):
            a.peca([P(r0, t0), P(r1, t0), P(r1, t1), P(r0, t1)], [(0, 1, 2, 3)], TIN, tom=c)
    a.torno((0, 0, z), [(0, 0.0006), (0.007, 0.0006)], TIN, 8, (0, 0, 1), tom=vm)
    a.torno((0, 0, z), [(0.007, 0.0005), (0.016, 0.0005)], TIN, 12, (0, 0, 1), tom=vd)
    for i in range(n):                        # numeros viram tracos claros na borda
        t = i * math.tau / n
        q = Quadro((0.192 * math.cos(t), 0.192 * math.sin(t), z + 0.0008), (math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1))
        a.placa(q, -0.010, 0.010, -0.005, 0.005, 0, TIN, tom=cor("#cfc6b0"))
    for x, y, dx, dy, c in ((0.022, 0.105, 0.02, 0.03, "#a5302a"), (-0.05, -0.03, -0.03, 0.02, "#d9a520"), (0.10, -0.06, 0.02, -0.02, "#a5302a")):
        o, d = Vector((x, y, z)), Vector((dx, dy, 0.115))
        a.tubo([o, o + d * 0.32], [0.0012, 0.0030], TIN, 4, tom=cor("#8a8c8e"))
        a.tubo([o + d * 0.32, o + d * 0.75], [0.0045, 0.0035], TIN, 5, tom=cor("#b89a4a"))
        e = o + d * 0.72
        f = o + d * 1.25
        for u in (Vector((0.017, 0, 0)), Vector((0, 0.017, 0))):
            a.peca([e, f + u, f, f - u], [(0, 1, 2, 3), (3, 2, 1, 0)], TIN, tom=cor(c))
    return [a, p]


@movel("placar", False, 0.05)
def placar():
    m = Malha("placar", semente=259)
    m.moldura(G, -0.52, 0.52, -0.215, 0.215, [(0, 0), (0, 0.018), (0.004, 0.022), (0.026, 0.022), (0.030, 0.008)], ESC, liso=30)
    m.peca([(-0.492, -0.187, 0.009), (0.492, -0.187, 0.009), (0.492, 0.187, 0.009), (-0.492, 0.187, 0.009)], [(0, 1, 2, 3)], JOG, uv=[(0.002, 0.503), (0.998, 0.503), (0.998, 0.997), (0.002, 0.997)])
    m.ext(G, "a", [(-0.215, 0), (-0.215, 0.055), (-0.200, 0.057), (-0.205, 0.0)], -0.30, 0.30, ESC, tampas="-+")
    simples(m, (-0.10, -0.03), (-0.204, -0.194), (0.030, 0.040), ESC, 1.0, "y-")
    return m


@movel("fotos_vitoria", False, 0.05)
def fotos_vitoria():
    """Hospedes comemorando (duas molduras)."""
    m = Malha("fotos_vitoria", semente=260)
    for x, y, k in ((-0.27, 0.03, 0), (0.28, -0.02, 1)):
        l, a = 0.46, 0.37
        m.moldura(G, x - l / 2, x + l / 2, y - a / 2, y + a / 2, [(0, 0), (0, 0.016), (0.004, 0.020), (0.018, 0.018), (0.022, 0.008)], ESC, tom=0.85, liso=40)
        m.placa(G, x - l / 2 + 0.022, x + l / 2 - 0.022, y - a / 2 + 0.022, y + a / 2 - 0.022, 0.007, "mat_papel", tom=0.92)
        u, w, h = 0.5 * k, l / 2 - 0.045, a / 2 - 0.045
        m.peca([(x - w, y - h, 0.0078), (x + w, y - h, 0.0078), (x + w, y + h, 0.0078), (x - w, y + h, 0.0078)], [(0, 1, 2, 3)], JOG, uv=[(u + 0.004, 0.004), (u + 0.496, 0.004), (u + 0.496, 0.496), (u + 0.004, 0.496)])
    return m


@movel("estante_jogos")
def estante_jogos():
    """Jogos de tabuleiro em cima; embaixo o armario (`porta_e`, `porta_d`) com `lanterna` e pilhas. `jogo_memoria` sai."""
    m = Malha("estante_jogos", semente=261)
    X, P, H, A = 0.75, 0.20, 1.92, 0.78
    m.placa(Quadro((0, 0, -P + 0.012)), -X, X, 0, H - 0.04, 0, ESC, passo=0.8, tom=0.65)
    for s in (-1, 1):
        a = sorted((s * X, s * (X - 0.028)))
        m.ext(G, "b", ret(-P, P - 0.02, *a, 0.004), 0, H - 0.04, ESC, segs=3, tom=m.tom(0.08))
    m.caixa(G, (-X - 0.03, X + 0.03), (H - 0.04, H), (-P, P + 0.02), ESC, 0.008, segs=2)
    m.caixa(G, (-X - 0.01, X + 0.01), (A - 0.03, A), (-P, P + 0.01), ESC, 0.006, segs=2)
    m.ext(G, "a", ret(0, 0.09, P - 0.05, P - 0.03), -X + 0.028, X - 0.028, ESC, tom=0.85)
    m.ext(G, "a", ret(0.09, 0.11, -P + 0.012, P - 0.025), -X + 0.028, X - 0.028, ESC, tom=0.8)
    ys = (A, 1.15, 1.52)
    for y in ys[1:]:
        m.ext(G, "a", ret(y - 0.022, y, -P + 0.012, P - 0.03, (0, 0.003, 0.003, 0)), -X + 0.028, X - 0.028, ESC, segs=2, tom=m.tom(0.1))
    r = m.rnd
    pal = ("#a8322a", "#2f5a7a", "#3f6a4a", "#c98a2e", "#6a3f6a", "#d8c9a0", "#23302f", "#b8562f")

    def caixa_jogo(x, y, w, h, p, c):
        z = P - 0.055 - r.uniform(0, 0.03)
        simples(m, (x, x + w), (y, y + h), (z - p, z), TIN, cor(c, r.uniform(0.8, 1.1)), "y- z-")
        q = Quadro((x, y, z + 0.0006))
        if w > h:                           # deitada: faixa com o nome
            m.placa(q, w * 0.12, w * 0.62, h * 0.22, h * 0.78, 0, TIN, tom=cor(r.choice(("#e8dcb8", "#1d1a18", "#d9b23c"))))
        else:
            m.placa(q, w * 0.2, w * 0.8, h * 0.30, h * 0.85, 0, TIN, tom=cor(r.choice(("#e8dcb8", "#1d1a18", "#d9b23c"))))
    for n, y in enumerate(ys):
        x, topo = -X + 0.05, (ys[n + 1] - 0.03 if n < 2 else H - 0.06)
        while x < X - 0.12:
            if n == 1 and -0.02 < x + 0.2 and x < 0.24:      # vao do jogo da memoria
                x = 0.27
                continue
            if r.random() < 0.55 and x + 0.36 < X - 0.03 and not (n == 1 and x < 0 and x + 0.36 > -0.02):
                yy, w = y, r.uniform(0.28, 0.35)
                while yy < topo - 0.10 and yy - y < 0.24:
                    h = r.uniform(0.035, 0.065)
                    caixa_jogo(x + r.uniform(0, 0.02), yy, w - r.uniform(0, 0.03), h, 0.26, r.choice(pal))
                    yy += h
                x += w + 0.05
            else:
                w = r.uniform(0.035, 0.065)
                caixa_jogo(x, y, w, min(r.uniform(0.22, 0.29), topo - y - 0.02), 0.24, r.choice(pal))
                x += w + 0.002
    j = Malha("jogo_memoria", (0.11, ys[1], P - 0.03), 262)
    y = ys[1] + 0.0005
    simples(j, (0.0, 0.22), (y, y + 0.055), (P - 0.23, P - 0.012), TIN, cor("#d8c9a0"), "y-")
    j.placa(Quadro((0, 0, P - 0.0114)), 0.02, 0.20, y + 0.010, y + 0.045, 0, TIN, tom=cor("#7a2f4a"))
    for i in range(5):                       # pecas na tampa
        j.placa(Quadro((0, y + 0.0556, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), 0.018 + 0.038 * i, 0.048 + 0.038 * i, -P + 0.05, -P + 0.08, 0, TIN, tom=cor(("#2f5a7a", "#a8322a", "#3f6a4a", "#c98a2e", "#6a3f6a")[i]))
        j.placa(Quadro((0, y + 0.0556, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), 0.018 + 0.038 * i, 0.048 + 0.038 * i, -P + 0.10, -P + 0.13, 0, TIN, tom=cor(("#c98a2e", "#6a3f6a", "#2f5a7a", "#a8322a", "#3f6a4a")[i]))
    ps = []
    for nome, s in (("porta_e", -1), ("porta_d", 1)):
        d = Malha(nome, (s * (X - 0.03), 0.11, P - 0.03), 263)
        a = sorted((s * 0.002, s * (X - 0.032)))
        b0, b1 = 0.113, A - 0.033
        q = Quadro((0, 0, P - 0.012))
        d.caixa(G, a, (b0, b1), (P - 0.032, P - 0.030), ESC, 0, eixo="b", tom=0.5)
        d.moldura(q, *a, b0, b1, [(0, -0.018), (0, -0.003), (0.003, 0)], ESC, tom=0.9, liso=20)
        d.placa(q, a[0] + 0.003, a[1] - 0.003, b0 + 0.003, b1 - 0.003, 0, ESC, furos=[(a[0] + 0.075, a[1] - 0.075, b0 + 0.075, b1 - 0.075)], tom=1.0)
        almofada(d, q, a[0] + 0.075, a[1] - 0.075, b0 + 0.075, b1 - 0.075, 1.0)
        puxador(d, q, s * 0.036, 0.46, 0, ESC)
        ps.append(d)
    t = Malha("lanterna", (0.28, 0.11, 0.02), 264)
    t.torno((0.28, 0.137, 0.02), [(0, 0.115), (0.025, 0.115), (0.026, 0.075), (0.017, 0.05), (0.017, -0.09), (0, -0.092)], BRI, 9, (1, 0, 0.35), tom=cor("#b3291f"))
    t.torno((0.28, 0.137, 0.02), [(0, 0.1155), (0.021, 0.1156)], BRI, 9, (1, 0, 0.35), tom=cor("#e8e6da"))
    for k in range(4):
        t.torno((0.10 + 0.022 * k, 0.1105, 0.05), [(0, 0.052), (0.004, 0.052), (0.004, 0.050), (0.0072, 0.050), (0.0072, 0.0)], BRI, 7, tom=cor("#c98a2e"))
    return [m, j] + ps + [t], [((-X, X), (0, H), (-P, P))], []


@movel("caixa_som", False, 0.05)
def caixa_som():
    """Caixinha bluetooth do Gustavo. `led` separado (azul, funciona na bateria)."""
    m, l = Malha("caixa_som", semente=265), Malha("led", (0.055, 0.0835, 0.018), 265)
    m.torno((0, 0.044, 0), [(0, 0.100), (0.030, 0.100), (0.040, 0.092), (0.042, 0.080), (0.042, -0.080), (0.040, -0.092), (0.030, -0.100), (0, -0.100)], TIN, 14, (1, 0, 0), tom=cor("#2a2d30"))
    for s in (-1, 1):
        m.torno((s * 0.082, 0.044, 0), [(0.0425, 0.004), (0.0435, 0), (0.0425, -0.004)], BRI, 14, (1, 0, 0), tom=cor("#c8641e"))
        m.torno((s * 0.1003, 0.044, 0), [(0, 0.0005), (0.024, 0.0004)], BRI, 12, (s, 0, 0), tom=cor("#7a7d80"))
        simples(m, sorted((s * 0.06, s * 0.045)), (0, 0.008), (-0.025, 0.025), BRI, cor("#17181a"), "y+")
    for k in range(3):
        simples(m, (-0.045 + 0.028 * k, -0.027 + 0.028 * k), (0.083, 0.088), (-0.006, 0.006), BRI, cor("#8a8d90"), "y-")
    m.tubo([(-0.098, 0.05, 0), (-0.125, 0.045, 0.01), (-0.13, 0.012, 0.02), (-0.11, 0.003, 0.03)], 0.0025, BRI, 4, tom=cor("#c8641e"))
    l.torno((0.055, 0.0825, 0.012), [(0, 0.0035), (0.0035, 0.002), (0.0035, 0)], LED, 7, (0, 1, 0.3))
    return [m, l]


@movel("mesa_bistro")
def mesa_bistro():
    m = Malha("mesa_bistro", semente=267)
    m.torno((0, 0, 0), [(0, 1.05), (0.300, 1.05), (0.310, 1.042), (0.310, 1.022), (0.290, 1.012), (0, 1.012)], CLA, 18, liso=35)
    m.torno((0, 0, 0), [(0.10, 1.012), (0.032, 0.97), (0.028, 0.16), (0.045, 0.10), (0.20, 0.03), (0.21, 0.0)], FER, 12, liso=40)
    m.torno((0, 0.32, 0), [(0.150, 0.008), (0.158, 0.0), (0.150, -0.008), (0.142, 0.0), (0.150, 0.008)], FER, 14)
    for k in range(4):
        t = k * math.pi / 2 + 0.4
        m.tubo([(0.028 * math.cos(t), 0.32, 0.028 * math.sin(t)), (0.146 * math.cos(t), 0.32, 0.146 * math.sin(t))], 0.006, FER, 4, tampas=False)
    return m, [((-0.27, 0.27), (0, 1.05), (-0.27, 0.27))], []


@movel("banqueta")
def banqueta():
    m = Malha("banqueta", semente=268)
    m.torno((0, 0, 0), [(0, 0.752), (0.13, 0.755), (0.165, 0.745), (0.172, 0.725), (0.160, 0.705), (0, 0.705)], COURO, 14, liso=60)
    for k in range(4):
        t = k * math.pi / 2 + math.pi / 4
        c, s = math.cos(t), math.sin(t)
        m.tubo([(0.115 * c, 0.708, 0.115 * s), (0.185 * c, 0, 0.185 * s)], [0.017, 0.013], ESC, 6)
    r = 0.153
    for y, k in ((0.27, 0.158), (0.29, 0.156)):
        for a in ((0, 2) if y < 0.28 else (1, 3)):
            t0, t1 = a * math.pi / 2 + math.pi / 4, (a + 1) * math.pi / 2 + math.pi / 4
            m.tubo([(k * math.cos(t0), y, k * math.sin(t0)), (k * math.cos(t1), y, k * math.sin(t1))], 0.010, ESC, 5, tampas=False)
    return m, [((-0.15, 0.15), (0, 0.75), (-0.15, 0.15))], []


@movel("cervejas", False, 0.08)
def cervejas():
    """Tres garrafas e dois copos em cima da mesa alta."""
    m, v = Malha("cervejas", semente=269), Malha("copos", semente=269)
    for x, z, cheia in ((-0.13, -0.08, 1), (-0.06, -0.14, 1), (0.13, 0.09, 0)):
        m.torno((x, 0, z), [(0, 0.243), (0.0135, 0.243), (0.0125, 0.20), (0.016, 0.175), (0.030, 0.135), (0.0305, 0.0)], BRI, 9, tom=cor("#4a2712"))
        m.torno((x, 0, z), [(0.0309, 0.105), (0.0309, 0.035)], TIN, 9, tom=cor("#d9b23c"))
        m.torno((x, 0, z), [(0.0312, 0.082), (0.0312, 0.058)], TIN, 9, tom=cor("#8d2a22"))
        if cheia:
            m.torno((x, 0.243, z), [(0, 0.006), (0.0145, 0.005), (0.0155, -0.002)], BRI, 8, tom=cor("#c9a84a"))
    for x, z, h in ((0.02, 0.16, 0.055), (0.18, -0.06, 0.018)):
        m.torno((x, 0, z), [(0, 0.0014), (0.046, 0.001)], TIN, 10, tom=cor("#b59a6a"))
        m.torno((x, 0.0016, z), [(0, h), (0.0265, h), (0.025, 0.002)], BRI, 9, tom=cor("#c98a2e"))
        m.torno((x, 0.0016, z), [(0, h + 0.006), (0.0265, h + 0.0045), (0.0268, h)], BRI, 9, tom=cor("#efe6cc"))
        v.torno((x, 0.0016, z), [(0.033, 0.125), (0.026, 0.0)], "mat_vidro", 9, liso=80)
    return [m, v]


# Menos desenhos: materiais parecidos da mesma peca viram um so, com a cor levada para o vertice.
JUNTAR = {"bancada_pia": {TIN: BRI}, "bancada_gaveta": {CLA: BRI}, "mesa_preparo": {TIN: BRI}, "preparo": {TIN: BRI, ACO: BRI}, "prateleira_temperos": {TIN: BRI},
          "quadro_funcionarios": {BRI: ACO}, "estante_mantimentos": {BRI: TIN, ACO: TIN}, "porta_servico": {BRI: ACO, FER: ACO}, "limpeza_canto": {TIN: BRI, FER: BRI, ACO: BRI},
          "radio_branco": {ACO: BRI}, "panelas_fogao": {ACO: BRI, TIN: BRI}, "cervejas": {TIN: BRI}, "caixa_som": {TIN: BRI}, "mesa_sinuca": {TIN: BRI}}


def juntar(nome, f):
    def nova():
        r = f()
        ms = r[0] if isinstance(r, tuple) else r
        for m in ms if isinstance(ms, list) else [ms]:
            for k, velho in enumerate(m.m):
                novo = JUNTAR[nome].get(velho)
                if novo:
                    a, b = MATERIAIS[velho][0], MATERIAIS[novo][0]
                    t = m.t[k] if isinstance(m.t[k], tuple) else (m.t[k],) * 3
                    m.m[k], m.t[k] = novo, tuple(min(1.0, x * y / z) for x, y, z in zip(t, a, b))
        return r
    return nova


for _n in JUNTAR:
    M.FEITOS[_n] = (juntar(_n, M.FEITOS[_n][0]), *M.FEITOS[_n][1:])


if __name__ == "__main__":
    for n in sys.argv[1:] or list(M.FEITOS):
        fazer(n)
