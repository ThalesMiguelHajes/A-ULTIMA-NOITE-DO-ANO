"""Moveis e objetos do trecho 2 (sala de estar, salao, escritorio). Uso: python arq_moveis.py [nome ...]

Origem no chao (ou na base, para o que fica em cima de outro movel); frente em +Z. Objetos de parede: origem no
centro da face de tras. Pecas que se mexem sao nos separados, com a origem no trilho ou no eixo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403
from arq_portas import almofada  # noqa: E402

ESC, CLA, FER, LAT = "mat_madeira_escura", "mat_madeira_clara", "mat_metal_escuro", "mat_latao"
TIN, BRI, COURO, TOA, INOX = "mat_cor_tinta", "mat_cor_brilho", "mat_cor_couro", "mat_cor_toalha", "mat_cor_inox"
G = GLOBAL
TRAS = lambda z: Quadro((0, 0, z), (-1, 0, 0), (0, 1, 0), (0, 0, -1))


def fofo(m, a, b, c, r, mat, puff=(0, 0, 0), tom=1.0, veio=(1, 0, 0), n=(4, 4, 4)):
    """Caixa de cantos redondos com a face um pouco estufada (almofadas, bracos de sofa)."""
    lim = (a, b, c)
    ce = [(x0 + x1) / 2 for x0, x1 in lim]
    h = [(x1 - x0) / 2 for x0, x1 in lim]

    def amostras(i):
        k = max(h[i] - r, h[i] * 0.05)
        meio = [-k + 2 * k * j / (n[i] - 3) for j in range(n[i] - 2)]
        return [-h[i]] + meio + [h[i]]
    s = [amostras(i) for i in range(3)]
    vs, ix, fs = [], {}, []

    def v(p):
        key = tuple(round(x, 5) for x in p)
        if key not in ix:
            nuc = [max(-(h[i] - r), min(h[i] - r, p[i])) for i in range(3)]
            d = Vector([p[i] - nuc[i] for i in range(3)])
            q = [nuc[i] + (d.normalized()[i] * r if d.length > 1e-9 else 0) for i in range(3)]
            for i in range(3):
                j, k = (i + 1) % 3, (i + 2) % 3
                if abs(p[i]) > h[i] - 1e-6:
                    q[i] += math.copysign(puff[i], p[i]) * max(0, 1 - (p[j] / h[j]) ** 2) * max(0, 1 - (p[k] / h[k]) ** 2)
            ix[key] = len(vs)
            vs.append([ce[i] + q[i] for i in range(3)])
        return ix[key]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for sg in (-1, 1):
            for u0, u1 in zip(s[j], s[j][1:]):
                for w0, w1 in zip(s[k], s[k][1:]):
                    f = []
                    for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1)):
                        p = [0, 0, 0]
                        p[i], p[j], p[k] = sg * h[i], u, w
                        f.append(v(p))
                    fs.append(tuple(f) if sg > 0 else tuple(f[::-1]))
    m.peca(vs, fs, mat, veio, tom, 80)


def simples(m, a, b, c, mat, tom=1.0, sem="", veio=(1, 0, 0)):
    """Caixa lisa; sem: faces omitidas entre 'x-','x+','y-','y+','z-','z+' (texto separado por espaco)."""
    p = [(x, y, z) for x in a for y in b for z in c]
    f = {"x-": (0, 1, 3, 2), "x+": (4, 6, 7, 5), "y-": (0, 4, 5, 1), "y+": (2, 3, 7, 6), "z-": (0, 2, 6, 4), "z+": (1, 5, 7, 3)}
    m.peca(p, [i for k, i in f.items() if k not in sem.split()], mat, veio, tom)


def pe(m, x, z, y1, mat=ESC, e=0.026, topo=1.35):
    """Pe quadrado que afina para baixo."""
    t = e * topo
    vs = [(x + sx * k, y, z + sz * k) for y, k in ((0, e), (y1, t)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    m.peca(vs, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], mat, (0, 1, 0), m.tom(0.1))


def puxador(m, q, x, y, c=0.0, mat=LAT):
    m.torno(q.p(x, y, c), [(0, 0.024), (0.011, 0.021), (0.013, 0.014), (0.006, 0.007), (0.006, 0)], mat, 6, q.c)


def concha(m, q, x, y, c=0.0, l=0.045, mat=LAT):
    m.ext(q, "a", [(y + 0.014, c), (y + 0.012, c + 0.014), (y - 0.004, c + 0.022), (y - 0.016, c + 0.020), (y - 0.016, c)], x - l, x + l, mat, fechado=True, tampas="-+", liso=60)


FEITOS = {}


def movel(nome, chao=True, alcance=0.35, forca=0.5):
    def deco(f):
        FEITOS[nome] = (f, chao, alcance, forca)
        return f
    return deco


def fazer(nome):
    limpar()
    f, chao, alcance, forca = FEITOS[nome]
    r = f()
    malhas, cols, vazios = r if isinstance(r, tuple) else (r, [], [])
    malhas = malhas if isinstance(malhas, list) else [malhas]
    oclusao(malhas, chao=chao, alcance=alcance, forca=forca, raios=20)
    for m in malhas:
        getattr(m, "depois", lambda: None)()
    t = 0
    for m in malhas:
        m.objeto()
        t += m.triangulos()
    for i, c in enumerate(cols):
        colisao(f"col_{nome}" + (str(i + 1) if len(cols) > 1 else ""), *c)
    for v in vazios:
        vazio(*v)
    exportar(nome + ".glb")
    print(f"== {nome:22s}{t:6d} tri  mats {len({x for m in malhas for x in m.m})}  desenhos {sum(len(set(m.m)) for m in malhas)}  nos {[m.nome for m in malhas]}")


# ==================================================================== sala

@movel("sofa")
def sofa():
    """Tres lugares, couro gasto."""
    m = Malha("sofa", semente=1)
    fofo(m, (-0.90, 0.90), (0.12, 0.33), (-0.40, 0.40), 0.03, COURO, tom=0.72)
    for s in (-1, 1):
        fofo(m, sorted((s * 0.86, s * 1.08)), (0.11, 0.63), (-0.43, 0.43), 0.075, COURO, (0.012, 0.015, 0.0), m.tom(0.08) * 0.9, (0, 0, 1), (4, 4, 4))
        for z in (-0.34, 0.34):
            pe(m, s * 0.96, z, 0.13, e=0.02)
    fofo(m, (-0.90, 0.90), (0.20, 0.82), (-0.45, -0.25), 0.06, COURO, (0, 0.0, 0), 0.8)
    for i in range(3):
        x = -0.573 + 0.573 * i
        d = 0.006 * (i - 1)
        fofo(m, (x - 0.284, x + 0.284), (0.31, 0.47), (-0.26, 0.42), 0.045, COURO, (0, 0.028, 0.012), m.tom(0.14))
        fofo(m, (x - 0.280, x + 0.280), (0.45 + d, 0.88 + d), (-0.30, -0.10), 0.065, COURO, (0, 0.012, 0.035), m.tom(0.14))
    return m, [((-1.08, 1.08), (0, 0.46), (-0.45, 0.43)), ((-1.08, 1.08), (0.46, 0.86), (-0.45, -0.12))], []


@movel("mesa_centro")
def mesa_centro():
    m = Malha("mesa_centro", semente=2)
    m.caixa(G, (-0.60, 0.60), (0.385, 0.425), (-0.33, 0.33), CLA, 0.008, segs=3)
    m.ext(G, "a", ret(0.12, 0.142, -0.24, 0.24, 0.004), -0.50, 0.50, ESC, segs=2, tom=0.9)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.ext(G, "b", ret(*sorted((sz * 0.27, sz * 0.215)), *sorted((sx * 0.54, sx * 0.485)), 0.006), 0, 0.385, ESC, tom=m.tom(0.1))
        m.ext(G, "c", ret(*sorted((sx * 0.525, sx * 0.50)), 0.31, 0.385), -0.22, 0.22, ESC)
    for s in (-1, 1):
        m.ext(G, "a", ret(0.31, 0.385, *sorted((s * 0.255, s * 0.23))), -0.49, 0.49, ESC)
    return m, [((-0.60, 0.60), (0, 0.425), (-0.33, 0.33))], []


def livro(m, x, y, z, l, h, p, giro, capa, deitado=True):
    """Livro ou revista deitado: capa colorida e miolo claro."""
    co, si = math.cos(giro), math.sin(giro)
    q = Quadro((x, y, z), (co, 0, -si), (0, 1, 0), (si, 0, co))
    m.caixa(q, (-l / 2, l / 2), (0, h), (-p / 2, p / 2), TIN, 0, tampas="-+", tom=cor(capa))
    if h > 0.012:
        m.ext(q, "a", ret(h * 0.14, h * 0.86, -p / 2 + 0.01, p / 2 + 0.0012), -l / 2 + 0.012, l / 2 + 0.0012, TIN, tampas="+", tom=cor("#d9cba6"))


@movel("revistas", False, 0.12)
def revistas():
    """Livros e revistas da mesa de centro; uma aberta."""
    m = Malha("revistas", semente=3)
    y = 0
    for l, h, p, g, c in ((0.27, 0.030, 0.20, 0.12, "#5b2f28"), (0.24, 0.026, 0.17, -0.10, "#2f4a52"), (0.20, 0.022, 0.14, 0.25, "#a5803c")):
        livro(m, -0.17, y, 0.0, l, h, p, g, c)
        y += h
    for i, (g, c) in enumerate(((0.5, "#8b9a86"), (0.32, "#b56f52"), (0.18, "#cfc3a4"))):
        livro(m, 0.17, 0.005 * i, -0.06, 0.21, 0.005, 0.28, g, c)
    q = Quadro((0.17, 0.016, 0.0), (math.cos(0.18), 0, -math.sin(0.18)), (0, 1, 0), (math.sin(0.18), 0, math.cos(0.18)))
    # revista aberta, paginas arqueadas
    pf = [(0.003, -0.20), (0.012, -0.15), (0.013, -0.06), (0.002, 0.0), (0.013, 0.06), (0.012, 0.15), (0.003, 0.20)]
    qq = Quadro(q.o + Vector((0, 0, 0.17)), q.a, q.b, q.c)
    vs = [qq.p(a, b, c) for c in (0.13, -0.13) for b, a in pf]
    m.peca(vs, [(i, i + 1, i + 8, i + 7) for i in range(6)], TIN, tom=cor("#d8cfb8"), liso=60)
    for a0, a1, c0, c1, k in ((-0.17, -0.04, -0.11, 0.0, "#6d7f74"), (0.04, 0.17, -0.11, -0.05, "#9b6a4c"), (0.04, 0.17, -0.02, 0.10, "#b7ab92"), (-0.17, -0.04, 0.03, 0.10, "#b7ab92")):
        m.peca([qq.p(a, 0.0145, c) for a, c in ((a0, c1), (a1, c1), (a1, c0), (a0, c0))], [(0, 1, 2, 3)], TIN, tom=cor(k))
    return m


@movel("caneca_chocolate", False, 0.06)
def caneca():
    m = Malha("caneca_chocolate", semente=4)
    c = cor("#7c8f8a")
    m.torno((0, 0, 0), [(0.036, 0.088), (0.040, 0.086), (0.041, 0.02), (0.034, 0.0)], BRI, 12, tom=c)
    m.torno((0, 0, 0), [(0.037, 0.070), (0.0365, 0.088)], BRI, 12, tom=cor("#cfc8b6"))
    m.torno((0, 0, 0), [(0, 0.0705), (0.037, 0.0705)], BRI, 12, tom=cor("#4a2a18"))
    for i in range(3):
        a = i * 2.2
        simples(m, (0.012 * math.cos(a) - 0.007, 0.012 * math.cos(a) + 0.007), (0.068, 0.077), (0.012 * math.sin(a) - 0.007, 0.012 * math.sin(a) + 0.007), BRI, cor("#eee3d2"), "y-")
    m.tubo([(0.038, 0.070, 0), (0.062, 0.068, 0), (0.068, 0.045, 0), (0.058, 0.022, 0), (0.039, 0.022, 0)], 0.0055, BRI, 5, tom=c)
    return m


def lombadas(m, x0, x1, y, zf, alt, prof, denso=1.0, deitar=True):
    """Fileira de livros: so as faces que aparecem."""
    pal = ("#5a2a24", "#2d3f3a", "#7a5a2c", "#33405a", "#6b3b2a", "#40412c", "#8c7a58", "#4c2f3d", "#9a8a68", "#27322f", "#74402e")
    x = x0
    while x < x1 - 0.02:
        r = m.rnd.random()
        if r > denso:
            x += m.rnd.uniform(0.04, 0.10)
            continue
        if deitar and r < 0.07 and x + 0.2 < x1:
            yy = y
            for _ in range(m.rnd.randint(2, 4)):
                h = m.rnd.uniform(0.02, 0.035)
                l = m.rnd.uniform(0.15, 0.19)
                simples(m, (x, x + l), (yy, yy + h), (zf - prof, zf - m.rnd.uniform(0, 0.02)), TIN, cor(m.rnd.choice(pal), m.rnd.uniform(0.8, 1.2)), "y- z-")
                yy += h
            x += 0.2
            continue
        w, h = m.rnd.uniform(0.026, 0.054), alt * m.rnd.uniform(0.70, 0.97)
        w = min(w, x1 - x)
        z = zf - m.rnd.uniform(0, 0.025)
        c = cor(m.rnd.choice(pal), m.rnd.uniform(0.8, 1.25))
        simples(m, (x, x + w - 0.0015), (y, y + h), (zf - prof, z), TIN, c, "y- z-")
        if m.rnd.random() < 0.45:      # filete dourado
            yy = y + h * m.rnd.uniform(0.7, 0.85)
            m.peca([(x + 0.002, yy, z + 0.0006), (x + w - 0.0035, yy, z + 0.0006), (x + w - 0.0035, yy + 0.008, z + 0.0006), (x + 0.002, yy + 0.008, z + 0.0006)], [(0, 1, 2, 3)], TIN, tom=cor("#c49a4a"))
        x += w


@movel("estante")
def estante():
    """Estante alta com livros; `livro_manual` e o caderno de eletronica com anotacoes, um pouco para fora."""
    m = Malha("estante", semente=5)
    l, p, h = 0.72, 0.32, 2.05
    zt = -p / 2
    m.placa(Quadro((0, 0, zt + 0.012)), -l, l, 0, h - 0.04, 0, ESC, passo=0.8, tom=0.75)
    for s in (-1, 1):
        a = sorted((s * l, s * (l - 0.03)))
        m.ext(G, "b", ret(zt, p / 2, *a, 0.004), 0, h - 0.04, ESC, segs=3, tom=m.tom(0.08))
    m.caixa(G, (-l - 0.03, l + 0.03), (h - 0.04, h), (zt, p / 2 + 0.03), ESC, 0.008, segs=2)
    m.ext(G, "a", ret(0, 0.09, p / 2 - 0.03, p / 2 - 0.012), -l + 0.03, l - 0.03, ESC, segs=2, tom=0.85)
    ys = (0.09, 0.50, 0.88, 1.24, 1.60)
    for y in ys:
        m.ext(G, "a", ret(y, y + 0.024, zt + 0.012, p / 2 - 0.006, (0, 0.003, 0.003, 0)), -l + 0.03, l - 0.03, ESC, segs=2, tom=m.tom(0.1))
    zf = p / 2 - 0.05
    for i, (y, d) in enumerate(zip(ys, (0.86, 0.90, 0.86, 0.90, 0.72))):
        alt = (ys[i + 1] if i < 4 else h - 0.04) - y - 0.05
        if i == 3:       # vao onde fica o manual
            lombadas(m, -l + 0.035, 0.10, y + 0.024, zf, min(alt, 0.27), 0.17, d)
            lombadas(m, 0.165, l - 0.035, y + 0.024, zf, min(alt, 0.27), 0.17, d)
        else:
            lombadas(m, -l + 0.035, l - 0.035, y + 0.024, zf, min(alt, 0.30), 0.18, d)
    q = Malha("livro_manual", (0.132, ys[3] + 0.024, zf), 6)
    y0 = ys[3] + 0.0245
    simples(q, (0.108, 0.156), (y0, y0 + 0.25), (zf - 0.17, zf + 0.022), TIN, cor("#a8a08a"), "z-")
    simples(q, (0.107, 0.157), (y0 + 0.17, y0 + 0.205), (zf - 0.02, zf + 0.0235), TIN, cor("#8d3a2c"), "z-")
    for k in range(3):   # papeis marcando paginas
        simples(q, (0.117 + 0.011 * k, 0.123 + 0.011 * k), (y0 + 0.25, y0 + 0.262 + 0.006 * (k % 2)), (zf - 0.10 + 0.03 * k, zf - 0.08 + 0.03 * k), TIN, cor("#ded3ad"), "y-")
    return [m, q], [((-l, l), (0, h), (zt, p / 2))], []


@movel("rack")
def rack():
    """Movel baixo de duas portas com vao aberto: serve para a TV e para o radio."""
    m = Malha("rack", semente=7)
    l, h, p = 0.50, 0.56, 0.21
    m.caixa(G, (-l - 0.02, l + 0.02), (h - 0.03, h), (-p, p + 0.015), ESC, 0.007, segs=2)
    for x in (-l, l - 0.022):
        m.ext(G, "b", ret(-p, p, x, x + 0.022), 0.10, h - 0.03, ESC, segs=1, tom=m.tom(0.1))
    m.ext(G, "a", ret(0.10, 0.122, -p, p), -l + 0.022, l - 0.022, ESC)
    m.ext(G, "a", ret(0.38, 0.40, -p + 0.01, p - 0.01), -l + 0.022, l - 0.022, ESC)
    m.placa(Quadro((0, 0, -p + 0.012)), -l, l, 0.10, h - 0.03, 0, ESC, tom=0.6)
    q = Quadro((0, 0, p - 0.006))
    for s in (-1, 1):
        a = sorted((s * 0.003, s * (l - 0.024)))
        m.placa(q, *a, 0.125, 0.378, 0, ESC, furos=[(a[0] + 0.05, a[1] - 0.05, 0.175, 0.328)], tom=m.tom(0.1))
        almofada(m, q, a[0] + 0.05, a[1] - 0.05, 0.175, 0.328, 1.0)
        puxador(m, q, s * 0.03, 0.26)
        for z in (-p + 0.04, p - 0.04):
            pe(m, s * (l - 0.05), z, 0.10, e=0.018)
    return m, [((-l - 0.02, l + 0.02), (0, h), (-p, p + 0.015))], []


@movel("tv_tubo", False, 0.12)
def tv():
    """TV de tubo sem antena nem cabo. `tela` separada, para acender."""
    m, t = Malha("tv_tubo", semente=8), Malha("tela", (0, 0.24, 0.198))
    m.caixa(G, (-0.31, 0.31), (0.02, 0.47), (-0.10, 0.20), TIN, 0.014, eixo="a", tom=cor("#3a2b22"))
    vs = [(x * k, 0.245 + y * k, z) for z, k in ((-0.10, 1), (-0.27, 0.62)) for x, y in ((-0.285, -0.2), (0.285, -0.2), (0.285, 0.2), (-0.285, 0.2))]
    m.peca(vs, [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)] + [(4, 7, 6, 5)], TIN, tom=cor("#1f1c1a"))
    q = Quadro((0, 0, 0.2005))
    m.moldura(q, -0.29, 0.155, 0.045, 0.445, [(0, 0), (0.006, 0.006), (0.022, 0.006), (0.034, -0.002)], TIN, tom=cor("#141312"))
    m.placa(q, 0.17, 0.285, 0.045, 0.445, 0.001, TIN, tom=cor("#6b6358"))
    for y in (0.385, 0.30):
        m.torno(q.p(0.228, y, 0.001), [(0, 0.022), (0.026, 0.020), (0.029, 0.0)], TIN, 10, q.c, tom=cor("#cfc6b2"))
        m.ext(q, "b", ret(0.021, 0.026, 0.225, 0.231), y, y + 0.024, TIN, tampas="-+", tom=cor("#2b2622"))
    for k in range(7):
        y = 0.075 + 0.022 * k
        m.placa(q, 0.185, 0.270, y, y + 0.010, 0.0016, TIN, tom=cor("#1c1a18"))
    for s in (-1, 1):
        for z in (-0.06, 0.15):
            simples(m, sorted((s * 0.27, s * 0.23)), (0, 0.022), (z - 0.015, z + 0.015), TIN, cor("#141312"), "y+")
    n = 6
    vs, uv = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            z = 0.199 + 0.018 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2) ** 0.8
            vs.append((-0.257 + 0.380 * u, 0.078 + 0.334 * v, z))
            uv.append((u, v))
    t.peca(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], "mat_cor_tela_apagada", uv=uv, liso=80)
    return [m, t]


@movel("radio_antigo", False, 0.08)
def radio():
    """Radio de valvula em caixa de madeira. `mostrador` aceso separado; botoes giram em Z; ponteiro anda em X."""
    m, d = Malha("radio_antigo", semente=9), Malha("mostrador", (0, 0.225, 0.1))
    p = [(-0.23, 0.012), (0.23, 0.012), (0.23, 0.22), (0.215, 0.262), (0.18, 0.288), (-0.18, 0.288), (-0.215, 0.262), (-0.23, 0.22)]
    m.ext(G, "c", p, -0.10, 0.10, ESC, tampas="-+", liso=50)
    m.ext(G, "c", ret(-0.24, 0.24, 0, 0.018, 0.004), -0.105, 0.108, ESC, tampas="-+", tom=0.8)
    q = Quadro((0, 0, 0.1002))
    # pano do alto-falante com ripas
    m.placa(q, -0.205, 0.205, 0.085, 0.19, 0.0004, TIN, passo=0.1, tom=cor("#a98c5c"))
    m.moldura(q, -0.213, 0.213, 0.077, 0.198, [(0, 0), (0.001, 0.007), (0.008, 0.007), (0.009, 0.0006)], ESC, tom=0.75)
    for k in range(1, 8):
        x = -0.205 + 0.41 * k / 8
        m.ext(q, "b", [(0.0005, x - 0.004), (0.006, x - 0.003), (0.006, x + 0.003), (0.0005, x + 0.004)], 0.084, 0.191, ESC, fechado=False, tom=0.9)
    m.moldura(q, -0.15, 0.15, 0.203, 0.252, [(0, 0), (0.001, 0.005), (0.006, 0.005), (0.007, 0.0006)], TIN, tom=cor("#b08d45"))
    d.placa(q, -0.144, 0.144, 0.209, 0.246, 0.0012, "mat_lampada", tom=0.85)
    for k in range(13):       # escala sem numeros
        x = -0.125 + 0.25 * k / 12
        m.placa(q, x - 0.0010, x + 0.0010, 0.226, 0.226 + (0.013 if k % 3 == 0 else 0.008), 0.0018, TIN, tom=cor("#17120f"))
    po = Malha("ponteiro", (0.035, 0.2275, 0.1025))
    po.placa(q, 0.0338, 0.0362, 0.211, 0.244, 0.0024, TIN, tom=cor("#a3221a"))
    bs = []
    for n, x in (("botao_volume", -0.165), ("botao_sintonia", 0.165)):
        b = Malha(n, (x, 0.047, 0.1))
        b.torno((x, 0.047, 0.1), [(0, 0.024), (0.019, 0.022), (0.022, 0.004), (0.022, 0)], TIN, 10, (0, 0, 1), tom=cor("#d8caa6"))
        b.placa(Quadro((x, 0.047, 0.1243)), -0.0015, 0.0015, 0.004, 0.018, 0, TIN, tom=cor("#4a3424"))
        bs.append(b)
    return [m, d, po] + bs


@movel("abajur", False, 0.15)
def abajur():
    """Abajur de pano. `cupula` acesa separada."""
    m, c = Malha("abajur", semente=10), Malha("cupula", (0, 0.30, 0))
    m.torno((0, 0, 0), [(0.012, 0.31), (0.012, 0.235), (0.030, 0.222), (0.062, 0.17), (0.066, 0.12), (0.045, 0.06), (0.032, 0.035), (0.062, 0.018), (0.064, 0.0)], BRI, 12, tom=cor("#5d7268"))
    pf = [(0.105, 0.46), (0.165, 0.265)]
    c.torno((0, 0, 0), pf, "mat_lampada", 14, tom=0.9)
    c.torno((0, 0, 0), [(r - 0.003, h) for r, h in pf[::-1]], "mat_lampada", 14, tom=0.95)
    for r, h in ((0.106, 0.457), (0.166, 0.268)):
        c.torno((0, 0, 0), [(r - 0.001, h + 0.006), (r + 0.002, h + 0.005), (r + 0.002, h - 0.005), (r - 0.001, h - 0.006)], TIN, 14, tom=cor("#7a3a2a"))
    return [m, c]


@movel("caixa_presentes", True, 0.2)
def presentes():
    """Caixa de papelao decorada, aberta, com os presentes do amigo secreto."""
    m = Malha("caixa_presentes", semente=11)
    w, h, p, e = 0.34, 0.34, 0.25, 0.012
    pap = cor("#a8804f")
    for q, l in ((Quadro((0, 0, p)), w), (TRAS(-p), w), (Quadro((w, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), p), (Quadro((-w, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), p)):
        m.placa(q, -l, l, 0, h, 0, TIN, tom=pap)
        qi = Quadro(q.p(0, 0, -e), -q.a, q.b, -q.c)
        m.placa(qi, -l + e, l - e, 0.02, h, 0, TIN, tom=cor("#8a6840"))
        m.placa(q, -l, l, 0.25, 0.285, 0.001, TIN, tom=cor("#8d2f2a"))
        n = round(l * 2 / 0.115)
        for i in range(n):      # estrelas simples de papel
            x, y = -l + (i + 0.5) * 2 * l / n, 0.13 + 0.05 * (i % 2)
            r = 0.028
            vs = [q.p(x + (r if k % 2 == 0 else r * 0.42) * math.sin(k * math.pi / 5), y + (r if k % 2 == 0 else r * 0.42) * math.cos(k * math.pi / 5), 0.0015) for k in range(10)] + [q.p(x, y, 0.0015)]
            m.peca(vs, [(10, (k + 1) % 10, k) for k in range(10)], TIN, tom=cor(("#d9b44a", "#e8dcc0", "#5f7f5e")[i % 3]))
        # aba aberta
        vs = [q.p(-l, h, 0), q.p(l, h, 0), q.p(l - 0.02, h - 0.075, 0.13), q.p(-l + 0.02, h - 0.075, 0.13)]
        m.peca(vs, [(3, 2, 1, 0)], TIN, tom=cor("#b58d5b"))
        m.peca(vs, [(0, 1, 2, 3)], TIN, tom=cor("#8a6840"))
    simples(m, (-w + e, w - e), (0.0, 0.10), (-p + e, p - e), TIN, cor("#6a4e30"), "y- x- x+ z- z+")
    for x, z, a, b, y0, y1, g, c1, c2 in ((-0.17, -0.08, 0.13, 0.11, 0.12, 0.40, 0.15, "#7d2b2b", "#d9b44a"), (0.13, -0.10, 0.12, 0.09, 0.12, 0.345, -0.2, "#35574a", "#e8dcc0"),
                                          (0.17, 0.12, 0.10, 0.09, 0.12, 0.30, 0.3, "#2f4a6b", "#d8d2c4"), (-0.06, 0.13, 0.11, 0.08, 0.12, 0.27, -0.1, "#c9a26a", "#8d2f2a")):
        q = Quadro((x, 0, z), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.ext(q, "b", ret(-b, b, -a, a), y0, y1, TIN, tampas="+", tom=cor(c1))
        for f, d in ((0.016, b + 0.001),):
            m.ext(q, "b", ret(-d, d, -f, f), y0, y1 + 0.0012, TIN, tampas="+", tom=cor(c2))
            m.ext(q, "b", ret(-f, f, -a - 0.001, a + 0.001), y0, y1 + 0.0016, TIN, tampas="+", tom=cor(c2))
        for s in (-1, 1):      # laco
            vs = [q.p(0, y1 + 0.002, 0), q.p(s * 0.055, y1 + 0.030, 0.020), q.p(s * 0.062, y1 + 0.022, -0.012), q.p(s * 0.020, y1 + 0.004, -0.020)]
            m.peca(vs, [(0, 1, 2, 3), (3, 2, 1, 0)], TIN, tom=cor(c2, 0.9))
    return m, [((-w - 0.02, w + 0.02), (0, 0.38), (-p - 0.02, p + 0.02))], []


@movel("pilha_lenha", True, 0.15)
def lenha():
    m = Malha("pilha_lenha", semente=12)
    y0 = 0.065
    linhas = [(5, 0.0), (4, 0.068), (3, 0.0), (2, 0.068)]
    for j, (n, d) in enumerate(linhas):
        for i in range(n):
            r = m.rnd.uniform(0.050, 0.066)
            x = -0.27 + d + i * 0.135
            z0, z1 = -0.17 + m.rnd.uniform(-0.02, 0.02), 0.17 + m.rnd.uniform(-0.02, 0.02)
            y = y0 + j * 0.112
            vs, k = [], 7
            f = m.rnd.random() * 6
            rs = [r * m.rnd.uniform(0.9, 1.08) for _ in range(k)]
            for z in (z0, z1):
                vs += [(x + rs[t] * math.cos(f + t * 2 * math.pi / k), y + rs[t] * math.sin(f + t * 2 * math.pi / k), z) for t in range(k)]
            m.peca(vs, [(t, (t + 1) % k, (t + 1) % k + k, t + k) for t in range(k)], ESC, (0, 0, 1), m.tom(0.3) * 0.75, 75)
            m.peca(vs[k:], [tuple(range(k))], CLA, (1, 0, 0), m.tom(0.2))
            m.peca(vs[:k], [tuple(range(k))[::-1]], CLA, (1, 0, 0), m.tom(0.2))
    return m, [((-0.34, 0.34), (0, 0.46), (-0.18, 0.18))], []


def foto_parede(m, x, y, l, a, cel, tomf=1.0, q=G):
    """Moldura fina com passe-partout e uma das quatro fotografias (coluna, linha de cima para baixo)."""
    m.moldura(q, x - l / 2, x + l / 2, y - a / 2, y + a / 2, [(0, 0), (0, 0.016), (0.004, 0.020), (0.018, 0.018), (0.022, 0.008)], ESC, tom=0.85, liso=40)
    i = 0.022
    m.placa(q, x - l / 2 + i, x + l / 2 - i, y - a / 2 + i, y + a / 2 - i, 0.007, "mat_papel", tom=0.92)
    foto(m, q, x, y, l - 0.11, a - 0.10, 0.0078, cel)


def foto(m, q, x, y, l, a, c, cel):
    u, v = cel[0] * 0.5, 0.5 - cel[1] * 0.5
    k = 0.004
    m.peca([q.p(x - l / 2, y - a / 2, c), q.p(x + l / 2, y - a / 2, c), q.p(x + l / 2, y + a / 2, c), q.p(x - l / 2, y + a / 2, c)], [(0, 1, 2, 3)], "mat_ext_fotos",
           uv=[(u + k, v + k), (u + 0.5 - k, v + k), (u + 0.5 - k, v + 0.5 - k), (u + k, v + 0.5 - k)])


@movel("fotos_construcao", False, 0.05)
def fotos_sala():
    """Duas fotografias em preto e branco da construcao da pousada (parede)."""
    m = Malha("fotos_construcao", semente=13)
    foto_parede(m, -0.30, 0.02, 0.50, 0.40, (0, 0))
    foto_parede(m, 0.27, -0.03, 0.44, 0.36, (1, 0))
    return m


def porta_retrato(nome, cel, l=0.20, a=0.16):
    m = Malha(nome, semente=14)
    inc = 0.22
    q = Quadro((0, 0.004, 0.02), (1, 0, 0), (0, math.cos(inc), -math.sin(inc)), (0, math.sin(inc), math.cos(inc)))
    m.moldura(q, -l / 2, l / 2, 0, a, [(0, -0.008), (0, 0.004), (0.004, 0.007), (0.014, 0.006), (0.017, 0.001)], LAT, liso=40)
    foto(m, q, 0, a / 2, l - 0.03, a - 0.03, 0.0015, cel)
    m.placa(Quadro(q.p(0, 0, -0.008), -q.a, q.b, -q.c), -l / 2, l / 2, 0, a, 0, LAT, tom=0.12)
    p0, p1 = q.p(0, a * 0.72, -0.008), Vector((0, 0.0, -0.075))
    vs = [p0 + Vector((-0.02, 0, 0)), p0 + Vector((0.02, 0, 0)), p1 + Vector((0.025, 0, 0)), p1 + Vector((-0.025, 0, 0))]
    m.peca(vs, [(0, 1, 2, 3), (3, 2, 1, 0)], LAT, tom=0.12)
    return m


@movel("retrato_vale", False, 0.05)
def retrato_vale():
    return porta_retrato("retrato_vale", (0, 1), 0.24, 0.19)


@movel("retrato_meninas", False, 0.05)
def retrato_meninas():
    return porta_retrato("retrato_meninas", (1, 1))


@movel("chave_pequena", False, 0.02)
def chave():
    """Chave de gaveta, 5 cm, deitada."""
    m = Malha("chave_pequena", semente=15)
    m.tubo([(-0.018 + 0.008 * math.cos(t * math.pi / 4), 0.0022, 0.010 * math.sin(t * math.pi / 4)) for t in range(8)][::-1], 0.0019, LAT, 4, fechado=True)
    m.tubo([(-0.010, 0.0022, 0), (0.027, 0.0022, 0)], 0.0019, LAT, 5)
    for x in (0.017, 0.024):
        simples(m, (x - 0.002, x + 0.002), (0.0010, 0.0034), (0, 0.008), LAT)
    return m


# =================================================================== salao

MX, MZ, MY = 1.90, 0.52, 0.76      # mesa principal
LUGARES = [(x, s) for s in (1, -1) for x in (-1.32, -0.44, 0.44, 1.32)]


def toalha(m, x, z, y, queda, passo=0.26, amp=0.022, r=0.03):
    """Tampo de pano e saia com ondas suaves."""
    m.placa(Quadro((0, y, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -x, x, -z, z, 0, TOA, passo=0.55)
    per = []
    for (x0, z0), (x1, z1), (nx, nz) in (((-x, z), (x, z), (0, 1)), ((x, z), (x, -z), (1, 0)), ((x, -z), (-x, -z), (0, -1)), ((-x, -z), (-x, z), (-1, 0))):
        n = max(2, round(math.hypot(x1 - x0, z1 - z0) / passo))
        n += n % 2
        per += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, nx, nz, i, n) for i in range(n)]
    k = len(per)
    vs = [(a, y, b) for a, b, *_ in per]
    for a, b, nx, nz, i, n in per:
        o = 0.022 if i == 0 else 0.010 + (amp if i % 2 else -amp * 0.4)
        if i == 0:      # canto cai mais aberto
            a, b = a + math.copysign(0.016, a), b + math.copysign(0.016, b)
            o = 0
        vs.append((a + nx * o, y - queda * (1.0 if i else 1.12), b + nz * o))
    m.peca(vs, [(i + k, (i + 1) % k + k, (i + 1) % k, i) for i in range(k)], TOA, (0, 1, 0), 0.96, 60)


@movel("mesa_salao")
def mesa_salao():
    m = Malha("mesa_salao", semente=21)
    toalha(m, MX, MZ, MY, 0.24)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.ext(G, "b", ret(*sorted((sz * 0.44, sz * 0.35)), *sorted((sx * 1.78, sx * 1.69)), 0.012), 0, 0.60, ESC, tom=m.tom(0.1))
    m.ext(G, "a", ret(0.10, 0.17, -0.03, 0.03, 0.008), -1.72, 1.72, ESC, segs=2)
    for s in (-1, 1):
        m.ext(G, "c", ret(s * 1.735 - 0.03, s * 1.735 + 0.03, 0.10, 0.17), -0.36, 0.36, ESC)
    return m, [((-MX, MX), (0, MY), (-MZ, MZ))], []


def lugar(m, v, x, z, g):
    """Prato, guardanapo em leque, garfo, faca e taca; `g` = giro (0: quem senta em +Z)."""
    co, si = math.cos(g), math.sin(g)
    P = lambda a, b, c: (x + a * co + c * si, b, z - a * si + c * co)
    y = 0.0012
    m.torno(P(0, y, 0), [(0.135, 0.017), (0.085, 0.006), (0.080, 0.0)][:2], BRI, 12, tom=cor("#d9d2c0"), liso=80)
    m.torno(P(0, y, 0), [(0, 0.0065), (0.085, 0.0065), (0.135, 0.0185)], BRI, 12, tom=cor("#ece6d6"), liso=30)
    m.torno(P(0, y, 0), [(0.122, 0.0162), (0.128, 0.0177)], BRI, 12, tom=cor("#7d3b32"), liso=30)
    # guardanapo em leque
    n = 6
    base = P(0, y + 0.009, 0.02)
    vs = [base]
    for i in range(n + 1):
        t = math.radians(-62 + 124 * i / n)
        vs.append(P(0.088 * math.sin(t), y + 0.012 + 0.088 * math.cos(t) * 0.8, 0.02 - 0.030 - (0.013 if i % 2 else 0)))
    fs = [(0, i + 2, i + 1) for i in range(n)]
    m.peca(vs, fs + [f[::-1] for f in fs], BRI, tom=cor("#a8564a"))
    q = Quadro(P(0, 0, 0), (co, 0, -si), (0, 1, 0), (si, 0, co))
    T = lambda a0, a1, c0, c1, c=0.0035: m.peca([q.p(a0, y + c, c1), q.p(a1, y + c, c1), q.p(a1, y + c, c0), q.p(a0, y + c, c0)], [(0, 1, 2, 3)], INOX)
    T(-0.182, -0.174, -0.02, 0.10)                      # garfo
    T(-0.190, -0.166, -0.045, -0.02)
    for a in (-0.190, -0.180, -0.170):
        T(a, a + 0.0045, -0.085, -0.045)
    T(0.170, 0.180, 0.01, 0.10)                         # faca
    m.peca([q.p(0.168, y + 0.0035, 0.01), q.p(0.181, y + 0.0035, 0.01), q.p(0.180, y + 0.0035, -0.09), q.p(0.172, y + 0.0035, -0.075)], [(0, 1, 2, 3)], INOX)
    t = P(0.16, y, -0.17)
    v.torno(t, [(0.031, 0.165), (0.038, 0.125), (0.030, 0.088), (0.005, 0.070), (0.004, 0.008), (0.031, 0.0)], "mat_vidro", 7, liso=80)


@movel("mesa_posta", False, 0.05, 0.35)
def mesa_posta():
    """Oito lugares ja postos, para a mesa do salao (origem no centro do tampo)."""
    m, v = Malha("mesa_posta", semente=22), Malha("tacas", semente=22)
    for x, s in LUGARES:
        lugar(m, v, x, s * 0.35, 0 if s > 0 else math.pi)
    return [m, v]


@movel("lugar_posto", False, 0.05, 0.35)
def lugar_posto():
    m, v = Malha("lugar_posto", semente=23), Malha("taca", semente=23)
    lugar(m, v, 0, 0, 0)
    return [m, v]


@movel("comida", False, 0.10)
def comida():
    """Pinhao na tigela de barro, entrevero na panela de ferro e pao: o centro da mesa na hora do jantar."""
    m = Malha("comida", semente=24)
    r = m.rnd
    m.torno((-0.42, 0, 0), [(0.125, 0.085), (0.135, 0.088), (0.130, 0.06), (0.085, 0.01), (0.075, 0.0)], TIN, 12, tom=cor("#8a4a2e"))
    m.torno((-0.42, 0, 0), [(0, 0.098), (0.07, 0.092), (0.126, 0.078)], TIN, 12, tom=cor("#4a2615"))
    for _ in range(16):
        a, d = r.uniform(0, 6.3), 0.1 * math.sqrt(r.random())
        x, z, g = -0.42 + d * math.cos(a), d * math.sin(a), r.uniform(0, 6.3)
        q = Quadro((x, 0.094 - d * 0.10, z), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.peca([q.p(-0.022, 0.004, 0), q.p(0, 0.002, 0.009), q.p(0.018, 0.004, 0), q.p(0, 0.002, -0.009), q.p(0.004, 0.016, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], TIN, tom=cor(r.choice(("#8a4522", "#a45a2c", "#6d3418"))), liso=80)
    m.torno((0.05, 0, 0), [(0.160, 0.075), (0.170, 0.078), (0.165, 0.02), (0.145, 0.0)], TIN, 14, tom=cor("#23211f"))
    m.torno((0.05, 0, 0), [(0, 0.066), (0.162, 0.062)], TIN, 14, tom=cor("#6a4120"))
    for s in (-1, 1):
        m.tubo([(0.05 + s * 0.165, 0.058, -0.035), (0.05 + s * 0.205, 0.062, -0.025), (0.05 + s * 0.205, 0.062, 0.025), (0.05 + s * 0.165, 0.058, 0.035)], 0.007, TIN, 4, tom=cor("#23211f"))
    for _ in range(26):
        a, d = r.uniform(0, 6.3), 0.14 * math.sqrt(r.random())
        x, z, e = 0.05 + d * math.cos(a), d * math.sin(a), r.uniform(0.010, 0.017)
        g = r.uniform(0, 1.5)
        q = Quadro((x, 0.060, z), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.ext(q, "b", ret(-e, e, -e * 0.8, e * 0.8), 0, r.uniform(0.012, 0.024), TIN, tampas="+", tom=cor(r.choice(("#8c4a2a", "#5a2f1c", "#b5502a", "#4f6a30", "#c98f4a"))))
    simples(m, (0.36, 0.72), (0, 0.018), (-0.10, 0.10), TIN, cor("#7a5230"), "y-")
    fofo(m, (0.40, 0.61), (0.016, 0.095), (-0.055, 0.055), 0.036, TIN, (0, 0.012, 0), cor("#b5773a"))
    for k in range(3):
        x = 0.630 + 0.022 * k
        vs = [(x + 0.03 * k * 0.3, 0.020 + y * 0.9, z) for y, z in ((0, -0.05), (0, 0.05), (0.045, 0.054), (0.070, 0.02), (0.070, -0.02), (0.045, -0.054))]
        m.peca(vs, [tuple(range(6))[::-1]], TIN, tom=cor("#e4cd9a"))
        m.peca([(p[0] - 0.012, p[1], p[2]) for p in vs], [tuple(range(6))], TIN, tom=cor("#e4cd9a"))
        m.peca(vs + [(p[0] - 0.012, p[1], p[2]) for p in vs], [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6)[::-1] for i in range(6)], TIN, tom=cor("#a5662e"))
    return m


@movel("cadeira")
def cadeira():
    """Cadeira de espaldar com travessas; um material so, para repetir a vontade."""
    m = Malha("cadeira", semente=25)
    A = "mat_madeira_clara"
    e = 0.019
    for s in (-1, 1):
        x = sorted((s * 0.205, s * (0.205 - 2 * e)))
        m.ext(G, "b", ret(0.165, 0.165 + 2 * e, *x, 0.005), 0, 0.445, A, tom=m.tom(0.1) * 0.8)
        lado = [(0, -0.215), (0, -0.180), (0.45, -0.168), (0.45, -0.206)]
        m.ext(G, "a", lado, *x, A, tom=0.78, veio=(0, 1, 0))
        m.ext(G, "a", [(0.45, -0.206), (0.45, -0.168), (0.95, -0.228), (0.95, -0.256)], *x, A, tampas="", tom=0.8, veio=(0, 1, 0))
        m.peca([(x[0], 0.95, -0.228), (x[1], 0.95, -0.228), (x[1], 0.95, -0.256), (x[0], 0.95, -0.256)], [(0, 1, 2, 3)], A, tom=0.85)
        xt = sorted((s * 0.198, s * 0.178))
        m.ext(G, "c", ret(*xt, 0.17, 0.20), -0.175, 0.17, A, tom=0.75)
        m.ext(G, "c", ret(*xt, 0.385, 0.435), -0.175, 0.17, A, tom=0.8)
    m.ext(G, "a", ret(0.23, 0.26, 0.174, 0.194), -0.17, 0.17, A, tom=0.75)
    m.ext(G, "a", ret(0.385, 0.435, 0.174, 0.196), -0.17, 0.17, A, tom=0.8)
    m.caixa(G, (-0.222, 0.222), (0.435, 0.460), (-0.185, 0.225), A, 0.008, tom=0.95)
    for y0, y1 in ((0.56, 0.625), (0.70, 0.765), (0.845, 0.925)):
        z = -0.187 - (y0 - 0.45) * 0.12
        vs, n = [], 4
        for i in range(n + 1):
            u = i / n * 2 - 1
            zz = z - 0.022 * (1 - u * u)
            t = 0.012 * (1 - u * u)
            for y, d in ((y0, 0.008), (y1 + t, 0.004), (y1 + t, -0.010), (y0, -0.006)):
                vs.append((u * 0.172, y, zz + d))
        m.peca(vs, [(i * 4 + k, (i + 1) * 4 + k, (i + 1) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4) for i in range(n) for k in range(4)], A, (1, 0, 0), m.tom(0.1) * 0.9, 50)
    return m, [((-0.21, 0.21), (0, 0.95), (-0.24, 0.21))], []


@movel("mesa_pequena")
def mesa_pequena():
    """Mesa de dois lugares perto da janela, com toalha."""
    m = Malha("mesa_pequena", semente=26)
    toalha(m, 0.40, 0.40, 0.75, 0.20, 0.2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.ext(G, "b", ret(*sorted((sz * 0.34, sz * 0.285)), *sorted((sx * 0.34, sx * 0.285)), 0.006), 0, 0.62, ESC, tom=m.tom(0.1))
    return m, [((-0.41, 0.41), (0, 0.75), (-0.41, 0.41))], []


@movel("aparador")
def aparador():
    """Aparador com tres gavetas (nos separados, abrem em +Z ate 0,28 m) e duas portas."""
    m = Malha("aparador", semente=27)
    l, h, p = 0.85, 0.90, 0.22
    m.caixa(G, (-l - 0.025, l + 0.025), (h - 0.035, h), (-p, p + 0.025), ESC, 0.009, segs=3)
    q = Quadro((0, 0, p))
    fs = [(-0.80 + i * 0.54, -0.80 + i * 0.54 + 0.52, 0.665, 0.835) for i in range(3)]
    ps = [(-0.80, -0.415, 0.16, 0.62), (-0.385, -0.01, 0.16, 0.62), (0.01, 0.385, 0.16, 0.62), (0.415, 0.80, 0.16, 0.62)]
    m.placa(q, -l, l, 0.10, h - 0.035, 0, ESC, furos=fs + ps, tom=0.9)
    for f in fs:
        m.moldura(q, *f, [(0, 0), (0, -0.02)], ESC, tom=0.6)
    for i, f in enumerate(ps):
        m.moldura(q, *f, [(0, 0), (0.003, -0.004), (0.006, 0)], ESC, tom=0.6, liso=20)
        a0, a1, b0, b1 = f[0] + 0.006, f[1] - 0.006, f[2] + 0.006, f[3] - 0.006
        m.placa(q, a0, a1, b0, b1, 0, ESC, furos=[(a0 + 0.05, a1 - 0.05, b0 + 0.05, b1 - 0.05)], tom=m.tom(0.1))
        almofada(m, q, a0 + 0.05, a1 - 0.05, b0 + 0.05, b1 - 0.05, 1.0)
        puxador(m, q, a1 - 0.024 if i % 2 == 0 else a0 + 0.024, 0.42)
    for s in (-1, 1):
        ql = Quadro((s * l, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0))
        m.placa(ql, -p, p, 0.10, h - 0.035, 0, ESC, tom=m.tom(0.1))
        for z in (-p + 0.035, p - 0.035):
            pe(m, s * (l - 0.035), z, 0.10, e=0.022)
    m.placa(Quadro((0, 0.10, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), -l, l, -p, p, 0, ESC, tom=0.5)
    ms = [m]
    for i, f in enumerate(fs):
        ms.append(gaveta(f"gaveta_{i + 1}", f, p, 0.36, 30 + i))
    return ms, [((-l - 0.025, l + 0.025), (0, h), (-p, p + 0.025))], []


def gaveta(nome, f, z, prof, sem, pux="bola", fech=False, m2=ESC):
    """Gaveta que desliza em +Z: frente em Z = z, caixa vazia atras. f = (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = f[0] + 0.003, f[1] - 0.003, f[2] + 0.003, f[3] - 0.003
    xc = (x0 + x1) / 2
    g = Malha(nome, (xc, y0, z), sem)
    g.caixa(G, (x0, x1), (y0, y1), (z - 0.018, z + 0.003), ESC, 0.004, tom=g.tom(0.1))
    q = Quadro((0, 0, z + 0.003))
    if pux == "bola":
        for s in ((-1, 1) if x1 - x0 > 0.45 else (0,)):
            puxador(g, q, xc + s * (x1 - x0) * 0.27, (y0 + y1) / 2, 0, m2)
    elif pux == "concha":
        concha(g, q, xc, (y0 + y1) / 2, 0, 0.05, LAT if fech else m2)
    if fech:         # fechadura pequena
        g.torno(q.p(xc, y1 - 0.030, 0), [(0, 0.003), (0.010, 0.0028), (0.011, 0)], LAT, 8, q.c)
        g.placa(q, xc - 0.0013, xc + 0.0013, y1 - 0.036, y1 - 0.026, 0.0032, LAT, tom=0.04)
    b, t = y0 + 0.004, y1 - 0.025
    for s, xx in ((1, x0 + 0.006), (-1, x1 - 0.006)):
        a = sorted((xx, xx + s * 0.010))
        simples(g, a, (b, t), (z - prof, z - 0.018), ESC, 0.62, "y- z- z+", (0, 0, 1))
    simples(g, (x0 + 0.016, x1 - 0.016), (b, t), (z - prof, z - prof + 0.010), ESC, 0.62, "y- x- x+")
    g.placa(Quadro((0, b + 0.004, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), x0 + 0.016, x1 - 0.016, -z + 0.018, -z + prof - 0.01, 0, ESC, tom=0.55)
    return g


@movel("garrafas_vinho", False, 0.12)
def garrafas():
    """Vinhos da serra: tres fechados, um aberto com a rolha ao lado, dois copos."""
    m, v = Malha("garrafas_vinho", semente=28), Malha("copos", semente=28)
    for x, z, c, r_, cap in ((-0.20, 0.0, "#1f2b1c", "#d9cba6", "#5a1f22"), (-0.10, -0.05, "#1d2a1f", "#e4dcc4", "#2b2b2b"), (-0.015, 0.02, "#2a1c18", "#cdbb92", "#7a5a24"), (0.09, -0.035, "#1f2b1c", "#d9cba6", None)):
        m.torno((x, 0, z), [(0.0135, 0.30), (0.0135, 0.235), (0.020, 0.215), (0.036, 0.185), (0.0375, 0.170), (0.0375, 0.0)], BRI, 10, tom=cor(c), liso=60)
        m.torno((x, 0, z), [(0.0379, 0.135), (0.0379, 0.055)], TIN, 10, tom=cor(r_))
        m.torno((x, 0, z), [(0.0381, 0.112), (0.0381, 0.100)], TIN, 10, tom=cor("#7d3b32"))
        if cap:
            m.torno((x, 0, z), [(0, 0.303), (0.0145, 0.303), (0.0148, 0.245)], TIN, 8, tom=cor(cap))
        else:
            m.torno((x, 0, z), [(0, 0.292), (0.0135, 0.30)], TIN, 8, tom=cor("#0c0c0c"))
    m.torno((0.155, 0.011, 0.055), [(0, 0.021), (0.0105, 0.021), (0.0105, -0.021), (0, -0.021)], TIN, 7, (1, 0, 0.3), tom=cor("#b58a5a"))
    for x, z in ((0.20, -0.02), (0.275, 0.035)):
        v.torno((x, 0, z), [(0.032, 0.105), (0.027, 0.0)], "mat_vidro", 8, liso=80)
        v.torno((x, 0, z), [(0, 0.004), (0.027, 0.004)], "mat_vidro", 8)
    return [m, v]


@movel("castical", False, 0.10)
def castical():
    """Castical de ferro com tres velas. `chamas` separada (nao depende da energia)."""
    m, c = Malha("castical", semente=29), Malha("chamas", (0, 0.30, 0))
    m.torno((0, 0, 0), [(0.007, 0.165), (0.007, 0.06), (0.018, 0.05), (0.010, 0.035), (0.055, 0.012), (0.058, 0.0)], FER, 8)
    m.tubo([(-0.12, 0.165, 0), (-0.115, 0.125, 0), (-0.06, 0.105, 0), (0, 0.130, 0), (0.06, 0.105, 0), (0.115, 0.125, 0), (0.12, 0.165, 0)], 0.0055, FER, 5)
    for x, h in ((-0.12, 0.115), (0, 0.145), (0.12, 0.09)):
        m.torno((x, 0.165, 0), [(0.012, 0.016), (0.024, 0.012), (0.012, 0.0)], FER, 8)
        m.torno((x, 0.170, 0), [(0, h - 0.004), (0.0095, h), (0.011, h - 0.02), (0.0105, 0.0)], TIN, 7, tom=cor("#e9dfc4"))
        c.torno((x, 0.170 + h, 0), [(0, 0.040), (0.0045, 0.024), (0.0065, 0.010), (0, 0.001)], "mat_cor_brasa", 6, tom=(1, 1, 1))
    return [m, c]


@movel("relogio_romano", False, 0.05)
def relogio():
    """Relogio de parede com algarismos romanos. Ponteiros giram em Z; zero = 12 horas."""
    m = Malha("relogio_romano", semente=30)
    R = 0.21
    z = (0, 0, 1)
    m.torno((0, 0, 0), [(R - 0.035, 0.030), (R - 0.020, 0.044), (R - 0.004, 0.040), (R, 0.022), (R, 0.0)], TIN, 24, z, 50, tom=cor("#4a2f20"))
    m.torno((0, 0, 0), [(R - 0.040, 0.026), (R - 0.034, 0.032)], LAT, 24, z)
    m.torno((0, 0, 0), [(0, 0.024), (R - 0.036, 0.024)], TIN, 24, z, tom=cor("#e6dabb"))
    q = Quadro((0, 0, 0.0246))
    num = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")

    def traco(p0, p1, e, co, si, cx, cy):
        d = Vector((p1[0] - p0[0], p1[1] - p0[1], 0)).normalized()
        n = Vector((-d.y, d.x, 0)) * e
        pts = [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)]
        vs = [q.p(cx + a * co + b * si, cy - a * si + b * co, 0) for a, b in pts]
        f = (0, 1, 2, 3)
        nz = (vs[1] - vs[0]).cross(vs[2] - vs[1]).z
        m.peca(vs, [f if nz > 0 else f[::-1]], TIN, tom=cor("#221a15"))
    for k, s in enumerate(num):
        t = math.tau * k / 12
        cx, cy = 0.136 * math.sin(t), 0.136 * math.cos(t)
        larg = {"I": 0.0085, "V": 0.0185, "X": 0.0185}
        x = -sum(larg[c] for c in s) / 2
        h = 0.0165
        for c in s:
            w = larg[c]
            if c == "I":
                traco((x + w / 2, -h), (x + w / 2, h), 0.0019, math.cos(t), math.sin(t), cx, cy)
            elif c == "V":
                traco((x + 0.002, h), (x + w / 2, -h), 0.0020, math.cos(t), math.sin(t), cx, cy)
                traco((x + w - 0.002, h), (x + w / 2, -h), 0.0012, math.cos(t), math.sin(t), cx, cy)
            else:
                traco((x + 0.002, h), (x + w - 0.002, -h), 0.0020, math.cos(t), math.sin(t), cx, cy)
                traco((x + w - 0.002, h), (x + 0.002, -h), 0.0012, math.cos(t), math.sin(t), cx, cy)
            x += w
    ms = [m]
    for n, l, e, c in (("ponteiro_hora", 0.078, 0.0055, 0.0275), ("ponteiro_minuto", 0.122, 0.0038, 0.0300)):
        p = Malha(n, (0, 0, c))
        qq = Quadro((0, 0, c))
        p.peca([qq.p(-e, -0.022, 0), qq.p(e, -0.022, 0), qq.p(e * 1.4, l * 0.62, 0), qq.p(0, l, 0), qq.p(-e * 1.4, l * 0.62, 0)], [(0, 1, 2, 3, 4)], TIN, tom=cor("#17120f"))
        ms.append(p)
    m.torno((0, 0, 0), [(0, 0.034), (0.006, 0.033), (0.007, 0.026)], LAT, 8, z)
    return ms


@movel("quadro_avisos", False, 0.05)
def quadro_avisos():
    m = Malha("quadro_avisos", semente=31)
    q = G
    m.moldura(q, -0.52, 0.52, -0.37, 0.37, [(0, 0), (0, 0.020), (0.004, 0.024), (0.034, 0.024), (0.040, 0.010)], ESC, liso=30)
    m.peca([(-0.482, -0.332, 0.010), (0.482, -0.332, 0.010), (0.482, 0.332, 0.010), (-0.482, 0.332, 0.010)], [(0, 1, 2, 3)], "mat_ext_avisos", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return m


# =============================================================== escritorio

@movel("escrivaninha")
def escrivaninha():
    """Quem trabalha senta em +Z. Quatro gavetas; `gaveta_trancada` tem fechadura. Abrem em +Z ate 0,38 m."""
    m = Malha("escrivaninha", semente=41)
    l, h, p = 0.78, 0.76, 0.36
    m.caixa(G, (-l, l), (h - 0.035, h), (-p, p), ESC, 0.008, segs=3)
    # tampo de couro
    m.placa(Quadro((0, h + 0.0006, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -0.42, 0.42, -0.30, 0.22, 0, COURO, passo=0.45, tom=(0.45, 0.75, 0.5))
    q = Quadro((0, 0, p - 0.03))
    ms, k = [m], 0
    vaos = [(-0.745, -0.385, 0.075, 0.315), (-0.745, -0.385, 0.335, 0.700), (0.385, 0.745, 0.075, 0.395), (0.385, 0.745, 0.415, 0.700)]
    nomes = ("gaveta_1", "gaveta_2", "gaveta_3", "gaveta_trancada")
    for s in (-1, 1):
        a = sorted((s * 0.76, s * 0.37))
        fs = [f for f in vaos if a[0] < (f[0] + f[1]) / 2 < a[1]]
        m.placa(q, *a, 0.05, h - 0.035, 0, ESC, furos=fs, tom=0.9)
        for x, sx in ((a[0], -1), (a[1], 1)):
            m.placa(Quadro((x, 0, 0), (0, 0, -sx), (0, 1, 0), (sx, 0, 0)), -p + 0.03, p - 0.03, 0.05, h - 0.035, 0, ESC, tom=m.tom(0.1))
        m.ext(G, "a", ret(0, 0.05, -p + 0.05, p - 0.05), a[0] + 0.015, a[1] - 0.015, ESC, tampas="-+", tom=0.6)
        for f in fs:
            m.moldura(q, *f, [(0, 0), (0, -0.02)], ESC, tom=0.55)
    # frente para as visitas (-Z): tres almofadas
    t = TRAS(-p + 0.03)
    pn = [(-0.70, -0.27, 0.14, 0.64), (-0.215, 0.215, 0.14, 0.64), (0.27, 0.70, 0.14, 0.64)]
    m.placa(t, -0.76, 0.76, 0.05, h - 0.035, 0, ESC, passo=0.8, furos=pn, tom=0.92)
    for f in pn:
        almofada(m, t, *f, m.tom(0.1))
    m.placa(Quadro((0, 0, -p + 0.045)), -0.37, 0.37, 0.05, h - 0.035, 0, ESC, tom=0.5)
    for n, f in zip(nomes, vaos):
        ms.append(gaveta(n, f, p - 0.03, 0.55, 50 + k, "concha", n == "gaveta_trancada"))
        k += 1
    return ms, [((-l, l), (0, h), (-p, p))], []


@movel("cadeira_escritorio")
def cadeira_escritorio():
    """Cadeira giratoria antiga: assento de couro, encosto curvo. Frente em +Z."""
    m = Malha("cadeira_escritorio", semente=42)
    for i in range(5):
        t = math.tau * i / 5 + 0.3
        c, s = math.cos(t), math.sin(t)
        m.tubo([(0.03 * c, 0.115, 0.03 * s), (0.17 * c, 0.095, 0.17 * s), (0.27 * c, 0.062, 0.27 * s)], [0.022, 0.018, 0.015], ESC, 5)
        m.torno((0.265 * c, 0.027, 0.265 * s), [(0, 0.012), (0.027, 0.011), (0.027, -0.011), (0, -0.012)], "mat_preto", 8, (-s, 0, c))
    m.torno((0, 0, 0), [(0.028, 0.43), (0.022, 0.20), (0.040, 0.15), (0.040, 0.09)], FER, 8)
    m.caixa(G, (-0.23, 0.23), (0.425, 0.45), (-0.21, 0.23), ESC, 0.01)
    fofo(m, (-0.215, 0.215), (0.445, 0.50), (-0.195, 0.215), 0.025, COURO, (0, 0.012, 0))
    n = 8
    arc = [(0.25 * math.sin(math.radians(-88 + 176 * i / n)), -0.02 - 0.225 * math.cos(math.radians(-88 + 176 * i / n))) for i in range(n + 1)]
    for y0, y1, e, mt in ((0.69, 0.735, 0.022, ESC),):
        vs = []
        for x, z in arc:
            d = Vector((x, 0, z + 0.02)).normalized() * e
            vs += [(x - d.x, y0, z - d.z), (x + d.x, y0, z + d.z), (x + d.x, y1, z + d.z), (x - d.x, y1, z - d.z)]
        fs = [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(n) for k in range(4)]
        fs += [(0, 3, 2, 1), (n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3)]
        m.peca(vs, [f[::-1] for f in fs], mt, (1, 0, 0))
    for i in range(1, n):
        x, z = arc[i]
        m.tubo([(x * 0.88, 0.445, z * 0.86), (x, 0.70, z)], 0.0095, ESC, 4, tampas=False)
    return m, [((-0.25, 0.25), (0, 0.73), (-0.25, 0.25))], []


@movel("arquivo_metal")
def arquivo():
    """Arquivo de aco de quatro gavetas (separadas, abrem em +Z ate 0,40 m)."""
    m = Malha("arquivo_metal", semente=43)
    l, h, p = 0.235, 1.32, 0.30
    c = cor("#66705f")
    q = Quadro((0, 0, p))
    fs = [(-0.215, 0.215, 0.07 + 0.305 * i, 0.07 + 0.305 * i + 0.295) for i in range(4)]
    m.placa(q, -l, l, 0, h, 0, BRI, furos=fs, tom=c)
    for f in fs:
        m.moldura(q, *f, [(0, 0), (0, -0.02)], BRI, tom=cor("#33382f"))
    for s in (-1, 1):
        m.placa(Quadro((s * l, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0)), -p, p, 0, h, 0, BRI, passo=0.7, tom=cor("#5f6959"))
    m.placa(Quadro((0, h, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -l, l, -p, p, 0, BRI, tom=cor("#6d7766"))
    m.placa(TRAS(-p), -l, l, 0, h, 0, BRI, tom=c)
    ms = [m]
    for i, f in enumerate(fs):
        x0, x1, y0, y1 = f[0] + 0.003, f[1] - 0.003, f[2] + 0.003, f[3] - 0.003
        g = Malha(f"gaveta_{4 - i}", (0, y0, p), 60 + i)
        g.caixa(G, (x0, x1), (y0, y1), (p - 0.016, p + 0.006), BRI, 0.004, tom=cor("#6d7766"))
        qf = Quadro((0, 0, p + 0.006))
        concha(g, qf, 0, y0 + 0.13, 0, 0.055, BRI)
        g.placa(qf, -0.045, 0.045, y0 + 0.18, y0 + 0.225, 0.0012, BRI, tom=cor("#c9c2ac"))
        g.moldura(qf, -0.050, 0.050, y0 + 0.175, y0 + 0.230, [(0, 0), (0.001, 0.003), (0.005, 0.003), (0.006, 0.0012)], BRI, tom=cor("#8f8f86"))
        if i == 3:
            g.torno(qf.p(0.16, y1 - 0.03, 0), [(0, 0.004), (0.010, 0.004), (0.010, 0)], BRI, 8, qf.c, tom=cor("#a8a89e"))
        for s in (-1, 1):
            a = sorted((s * 0.205, s * 0.199))
            simples(g, a, (y0 + 0.01, y1 - 0.09), (-p + 0.03, p - 0.016), BRI, cor("#454b40"), "y- z- z+")
        g.placa(Quadro((0, y0 + 0.012, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -0.199, 0.199, -p + 0.016, p - 0.03, 0, BRI, tom=cor("#3a3f36"))
        for k in range(7):         # pastas
            z = -p + 0.07 + 0.062 * k
            simples(g, (-0.18, 0.18), (y0 + 0.012, y1 - 0.055 - 0.012 * (k % 3)), (z, z + 0.012), BRI, cor(("#b99a5e", "#c7ab74", "#a98a50")[k % 3]), "y- z-")
        ms.append(g)
    return ms, [((-l, l), (0, h), (-p, p))], []


@movel("monitor_seguranca", False, 0.10)
def monitor():
    """Monitor pequeno de circuito fechado. `tela` separada, UV de 0 a 1, para o jogo desenhar a imagem."""
    m, t = Malha("monitor_seguranca", semente=44), Malha("tela", (0, 0.145, 0.131))
    m.caixa(G, (-0.155, 0.155), (0.015, 0.275), (-0.08, 0.13), BRI, 0.010, tom=cor("#3b3d3f"))
    vs = [(x * k, 0.145 + y * k, z) for z, k in ((-0.08, 1), (-0.17, 0.62)) for x, y in ((-0.14, -0.115), (0.14, -0.115), (0.14, 0.115), (-0.14, 0.115))]
    m.peca(vs, [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)] + [(4, 7, 6, 5)], BRI, tom=cor("#26282a"))
    q = Quadro((0, 0, 0.1303))
    m.moldura(q, -0.130, 0.130, 0.060, 0.255, [(0, 0), (0.004, 0.004), (0.014, 0.004), (0.020, -0.002)], BRI, tom=cor("#17181a"))
    for i in range(4):
        m.torno(q.p(-0.105 + 0.030 * i, 0.038, 0), [(0, 0.010), (0.008, 0.009), (0.008, 0)], BRI, 6, q.c, tom=cor("#8a8c8e"))
    m.placa(q, 0.105, 0.115, 0.034, 0.042, 0.0006, "mat_lampada")
    for s in (-1, 1):
        simples(m, sorted((s * 0.13, s * 0.10)), (0, 0.016), (-0.05, 0.10), BRI, cor("#17181a"), "y+")
    n = 5
    vs, uv = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            vs.append((-0.111 + 0.222 * u, 0.079 + 0.157 * v, 0.1290 + 0.010 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2)))
            uv.append((u, v))
    t.peca(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], "mat_tela", uv=uv, liso=80)
    return [m, t]


@movel("papeis_escritorio", False, 0.06)
def papeis():
    """Pasta sanfonada fechada com elastico, contas empilhadas e porta-canetas."""
    m = Malha("papeis_escritorio", semente=45)
    q = Quadro((-0.17, 0, 0), (math.cos(0.1), 0, -math.sin(0.1)), (0, 1, 0), (math.sin(0.1), 0, math.cos(0.1)))
    m.caixa(q, (-0.17, 0.17), (0, 0.006), (-0.12, 0.12), TIN, 0, tom=cor("#5a3428"))
    for i in range(5):       # foles
        y = 0.006 + 0.008 * i
        m.ext(q, "a", ret(y, y + 0.0065, -0.112 + 0.003 * (i % 2), 0.114 - 0.003 * (i % 2)), -0.165, 0.165, TIN, tampas="-+", tom=cor("#8a5a40" if i % 2 else "#6f4632"))
    m.caixa(q, (-0.17, 0.17), (0.046, 0.053), (-0.12, 0.12), TIN, 0, tom=cor("#64392b"))
    m.ext(q, "c", ret(0.09, 0.098, -0.0005, 0.0545), -0.1212, 0.1212, TIN, tampas="-+", tom=cor("#1d1a18"))
    m.placa(Quadro(q.p(0, 0.0536, 0), q.a, -q.c, q.b), -0.12, 0.02, -0.05, 0.03, 0, TIN, tom=cor("#ddd2b4"))
    for i in range(4):
        g = m.rnd.uniform(-0.12, 0.12)
        qq = Quadro((0.16, 0.0025 * i, 0.0), (math.cos(g), 0, -math.sin(g)), (0, 1, 0), (math.sin(g), 0, math.cos(g)))
        m.ext(qq, "a", ret(0, 0.0022, -0.145, 0.145), -0.10, 0.10, TIN, tampas="-+", tom=cor(("#d6cdb6", "#e3dcc8")[i % 2]))
    for k in range(7):
        w = m.rnd.uniform(0.07, 0.14)
        m.placa(Quadro(qq.p(0, 0.0026, 0), qq.a, -qq.c, qq.b), -0.08, -0.08 + w, 0.10 - 0.030 * k, 0.106 - 0.030 * k, 0, TIN, tom=cor("#8b8578"))
    m.torno((0.33, 0, -0.08), [(0.034, 0.10), (0.038, 0.10), (0.036, 0.0)], TIN, 10, tom=cor("#3f5a55"))
    m.torno((0.33, 0, -0.08), [(0, 0.03), (0.034, 0.10)], TIN, 10, tom=cor("#141c1a"))
    for a, c in ((0.3, "#2f4a8a"), (2.1, "#a3221a"), (4.0, "#c79a3a"), (5.1, "#222222")):
        d = Vector((math.cos(a) * 0.018, 0.145, math.sin(a) * 0.018))
        m.tubo([(0.33 - d.x * 0.5, 0.02, -0.08 - d.z * 0.5), (0.33 + d.x * 1.4, d.y, -0.08 + d.z * 1.4)], 0.0038, TIN, 4, tom=cor(c))
    return m


@movel("tapete_grande", False, 0.02, 0.0)
def tapete():
    """Tapete espesso da sala (3,2 x 2,2 m), com barra e losangos."""
    m = Malha("tapete_grande", semente=46)
    a, b = 1.6, 1.1
    m.moldura(Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -a, a, -b, b, [(0, 0), (0.006, 0.013), (0.09, 0.015)], TIN, tom=cor("#33191a"), liso=30)
    q = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    m.moldura(q, -a + 0.09, a - 0.09, -b + 0.09, b - 0.09, [(0, 0.015), (0.05, 0.015)], TIN, tom=cor("#8e7346"))
    m.moldura(q, -a + 0.14, a - 0.14, -b + 0.14, b - 0.14, [(0, 0.015), (0.16, 0.015)], TIN, tom=cor("#4f2320"))
    x, y = a - 0.30, b - 0.30
    m.placa(q, -x, x, -y, y, 0.0150, TIN, passo=0.5, tom=cor("#5e2b26"))
    for i in range(5):
        cx = -x + (i + 0.5) * 2 * x / 5
        for rx, ry, c, k in ((0.24, 0.66, "#2f2220", 0.0165), (0.17, 0.46, "#8e7346", 0.0175), (0.115, 0.31, "#47201e", 0.0185)):
            m.peca([q.p(cx, -ry, k), q.p(cx + rx, 0, k), q.p(cx, ry, k), q.p(cx - rx, 0, k)], [(0, 1, 2, 3)], TIN, tom=cor(c))
    for s in (-1, 1):
        for i in range(24):          # franja
            z = -b + 0.02 + (2 * b - 0.04) * i / 23
            p = [q.p(s * a, z - 0.022, 0.004), q.p(s * (a + 0.06), z - 0.016, 0.003), q.p(s * (a + 0.06), z + 0.016, 0.003), q.p(s * a, z + 0.022, 0.004)]
            m.peca(p, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], TIN, tom=cor("#c9b288", m.rnd.uniform(0.8, 1.05)))
    return m


if __name__ == "__main__":
    for n in sys.argv[1:] or list(FEITOS):
        fazer(n)
