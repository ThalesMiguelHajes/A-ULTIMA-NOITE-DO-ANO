"""Pecas da area de servico e da casa de maquinas. Uso: python arq_moveis3.py [nome ...]

Convencoes de arq_moveis.py. Decalques de chao (mancha, pegadas, pocas) ficam de 1 a 4 mm acima do piso.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arq_moveis2 as M2  # noqa: E402
from arq_moveis2 import *  # noqa: E402,F403
from arq_comodos import tom_chao  # noqa: E402

M = M2.M
M.FEITOS.clear()
PAP = "mat_ext_papeis"
PRETO, FERRUGEM, CROMO = cor("#1a1a1a"), cor("#7a4326"), cor("#b9bcbc")
CHAO = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
esc = lambda c, k: tuple(x * k for x in c)


def borrao(m, q, x, y, rx, ry, c, mat, tom, n=16, irr=0.25, fase=None, pontas=0.0):
    """Mancha irregular (leque) no plano A, B de q."""
    f = m.rnd.uniform(0, 6.3) if fase is None else fase
    vs = [q.p(x, y, c)]
    for k in range(n):
        t = math.tau * k / n
        d = 1 + irr * (0.6 * math.sin(2 * t + f) + 0.4 * math.sin(5 * t + 2 * f)) + m.rnd.uniform(-irr, irr) * 0.35 + (pontas if k % 5 == 0 else 0)
        vs.append(q.p(x + rx * d * math.cos(t), y + ry * d * math.sin(t), c))
    m.peca(vs, [(0, k + 1, (k + 1) % n + 1) for k in range(n)], mat, tom=tom)


# ==================================================================== portas

def batente(m, esp, dos_dois, tom, L=0.9, h=2.1):
    """Quadro de ferro dentro do vao, com soleira e sem encosto (a folha passa pelo vao ao abrir); guarnicao atras (e na frente, se dos_dois)."""
    m.moldura(G, 0, L, -0.02, h, [(0.002, 0.0), (0.002, -esp)], TIN, "esd", tom=tom, liso=20)
    pf = [(0, 0), (0, 0.016), (0.005, 0.020), (0.057, 0.020), (0.062, 0.015), (0.062, -0.003)]
    lados = [Quadro((L, 0, -esp), (-1, 0, 0), (0, 1, 0), (0, 0, -1))] + ([G] if dos_dois else [])
    for q in lados:
        m.moldura(q, -0.06, L + 0.06, -0.08, h + 0.06, pf, TIN, "esd", tom=tom, liso=20)
    m.ext(G, "a", [(0.0, -esp - 0.02), (0.0072, -esp), (0.0072, -0.004), (0, 0.012 if dos_dois else 0.006)], 0.002, L - 0.002, ACO, fechado=False, tom=0.55)


def porta(nome, folha_, esp, dos_dois, tom, juntar_):
    def f():
        limpar()
        b, d = Malha("batente", semente=401), Malha("folha", semente=402)
        batente(b, esp, dos_dois, tom)
        folha_(d)
        for m in (b, d):
            for k, v in enumerate(m.m):
                if v in juntar_:
                    m.t[k] = tuple(min(1, x * y / z) for x, y, z in zip(m.t[k] if isinstance(m.t[k], tuple) else (m.t[k],) * 3, MATERIAIS[v][0], MATERIAIS[juntar_[v]][0]))
                    m.m[k] = juntar_[v]
        oclusao([b, d], chao=False, alcance=0.09, forca=0.5)
        b.objeto()
        o = d.objeto()
        colisao("col_folha", (FOLGA, 0.9 - FOLGA), (PISO, 2.1 - FOLGA), (-E, 0), o)
        exportar(nome + ".glb")
        print(f"== {nome:22s}{b.triangulos() + d.triangulos():6d} tri  desenhos {sum(len(set(m.m)) for m in (b, d))}")
    return f


def folha_servico(m):
    """Porta pesada pintada, com chapa de aco, barra e mola aerea."""
    c = cor("#7c8a84")
    f, L, h = FOLGA, 0.9, 2.1
    m.caixa(G, (f, L - f), (PISO, h - f), (-E, 0), TIN, 0.004, eixo="b", segs=4, tom=c)
    for q in (G, Quadro((L, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1))):
        for b0, b1 in ((1.18, 1.98), (0.36, 1.00)):
            m.moldura(q, 0.10, 0.80, b0, b1, [(0, 0.0005), (0.006, 0.006), (0.020, 0.006), (0.026, 0.0005)], TIN, tom=esc(c, 0.9), liso=20)
        m.placa(q, 0.03, 0.87, 0.03, 0.28, 0.0012, ACO, passo=0.5, tom=0.8)
    m.tubo([(0.10, 1.05, 0), (0.10, 1.05, 0.055), (0.80, 1.05, 0.055), (0.80, 1.05, 0)], 0.012, ACO, 7)
    m.caixa(G, (0.80, 0.845), (0.90, 1.12), (0, 0.006), ACO, 0.002, eixo="b", tom=0.7)
    m.torno((0.822, 0.945, 0.006), [(0, 0.001), (0.009, 0.001)], BRI, 7, (0, 0, 1), tom=cor("#141414"))
    # do lado do corredor: macaneta de alavanca
    m.caixa(G, (0.80, 0.845), (0.95, 1.12), (-E - 0.006, -E), ACO, 0.002, eixo="b", tom=0.7)
    m.tubo([(0.822, 1.06, -E), (0.822, 1.06, -E - 0.05), (0.70, 1.055, -E - 0.052)], 0.009, ACO, 6, tom=0.85)
    m.caixa(G, (0.10, 0.36), (1.995, 2.055), (0.002, 0.052), ACO, 0.006, tom=0.6)
    m.tubo([(0.22, 2.062, 0.027), (0.42, 2.066, 0.13), (0.55, 2.070, 0.02)], 0.008, ACO, 5, tom=0.55)
    for y in (0.24, 1.08, 1.88):
        m.torno((0.002, y, 0.005), [(0, 0.056), (0.0075, 0.047), (0.0075, -0.047), (0, -0.056)], FER, 7)


def folha_maquinas(m):
    """Chapa de ferro pintada de amarelo-ocre, gasta: reforcos em Z, veneziana embaixo, ferrugem, trinco de alavanca."""
    c = cor("#8f7a42")
    f, L, h = FOLGA, 0.9, 2.1
    costas = Quadro((L, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    m.caixa(G, (f, L - f), (PISO, h - f), (-E, 0), TIN, 0.003, eixo="b", segs=5, tom=c)
    for q, frente in ((G, True), (costas, False)):
        m.moldura(q, 0.03, L - 0.03, 0.035, h - 0.03, [(0, 0.0004), (0.002, 0.007), (0.043, 0.007), (0.045, 0.0004)], TIN, tom=esc(c, 0.93), liso=20)
        m.caixa(q, (0.075, L - 0.075), (1.02, 1.065), (0, 0.007), TIN, 0.0015, tom=esc(c, 0.93))
        if frente:                             # travessa inclinada
            a, b = (0.09, 1.10), (0.80, 2.00)
            d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
            m.caixa(Quadro((a[0], a[1], 0), d, (-d.y, d.x, 0), (0, 0, 1)), (0, math.hypot(b[0] - a[0], b[1] - a[1])), (-0.022, 0.022), (0, 0.0065), TIN, 0.0015, tom=esc(c, 0.9))
        for k in range(8):                     # veneziana
            y = 0.40 + 0.055 * k
            m.ext(q, "a", [(y + 0.030, 0.0004), (y, 0.014), (y - 0.004, 0.012), (y - 0.002, 0.0004)], 0.18, 0.72, TIN, fechado=False, tampas="", tom=esc(c, 0.8), liso=20)
        for _ in range(9):                     # tinta solta e ferrugem, mais embaixo
            x, y = m.rnd.uniform(0.09, 0.81), 0.10 + 1.9 * m.rnd.random() ** 1.7
            if 0.34 < y < 0.86 and 0.14 < x < 0.76:
                x = m.rnd.choice((0.115, 0.79))
            borrao(m, q, x, y, m.rnd.uniform(0.015, 0.05), m.rnd.uniform(0.02, 0.07), 0.0010, TIN, esc(FERRUGEM, m.rnd.uniform(0.7, 1.1)), 9, 0.4)
        for x in (0.052, L - 0.052):           # ferrugem na barra de baixo
            borrao(m, q, x, 0.07, 0.020, 0.030, 0.0078, TIN, esc(FERRUGEM, 0.8), 8, 0.2)
        x = 0.822 if frente else L - 0.822
        s = -1 if frente else 1
        m.caixa(q, (x - 0.024, x + 0.024), (0.86, 1.00), (0.006, 0.013), ACO, 0.002, eixo="b", tom=0.55)
        m.tubo([q.p(x, 0.95, 0.012), q.p(x, 0.95, 0.055), q.p(x + s * 0.125, 0.94, 0.060)], [0.010, 0.010, 0.012], ACO, 6, tom=0.7)
    for y in (0.24, 1.08, 1.86):
        m.torno((0.002, y, 0.006), [(0, 0.062), (0.009, 0.052), (0.009, -0.052), (0, -0.062)], ACO, 7, tom=0.4)


# ================================================================== corredor

def pano(m, q, x0, x1, topo, base, c, listra=None):
    """Pano dobrado sobre o arame: frente e verso, com ondas."""
    n = 6
    for lado, y1, k in ((1, base, 1.0), (-1, base + 0.16, 0.8)):
        vs = []
        for j, y in enumerate((topo + 0.004, topo - 0.03, (topo + y1) / 2, y1)):
            for i in range(n + 1):
                o = (0.0 if j == 0 else 0.010 + 0.018 * (j - 1)) + (0.010 * j / 2) * math.sin(i * 2.1 + x0 * 9 + lado)
                vs.append(q.p(x0 + (x1 - x0) * (i / n) + 0.008 * j * math.sin(i + x0 * 5), y + 0.012 * math.sin(i * 1.7) * (j == 3), lado * o))
        w = n + 1
        fs = [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(3) for i in range(n)]
        if lado < 0:
            fs = [f[::-1] for f in fs]
        m.peca(vs, fs + [f[::-1] for f in fs], TIN, q.b, esc(c, k), 70)
        if listra:
            for j0, j1 in ((0.72, 0.78), (0.84, 0.87)):
                a, b = 2 * w, 3 * w
                P = lambda i, t: vs[a + i] + (vs[b + i] - vs[a + i]) * t + q.c * (0.0015 * lado)
                for i in range(n):
                    g = [P(i, j0), P(i, j1), P(i + 1, j1), P(i + 1, j0)]
                    m.peca(g, [(0, 1, 2, 3) if lado > 0 else (3, 2, 1, 0)], TIN, tom=esc(listra, k))


def trapo(m, x0, x1, y, z0, z1, h, mat, c, n=6):
    """Trapo largado: monte de dobras com beira irregular."""
    f = m.rnd.uniform(0, 6)
    vs = []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1
            e = 1 - max(abs(u), abs(v))
            a = u * math.sqrt(1 - v * v / 2.3) * (1 + 0.14 * math.sin(5 * v + f))
            b = v * math.sqrt(1 - u * u / 2.3) * (1 + 0.14 * math.sin(4 * u + 2 * f))
            alto = 0 if e < 1e-6 else h * (0.35 + 0.65 * e ** 0.5) * (0.62 + 0.38 * math.sin(4.2 * u + 2.5 * v + f) * math.cos(3.7 * v - 1.5 * u + f)) + 0.003
            vs.append(((x0 + x1) / 2 + a * (x1 - x0) / 2, y + alto, (z0 + z1) / 2 - b * (z1 - z0) / 2))
    w = n + 1
    m.peca(vs, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(n) for i in range(n)], mat, tom=c, liso=50)


@movel("varal", False, 0.12)
def varal():
    """Varal de parede: duas maos francesas, tres arames e panos de prato pingando. Origem no chao, na parede; corre em X."""
    m, p = Malha("varal", semente=411), Malha("pocas", semente=412)
    X, Y = 1.30, 1.98
    for s in (-1, 1):
        x = s * X
        m.ext(Quadro(), "a", ret(Y - 0.012, Y + 0.012, 0, 0.46), x - 0.008, x + 0.008, TIN, tampas="-+", tom=cor("#6a6f6c"))
        m.tubo([(x, Y - 0.24, 0.006), (x, Y - 0.01, 0.34)], 0.007, TIN, 5, tom=cor("#6a6f6c"))
        m.caixa(G, (x - 0.02, x + 0.02), (Y - 0.30, Y + 0.05), (0, 0.006), TIN, 0.002, eixo="b", tom=cor("#6a6f6c"))
    for z in (0.16, 0.29, 0.42):
        m.tubo([(-X, Y + 0.012, z), (0, Y - 0.012, z), (X, Y + 0.012, z)], 0.0016, TIN, 4, tampas=False, tom=cor("#b8bab6"))
    for z, x0, x1, base, c, l in ((0.42, -1.12, -0.64, 1.36, "#d6cfbb", "#9c4a3e"), (0.42, -0.50, -0.04, 1.30, "#c8cdbf", "#4a6f86"), (0.42, 0.28, 0.74, 1.40, "#d9d2bf", None),
                                  (0.29, -0.86, -0.36, 1.33, "#b9b39d", "#5a7a55"), (0.29, 0.02, 0.50, 1.34, "#cfc4a4", "#9c4a3e"), (0.29, 0.66, 1.12, 1.31, "#d2d0c4", "#4a6f86")):
        pano(m, Quadro((0, 0, z)), x0, x1, Y - 0.004, base, cor(c), cor(l) if l else None)
        for x in (x0 + 0.05, x1 - 0.05):
            simples(m, (x - 0.006, x + 0.006), (Y - 0.035, Y + 0.022), (z - 0.009, z + 0.009), TIN, cor("#b58a5a"))
    for x, z, rx, rz in ((-0.78, 0.40, 0.17, 0.12), (-0.24, 0.44, 0.13, 0.10), (0.30, 0.34, 0.15, 0.09), (0.86, 0.32, 0.20, 0.13), (0.55, 0.52, 0.06, 0.05)):
        borrao(p, CHAO, x, -z, rx, rz, 0.0022, BRI, cor("#716f68"), 18, 0.22)
    return [m, p]


def bota(m, x, z, g, c, tomba=False, lodo=False):
    """Bota de borracha de cano medio (0,30 m). g = giro; tomba = deitada de lado, sola para fora."""
    co, si = math.cos(g), math.sin(g)
    if tomba:      # deitada: o cano corre em +a, a sola olha para -a
        q = Quadro((x, 0.052, z), (0 * co - si * 0, 1, 0), (co, 0, -si), (-si, 0, -co))
        P = lambda a, b, d: q.o + q.a * a + q.b * b + q.c * d
    else:
        P = lambda a, b, d: Vector((x + a * co + d * si, b, z - a * si + d * co))
    secs = [(0.000, 0.046, 0.075, 0.160), (0.030, 0.047, 0.076, 0.165), (0.060, 0.044, 0.072, 0.130), (0.095, 0.043, 0.066, 0.055), (0.150, 0.046, 0.060, 0.050), (0.290, 0.055, 0.062, 0.062), (0.300, 0.058, 0.065, 0.065)]
    n = 10
    vs = []
    for b, la, tr, fr in secs:
        for k in range(n):
            t = math.tau * k / n
            d = fr * math.sin(t) if math.sin(t) > 0 else tr * math.sin(t)
            a_ = math.cos(t)
            if math.sin(t) > 0 and b < 0.08:      # bico redondo
                a_ = math.copysign(abs(a_) ** 0.55, a_)
            vs.append(P(la * a_, b, d))
    fs = [(j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n) for j in range(len(secs) - 1) for k in range(n)]
    v0 = [vs[i] for i in fs[0]]
    cen = P(0, 0.015, 0.03)
    if (v0[1] - v0[0]).cross(v0[2] - v0[1]).dot(sum(v0, Vector()) / 4 - cen) < 0:
        fs = [f[::-1] for f in fs]
    sola = cor("#2b2a26")
    up = (P(0, 1, 0) - P(0, 0, 0))
    m.peca(vs, fs[n:], BRI, up, c, 60)
    m.peca(vs, fs[:n], BRI, up, cor("#4f422d") if lodo else esc(sola, 1.3), 60)
    # por dentro do cano, escuro
    a, b = vs[-n:], [P((v_ - 0) * 0.86, 0.20, w * 0.86) for v_, w in ((0.05 * math.cos(math.tau * k / n), 0.055 * math.sin(math.tau * k / n)) for k in range(n))]
    vv = a + b
    f2 = [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]
    g0 = [vv[i] for i in f2[0]]
    if (g0[1] - g0[0]).cross(g0[2] - g0[1]).dot(P(0, 0.25, 0) - g0[0]) < 0:
        f2 = [f[::-1] for f in f2]
    fundo = tuple(range(n, 2 * n))
    nn = (vv[n + 1] - vv[n]).cross(vv[n + 2] - vv[n + 1])
    m.peca(vv, f2 + [fundo if nn.dot(up) > 0 else fundo[::-1]], BRI, up, esc(c, 0.25), 60)
    # sola
    s = [P(0.046 * math.copysign(abs(math.cos(math.tau * k / n)) ** (0.55 if 0 < k < n / 2 else 1), math.cos(math.tau * k / n)), -0.0005, (0.16 if math.sin(math.tau * k / n) > 0 else 0.075) * math.sin(math.tau * k / n)) for k in range(n)]
    f = tuple(range(n))
    nn = (s[1] - s[0]).cross(s[2] - s[1])
    m.peca(s, [f if nn.dot(up) < 0 else f[::-1]], BRI, tom=sola)
    lista = lambda pts, tom, dd: m.peca([P(a_, -dd, d_) for a_, d_ in pts], [tuple(range(len(pts))) if ((P(*[pts[1][0], 0, pts[1][1]]) - P(pts[0][0], 0, pts[0][1])).cross(P(pts[2][0], 0, pts[2][1]) - P(pts[1][0], 0, pts[1][1]))).dot(up) < 0 else tuple(range(len(pts)))[::-1]], BRI, tom=tom)
    if lodo:       # lodo escuro e seco, em placas entre os gomos
        lista([(0.040 * math.cos(t), 0.075 + 0.070 * math.sin(t) * (1 + 0.2 * math.sin(3 * t))) for t in (math.tau * k / 11 for k in range(11))], cor("#4a3d2a"), 0.0040)
        lista([(0.034 * math.cos(t) * (1 + 0.2 * math.sin(4 * t)), -0.040 + 0.028 * math.sin(t)) for t in (math.tau * k / 9 for k in range(9))], cor("#4a3d2a"), 0.0040)
        for a_, d_, r in ((0.030, 0.01, 0.014), (-0.028, 0.02, 0.012), (0.0, 0.0, 0.010)):
            lista([(a_ + r * math.cos(math.tau * k / 6), d_ + r * math.sin(math.tau * k / 6)) for k in range(6)], cor("#5c4d37"), 0.0035)
    else:
        for k in range(5):                    # gomos
            d_ = -0.05 + 0.045 * k
            lista([(-0.034, d_), (0.034, d_), (0.034, d_ + 0.014), (-0.034, d_ + 0.014)], esc(sola, 1.7), 0.0015)


@movel("botas", True, 0.12)
def botas():
    """Tres pares enfileirados ao longo de X, bicos para +Z; uma caida. `bota_livia` e a de sola suja (origem no cano)."""
    m = Malha("botas", semente=414)
    for x, c in ((-0.60, "#2e3a34"), (-0.47, "#2e3a34"), (-0.26, "#23262a"), (0.62, "#c0a23a"), (0.75, "#c0a23a")):
        bota(m, x, 0.02 + m.rnd.uniform(-0.012, 0.012), m.rnd.uniform(-0.08, 0.08), cor(c))
    bota(m, -0.12, 0.03, 0.14, cor("#23262a"))
    l = Malha("bota_livia", (0.20, 0.052, 0.13), 415)
    bota(l, 0.20, 0.13, 2.6, cor("#5e3438"), tomba=True, lodo=True)
    bota(m, 0.40, 0.02, 0.05, cor("#5e3438"))
    return [m, l]


@movel("lampada_nua", False, 0.05)
def lampada_nua():
    """Origem no forro. `lampada` separada, para piscar."""
    m, l = Malha("lampada_nua", semente=417), Malha("lampada", (0, -0.46, 0), 417)
    m.torno((0, 0, 0), [(0.045, 0), (0.042, -0.018), (0, -0.026)], BRI, 10, tom=cor("#d0cab8"))
    m.tubo([(0, -0.02, 0), (0.004, -0.2, 0.002), (0, -0.38, 0)], 0.0035, BRI, 5, tampas=False, tom=PRETO)
    m.torno((0, 0, 0), [(0.007, -0.37), (0.019, -0.38), (0.021, -0.43), (0.017, -0.437), (0, -0.437)], BRI, 9, tom=PRETO)
    l.torno((0, 0, 0), [(0.0135, -0.432), (0.0145, -0.455), (0.030, -0.490), (0.031, -0.510), (0.020, -0.533), (0, -0.540)], "mat_lampada", 10)
    return [m, l]


@movel("mariposas", False, 0.01, 0.2)
def mariposas():
    """Mariposas mortas embaixo da lampada."""
    m = Malha("mariposas", semente=418)
    for _ in range(9):
        x, z, g, r = m.rnd.uniform(-0.42, 0.42), m.rnd.uniform(-0.42, 0.42), m.rnd.uniform(0, 6.3), m.rnd.uniform(0.011, 0.019)
        c = cor(m.rnd.choice(("#a89678", "#7d6c52", "#b9ab8e")))
        q = Quadro((x, 0.002, z), (math.cos(g), 0, -math.sin(g)), (-math.sin(g), 0, -math.cos(g)), (0, 1, 0))
        for s in (-1, 1):
            t = [q.p(0, 0.5 * r, 0.001), q.p(0, -0.4 * r, 0.001), q.p(s * 1.1 * r, -0.7 * r, 0.004), q.p(s * 1.3 * r, 0.3 * r, 0.005)]
            m.peca(t, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], TIN, tom=c)
        m.placa(q, -0.12 * r, 0.12 * r, -0.6 * r, 0.6 * r, 0.0055, TIN, tom=esc(c, 0.5))
    return m


@movel("tanque")
def tanque():
    """Tanque de cimento com esfregador, torneira, caixa de sabao em po e balde embaixo."""
    m = Malha("tanque", semente=421)
    c = cor("#b9b6ab")
    X, z0, z1, H = 0.34, -0.27, 0.27, 0.86
    o, i = [(-X, z1), (X, z1), (X, z0), (-X, z0)], [(-X + .04, z1 - .04), (X - .04, z1 - .04), (X - .04, z0 + .04), (-X + .04, z0 + .04)]
    f = [(-X + .10, z1 - .09), (X - .10, z1 - .09), (X - .10, z0 + .10), (-X + .10, z0 + .10)]
    vs = [(x * .93, 0.50, z * .93) for x, z in o] + [(x, H, z) for x, z in o] + [(x, H, z) for x, z in i] + [(x, 0.60, z) for x, z in f]
    m.peca(vs, [(j * 4 + k, j * 4 + (k + 1) % 4, j * 4 + 4 + (k + 1) % 4, j * 4 + 4 + k) for j in range(3) for k in range(4)] + [(12, 13, 14, 15), (3, 2, 1, 0)], TIN, (0, 1, 0), c, 20)
    m.torno((0, 0.601, -0.02), [(0, 0), (0.022, 0.0003)], TIN, 8, tom=PRETO)
    for k in range(7):                       # esfregador na frente
        t = k / 7
        a, b = Vector((0, 0.845, 0.228)).lerp(Vector((0, 0.625, 0.182)), t), Vector((0, 0.845, 0.228)).lerp(Vector((0, 0.625, 0.182)), t + 0.07)
        n = Vector((0, 0.045, -0.22)).normalized() * 0.008
        m.peca([(-0.20, *a.yz), (0.20, *a.yz), (0.20, *(b + n).yz), (-0.20, *(b + n).yz)], [(3, 2, 1, 0), (0, 1, 2, 3)][:1], TIN, tom=esc(c, 0.75))
    for s in (-1, 1):
        m.caixa(G, sorted((s * 0.27, s * 0.17)), (0, 0.51), (-0.20, 0.20), TIN, 0.008, eixo="b", tom=esc(c, 0.86))
    m.tubo([(0.06, 1.10, z0 - 0.01), (0.06, 1.10, z0 + 0.10), (0.06, 1.05, z0 + 0.115)], 0.012, ACO, 7, tom=0.7)
    m.torno((0.06, 1.115, z0 + 0.06), [(0, 0.035), (0.024, 0.032), (0.024, 0.026), (0.006, 0.024), (0.006, 0)], ACO, 7, tom=0.7)
    # sabao em po, sem marca
    simples(m, (-0.325, -0.205), (H, H + 0.21), (z0 + 0.0, z0 + 0.045), TIN, cor("#2f6ea8"), "y-")
    q = Quadro((-0.265, H, z0 + 0.0456))
    borrao(m, q, 0, 0.125, 0.045, 0.045, 0, TIN, cor("#e9e4d2"), 12, 0.05)
    m.placa(q, -0.05, 0.05, 0.03, 0.055, 0, TIN, tom=cor("#d9b23c"))
    m.torno((-0.13, H, z0 + 0.018), [(0.0, 0.012), (0.018, 0.0)], TIN, 8, tom=cor("#dfe6ec"))
    fofo(m, (0.20, 0.29), (H, H + 0.030), (z0 + 0.0, z0 + 0.04), 0.012, TIN, tom=cor("#8a9a4a"))
    m.torno((0.0, 0, 0.0), [(0.128, 0.24), (0.140, 0.245), (0.140, 0.235), (0.105, 0)], BRI, 12, tom=cor("#8d3a30"))
    m.torno((0.0, 0, 0.0), [(0, 0.13), (0.117, 0.13), (0.129, 0.24)], BRI, 12, tom=cor("#49585c"), liso=30)
    return m, [((-X, X), (0, H), (z0, z1))], []


@movel("capas", False, 0.12)
def capas():
    """Tres capas de chuva amarelas em ganchos. Origem no chao, na parede; correm em X."""
    m = Malha("capas", semente=423)
    m.caixa(G, (-0.68, 0.68), (1.74, 1.83), (0, 0.022), TIN, 0.004, tom=cor("#6b4a30"))
    for x in (-0.54, -0.18, 0.18, 0.54):
        m.tubo([(x, 1.785, 0.02), (x, 1.775, 0.065), (x, 1.80, 0.078)], 0.006, ACO, 5, tom=0.5)
    for x, comp, c, g in ((-0.54, 0.98, "#c9a227", 0.3), (-0.18, 1.06, "#bd9524", 1.4), (0.54, 0.94, "#cfa92e", 2.3)):
        n, y0 = 12, 1.785
        secs = [(0.0, 0.020, 0.016), (0.05, 0.075, 0.045), (0.16, 0.135, 0.066), (0.28, 0.160, 0.072), (0.62 * comp, 0.165, 0.080), (comp, 0.185, 0.090)]
        vs = []
        for j, (d, a, b) in enumerate(secs):
            for k in range(n):
                t = math.tau * k / n
                dobra = 1 + (0.13 * math.sin(5 * t + g + j * 0.35) if j > 1 else 0)
                z = 0.085 + b * dobra * math.sin(t)
                vs.append((x + a * dobra * math.cos(t), y0 - d - (0.02 * math.sin(3 * t + g) if j == len(secs) - 1 else 0), max(0.012, z)))
        fs = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k)[::-1] for j in range(len(secs) - 1) for k in range(n)]
        m.peca(vs, fs, BRI, (0, 1, 0), cor(c), 45)
        m.peca(vs[-n:], [tuple(range(n))], BRI, tom=esc(cor(c), 0.25))
        # capuz caido na frente, mangas e botoes
        fofo(m, (x - 0.085, x + 0.085), (y0 - 0.25, y0 - 0.045), (0.115, 0.185), 0.034, BRI, (0, 0.01, 0.012), esc(cor(c), 0.93))
        for s in (-1, 1):
            m.tubo([(x + s * 0.12, y0 - 0.17, 0.09), (x + s * 0.185, y0 - 0.38, 0.105), (x + s * 0.18, y0 - 0.70, 0.115)], [0.048, 0.045, 0.050], BRI, 7, tom=esc(cor(c), 0.88))
        m.placa(Quadro((x, 0, 0.178)), -0.004, 0.004, y0 - comp * 0.9, y0 - 0.27, 0, BRI, tom=esc(cor(c), 0.6)) if False else None
    return m


@movel("pegadas_lodo", False, 0.01, 0.0)
def pegadas():
    """Pegadas de lodo da ponta norte ate a porta da cozinha. Origem do arquivo = origem do mundo."""
    m = Malha("pegadas_lodo", semente=425)
    rota = [Vector((12.2, 0, -13.75)), Vector((12.12, 0, -11.0)), Vector((11.98, 0, -8.6)), Vector((11.80, 0, -7.1)), Vector((11.36, 0, -6.15))]
    comp = [0.0]
    for a, b in zip(rota, rota[1:]):
        comp.append(comp[-1] + (b - a).length)
    t, k = 0.0, 0
    while t < comp[-1]:
        i = next(j for j in range(len(rota) - 1) if comp[j + 1] >= t)
        d = (rota[i + 1] - rota[i]).normalized()
        o = rota[i] + d * (t - comp[i])
        s = 1 if k % 2 else -1
        lado = Vector((-d.z, 0, d.x))
        o = o + lado * s * 0.095
        g = m.rnd.uniform(-0.12, 0.12) + s * 0.12
        dd = (d * math.cos(g) + lado * math.sin(g)).normalized()
        q = Quadro((o.x, 0.0026, o.z), dd.cross(Vector((0, 1, 0))), dd, (0, 1, 0))
        f = 1 - 0.45 * t / comp[-1]           # vai secando
        c = tuple(x * f + y * (1 - f) for x, y in zip(cor("#2f2a1e"), cor("#6f6a5c")))
        sola = [(0.040, 0.0), (0.047, 0.06), (0.044, 0.115), (0.024, 0.155), (-0.024, 0.155), (-0.042, 0.115), (-0.044, 0.06), (-0.034, 0.0)]
        m.peca([q.p(a * s * m.rnd.uniform(0.9, 1.06), b + m.rnd.uniform(-0.004, 0.004), 0) for a, b in sola], [tuple(range(8)) if s > 0 else tuple(range(8))[::-1]], BRI, tom=c)
        m.peca([q.p(0.034 * math.cos(math.tau * j / 7), -0.045 + 0.034 * math.sin(math.tau * j / 7), 0) for j in range(7)], [tuple(range(7))], BRI, tom=c)
        for _ in range(3):
            borrao(m, q, m.rnd.uniform(-0.09, 0.09), m.rnd.uniform(-0.10, 0.20), 0.008 * f, 0.010 * f, 0.0002, BRI, c, 6, 0.3)
        t += m.rnd.uniform(0.34, 0.40)
        k += 1
    return m


# =========================================================== casa de maquinas

VERDE = cor("#4b6552")


@movel("gerador", True, 0.30, 0.5)
def gerador():
    """Gerador a diesel dos anos 80. Eixo do motor em X; `volante` gira em X (origem no eixo). Painel e luz para +Z."""
    m = Malha("gerador", semente=431)
    v2 = esc(VERDE, 0.8)
    EY = 0.60
    # base: dois perfis, travessas e bandeja
    for s in (-1, 1):
        m.ext(G, "a", [(0.0, s * 0.36), (0.0, s * 0.27), (0.02, s * 0.27), (0.02, s * 0.33), (0.12, s * 0.33), (0.12, s * 0.27), (0.14, s * 0.27), (0.14, s * 0.36)][::s], -0.95, 0.88, BRI, segs=2, tampas="", tom=cor("#3a3d3c"), liso=20)
    for x in (-0.90, -0.35, 0.30, 0.82):
        simples(m, (x - 0.05, x + 0.05), (0.03, 0.11), (-0.33, 0.33), BRI, cor("#343635"), "z- z+")
    # motor: carter, bloco, cabecote, tampa
    m.caixa(G, (-0.28, 0.42), (0.20, 0.34), (-0.13, 0.13), BRI, 0.02, tom=esc(VERDE, 0.6))
    m.caixa(G, (-0.32, 0.46), (0.33, 0.76), (-0.20, 0.20), BRI, 0.018, tom=VERDE)
    m.caixa(G, (-0.30, 0.44), (0.76, 0.88), (-0.155, 0.155), BRI, 0.012, tom=esc(VERDE, 0.9))
    m.caixa(G, (-0.28, 0.42), (0.88, 0.95), (-0.10, 0.10), BRI, 0.022, tom=esc(VERDE, 1.12))
    for s in (-1, 1):
        for x in (-0.24, 0.38):               # calcos
            m.caixa(G, (x - 0.05, x + 0.05), (0.14, 0.38), sorted((s * 0.19, s * 0.27)), BRI, 0, eixo="b", tom=v2)
    for k in range(4):
        x = -0.21 + 0.187 * k
        # nervuras do bloco e injetores na frente
        m.caixa(G, (x - 0.055, x + 0.055), (0.42, 0.68), (0.195, 0.213), BRI, 0, eixo="b", tom=esc(VERDE, 0.93))
        m.torno((x, 0.88, 0.128), [(0, 0.055), (0.011, 0.05), (0.013, 0)], ACO, 5, tom=0.6)
        m.tubo([(x, 0.93, 0.128), (x + 0.02, 0.97, 0.19), (0.05 + 0.02 * k, 0.80, 0.245), (0.05 + 0.02 * k, 0.62, 0.262)], 0.0042, ACO, 3, tampas=False, tom=0.75)
        # escape: quatro saidas atras
        m.tubo([(x, 0.80, -0.15), (x + 0.02, 0.81, -0.235)], 0.026, BRI, 6, tampas=False, tom=FERRUGEM)
    m.tubo([(-0.24, 0.81, -0.245), (0.40, 0.81, -0.245), (0.47, 0.86, -0.245), (0.48, 1.00, -0.245), (0.48, 1.30, -0.245)], 0.032, BRI, 7, tom=esc(FERRUGEM, 0.9))
    m.torno((0.48, 1.28, -0.245), [(0.032, 0.62), (0.085, 0.58), (0.085, 0.04), (0.032, 0.0)], BRI, 10, tom=esc(FERRUGEM, 0.75))
    m.tubo([(0.48, 1.88, -0.245), (0.48, 3.33, -0.245)], 0.030, BRI, 7, tampas=False, tom=esc(FERRUGEM, 0.8))
    m.torno((0.48, 3.262, -0.245), [(0.031, 0.03), (0.075, 0.0), (0.031, -0.004)], BRI, 9, tom=cor("#5d5a55"))
    # bomba injetora, filtro e carga da bateria na frente
    m.caixa(G, (0.02, 0.17), (0.50, 0.63), (0.21, 0.30), BRI, 0, tom=cor("#7d7f7c"))
    m.torno((0.30, 0.40, 0.265), [(0.030, 0.19), (0.042, 0.18), (0.042, 0.0), (0, 0.0)], BRI, 8, tom=cor("#a8622a"))
    m.caixa(G, (0.265, 0.335), (0.58, 0.63), (0.20, 0.31), BRI, 0, tom=v2)
    # radiador em +X, com grade e helice
    r0, r1 = 0.60, 0.72
    m.caixa(G, (r0, r1), (0.14, 0.26), (-0.35, 0.35), BRI, 0, eixo="c", tom=v2)
    m.caixa(G, (r0 - 0.01, r1 + 0.01), (1.00, 1.12), (-0.36, 0.36), BRI, 0.025, eixo="c", tom=VERDE)
    for s in (-1, 1):
        m.caixa(G, (r0, r1), (0.25, 1.01), sorted((s * 0.35, s * 0.30)), BRI, 0, eixo="b", tom=v2)
    simples(m, (r0 + 0.03, r1 - 0.03), (0.25, 1.01), (-0.31, 0.31), BRI, cor("#191b1a"), "y- y+ z- z+")
    for k in range(8):
        y = 0.29 + 0.088 * k
        m.ext(G, "c", ret(r1 - 0.012, r1 - 0.004, y, y + 0.020), -0.305, 0.305, BRI, tampas="", tom=cor("#5d625e"))
    m.torno((0.66, 1.12, 0.0), [(0, 0.035), (0.032, 0.03), (0.036, 0.0)], ACO, 8, tom=0.6)
    for a, b in (((0.60, 0.98, 0.16), (0.42, 0.86, 0.12)), ((0.60, 0.33, -0.2), (0.44, 0.42, -0.17))):
        p = Vector(a).lerp(Vector(b), 0.5) + Vector((0, 0.03, 0))
        m.tubo([a, p, b], 0.024, BRI, 7, tampas=False, tom=PRETO)
    m.torno((0.48, 0.62, 0), [(0, 0.07), (0.05, 0.06), (0.055, 0.0)], BRI, 9, (1, 0, 0), tom=cor("#3a3d3c"))
    for k in range(6):
        t = math.tau * k / 6
        u, w = Vector((0, math.cos(t), math.sin(t))), Vector((0, -math.sin(t), math.cos(t)))
        o = Vector((0.535, 0.62, 0))
        pts = [o + u * 0.05 - w * 0.02 + Vector((-0.01, 0, 0)), o + u * 0.05 + w * 0.02 + Vector((0.01, 0, 0)), o + u * 0.26 + w * 0.045 + Vector((0.016, 0, 0)), o + u * 0.26 - w * 0.045 + Vector((-0.016, 0, 0))]
        m.peca(pts, [(0, 1, 2, 3), (3, 2, 1, 0)], BRI, tom=cor("#8d2f26"))
    # alternador em -X, com aletas
    m.torno((0, EY, 0), [(0, -0.49), (0.16, -0.49), (0.235, -0.53), (0.235, -0.90), (0.20, -0.935), (0.07, -0.945), (0, -0.945)], BRI, 16, (1, 0, 0), tom=cor("#6d7370"), liso=40)
    for k in range(3):
        x = -0.60 - 0.115 * k
        m.torno((x, EY, 0), [(0.233, 0.014), (0.254, 0.0), (0.233, -0.014)], BRI, 16, (1, 0, 0), tom=cor("#5c625f"), liso=40)
    for k in range(8):
        t = math.tau * k / 8
        q = Quadro((-0.9385, EY, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
        borrao(m, q, 0.13 * math.cos(t), 0.13 * math.sin(t), 0.026, 0.026, 0.0, BRI, PRETO, 5, 0.0, 0)
    for s in (-1, 1):
        m.caixa(G, (-0.86, -0.60), (0.13, 0.42), sorted((s * 0.15, s * 0.21)), BRI, 0, tom=v2)
    # tanque de diesel em cima, com cintas
    m.torno((0.08, 1.20, 0), [(0, 0.33), (0.125, 0.33), (0.145, 0.31), (0.145, -0.31), (0.125, -0.33), (0, -0.33)], BRI, 12, (1, 0, 0), tom=cor("#8a7340"), liso=40)
    for x in (-0.12, 0.28):
        m.torno((x, 1.20, 0), [(0.1475, 0.016), (0.1475, -0.016)], BRI, 14, (1, 0, 0), tom=cor("#3a3d3c"))
        for s in (-1, 1):
            m.tubo([(x, 0.80, s * 0.16), (x, 1.15, s * 0.135)], 0.012, BRI, 5, tampas=False, tom=cor("#3a3d3c"))
    m.torno((0.20, 1.34, 0), [(0, 0.03), (0.035, 0.026), (0.035, 0)], BRI, 9, tom=cor("#8d2f26"))
    m.tubo([(0.34, 1.10, 0.08), (0.40, 1.02, 0.17), (0.33, 0.80, 0.27), (0.30, 0.62, 0.265)], 0.008, BRI, 5, tampas=False, tom=PRETO)
    # quadro de comando sobre o alternador
    for x in (-0.86, -0.60):
        m.ext(G, "b", ret(0.10, 0.13, x - 0.015, x + 0.015), 0.78, 0.98, BRI, tom=cor("#3a3d3c"))
    m.caixa(G, (-0.93, -0.53), (0.97, 1.27), (0.0, 0.20), BRI, 0.008, tom=cor("#7f8580"))
    q = Quadro((0, 0, 0.2004))
    for x in (-0.84, -0.73):
        m.torno(q.p(x, 1.185, 0), [(0.044, 0.0), (0.036, 0.008)], BRI, 10, q.c, tom=PRETO)
        m.torno(q.p(x, 1.185, 0), [(0, 0.003), (0.040, 0.003)], BRI, 10, q.c, tom=cor("#dcd6c0"))
        m.peca([q.p(x - 0.003, 1.172, 0.0036), q.p(x + 0.003, 1.172, 0.0036), q.p(x - 0.016, 1.206, 0.0036)], [(0, 1, 2)], BRI, tom=cor("#a3221a"))
    for x, c in ((-0.86, "#8d2a22"), (-0.80, "#2c6a48")):
        m.torno(q.p(x, 1.06, 0), [(0, 0.020), (0.016, 0.018), (0.018, 0)], BRI, 7, q.c, tom=cor(c))
    m.placa(q, -0.74, -0.58, 1.02, 1.09, 0.001, BRI, tom=cor("#b7b2a0"))          # plaqueta gasta, sem texto
    m.torno(q.p(-0.60, 1.185, 0), [(0.022, 0.0), (0.019, 0.007), (0.014, 0.006)], BRI, 10, q.c, tom=cor("#2a2c2b"))
    l = Malha("luz_gerador", (-0.60, 1.185, 0.205), 432)
    l.torno(q.p(-0.60, 1.185, 0), [(0, 0.016), (0.009, 0.013), (0.014, 0.004)], LED, 9, q.c)
    # volante com cinco raios, entre motor e alternador
    v = Malha("volante", (-0.40, EY, 0), 433)
    o, ax = (-0.40, EY, 0), (1, 0, 0)
    cv = cor("#8d2f26")
    v.torno(o, [(0.245, 0.028), (0.298, 0.028), (0.298, -0.028), (0.245, -0.028), (0.245, 0.028)], BRI, 18, ax, tom=cv, liso=40)
    v.torno(o, [(0, 0.045), (0.052, 0.045), (0.052, -0.045), (0, -0.045)], BRI, 8, ax, tom=cor("#6b6f6d"), liso=40)
    for k in range(5):
        t = math.tau * k / 5
        u, w = Vector((0, math.cos(t), math.sin(t))), Vector((0, -math.sin(t), math.cos(t)))
        v.ext(Quadro(Vector(o), u, w, (1, 0, 0)), "a", ret(-0.022, 0.022, -0.012, 0.012), 0.045, 0.25, BRI, tampas="", tom=esc(cv, 0.85))
    borrao(v, Quadro(o, (0, 0, 1), (0, 1, 0), (-1, 0, 0)), 0, 0.271, 0.018, 0.014, 0.0287, BRI, cor("#e6dcb8"), 6, 0.0, 0)   # marca branca, para ver girar
    # bateria e protecao do volante
    m.caixa(G, (0.52, 0.80), (0.14, 0.151), (0.36, 0.56), BRI, 0, tom=cor("#343635"))
    m.caixa(G, (0.54, 0.78), (0.15, 0.32), (0.38, 0.54), BRI, 0.006, tom=PRETO)
    for x, c in ((0.59, "#a3221a"), (0.73, "#5d625e")):
        m.torno((x, 0.32, 0.46), [(0, 0.02), (0.012, 0.018), (0.013, 0)], BRI, 6, tom=cor(c))
        m.tubo([(x, 0.335, 0.46), (x - 0.06, 0.42, 0.40), (0.36, 0.44, 0.24)], 0.006, BRI, 4, tampas=False, tom=cor(c) if c[1] == "a" else PRETO)
    for s in (-1, 1):
        m.tubo([(-0.40 + s * 0.045, 0.14, 0.335), (-0.40 + s * 0.045, 0.60, 0.335), (-0.40 + s * 0.045, 0.84, 0.235), (-0.40 + s * 0.045, 0.935, 0.0)], 0.007, BRI, 4, tom=cor("#b59a3a"))
    return [m, v, l], [((-0.97, 0.90), (0, 1.35), (-0.37, 0.37))], []


@movel("cabos", False, 0.10, 0.4)
def cabos():
    """Cabos grossos que saem das paredes e do gerador e somem sob uma chapa. Origem do arquivo = origem do mundo."""
    m = Malha("cabos", semente=441)
    PX_, PZ_ = 11.95, -18.75
    # chapa xadrez sobre um quadro de cantoneira
    m.ext(G, "a", [(0, PZ_ - 0.44), (0.045, PZ_ - 0.42), (0.045, PZ_ + 0.42), (0, PZ_ + 0.44)], PX_ - 0.55, PX_ + 0.55, ACO, fechado=False, tom=(0.52, 0.50, 0.47), liso=20)
    for s in (-1, 1):
        q = Quadro((PX_ + s * 0.55, 0, PZ_), (0, 0, -s), (0, 1, 0), (s, 0, 0))
        m.peca([q.p(-0.44, 0, 0), q.p(0.44, 0, 0), q.p(0.42, 0.045, 0), q.p(-0.42, 0.045, 0)], [(0, 1, 2, 3)], ACO, tom=0.35)
    q = Quadro((PX_, 0.0455, PZ_), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    for i in range(9):
        for j in range(6):
            a, b = -0.47 + 0.115 * i + 0.05 * (j % 2), -0.35 + 0.14 * j
            s = 1 if (i + j) % 2 else -1
            m.peca([q.p(a - 0.024, b - s * 0.012, 0), q.p(a - 0.018, b - s * 0.020, 0), q.p(a + 0.024, b + s * 0.012, 0), q.p(a + 0.018, b + s * 0.020, 0)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], ACO, tom=0.72)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.torno((PX_ + sx * 0.49, 0.045, PZ_ + sz * 0.36), [(0, 0.012), (0.016, 0.010), (0.018, 0)], ACO, 6, tom=0.45)
    pt = lambda lista, r, c=PRETO: m.tubo(lista, r, BRI, 7, tampas=False, tom=c)
    # do gerador (alternador, lado de tras) pelo chao ate a chapa
    for k, (r, z) in enumerate(((0.030, -17.50), (0.026, -17.42), (0.030, -17.33))):
        pt([(9.62, 0.52 - 0.05 * k, -17.33), (9.58 - 0.04 * k, 0.25, z - 0.12), (9.75, r + 0.004, -17.78 - 0.07 * k), (10.35, r + 0.002, -18.02 - 0.075 * k), (10.95, r + 0.002, -18.32 - 0.09 * k), (11.36, r + 0.002, -18.52 - 0.10 * k), (11.50, 0.012, -18.56 - 0.10 * k)], r, cor(("#1a1a1a", "#241f1c", "#1f2422")[k]))
    # da parede leste: luvas de ferro e tres cabos que descem
    for k, (z, y, r) in enumerate(((-18.35, 0.95, 0.034), (-18.62, 1.05, 0.040), (-18.92, 0.90, 0.032))):
        m.torno((13.30, y, z), [(0.0, 0.03), (r + 0.004, 0.03), (r + 0.016, 0.028), (r + 0.020, 0.0)], ACO, 9, (-1, 0, 0), tom=0.45)
        pt([(13.31, y, z), (13.14, y - 0.01, z), (13.06, y - 0.12, z), (13.05, 0.22, z - 0.02), (12.96, r + 0.03, z - 0.03), (12.75, r + 0.002, z - 0.05), (12.50, r + 0.001, z - 0.07), (12.36, 0.01, z - 0.08)], r, cor(("#1a1a1a", "#1f1d22", "#26201b")[k]))
    # da parede norte, por tras da chapa
    for k, (x, y, r) in enumerate(((11.72, 0.62, 0.036), (12.02, 0.70, 0.030))):
        m.torno((x, y, -19.80), [(0.0, 0.03), (r + 0.004, 0.03), (r + 0.016, 0.028), (r + 0.020, 0.0)], ACO, 9, (0, 0, 1), tom=0.45)
        pt([(x, y, -19.81), (x, y - 0.01, -19.64), (x + 0.01, y - 0.14, -19.57), (x + 0.02, 0.16, -19.55), (x + 0.03, r + 0.01, -19.42), (x + 0.04, r, -19.24), (x + 0.04, 0.01, -19.12)], r, cor(("#1a1a1a", "#2a2320")[k]))
    # eletroduto do painel, que desce a parede norte e entra no chao
    for x in (9.88, 9.98, 10.10):
        m.tubo([(x, 1.12, -19.76), (x, 0.0, -19.76)], 0.016, ACO, 6, tampas=False, tom=0.6)
    for y in (0.35, 0.85):
        m.caixa(G, (9.84, 10.14), (y - 0.012, y + 0.012), (-19.80, -19.738), ACO, 0.002, tom=0.5)
    return m


@movel("painel", False, 0.10)
def painel():
    """Quadro de luz cinza. Origem no centro da face de tras. `porta_painel` abre em Y negativo (dobradica a esquerda);
    `disjuntor_1` a `disjuntor_7` giram em X: 0 ligado (como nascem), +44 graus desligado."""
    m = Malha("painel", semente=443)
    c = cor("#8a908e")
    X, Y, P = 0.30, 0.40, 0.17
    i = 0.012
    vs = [(x, y, z) for z in (0, P) for x, y in ((-X, -Y), (X, -Y), (X, Y), (-X, Y))]
    m.peca(vs, [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], TIN, (0, 0, 1), c, 20)
    m.moldura(G, -X, X, -Y, Y, [(0, P), (i, P), (i, 0.055)], TIN, tom=esc(c, 0.9), liso=20)
    m.placa(G, -X + i, X - i, -Y + i, Y - i, 0.055, TIN, tom=cor("#b0b3ab"))
    # espelho com as janelas dos disjuntores
    m.caixa(G, (-0.235, 0.235), (-0.30, 0.34), (0.055, 0.082), TIN, 0.004, tom=cor("#6f7573"))
    z = 0.0825
    lug = [(0.0, 0.245)] + [(sx * 0.105, 0.09 - 0.135 * k) for k in range(3) for sx in (-1, 1)]
    ds = []
    for n, (x, y) in enumerate(lug, 1):
        k = 1.35 if n == 1 else 1.0
        m.caixa(G, (x - 0.075 * k, x + 0.075 * k), (y - 0.042 * k, y + 0.042 * k), (0.080, 0.100), BRI, 0.004, tom=PRETO)
        m.placa(Quadro((x, y, 0.1004)), -0.020 * k, 0.020 * k, -0.034 * k, 0.034 * k, 0, BRI, tom=cor("#060606"))
        for s, cc in ((1, "#c9c4b0"), (-1, "#8d2a22")):          # marcas de ligado e desligado
            m.placa(Quadro((x, y, 0.1005)), 0.032 * k, 0.058 * k, *sorted((s * 0.012 * k, s * 0.022 * k)), 0, BRI, tom=cor(cc))
        d = Malha(f"disjuntor_{n}", (x, y, 0.096), 444)
        a = math.radians(22)
        q = Quadro((x, y, 0.096), (1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))
        # nasce ligado: alavanca apontando para cima
        d.caixa(q, (-0.016 * k, 0.016 * k), (-0.010 * k, 0.010 * k), (0, 0.040 * k), BRI, 0.003, eixo="c", tom=cor("#a3221a") if n == 1 else cor("#d2cdb9"))
        ds.append(d)
        m.placa(Quadro((x, y - 0.056 * k, 0.0826)), -0.05, 0.05, -0.008, 0.008, 0, TIN, tom=cor("#d8d2bc"))   # etiqueta em branco
    # fios soltos embaixo
    for k, cc in enumerate(("#a3221a", "#2b2b2b", "#2f5a7a", "#2b2b2b")):
        x = -0.18 + 0.12 * k
        m.tubo([(x, -0.29, 0.07), (x + 0.02, -0.34, 0.095), (x + 0.03, -0.385, 0.07)], 0.005, BRI, 4, tampas=False, tom=cor(cc))
    for x in (-0.10, 0.02):
        m.torno((x, Y, 0.08), [(0.020, 0.03), (0.020, 0.0)], ACO, 7, tom=0.6)
    d = Malha("porta_painel", (-X, 0, P), 445)
    d.caixa(G, (-X + 0.002, X - 0.002), (-Y + 0.002, Y - 0.002), (P + 0.001, P + 0.016), TIN, 0.004, eixo="b", tom=esc(c, 1.05))
    d.torno((X - 0.045, 0, P + 0.016), [(0, 0.016), (0.012, 0.015), (0.014, 0.003), (0.018, 0)], ACO, 8, (0, 0, 1), tom=0.6)
    f = Quadro((0, 0, P + 0.0164))                              # triangulo de aviso, sem texto
    d.peca([f.p(-0.065, 0.12, 0), f.p(0.065, 0.12, 0), f.p(0, 0.235, 0)], [(0, 1, 2)], TIN, tom=cor("#b8922a"))
    d.peca([f.p(-0.004, 0.137, 0.0004), f.p(0.012, 0.172, 0.0004), f.p(0.001, 0.171, 0.0004), f.p(0.007, 0.205, 0.0004), f.p(-0.012, 0.165, 0.0004), f.p(-0.001, 0.166, 0.0004)], [(0, 1, 2, 3, 4, 5)], TIN, tom=PRETO)
    for x, y, r in ((-0.24, -0.35, 0.035), (0.20, -0.36, 0.028), (0.25, 0.33, 0.020)):
        borrao(d, f, x, y, r, r * 0.8, 0.0002, TIN, esc(FERRUGEM, 0.95), 9, 0.4)
    return [m, d] + ds


@movel("medidor", False, 0.06)
def medidor():
    """Relogio de luz antigo. `disco` gira em Y, com marca escura na beira, atras do vidro. Origem no centro da face de tras."""
    m, d, v = Malha("medidor", semente=447), Malha("disco", (0, -0.030, 0.085), 448), Malha("vidro", semente=447)
    m.caixa(G, (-0.15, 0.15), (-0.24, 0.20), (0, 0.022), TIN, 0.004, eixo="b", tom=cor("#5b3f29"))
    z = (0, 0, 1)
    m.torno((0, 0.02, 0), [(0.128, 0.075), (0.140, 0.068), (0.142, 0.022)], BRI, 22, z, tom=cor("#2a2d2c"), liso=40)
    m.torno((0, 0.02, 0), [(0.112, 0.045), (0.118, 0.075), (0.128, 0.075)][::-1], BRI, 22, z, tom=cor("#3a3e3c"), liso=30)
    m.torno((0, 0.02, 0), [(0, 0.044), (0.113, 0.045)], BRI, 22, z, tom=cor("#d9d3be"))
    # janela do disco: rasgo escuro embaixo do mostrador
    q = Quadro((0, 0, 0.0452))
    m.placa(q, -0.085, 0.085, -0.052, -0.008, 0, BRI, tom=cor("#171513"))
    m.moldura(q, -0.089, 0.089, -0.056, -0.004, [(0, 0), (0.001, 0.003), (0.004, 0.003), (0.004, 0)], BRI, tom=cor("#8d8a7c"))
    for k in range(4):                        # mostradores de ponteiro, sem numeros
        x = -0.066 + 0.044 * k
        m.torno(q.p(x, 0.062, 0), [(0.0155, 0.0006), (0.0185, 0.0006)], BRI, 12, z, tom=cor("#2a2620"))
        for j in range(5):
            t = math.tau * j / 5
            m.placa(Quadro(q.p(x + 0.0125 * math.sin(t), 0.062 + 0.0125 * math.cos(t), 0.0006)), -0.0008, 0.0008, -0.0008, 0.0008, 0, BRI, tom=PRETO)
        t = (0.7, 2.6, 4.4, 5.5)[k]
        a, b = Vector((math.sin(t), math.cos(t), 0)), Vector((math.cos(t), -math.sin(t), 0))
        o = q.p(x, 0.062, 0.0012)
        m.peca([o + b * -0.0016, o + b * 0.0016, o + a * 0.0135], [(0, 1, 2)] if (b * 0.0032).cross(a).z > 0 else [(2, 1, 0)], BRI, tom=PRETO)
    m.placa(q, -0.045, 0.045, 0.020, 0.034, 0.0004, BRI, tom=cor("#b3ad98"))
    # disco de aluminio na horizontal, com risco preto na beira
    d.torno((0, -0.030, 0.085), [(0, 0.0022), (0.070, 0.0022), (0.0725, 0.0008), (0.0725, -0.0008), (0.070, -0.0022), (0, -0.0022)], ACO, 24, tom=1.0, liso=30)
    for t in (0.0,):
        for y, inv in ((0.0026, False), (-0.0026, True)):
            f = [(0.045 * math.sin(a), 0.045 * math.cos(a)) for a in (-0.16, 0.16)] + [(0.0728 * math.sin(a), 0.0728 * math.cos(a)) for a in (0.16, 0.0, -0.16)]
            vs = [(x, -0.030 + y, 0.085 + zz) for x, zz in f]
            nn = (Vector(vs[1]) - Vector(vs[0])).cross(Vector(vs[2]) - Vector(vs[1])).y
            d.peca(vs, [tuple(range(5)) if (nn > 0) != inv else tuple(range(5))[::-1]], ACO, tom=0.05)
        d.peca([(0.0732 * math.sin(a), -0.030 + y, 0.085 + 0.0732 * math.cos(a)) for a, y in ((-0.16, -0.0018), (0.16, -0.0018), (0.16, 0.0018), (-0.16, 0.0018))], [(0, 1, 2, 3)], ACO, tom=0.05)
    d.torno((0, -0.030, 0.085), [(0.0035, 0.018), (0.0035, -0.018)], ACO, 6, tom=0.5)
    v.torno((0, 0.02, 0), [(0, 0.182), (0.050, 0.180), (0.092, 0.170), (0.112, 0.150), (0.117, 0.075)], "mat_vidro", 18, z, liso=70)
    m.torno((0, 0.02, 0), [(0.116, 0.084), (0.124, 0.080), (0.128, 0.074)], BRI, 22, z, tom=cor("#6b6e6a"))
    # caixa de bornes e eletroduto
    m.caixa(G, (-0.075, 0.075), (-0.21, -0.125), (0.02, 0.075), BRI, 0.006, tom=cor("#2a2d2c"))
    m.tubo([(0, -0.21, 0.045), (0, -0.42, 0.045), (-0.02, -0.46, 0.045)], 0.012, ACO, 6, tampas=False, tom=0.6)
    m.tubo([(0, 0.155, 0.045), (0, 0.62, 0.045), (0, 0.66, 0.0)], 0.012, ACO, 6, tampas=False, tom=0.6)
    return [m, d, v]


@movel("bancada_mauro")
def bancada_mauro():
    """Bancada de trabalho com morsa e painel de ferramentas. `caderno` aberto e `radio_mauro` saem da mesa."""
    m = Malha("bancada_mauro", semente=451)
    X, Z, H = 0.95, 0.32, 0.90
    for k in range(4):
        z0 = -Z + 2 * Z * k / 4
        m.caixa(G, (-X, X), (H - 0.05, H), (z0 + 0.001, z0 + 0.159), CLA, 0.004, segs=2, tom=m.rnd.uniform(0.46, 0.62), desl=k * 0.4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.ext(G, "b", ret(*sorted((sz * 0.29, sz * 0.21)), *sorted((sx * 0.90, sx * 0.82)), 0.005), 0, H - 0.05, CLA, tom=0.42)
        m.ext(G, "c", ret(*sorted((sx * 0.885, sx * 0.845)), H - 0.15, H - 0.05), -0.22, 0.22, CLA, tom=0.4)
    m.ext(G, "a", ret(H - 0.15, H - 0.05, 0.255, 0.285), -0.83, 0.83, CLA, segs=2, tom=0.45)
    m.ext(G, "a", ret(0.18, 0.205, -0.28, 0.27), -0.86, 0.86, CLA, segs=2, tampas="-+", tom=0.42)
    # painel perfurado com ferramentas penduradas
    m.placa(Quadro((0, 0, -Z + 0.004)), -X, X, 1.02, 1.72, 0, CLA, passo=0.7, tom=0.55)
    m.moldura(Quadro((0, 0, -Z)), -X - 0.01, X + 0.01, 1.01, 1.73, [(0, 0), (0, 0.016), (0.02, 0.016), (0.02, 0.004)], CLA, tom=0.45, liso=20)
    zf = -Z + 0.012
    q = Quadro((0, 0, zf))
    for k, (x, l) in enumerate(((-0.80, 0.24), (-0.72, 0.21), (-0.645, 0.18), (-0.58, 0.15))):     # chaves de boca
        m.placa(q, x - 0.008, x + 0.008, 1.60 - l, 1.58, 0.004, ACO, tom=0.62)
        for y, r in ((1.60, 0.021), (1.60 - l, 0.018)):
            m.torno(q.p(x, y, 0), [(r * 0.5, 0.008), (r, 0.008), (r, 0)], ACO, 8, q.c, tom=0.62)
    m.ext(q, "b", ret(0, 0.022, -0.43, -0.405), 1.26, 1.52, BRI, tampas="-+", tom=cor("#8c6236"))                                  # martelo
    m.caixa(q, (-0.485, -0.355), (1.52, 1.555), (0, 0.032), ACO, 0.005, tom=0.4)
    m.peca([q.p(a, b, 0.004) for a, b in ((-0.24, 1.36), (0.12, 1.46), (0.12, 1.52), (-0.24, 1.55))], [(0, 1, 2, 3)], ACO, tom=0.7)     # serrote
    m.caixa(q, (0.11, 0.22), (1.42, 1.56), (0, 0.022), BRI, 0.008, tom=cor("#7a4a26"))
    for k, c in enumerate(("#a3221a", "#c9a227", "#a3221a", "#2f5a7a")):                            # chaves de fenda
        x = 0.36 + 0.065 * k
        m.ext(q, "b", ret(0.003, 0.021, x - 0.010, x + 0.010, 0.003), 1.48, 1.57, BRI, tampas="-+", tom=cor(c))
        m.ext(q, "b", ret(0.009, 0.015, x - 0.003, x + 0.003), 1.34, 1.48, ACO, tampas="-", tom=0.75)
    m.tubo([(0.78 + 0.075 * math.cos(math.tau * k / 9), 1.44 + 0.085 * math.sin(math.tau * k / 9), zf + 0.018) for k in range(9)], 0.014, BRI, 5, fechado=True, tom=PRETO)   # fio enrolado
    # morsa
    x, z = -0.72, 0.18
    m.caixa(G, (x - 0.07, x + 0.07), (H, H + 0.03), (z - 0.09, z + 0.09), BRI, 0.004, tom=cor("#3c5a66"))
    m.caixa(G, (x - 0.075, x + 0.075), (H + 0.03, H + 0.13), (z - 0.05, z - 0.01), BRI, 0.008, tom=cor("#3c5a66"))
    m.caixa(G, (x - 0.075, x + 0.075), (H + 0.03, H + 0.13), (z + 0.035, z + 0.075), BRI, 0.008, tom=cor("#3c5a66"))
    m.tubo([(x, H + 0.06, z - 0.02), (x, H + 0.06, z + 0.17)], 0.013, ACO, 6, tom=0.6)
    m.tubo([(x - 0.07, H + 0.045, z + 0.16), (x + 0.07, H + 0.075, z + 0.16)], 0.006, ACO, 5, tom=0.6)
    # latas, estopa e lapis; caixas embaixo
    for x, z, r, h, c in ((0.66, -0.20, 0.045, 0.12, "#8a5a2a"), (0.77, -0.18, 0.050, 0.10, "#6b6f6d"), (0.84, -0.06, 0.036, 0.085, "#8d3a30")):
        m.torno((x, H, z), [(0, h * 0.9), (r * 0.92, h * 0.9), (r, h), (r, 0)], BRI, 9, tom=cor(c))
    trapo(m, 0.28, 0.52, H, -0.25, -0.07, 0.055, TIN, cor("#8f7f68"))
    m.tubo([(0.32, H + 0.0045, 0.20), (0.17, H + 0.0045, 0.235)], 0.0036, BRI, 5, tom=cor("#c9862e"))
    simples(m, (-0.70, -0.25), (0.206, 0.44), (-0.22, 0.18), TIN, cor("#8a6a42"), "y-")
    m.caixa(G, (0.05, 0.50), (0.206, 0.40), (-0.12, 0.12), BRI, 0.01, tom=cor("#8d2f26"))
    m.tubo([(0.17, 0.40, 0), (0.17, 0.45, 0), (0.38, 0.45, 0), (0.38, 0.40, 0)], 0.008, ACO, 5, tom=0.6)
    # caderno espiral aberto
    c = Malha("caderno", (0.02, H, 0.06), 452)
    g = 0.10
    qc = Quadro((0.02, H + 0.0005, 0.06), (math.cos(g), 0, -math.sin(g)), (-math.sin(g), 0, -math.cos(g)), (0, 1, 0))
    L, A = 0.150, 0.105
    c.caixa(qc, (-L - 0.003, L + 0.003), (-A - 0.003, A + 0.003), (0, 0.003), BRI, 0, tom=cor("#2d4a3a"))
    for s in (-1, 1):
        pf = [(0.004, 0.006), (0.03, 0.013), (0.09, 0.0115), (L, 0.007)]
        for (a0, z0), (a1, z1) in zip(pf, pf[1:]):
            pts = [(s * a0, -A, z0), (s * a1, -A, z1), (s * a1, A, z1), (s * a0, A, z0)]
            uv = [(0.25 + 0.25 * a / L, 0.0 if b < 0 else 1.0) for a, b, _ in pts]
            vs = [qc.p(*p_) for p_ in pts]
            c.peca(vs, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], PAP, uv=uv, liso=60)
        c.peca([qc.p(s * L, -A, 0.003), qc.p(s * L, A, 0.003), qc.p(s * L, A, 0.007), qc.p(s * L, -A, 0.007)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], BRI, tom=cor("#cfc7ae"))
        for y in (-A, A):
            w = [qc.p(s * a_, y, b_) for a_, b_ in [(0.004, 0.003)] + pf + [(L, 0.003)]]
            f = tuple(range(6))
            nn = (w[2] - w[1]).cross(w[5] - w[2])
            c.peca(w, [f if nn.dot(qc.b * y) > 0 else f[::-1]], BRI, tom=cor("#cfc7ae"))
    for k in range(13):
        y = -A + 0.012 + k * 0.0155
        c.tubo([qc.p(-0.009, y, 0.012), qc.p(-0.005, y, 0.019), qc.p(0.005, y, 0.019), qc.p(0.009, y, 0.012)], 0.0011, ACO, 3, tampas=False, tom=0.7)
    # radio portatil em pe, antena esticada
    r = Malha("radio_mauro", (0.52, H, 0.08), 453)
    g = -0.35
    qr = Quadro((0.52, H, 0.08), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
    r.caixa(qr, (-0.085, 0.085), (0, 0.115), (-0.022, 0.022), BRI, 0.007, tom=cor("#2f3336"))
    r.placa(qr, -0.075, 0.010, 0.012, 0.078, 0.0224, BRI, tom=cor("#14161a"))
    for k in range(6):
        r.placa(qr, -0.072, 0.007, 0.016 + 0.010 * k, 0.021 + 0.010 * k, 0.0228, BRI, tom=cor("#6a6e70"))
    r.placa(qr, -0.075, 0.075, 0.085, 0.106, 0.0224, BRI, tom=cor("#d8cfae"))
    r.placa(qr, 0.018, 0.0205, 0.086, 0.105, 0.0228, BRI, tom=cor("#a3221a"))
    for k in range(9):
        r.placa(qr, -0.066 + 0.016 * k, -0.0648 + 0.016 * k, 0.086, 0.094, 0.0227, BRI, tom=PRETO)
    r.torno(qr.p(0.048, 0.045, 0.022), [(0, 0.012), (0.020, 0.011), (0.022, 0)], ACO, 10, qr.c, tom=0.8)
    r.torno(qr.p(0.072, 0.115, 0), [(0.0055, 0.014), (0.0055, 0)], ACO, 6, tom=0.6)
    r.tubo([qr.p(0.072, 0.118, 0), qr.p(0.115, 0.30, -0.02), qr.p(0.175, 0.56, -0.05)], [0.0032, 0.0024, 0.0016], ACO, 5, tom=0.95)
    r.tubo([qr.p(-0.085, 0.10, 0), qr.p(-0.112, 0.06, 0.006), qr.p(-0.108, 0.006, 0.02), qr.p(-0.07, 0.003, 0.05)], 0.0025, BRI, 4, tom=PRETO)
    return [m, c, r], [((-X, X), (0, H), (-Z, Z))], []


@movel("armario_ferramentas")
def armario():
    """Armario de aco. `porta_e` abre em Y negativo e `porta_d` em Y positivo; cadeado aberto pendurado na `porta_d`."""
    m, i = Malha("armario_ferramentas", semente=455), Malha("interior", (0, 1, 0), 456)
    X, P, H = 0.45, 0.225, 1.80
    c = cor("#56666e")
    for s in (-1, 1):
        q = Quadro((s * X, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0))
        m.placa(q, -P, P - 0.0, 0.06, H, 0, TIN, passo=0.7, tom=esc(c, 0.9))
        q = Quadro((s * (X - 0.004), 0, 0), (0, 0, s), (0, 1, 0), (-s, 0, 0))
        i.placa(q, -P + 0.004, P, 0.08, H - 0.02, 0, TIN, passo=0.7, tom=esc(c, 0.55))
        for z in (-P + 0.03, P - 0.03):
            m.caixa(G, sorted((s * X, s * (X - 0.05))), (0, 0.07), (z - 0.025, z + 0.025), TIN, 0.003, eixo="b", tom=esc(c, 0.7))
    m.caixa(G, (-X - 0.005, X + 0.005), (H - 0.02, H + 0.01), (-P, P + 0.018), TIN, 0.005, tom=c)
    m.moldura(Quadro((0, 0, P)), -X, X, 0.06, H, [(0, 0), (0.018, 0), (0.018, -0.02)], TIN, tom=esc(c, 0.85))
    i.placa(Quadro((0, 0, -P + 0.004)), -X, X, 0.08, H - 0.02, 0, TIN, passo=0.7, tom=esc(c, 0.45))
    ys = (0.08, 0.52, 0.94, 1.36)
    for y in ys:
        i.ext(G, "a", ret(y - 0.018, y, -P + 0.005, P - 0.02), -X + 0.005, X - 0.005, TIN, tom=esc(c, 0.7))
    r = i.rnd
    # em baixo: latas de tinta e galao; depois caixa de ferramentas; luvas e cordas; frascos
    for x, k in ((-0.28, "#b9b6ab"), (-0.02, "#6b6f6d"), (0.24, "#8a5a2a")):
        i.torno((x, 0.08, 0), [(0, 0.225), (0.09, 0.225), (0.105, 0.235), (0.105, 0)], BRI, 11, tom=cor(k))
    i.caixa(G, (-0.36, 0.06), (0.52, 0.70), (-0.12, 0.12), BRI, 0.01, tom=cor("#a3341f"))
    i.tubo([(-0.25, 0.70, 0), (-0.25, 0.745, 0), (-0.05, 0.745, 0), (-0.05, 0.70, 0)], 0.008, BRI, 5, tom=PRETO)
    i.caixa(G, (0.13, 0.38), (0.52, 0.64), (-0.10, 0.10), BRI, 0.008, tom=cor("#c9862e"))
    for k in range(3):                     # corda enrolada
        i.tubo([(-0.22 + 0.10 * math.cos(math.tau * j / 9), 0.955 + 0.024 * k, 0.02 + 0.10 * math.sin(math.tau * j / 9)) for j in range(9)][::-1], 0.013, TIN, 5, fechado=True, tom=cor("#a89468"))
    for k, (x, g) in enumerate(((0.12, 0.2), (0.27, -0.2))):          # luvas
        fofo(i, (x - 0.055, x + 0.055), (0.94, 0.972), (-0.08, 0.13), 0.014, TIN, tom=cor("#b59a4a"))
    for x, h, k in ((-0.34, 0.20, "#3f6a4a"), (-0.22, 0.16, "#d9b23c"), (-0.10, 0.22, "#2f5a7a"), (0.05, 0.14, "#8d3a30"), (0.20, 0.19, "#b9b6ab"), (0.33, 0.17, "#1f2422")):
        i.torno((x, 1.36, r.uniform(-0.05, 0.06)), [(0, h), (0.014, h), (0.014, h - 0.03), (0.038, h - 0.06), (0.038, 0)], BRI, 8, tom=cor(k))
    ps = []
    for n, s in (("porta_e", -1), ("porta_d", 1)):
        d = Malha(n, (s * (X - 0.002), 0, P), 457)
        a = sorted((s * (X - 0.002), s * 0.002))
        d.caixa(G, a, (0.075, H - 0.022), (P + 0.001, P + 0.018), TIN, 0.003, eixo="b", segs=2, tom=esc(c, 1.02))
        q = Quadro((0, 0, P + 0.0182))
        d.moldura(q, a[0] + 0.05, a[1] - 0.05, 0.14, H - 0.09, [(0, 0), (0.006, -0.003), (0.012, 0)], TIN, tom=esc(c, 0.8), liso=20)
        for k in range(4):                 # respiros
            y = 1.52 + 0.030 * k
            d.ext(q, "a", [(y + 0.014, 0.0), (y, 0.007), (y - 0.002, 0.0)], a[0] + 0.12, a[1] - 0.12, TIN, fechado=False, tom=esc(c, 0.7))
        borrao(d, q, s * r.uniform(0.15, 0.35), 0.16, 0.045, 0.05, 0.0004, TIN, esc(FERRUGEM, 0.8), 9, 0.4)
        d.caixa(q, sorted((s * 0.012, s * 0.045)), (0.88, 1.00), (0, 0.022), ACO, 0.004, eixo="b", tom=0.6)
        if s > 0:                          # cadeado aberto na argola
            d.caixa(q, (0.012, 0.044), (0.795, 0.840), (0.012, 0.030), "mat_latao", 0.004, eixo="b")
            d.tubo([q.p(0.018, 0.840, 0.021), q.p(0.018, 0.885, 0.021), q.p(0.028, 0.897, 0.021), q.p(0.038, 0.885, 0.021), q.p(0.038, 0.858, 0.021)], 0.0032, ACO, 5, tom=0.9)
        ps.append(d)
    return [m, i] + ps, [((-X, X), (0, H), (-P, P + 0.02))], []


@movel("viga", False, 0.20, 0.3)
def viga():
    """Viga I de aco com 5,98 m em X, origem no centro da mesa de baixo. Amassado, arranhoes, emenda soldada e chapa nova."""
    m = Malha("viga", semente=461)
    X, B, HV, t = 2.99, 0.085, 0.24, 0.012
    c = cor("#5c4238")
    n = 26
    xs = [-X + 2 * X * k / n for k in range(n + 1)]
    xd = -0.95                                 # onde bateu
    def am(x, z):                              # a aba de baixo entorta para cima, do lado +Z
        k = math.exp(-((x - xd) / 0.20) ** 2)
        return 0.050 * k * max(0.0, (z + 0.02) / B), 0.012 * k
    pf = [(0, -B), (0, 0.0), (0, B), (t, B), (t, 0.006), (HV - t, 0.006), (HV - t, B), (HV, B), (HV, -B), (HV - t, -B), (HV - t, -0.006), (t, -0.006), (t, -B)]
    vs = []
    for x in xs:
        for y, z in pf:
            dy, dz = am(x, z) if y < 0.02 else (0, 0)
            vs.append((x, y + dy, z - dz))
    w = len(pf)
    for i in range(n):
        for k in range(w):
            q = (i * w + k, i * w + (k + 1) % w, (i + 1) * w + (k + 1) % w, (i + 1) * w + k)
            x = (xs[i] + xs[i + 1]) / 2
            j = 1 + 0.14 * math.sin(3.1 * x + k) + 0.08 * math.sin(9 * x)
            v4 = [Vector(vs[a]) for a in q]
            m.peca(v4, [(0, 1, 2, 3)], BRI, (1, 0, 0), (min(1, c[0] * j), c[1] * j, c[2] * j * 0.95), 30)
    baixo = Quadro((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    nu, novo = cor("#a9a7a1"), cor("#c8cac8")
    # impacto: metal exposto e arranhoes, acompanhando o amassado
    def risco(x0, z0, x1, z1, e, tom, cc=0.0014):
        d = Vector((x1 - x0, z1 - z0, 0)).normalized()
        k = 5
        for i in range(k):
            p = []
            for u, s in ((i / k, -1), ((i + 1) / k, -1), ((i + 1) / k, 1), (i / k, 1)):
                g = e * s * (1 - abs(2 * u - 1) ** 2 * 0.85)
                x, z = x0 + (x1 - x0) * u - d.y * g, z0 + (z1 - z0) * u + d.x * g
                p.append(Vector((x, am(x, z)[0] - cc, z - am(x, z)[1])))
            m.peca(p, [(0, 1, 2, 3)], BRI, tom=tom)
    for x0, z0, x1, z1, e in ((-1.32, 0.060, -0.62, 0.030, 0.006), (-1.20, 0.020, -0.55, -0.030, 0.005), (-1.10, 0.075, -0.80, 0.050, 0.010), (-1.25, -0.030, -0.90, -0.055, 0.004), (-0.95, 0.078, -0.45, 0.066, 0.004), (0.55, 0.05, 0.95, -0.02, 0.004)):
        risco(x0, z0, x1, z1, e, esc(nu, m.rnd.uniform(0.75, 1.0)))
    for k in range(7):                         # fuligem da solda em volta
        borrao(m, baixo, 0.30 + m.rnd.uniform(-0.13, 0.13), m.rnd.uniform(-0.035, 0.035), 0.075, 0.034, 0.0008 + 0.0001 * k, BRI, cor("#2a2422"), 10, 0.3)
    # solda recente: cordao claro em escama atravessando a mesa e subindo pela alma, mais uma chapa nova
    m.caixa(Quadro((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.42, 0.86), (-0.062, 0.062), (0, 0.010), ACO, 0.003, segs=2, tom=0.92)
    def cordao(p0, p1, nor, passos):
        a, b, nor = Vector(p0), Vector(p1), Vector(nor)
        d = (b - a) / passos
        l = d.normalized().cross(nor)
        for k in range(passos):
            o = a + d * k
            pts = [o + l * -0.010, o + d * 0.35 + l * -0.007 + nor * 0.006, o + d * 0.35 + l * 0.007 + nor * 0.006, o + l * 0.010, o + d * 1.1 + l * 0.009, o + d * 1.1 + l * -0.009]
            f = [(0, 1, 2, 3), (1, 5, 4, 2)]
            nn = (pts[1] - pts[0]).cross(pts[2] - pts[1])
            m.peca(pts, f if nn.dot(nor) > 0 else [g[::-1] for g in f], ACO, tom=(1.0, 0.98, 0.92) if k % 2 else (0.84, 0.84, 0.86))
    cordao((0.30, -0.001, -B), (0.30, -0.001, B), (0, -1, 0), 14)
    for s in (-1, 1):
        cordao((0.30, 0.014, s * 0.0065), (0.30, HV - 0.014, s * 0.0065), (0, 0, s), 16)
        cordao((0.42, -0.004, s * 0.064), (0.86, -0.004, s * 0.064), (0, -0.7, s * 0.7), 26)
    for s in (-1, 1):                          # chapas de apoio nas paredes
        m.caixa(G, sorted((s * X, s * (X - 0.015))), (-0.07, HV + 0.05), (-0.14, 0.14), BRI, 0.003, eixo="b", tom=cor("#4a4d4c"))
        for y in (-0.03, HV + 0.02):
            for z in (-0.105, 0.105):
                m.torno((s * (X - 0.015), y, z), [(0, 0.012), (0.014, 0.012), (0.015, 0)], ACO, 6, (-s, 0, 0), tom=0.5)
    return m


@movel("relogio_destruido", False, 0.05, 0.3)
def relogio_destruido():
    """Relogio de parede quebrado, caido de costas; parado as 23h59. Origem no chao, no centro."""
    base = M_RELOGIO()
    m = Malha("relogio_destruido", semente=463)
    v = Malha("cacos", semente=464)
    a, b = math.radians(-90 + 7), math.radians(24)     # de costas, um lado mais alto
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)

    def gira(p, h=0.012):
        x, y, z = p
        y, z = y * ca - z * sa, y * sa + z * ca
        x, z = x * cb + z * sb, -x * sb + z * cb
        return Vector((x, y + h, z))
    for peca_ in base:
        ang = {"ponteiro_hora": math.radians(-359.5), "ponteiro_minuto": math.radians(-354)}.get(peca_.nome, 0)
        vs = []
        for p in peca_.v:
            p = Vector((p.x * math.cos(ang) - p.y * math.sin(ang), p.x * math.sin(ang) + p.y * math.cos(ang), p.z))
            r = math.hypot(p.x, p.y)
            if r > 0.16 and peca_.nome == "relogio_romano":        # aro amassado num canto
                t = math.atan2(p.y, p.x)
                k = max(0, math.cos(t - 0.7)) ** 6
                p = p * (1 - 0.16 * k)
                p.z += 0.0
            vs.append(gira(p, 0.036))
        o = len(m.v)
        m.v += vs
        for f, ns, uv, mt, t in zip(peca_.f, peca_.n, peca_.uv, peca_.m, peca_.t):
            nn = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[1]])
            nn = nn.normalized() if nn.length > 1e-12 else Vector((0, 1, 0))
            m.f.append(tuple(o + i for i in f)); m.n.append([nn] * len(f)); m.uv.append(uv); m.m.append(TIN); m.t.append(t if isinstance(t, tuple) else esc(MATERIAIS[mt][0], t))
    # rachaduras no mostrador
    for t0 in (0.9, 2.2, 3.9, 5.3):
        p, t = Vector((0.03, 0.02, 0.0252)), t0
        for _ in range(4):
            t += m.rnd.uniform(-0.5, 0.5)
            q_ = p + Vector((math.cos(t), math.sin(t), 0)) * 0.034
            if math.hypot(q_.x, q_.y) > 0.165:
                break
            n = Vector((-math.sin(t), math.cos(t), 0)) * 0.0011
            m.peca([gira(p - n, 0.036), gira(q_ - n, 0.036), gira(q_ + n, 0.036), gira(p + n, 0.036)], [(0, 1, 2, 3)], TIN, tom=cor("#3a3128"))
            p = q_
    for _ in range(11):                       # vidro e lascas de madeira pelo chao
        t, d, r = v.rnd.uniform(0, 6.3), v.rnd.uniform(0.22, 0.52), v.rnd.uniform(0.012, 0.038)
        o = Vector((d * math.cos(t), 0.003, d * math.sin(t)))
        k = [o + Vector((r * math.cos(g), v.rnd.uniform(0, 0.004), -r * math.sin(g))) * 1.0 for g in sorted(v.rnd.uniform(0, 6.3) for _ in range(3))]
        if (k[1] - k[0]).cross(k[2] - k[1]).length > 1e-6:
            v.peca(k, [(0, 1, 2)], "mat_vidro")
    for x, z, g, l in ((0.27, 0.12, 0.5, 0.09), (-0.24, 0.20, 1.9, 0.06), (0.10, -0.30, 2.8, 0.07)):
        q_ = Quadro((x, 0, z), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.ext(q_, "a", [(0, -0.010), (0.014, -0.004), (0.004, 0.010), (0, 0.012)], 0, l, TIN, tampas="-+", tom=cor("#4a2f20"))
    return [m, v]


@movel("mancha", False, 0.01, 0.0)
def mancha():
    """Mancha antiga absorvida pelo cimento, 1,7 x 1,4 m. Usa a textura e o tom do proprio piso, escurecendo da
    borda para dentro; por isso so casa com o chao em (10.25, 0, -15.50), giro 0."""
    m = Malha("mancha", semente=467)
    OX, OZ, n = 10.25, -15.50, 32

    def folha_(cx, cz, rx, rz, aneis, n, irr, alt):
        f = 1.1
        ds = [1 + irr * (0.6 * math.sin(2 * math.tau * k / n + f) + 0.4 * math.sin(5 * math.tau * k / n + 2 * f)) + m.rnd.uniform(-irr, irr) * 0.3 for k in range(n)]
        vs, ts = [Vector((cx, alt, cz))], [aneis[-1][1]]
        for r, t in aneis[:-1]:
            for k in range(n):
                d = 1 + (ds[k] - 1) * (0.4 + 0.6 * r)
                vs.append(Vector((cx + rx * r * d * math.cos(math.tau * k / n), alt if r < 1 else 0.0006, cz - rz * r * d * math.sin(math.tau * k / n))))
                ts.append(t)
        j = len(aneis) - 1
        fs = [(1 + i * n + k, 1 + i * n + (k + 1) % n, 1 + (i + 1) * n + (k + 1) % n, 1 + (i + 1) * n + k) for i in range(j - 1) for k in range(n)]
        fs += [(0, 1 + (j - 1) * n + k, 1 + (j - 1) * n + (k + 1) % n) for k in range(n)]
        o = len(m.f)
        m.peca(vs, fs, "mat_ext_cimento", uv=[((v.x + OX) / ESCALA_UV["mat_ext_cimento"], -(v.z + OZ) / ESCALA_UV["mat_ext_cimento"]) for v in vs])
        for i, fc in enumerate(fs):           # tom por vertice: piso x escurecimento
            m.ao_fixo = getattr(m, "ao_fixo", {})
            m.ao_fixo[o + i] = [tuple(tom_chao(vs[w].x + OX, vs[w].z + OZ) * c for c in ts[w]) for w in fc]
    g = lambda k, q=0.0: (k, k * (1 - 0.05 * q), k * (0.98 - 0.12 * q))
    folha_(0, 0, 0.82, 0.66, [(1.0, g(1)), (0.95, g(0.80, .5)), (0.91, g(0.60, 1)), (0.84, g(0.66, 1)), (0.55, g(0.50, 1)), (0, g(0.46, 1))], n, 0.20, 0.0022)
    for x, z, r in ((0.98, 0.20, 0.09), (0.80, -0.60, 0.07), (-0.92, 0.36, 0.08), (-0.62, -0.72, 0.06)):
        folha_(x, z, r, r * 0.8, [(1.0, g(1)), (0.7, g(0.66, 1)), (0, g(0.62, 1))], 10, 0.2, 0.0016)
    m.depois = lambda: [m.ao.__setitem__(i, list(v)) for i, v in m.ao_fixo.items()]
    return m


@movel("alcapao", False, 0.08)
def alcapao():
    """Alcapao de ferro no piso (0,90 x 0,90). `tampa` abre em X negativo (dobradica em Z = -0,41). `cadeado` a parte."""
    m, t, k = Malha("alcapao", semente=471), Malha("tampa", (0, 0.022, -0.41), 472), Malha("cadeado", (0, 0.05, 0.33), 473)
    q = CHAO
    m.placa(q, -0.41, 0.41, -0.41, 0.41, 0.0012, BRI, tom=cor("#070707"))                              # o escuro la embaixo
    m.moldura(q, -0.47, 0.47, -0.47, 0.47, [(0, 0), (0.004, 0.020), (0.055, 0.020), (0.058, 0.0014)], ACO, tom=(0.48, 0.43, 0.39), liso=20)
    t.caixa(G, (-0.408, 0.408), (0.016, 0.028), (-0.408, 0.408), ACO, 0.003, segs=2, tom=(0.60, 0.55, 0.50))
    q = Quadro((0, 0.0284, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    for i in range(8):
        for j in range(8):
            a, b = -0.34 + 0.097 * i, -0.34 + 0.097 * j
            if abs(a) < 0.13 and b < -0.22:
                continue
            s = 1 if (i + j) % 2 else -1
            t.peca([q.p(a - 0.024, b - s * 0.012, 0), q.p(a - 0.018, b - s * 0.020, 0), q.p(a + 0.024, b + s * 0.012, 0), q.p(a + 0.018, b + s * 0.020, 0)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], ACO, tom=0.78)
    for x in (-0.26, 0.26):
        t.torno((x, 0.026, -0.41), [(0, 0.05), (0.014, 0.05), (0.014, -0.05), (0, -0.05)], ACO, 8, (1, 0, 0), tom=0.45)
    t.tubo([(-0.075, 0.026, 0.17), (-0.075, 0.056, 0.17), (0.075, 0.056, 0.17), (0.075, 0.026, 0.17)], 0.008, ACO, 6, tom=0.6)
    borrao(t, q, -0.30, 0.28, 0.07, 0.05, 0.0006, BRI, esc(FERRUGEM, 0.85), 10, 0.35)
    borrao(t, q, 0.27, -0.10, 0.05, 0.07, 0.0006, BRI, esc(FERRUGEM, 0.75), 10, 0.35)
    t.caixa(G, (-0.03, 0.03), (0.028, 0.034), (0.26, 0.40), ACO, 0.001, eixo="c", tom=0.6)             # ferrolho
    m.tubo([(-0.022, 0.018, 0.435), (-0.022, 0.050, 0.435), (0.022, 0.050, 0.435), (0.022, 0.018, 0.435)], 0.006, ACO, 5, tom=0.6)
    k.caixa(G, (-0.032, 0.032), (0.021, 0.043), (0.452, 0.505), "mat_latao", 0.004, tom=0.9)
    k.tubo([(-0.018, 0.032, 0.455), (-0.018, 0.036, 0.428), (0.0, 0.037, 0.418), (0.018, 0.036, 0.428), (0.018, 0.032, 0.455)], 0.0045, ACO, 5)
    return [m, t, k]


@movel("planta_antiga", False, 0.02, 0.2)
def planta():
    """Folha de 0,72 x 0,72 presa com fita, um canto levantado. Origem no centro da face de tras."""
    m = Malha("planta_antiga", semente=475)
    L, n = 0.36, 6
    vs, uv = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            z = 0.003 + 0.004 * abs(math.sin(math.pi * 1.5 * u)) + 0.075 * max(0, (u - 0.62) + (0.34 - v)) ** 1.6 * 2.0
            vs.append((-L + 2 * L * u, -L + 2 * L * v, z))
            uv.append((0.502 + 0.496 * u, 0.004 + 0.992 * v))
    w = n + 1
    fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(n) for i in range(n)]
    m.peca(vs, fs, PAP, uv=uv, liso=70)
    m.peca([Vector(p) - Vector((0, 0, 0.0008)) for p in vs], [f[::-1] for f in fs], TIN, tom=cor("#a9a48f"), liso=70)
    for x, y, g in ((-0.33, 0.34, 0.7), (0.33, 0.34, -0.75), (-0.34, -0.33, -0.7)):
        q = Quadro((x, y, 0.0092), (math.cos(g), math.sin(g), 0), (-math.sin(g), math.cos(g), 0), (0, 0, 1))
        m.placa(q, -0.055, 0.055, -0.012, 0.012, 0, TIN, tom=cor("#c9b98a"))
    return m


@movel("lampada_grade", False, 0.06, 0.4)
def lampada_grade():
    """Origem no forro. `pendente` balanca (X ou Z) com a origem no gancho; dentro dele, `lampada`."""
    m, p, l = Malha("lampada_grade", semente=477), Malha("pendente", (0, -0.03, 0), 478), Malha("lampada", (0, -0.80, 0), 479)
    m.torno((0, 0, 0), [(0.050, 0.0), (0.046, -0.016), (0.012, -0.022), (0, -0.022)], ACO, 10, tom=0.55)
    m.tubo([(0, -0.02, 0.012), (0, -0.036, 0.010), (0, -0.036, -0.010), (0, -0.02, -0.012)], 0.004, ACO, 5, tom=0.6)
    p.tubo([(0, -0.03, 0), (0, -0.70, 0)], 0.0055, BRI, 5, tampas=False, tom=PRETO)
    p.torno((0, 0, 0), [(0.010, -0.69), (0.034, -0.705), (0.040, -0.74), (0.040, -0.772), (0.046, -0.775), (0.046, -0.786), (0, -0.786)], ACO, 10, tom=0.55)
    p.torno((0, 0, 0), [(0.046, -0.735), (0.13, -0.775), (0.134, -0.782), (0.128, -0.780), (0.046, -0.742)], BRI, 14, tom=cor("#3f5a48"), liso=30)
    for k in range(6):
        t = math.tau * k / 6
        P = lambda r, y: (r * math.cos(t), y, r * math.sin(t))
        p.tubo([P(0.042, -0.780), P(0.062, -0.83), P(0.060, -0.90), P(0.036, -0.945), P(0.0, -0.957)], 0.0028, ACO, 4, tampas=False, tom=0.5)
    for y, r in ((-0.84, 0.063), (-0.90, 0.060)):
        p.tubo([(r * math.cos(math.tau * k / 12), y, r * math.sin(math.tau * k / 12)) for k in range(12)][::-1], 0.0026, ACO, 4, fechado=True, tom=0.5)
    l.torno((0, 0, 0), [(0.018, -0.786), (0.022, -0.805), (0.038, -0.845), (0.039, -0.870), (0.026, -0.905), (0, -0.918)], "mat_lampada", 10)
    return [m, p, l]


@movel("galoes")
def galoes():
    """Tambor de diesel com bomba, dois galoes, trapos e extintor. Canto de parede: costas em Z = -0,25."""
    m = Malha("galoes", semente=481)
    c = cor("#35536a")
    m.torno((0.22, 0, 0.03), [(0, 0.862), (0.262, 0.862), (0.275, 0.880), (0.285, 0.872), (0.280, 0.60), (0.290, 0.59), (0.290, 0.575), (0.280, 0.565), (0.280, 0.31), (0.290, 0.30), (0.290, 0.285), (0.280, 0.275), (0.285, 0.0)], BRI, 18, tom=c, liso=35)
    m.torno((0.33, 0.862, 0.10), [(0, 0.022), (0.030, 0.020), (0.032, 0)], ACO, 8, tom=0.6)
    m.tubo([(0.12, 0.86, -0.06), (0.12, 1.16, -0.06), (0.12, 1.20, 0.0), (0.12, 1.17, 0.08)], 0.016, ACO, 6, tom=0.55)
    m.tubo([(0.12, 1.12, -0.06), (-0.04, 1.20, -0.05)], 0.008, BRI, 5, tom=cor("#8d2f26"))
    q = Quadro((0.22, 0, 0.03), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    for x, z, cc in ((-0.24, 0.02, "#a3341f"), (-0.33, 0.30, "#b59a3a")):
        m.caixa(G, (x - 0.09, x + 0.09), (0, 0.32), (z - 0.13, z + 0.13), BRI, 0.02, eixo="b", tom=cor(cc))
        m.caixa(G, (x - 0.022, x + 0.022), (0.32, 0.375), (z - 0.05, z + 0.08), BRI, 0.008, eixo="c", tom=esc(cor(cc), 0.9))
        m.torno((x, 0.31, z - 0.09), [(0, 0.05), (0.022, 0.048), (0.024, 0)], BRI, 7, tom=PRETO)
        for s in (-1, 1):
            m.placa(Quadro((x + s * 0.0905, 0, z), (0, 0, -s), (0, 1, 0), (s, 0, 0)), -0.08, 0.08, 0.06, 0.24, 0, BRI, tom=esc(cor(cc), 0.8))
    trapo(m, 0.06, 0.36, 0.862, 0.01, 0.23, 0.06, TIN, cor("#9a8f7a"))
    trapo(m, -0.20, 0.10, 0, 0.32, 0.58, 0.07, TIN, cor("#7d6e59"))
    trapo(m, 0.06, 0.36, 0, 0.40, 0.62, 0.08, TIN, cor("#95685a"))
    borrao(m, CHAO, -0.05, -0.42, 0.34, 0.20, 0.0022, BRI, cor("#3a3833"), 16, 0.3)
    return m, [((-0.44, 0.50), (0, 0.86), (-0.25, 0.32))], []


def M_RELOGIO():
    return ORIG_RELOGIO()


ORIG_RELOGIO = M.relogio
M2.JUNTAR.clear()
JUNTAR3 = {"lampada_nua": {}, "tanque": {TIN: BRI}, "capas": {TIN: BRI}, "bancada_mauro": {TIN: BRI, ACO: BRI}, "painel": {TIN: BRI, ACO: BRI}, "medidor": {TIN: BRI, ACO: BRI}, "cabos": {ACO: BRI}, "armario_ferramentas": {BRI: TIN, "mat_latao": TIN, ACO: TIN},
           "viga": {}, "alcapao": {BRI: ACO, "mat_latao": ACO}, "galoes": {TIN: BRI, ACO: BRI}, "gerador": {ACO: BRI}, "lampada_grade": {BRI: ACO}}
for _n in JUNTAR3:
    M.FEITOS[_n] = (juntar(_n, M.FEITOS[_n][0], JUNTAR3), *M.FEITOS[_n][1:])
PORTAS = {"porta_servico": porta("porta_servico", folha_servico, 0.155, False, cor("#5a645f"), {BRI: ACO, FER: ACO}),
          "porta_maquinas": porta("porta_maquinas", folha_maquinas, 0.155, True, cor("#6d6242"), {})}

if __name__ == "__main__":
    for n in sys.argv[1:] or [*PORTAS, *M.FEITOS]:
        PORTAS[n]() if n in PORTAS else fazer(n)
