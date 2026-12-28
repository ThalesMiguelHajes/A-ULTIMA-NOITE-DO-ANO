"""Interiores dos chales: a casca (igual para todos) e os moveis de cada um, juntos numa malha so por chale.

Uso: python chales_dentro.py [casca 01 02 03 04 05 06]. Saida em modelos/chales/. Coordenadas do chale (chales_fora.py):
frente em +Z com a parede de fora em Z = 0; por dentro, X de -2,55 a 2,55 e Z de -4,65 a -0,15; assoalho em Y = 0.
Pecas que mudam durante a noite sao nos separados (guitarra, envelope, chama...). `col_*` vira colisao.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arq_base  # noqa: E402
import chales_texturas as TEX  # noqa: E402
from arq_moveis2 import *  # noqa: E402,F403
from arq_moveis2 import cadeira  # noqa: E402

arq_base.SAIDA = os.path.normpath(os.path.join(AQUI, "..", "..", "modelos", "chales"))
MATERIAIS["mat_ext_chales"] = ((1.0, 1.0, 1.0), 0.8, 0.0, "chales.jpg")
PAP = "mat_ext_chales"
PAR, TETO, PISO, VID, LAMP = "mat_parede", "mat_teto", "mat_piso", "mat_vidro", "mat_lampada"
L, P, E = 2.7, 4.8, 0.15
XI, ZF, ZB = 2.55, -0.15, -4.65              # por dentro
BEIRA, CUME = 2.45, 4.15
INC = (CUME - BEIRA) / L
PORTA = (0.75, 1.65, 0.0, 2.1)
JAN = (-1.85, -0.35, 0.9, 2.0)
JAN_L = (-2.9, -1.7, 0.95, 2.0)
BX, BZ = 1.05, -3.15                         # quina do banheiro
CHAO = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
teto_y = lambda x: CUME - 0.12 - abs(x) * INC


def junta(m, s, x=0.0, y=0.0, z=0.0, giro=0.0, esc=1.0):
    """Copia a malha `s` para dentro de `m`, girada em volta do eixo Y (graus, como no Godot)."""
    c, k = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    g = lambda p: Vector((p.x * c + p.z * k, p.y, -p.x * k + p.z * c))
    b = len(m.v)
    m.v += [g(p) * esc + Vector((x, y, z)) for p in s.v]
    m.f += [tuple(i + b for i in f) for f in s.f]
    m.n += [[g(n) for n in ns] for ns in s.n]
    m.uv += s.uv
    m.m += s.m
    m.t += s.t
    return m


def nova(sem=1):
    return Malha("_", semente=sem)


def papel(m, q, nome, x, y, l, a, c=0.001, tom=1.0, dobra=0.0):
    """Um retangulo da folha de papeis, no plano A, B de q, com o centro em (x, y)."""
    rx, ry, rl, ra = TEX.REG[nome]
    u0, u1, v0, v1 = (rx + 1.5) / TEX.T, (rx + rl - 1.5) / TEX.T, 1 - (ry + ra - 1.5) / TEX.T, 1 - (ry + 1.5) / TEX.T
    n = 3 if dobra else 1
    vs, uv = [], []
    for i in range(n + 1):
        t = i / n
        for b, v in ((-a / 2, v0), (a / 2, v1)):
            vs.append(q.p(x - l / 2 + l * t, y + b, c + dobra * abs(2 * t - 1) ** 2))
            uv.append((u0 + (u1 - u0) * t, v))
    m.peca(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], PAP, tom=tom, uv=uv)


def deitado(x, y, z, giro=0.0):
    """Plano deitado: A para a direita, B para o fundo (longe de quem olha), C para cima, girado."""
    c, k = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    return Quadro((x, y, z), (c, 0, -k), (-k, 0, -c), (0, 1, 0))


# ==================================================================== a casca

def casca():
    m, v = Malha("dentro", semente=301), Malha("vidros")
    k = 26
    w = 2 * XI / k
    for i in range(k):                                         # assoalho, no sentido do comprimento
        x = -XI + i * w
        m.placa(CHAO, x + 0.002, x + w - 0.002, -ZF, -ZB, 0.0, PISO, passo=2.4, tom=m.tom(0.25) * 0.95)
    m.placa(CHAO, -XI, XI, -ZF, -ZB, -0.006, ESC, passo=9, tom=0.2)
    m.placa(CHAO, PORTA[0], PORTA[1], -0.02, 0.16, 0.001, ESC, tom=0.75)
    # paredes: lambri de madeira ate 0,95 e reboco em cima
    F = Quadro((0, 0, ZF), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    B = Quadro((0, 0, ZB), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    O = Quadro((-XI, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    D = Quadro((XI, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    lam = 0.95

    def parede(q, a0, a1, furos, empena, espelha):
        fs = [(-f[1], -f[0], f[2], f[3]) if espelha else f for f in furos]
        baixo = [(f[0], f[1], f[2], min(f[3], lam)) for f in fs if f[2] < lam]
        n = max(1, round((a1 - a0) / 0.145))
        marcas = sorted({round(a0 + (a1 - a0) * i / n, 4) for i in range(n + 1)} | {x for f in baixo for x in f[:2]})
        for x0, x1 in zip(marcas, marcas[1:]):
            if x1 - x0 < 0.004:
                continue
            meio = (x0 + x1) / 2
            y1 = lam
            y0 = 0.0
            for f in baixo:
                if f[0] < meio < f[1]:
                    y0, y1 = (f[3], lam) if f[2] <= 0.01 else (0.0, f[2])
            if y1 - y0 > 0.01:
                m.placa(q, x0 + 0.002, x1 - 0.002, y0, y1, 0.012, CLA, tom=m.tom(0.22) * 0.86)
        m.placa(q, a0, a1, 0, lam, 0.006, ESC, passo=9, tom=0.25, furos=baixo)
        for x0, x1 in _livres(a0, a1, [f for f in fs if f[2] < lam < f[3]]):
            m.ext(q, "a", [(lam - 0.02, 0.0), (lam - 0.02, 0.03), (lam + 0.02, 0.035), (lam + 0.03, 0.0)], x0, x1, ESC, tampas="-+", tom=0.8, fechado=True)
        for x0, x1 in _livres(a0, a1, [f for f in fs if f[2] < 0.05]):
            m.ext(q, "a", ret(0, 0.09, 0.0, 0.026), x0, x1, ESC, tampas="-+", tom=0.72)
        m.placa(q, a0, a1, lam, BEIRA - 0.12, 0.0, PAR, passo=0.75, furos=[f for f in fs if f[3] > lam])
        if empena:                                              # o triangulo ate a cumeeira
            for s in (-1, 1):
                pts = [(0, BEIRA - 0.12), (s * XI, BEIRA - 0.12), (s * XI, teto_y(XI)), (s * XI / 2, teto_y(XI / 2)), (0, teto_y(0))]
                f = (0, 1, 2, 3, 4)
                m.peca([q.p(a, b, 0) for a, b in pts], [f if s > 0 else f[::-1]], PAR, tom=0.97)
    parede(F, -XI, XI, [PORTA, JAN], True, True)
    parede(B, -XI, XI, [], True, False)
    parede(O, -ZF, -ZB, [(-JAN_L[1], -JAN_L[0], JAN_L[2], JAN_L[3])], False, False)
    parede(D, ZB, ZF, [], False, False)
    # forro inclinado, em tabuas, com terca e linha aparentes
    for s in (-1, 1):
        n = 9
        for i in range(n):
            x0, x1 = s * XI * i / n, s * XI * (i + 1) / n
            vs = [(x0, teto_y(x0), ZF), (x1, teto_y(x1), ZF), (x1, teto_y(x1), ZB), (x0, teto_y(x0), ZB)]
            m.peca(vs, [(0, 3, 2, 1) if s > 0 else (0, 1, 2, 3)], TETO, (0, 0, 1), m.tom(0.14))
    for z in (-1.65, -3.15):
        m.caixa(G, (-XI, XI), (2.42, 2.56), (z - 0.05, z + 0.05), ESC, 0.008, topo=False, tampas="", tom=0.85)
        m.caixa(G, (-0.05, 0.05), (2.56, teto_y(0) - 0.02), (z - 0.045, z + 0.045), ESC, 0, eixo="b", tampas="", topo=False, tom=0.8)
    m.caixa(G, (-0.06, 0.06), (teto_y(0) - 0.13, teto_y(0)), (ZB, ZF), ESC, 0, eixo="c", tampas="", topo=False, tom=0.75)
    # janelas: caixilho, travessas, peitoril e vidro
    for q, (a0, a1, b0, b1), n in ((F, (-JAN[1], -JAN[0], JAN[2], JAN[3]), 3), (O, (-JAN_L[1], -JAN_L[0], JAN_L[2], JAN_L[3]), 2)):
        m.moldura(q, a0, a1, b0, b1, [(-0.08, 0.0), (-0.08, 0.025), (0, 0.025), (0, -0.09)], ESC, tom=0.85, liso=30)
        m.moldura(q, a0, a1, b0, b1, [(0, -0.075), (0.045, -0.075), (0.045, -0.12)], ESC, tom=0.95, liso=30)
        for i in range(1, n):
            x = a0 + (a1 - a0) * i / n
            m.ext(q, "b", ret(-0.11, -0.075, x - 0.022, x + 0.022), b0 + 0.04, b1 - 0.04, ESC, tom=0.9)
        m.ext(q, "a", ret((b0 + b1) / 2 - 0.012, (b0 + b1) / 2 + 0.012, -0.105, -0.08), a0 + 0.04, a1 - 0.04, ESC, tom=0.9)
        m.caixa(q, (a0 - 0.12, a1 + 0.12), (b0 - 0.035, b0), (-0.10, 0.075), ESC, 0.006, tom=0.92)
        v.placa(q, a0, a1, b0, b1, -0.095, VID)
    m.moldura(F, -PORTA[1], -PORTA[0], PORTA[2], PORTA[3], [(-0.09, 0.0), (-0.09, 0.03), (0, 0.03), (0, -0.15)], ESC, "esd", tom=0.85, liso=30)
    # banheiro: um canto fechado, com porta propria
    q1 = Quadro((0, 0, BZ), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    q2 = Quadro((BX, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    pb = (1.42, 2.12, 0.0, 2.0)
    m.placa(q1, BX, XI, 0, 2.42, 0, PAR, passo=0.8, furos=[pb])
    m.placa(q2, ZB, BZ, 0, 2.42, 0, PAR, passo=0.8)
    for q, a0, a1, fs in ((q1, BX, XI, [pb]), (q2, ZB, BZ, [])):
        n = round((a1 - a0) / 0.145)
        for i in range(n):
            x0, x1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            if not any(f[0] - 0.08 < (x0 + x1) / 2 < f[1] + 0.08 for f in fs):
                m.placa(q, x0 + 0.002, x1 - 0.002, 0, lam, 0.012, CLA, tom=m.tom(0.22) * 0.86)
        for x0, x1 in _livres(a0, a1, [(f[0] - 0.07, f[1] + 0.07) for f in fs]):
            m.ext(q, "a", [(lam - 0.02, 0.0), (lam - 0.02, 0.03), (lam + 0.02, 0.035), (lam + 0.03, 0.0)], x0, x1, ESC, tampas="-+", tom=0.8, fechado=True)
    m.caixa(G, (BX - 0.035, XI), (2.42, 2.47), (ZB, BZ + 0.035), ESC, 0, tom=0.8)
    m.caixa(G, (BX - 0.03, BX + 0.03), (0, 2.42), (BZ - 0.03, BZ + 0.03), ESC, 0.006, eixo="b", topo=False, tampas="", tom=0.85)
    m.moldura(q1, *pb, [(-0.07, 0.0), (-0.07, 0.025), (0, 0.025), (0, -0.03)], ESC, "esd", tom=0.85, liso=30)
    m.placa(q1, pb[0], pb[1], 0, 2.0, -0.02, CLA, tom=0.9)
    for y0, y1 in ((0.16, 0.86), (1.02, 1.84)):
        m.moldura(q1, pb[0] + 0.1, pb[1] - 0.1, y0, y1, [(0, -0.02), (0.02, -0.010), (0.05, -0.010), (0.09, -0.018)], CLA, tom=0.8, liso=30)
        m.placa(q1, pb[0] + 0.19, pb[1] - 0.19, y0 + 0.09, y1 - 0.09, -0.018, CLA, tom=0.95)
    m.torno(q1.p(pb[0] + 0.07, 0.95, -0.02), [(0, 0.055), (0.022, 0.05), (0.025, 0.035), (0.009, 0.02), (0.009, 0)], LAT, 8, (0, 0, 1))
    # interruptor
    simples(m, (0.52, 0.60), (1.12, 1.24), (ZF - 0.012, ZF), BRI, cor("#d9d2c0"))
    oclusao([m], alcance=0.9, forca=0.5, raios=24)
    m.objeto()
    v.objeto()
    colisao("col_banheiro", (BX, XI), (0, 2.4), (ZB, BZ))
    exportar("chale_dentro.glb")
    print("== casca", m.triangulos(), "tri", sorted(set(m.m)))


def _livres(a0, a1, fs):
    """trechos de [a0, a1] fora dos furos"""
    r = [(a0, a1)]
    for f in fs:
        r = [t for x0, x1 in r for t in ((x0, min(x1, f[0])), (max(x0, f[1]), x1)) if t[1] - t[0] > 0.01]
    return r


# ==================================================================== moveis repetidos

def cama(larg=0.9, manta=("#7d3b33", "#c9a86a", "#3f5a52", "#e2d6bb"), sem=1, desarrumada=0.0, travesseiros=1):
    """Cabeceira em -Z (Z = 0 e a parede), pes em +Z. 2,02 m de comprimento."""
    m = nova(sem)
    l = larg / 2
    for x in (-l, l):
        m.caixa(G, (x - 0.035, x + 0.035), (0, 0.98), (0.02, 0.09), ESC, 0.01, eixo="b", tom=m.tom(0.1))
        m.caixa(G, (x - 0.035, x + 0.035), (0, 0.58), (1.95, 2.02), ESC, 0.01, eixo="b", tom=m.tom(0.1))
        m.caixa(G, (x - 0.018, x + 0.018), (0.20, 0.34), (0.08, 1.96), ESC, 0, eixo="c", tampas="", topo=False, tom=0.85)
    for y0, y1 in ((0.42, 0.56), (0.62, 0.76), (0.82, 0.96)):
        m.caixa(G, (-l, l), (y0, y1), (0.035, 0.065), CLA, 0.006, topo=False, tampas="", tom=m.tom(0.15))
    m.caixa(G, (-l, l), (0.22, 0.52), (1.97, 2.0), CLA, 0.006, topo=False, tampas="", tom=m.tom(0.1))
    fofo(m, (-l + 0.02, l - 0.02), (0.28, 0.47), (0.10, 1.95), 0.05, TIN, tom=cor("#d8d0bd"))
    for k in range(travesseiros):
        c = 0 if travesseiros == 1 else (-l / 2 if k == 0 else l / 2)
        w = min(0.33, l - 0.08) if travesseiros == 1 else l / 2 - 0.05
        fofo(m, (c - w, c + w), (0.47, 0.59), (0.14, 0.50), 0.055, TIN, (0.01, 0.025, 0.01), cor("#ebe4d2"))
    # a manta de retalhos: cada quadrado e uma cor, a barra cai dos lados
    nx, nz = 6 if larg < 1.2 else 9, 9
    z0, z1 = 0.62, 1.90
    r = m.rnd
    alt = lambda x, z: 0.492 + 0.008 * math.sin(x * 9 + sem) * math.sin(z * 7) + desarrumada * 0.05 * max(0, math.sin(x * 7 + z * 5 + sem))
    for i in range(nx):
        for j in range(nz):
            xs = [-l - 0.005 + (larg + 0.01) * (i + a) / nx for a in (0, 1)]
            zs = [z0 + (z1 - z0) * (j + b) / nz for b in (0, 1)]
            c = cor(manta[(i * 2 + j * 3 + (i * j) % 2) % len(manta)], r.uniform(0.86, 1.06))
            m.peca([(x, alt(x, z), z) for x, z in ((xs[0], zs[1]), (xs[1], zs[1]), (xs[1], zs[0]), (xs[0], zs[0]))], [(0, 1, 2, 3)], TIN, tom=c)
    for s in (-1, 1):
        for j in range(nz):
            za, zb = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            x = s * (l + 0.005)
            y0 = 0.24 + 0.012 * math.sin(j * 2 + sem)
            vs = [(x, alt(x, za), za), (x, alt(x, zb), zb), (x + s * 0.034, y0, zb), (x + s * 0.034, y0, za)]
            m.peca(vs, [(0, 1, 2, 3) if s > 0 else (0, 3, 2, 1)], TIN, tom=cor(manta[(j * 3 + 1) % len(manta)], 0.8))
    return m


def manta_dobrada(c="#6d6a5e", l=0.62):
    m = nova(5)
    for k in range(3):
        fofo(m, (-l / 2 + k * 0.008, l / 2 - k * 0.006), (k * 0.045, k * 0.045 + 0.05), (-0.17, 0.17 - k * 0.006), 0.022, TIN, tom=cor(c, 1 - 0.06 * k), n=(4, 4, 4))
    return m


def criado_mudo():
    m = nova(8)
    m.caixa(G, (-0.20, 0.20), (0.50, 0.53), (-0.17, 0.17), ESC, 0.006)
    m.caixa(G, (-0.18, 0.18), (0.16, 0.50), (-0.15, 0.15), ESC, 0, tom=0.85)
    q = Quadro((0, 0, 0.151))
    for y0, y1 in ((0.34, 0.48), (0.18, 0.32)):
        m.caixa(q, (-0.165, 0.165), (y0, y1), (0, 0.014), CLA, 0.004, tom=m.tom(0.12) * 0.9)
        puxador(m, q, 0, (y0 + y1) / 2, 0.014)
    for x in (-0.16, 0.16):
        for z in (-0.13, 0.13):
            simples(m, (x - 0.02, x + 0.02), (0, 0.16), (z - 0.02, z + 0.02), ESC, 0.8, "y- y+")
    return m


def luminaria(base="#5d7268", aro="#7a3a2a"):
    s = nova(10)
    s.torno((0, 0, 0), [(0.012, 0.31), (0.012, 0.235), (0.030, 0.222), (0.062, 0.17), (0.066, 0.12), (0.045, 0.06), (0.032, 0.035), (0.062, 0.018), (0.064, 0.0)], BRI, 10, tom=cor(base))
    pf = [(0.105, 0.46), (0.165, 0.265)]
    s.torno((0, 0, 0), pf, LAMP, 12, tom=0.9)
    s.torno((0, 0, 0), [(r - 0.003, h) for r, h in pf[::-1]], LAMP, 12, tom=0.95)
    for r, h in ((0.106, 0.457), (0.166, 0.268)):
        s.torno((0, 0, 0), [(r + 0.002, h + 0.005), (r + 0.002, h - 0.005)], TIN, 12, tom=cor(aro))
    return s


def aquecedor():
    """Aquecedor eletrico a oleo, de aletas, com rodinhas. Frente em +Z."""
    m = nova(12)
    c = cor("#cfc9ba")
    for k in range(8):
        x = -0.24 + k * 0.062
        fofo(m, (x - 0.017, x + 0.017), (0.09, 0.62), (-0.075, 0.075), 0.017, BRI, tom=tuple(v * m.tom(0.06) for v in c), n=(4, 4, 4))
    fofo(m, (0.225, 0.31), (0.09, 0.60), (-0.08, 0.08), 0.02, BRI, tom=cor("#b7b1a2"), n=(4, 4, 4))
    for y in (0.50, 0.38):
        m.torno((0.268, y, 0.08), [(0, 0.018), (0.022, 0.018), (0.024, 0)], BRI, 10, (0, 0, 1), tom=cor("#3a3835"))
    simples(m, (0.25, 0.285), (0.24, 0.27), (0.08, 0.084), BRI, cor("#c8452e"))
    for x in (-0.2, 0.2):
        simples(m, (x - 0.02, x + 0.02), (0.05, 0.09), (-0.12, 0.12), BRI, cor("#3a3835"))
        for z in (-0.11, 0.11):
            m.torno((x - 0.012, 0.026, z), [(0, 0.024), (0.026, 0.024), (0.026, 0), (0, 0)], BRI, 8, (1, 0, 0), tom=cor("#2a2826"))
    return m


def guarda_roupa():
    """Duas portas, 1,0 x 1,95 x 0,52. Frente em +Z, encosto em Z = 0."""
    m = nova(13)
    h, l, p = 1.95, 0.5, 0.52
    m.caixa(G, (-l - 0.03, l + 0.03), (h, h + 0.05), (-0.0, p + 0.035), ESC, 0.01, tom=0.95)
    m.caixa(G, (-l, l), (0.0, 0.09), (0.02, p - 0.03), ESC, 0, tom=0.6)
    for x, s in ((-l, -1), (l, 1)):
        m.placa(Quadro((x, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0)), *sorted((0, -s * p)), 0.09, h, 0, ESC, tom=m.tom(0.1), passo=1)
    q = Quadro((0, 0, p))
    for x0, x1 in ((-l, -0.003), (0.003, l)):
        m.placa(q, x0, x1, 0.09, h, 0, ESC, tom=m.tom(0.08), furos=[(x0 + 0.07, x1 - 0.07, 0.2, 0.92), (x0 + 0.07, x1 - 0.07, 1.02, h - 0.1)])
        for y0, y1 in ((0.2, 0.92), (1.02, h - 0.1)):
            m.moldura(q, x0 + 0.07, x1 - 0.07, y0, y1, [(0, 0), (0.012, -0.018)], ESC, tom=0.7)
            m.placa(q, x0 + 0.08, x1 - 0.08, y0 + 0.01, y1 - 0.01, -0.018, CLA, tom=m.tom(0.1) * 0.85)
    m.placa(q, -0.003, 0.003, 0.09, h, -0.01, ESC, tom=0.2)
    for x in (-0.05, 0.05):
        puxador(m, q, x, 0.98)
    return m


def mesa(l=1.05, p=0.52, mat=ESC):
    """Mesinha de escrever: tampo a 0,74. Senta-se em +Z."""
    m = nova(15)
    m.caixa(G, (-l / 2, l / 2), (0.71, 0.74), (-p / 2, p / 2), mat, 0.008, segs=2)
    for x in (-l / 2 + 0.05, l / 2 - 0.05):
        for z in (-p / 2 + 0.05, p / 2 - 0.05):
            pe(m, x, z, 0.71, mat, 0.017)
    for z in (-p / 2 + 0.05, p / 2 - 0.05):
        m.caixa(G, (-l / 2 + 0.06, l / 2 - 0.06), (0.60, 0.71), (z - 0.01, z + 0.01), mat, 0, tom=0.85)
    for x in (-l / 2 + 0.05, l / 2 - 0.05):
        m.caixa(G, (x - 0.01, x + 0.01), (0.60, 0.71), (-p / 2 + 0.06, p / 2 - 0.06), mat, 0, eixo="c", tom=0.85)
    q = Quadro((0, 0, p / 2 - 0.04))
    m.caixa(q, (-0.24, 0.24), (0.615, 0.70), (0, 0.016), mat, 0.004, tom=1.0)
    concha(m, q, 0, 0.655, 0.016)
    return m


def tapete(l, p, cores, sem=2):
    """Tapete de tear, em listras, com franja."""
    m = nova(sem)
    n = 14
    for i in range(n):
        z0, z1 = -p / 2 + p * i / n, -p / 2 + p * (i + 1) / n
        o = 0.006 * math.sin(i * 1.9)
        m.peca([(-l / 2 + o, 0.007, z1), (l / 2 + o, 0.007, z1), (l / 2 + o, 0.007, z0), (-l / 2 + o, 0.007, z0)], [(0, 1, 2, 3)], TIN, tom=cor(cores[(i * i + i // 3) % len(cores)], m.rnd.uniform(.82, 1)))
    for s in (-1, 1):
        for i in range(int(l / 0.05)):
            x = -l / 2 + 0.02 + i * 0.05
            m.peca([(x, 0.006, s * p / 2), (x + 0.02, 0.006, s * p / 2), (x + 0.01 + m.rnd.uniform(-.01, .01), 0.005, s * (p / 2 + 0.05))], [(0, 2, 1) if s > 0 else (0, 1, 2)], TIN, tom=cor(cores[0], 1.05))
    return m


def cortina(m, q, a0, a1, y0, y1, c, cor_, dobras=4, sem=0):
    """Pano pregueado no plano A, B de q."""
    n = dobras * 4
    vs = []
    for i in range(n + 1):
        t = i / n
        x = a0 + (a1 - a0) * t
        o = 0.022 * math.sin(t * dobras * math.tau + sem)
        vs += [q.p(x, y0 + 0.008 * math.sin(t * 9 + sem), c + o * 1.5), q.p(x, y1, c + o * 0.6)]
    for i in range(n):
        k = 0.78 + 0.22 * math.cos((i / n) * dobras * math.tau + sem)
        f = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)
        m.peca([vs[j] for j in f], [(0, 1, 2, 3)], TIN, tom=cor(cor_, k), liso=80)
        m.peca([vs[j] for j in f], [(3, 2, 1, 0)], TIN, tom=cor(cor_, k * 0.7), liso=80)


FR = Quadro((0, 0, ZF), (-1, 0, 0), (0, 1, 0), (0, 0, -1))     # parede da frente, por dentro (a = -X)
FU = Quadro((0, 0, ZB), (1, 0, 0), (0, 1, 0), (0, 0, 1))       # fundo
OE = Quadro((-XI, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))     # oeste (a = -Z)
LE = Quadro((XI, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))      # leste (a = Z)


def cortinas(m, c, abre=0.34):
    for q, (a0, a1, b0, b1) in ((FR, (-JAN[1], -JAN[0], JAN[2], JAN[3])), (OE, (-JAN_L[1], -JAN_L[0], JAN_L[2], JAN_L[3]))):
        m.tubo([q.p(a0 - 0.2, b1 + 0.13, 0.075), q.p(a1 + 0.2, b1 + 0.13, 0.075)], 0.011, ESC, 5, tom=0.7)
        w = (a1 - a0) * abre * 0.6
        cortina(m, q, a0 - 0.17, a0 - 0.17 + w + 0.12, b0 - 0.14, b1 + 0.13, 0.095, c, 3, 1)
        cortina(m, q, a1 + 0.17 - w - 0.12, a1 + 0.17, b0 - 0.14, b1 + 0.13, 0.095, c, 3, 2)


def quadro(m, q, nome, x, y, l=0.42, a=0.28):
    m.moldura(q, x - l / 2, x + l / 2, y - a / 2, y + a / 2, [(0, 0), (0, 0.018), (0.005, 0.022), (0.026, 0.018), (0.03, 0.008)], ESC, tom=0.8, liso=40)
    papel(m, q, nome, x, y, l - 0.05, a - 0.05, 0.009)


INCL = 0.09


def plano_do_espelho():
    return Quadro((0, 0.03, 0.17), (1, 0, 0), Vector((0, 1, -INCL)).normalized(), Vector((0, INCL, 1)).normalized())


def espelho(alto=1.62, larg=0.50):
    """De corpo inteiro, encostado. O vidro e claro em cima e escuro embaixo. Frente em +Z."""
    m = nova(21)
    q = plano_do_espelho()
    m.moldura(q, -larg / 2, larg / 2, 0, alto, [(0, -0.02), (0, 0.022), (0.012, 0.028), (0.05, 0.022), (0.058, 0.006)], ESC, tom=0.85, liso=40)
    m.placa(Quadro(q.p(0, 0, -0.02), -q.a, q.b, -q.c), -larg / 2, larg / 2, 0, alto, 0, ESC, tom=0.4)
    n = 7
    for i in range(n):
        y0, y1 = 0.05 + (alto - 0.1) * i / n, 0.05 + (alto - 0.1) * (i + 1) / n
        t = 0.32 + 0.34 * (i / n) ** 1.2
        m.placa(q, -larg / 2 + 0.05, larg / 2 - 0.05, y0, y1, 0.006, BRI, tom=(t * 0.9, t * 0.98, t))
    for x in (-larg / 2 + 0.05, larg / 2 - 0.05):
        m.tubo([(x, 0.0, 0.16), (x, 0.5, 0.115)], 0.016, ESC, 4, tom=0.7)
    return m


def mala(c="#41566b", l=0.62, a=0.42, h=0.23, aberta=False, dentro=("#a4574a", "#d8d0bd", "#5d6f58")):
    """Mala deitada: origem no centro do fundo. Aberta, a tampa sobe em -Z."""
    m = nova(23)
    k = cor(c)
    fofo(m, (-l / 2, l / 2), (0, h if not aberta else h * 0.62), (-a / 2, a / 2), 0.035, TIN, tom=k, n=(4, 4, 4))
    if aberta:
        y = h * 0.62
        simples(m, (-l / 2 + 0.025, l / 2 - 0.025), (y - 0.002, y + 0.004), (-a / 2 + 0.025, a / 2 - 0.025), TIN, cor(c, 0.45), "y-")
        r = m.rnd
        for i in range(5):                                       # roupa enfiada de qualquer jeito
            x, z = -l / 2 + 0.12 + 0.095 * i, r.uniform(-0.05, 0.05)
            fofo(m, (x - 0.09, x + 0.09), (y - 0.01, y + r.uniform(0.035, 0.085)), (z - 0.12, z + 0.12), 0.03, TIN, (0.01, 0.01, 0.01), cor(dentro[i % len(dentro)], r.uniform(.8, 1.05)), n=(4, 4, 4))
        t = nova(24)
        fofo(t, (-l / 2, l / 2), (0, h * 0.42), (-a / 2, a / 2), 0.03, TIN, tom=k, n=(4, 4, 4))
        simples(t, (-l / 2 + 0.03, l / 2 - 0.03), (-0.004, 0.002), (-a / 2 + 0.03, a / 2 - 0.03), TIN, cor(c, 0.4), "y+")
        g = math.radians(-105)                                    # a tampa tomba para tras na dobradica
        c_, s_ = math.cos(g), math.sin(g)
        b = len(m.v)
        gira = lambda p: Vector((p.x, p.y * c_ - (p.z + a / 2) * s_, p.y * s_ + (p.z + a / 2) * c_))
        m.v += [gira(p) + Vector((0, y, -a / 2)) for p in t.v]
        m.f += [tuple(i + b for i in f) for f in t.f]
        rot = lambda n: Vector((n.x, n.y * c_ - n.z * s_, n.y * s_ + n.z * c_))
        m.n += [[rot(n) for n in ns] for ns in t.n]
        m.uv += t.uv
        m.m += t.m
        m.t += t.t
    else:
        m.tubo([(-0.08, h * 0.5, a / 2), (-0.075, h * 0.5, a / 2 + 0.035), (0.075, h * 0.5, a / 2 + 0.035), (0.08, h * 0.5, a / 2)], 0.009, TIN, 4, tom=cor("#2a2826"))
        for x in (-l * 0.3, l * 0.3):
            simples(m, (x - 0.018, x + 0.018), (-0.001, h + 0.002), (-a / 2 - 0.002, a / 2 + 0.002), TIN, cor(c, 0.55), "y-")
    return m


def mochila(c="#3e4a3a", c2="#2b2f2a"):
    """Em pe, encostada em Z = 0, frente em +Z."""
    m = nova(25)
    fofo(m, (-0.17, 0.17), (0, 0.50), (0.02, 0.22), 0.06, TIN, (0.012, 0.0, 0.02), cor(c), n=(4, 4, 4))
    fofo(m, (-0.13, 0.13), (0.05, 0.26), (0.20, 0.29), 0.035, TIN, (0, 0, 0.012), cor(c, 0.85), n=(4, 4, 4))
    fofo(m, (-0.165, 0.165), (0.46, 0.56), (0.02, 0.24), 0.045, TIN, (0, 0.012, 0), cor(c2), n=(4, 4, 4))
    m.tubo([(-0.04, 0.54, 0.06), (0, 0.60, 0.06), (0.04, 0.54, 0.06)], 0.008, TIN, 4, tom=cor(c2))
    for x in (-0.09, 0.09):
        simples(m, (x - 0.012, x + 0.012), (0.28, 0.50), (0.236, 0.243), TIN, cor(c2, 1.3))
    return m


def bota(c="#4a3626"):
    m = nova(27)
    fofo(m, (-0.045, 0.045), (0.02, 0.24), (-0.05, 0.05), 0.03, TIN, tom=cor(c), n=(4, 4, 4))
    fofo(m, (-0.05, 0.05), (0.02, 0.11), (-0.06, 0.20), 0.035, TIN, tom=cor(c, 0.92), n=(4, 4, 4))
    simples(m, (-0.052, 0.052), (0, 0.025), (-0.065, 0.205), TIN, cor("#1d1b19"))
    m.torno((0, 0.241, 0), [(0.0, 0.0), (0.032, 0.0)], TIN, 6, tom=cor("#15110e"))
    return m


def roupa(c, saia=False, comp=0.62):
    """Peca no cabide, de frente em +Z, origem no gancho."""
    m = nova(29)
    k = cor(c)
    m.tubo([(0, 0, 0), (0, -0.05, 0)], 0.004, FER, 3)
    pts = [(-0.05, -0.05), (0.05, -0.05), (0.2, -0.12), (0.27, -0.30), (0.19, -0.33), (0.165, -0.22), (0.15 if not saia else 0.13, -0.42), (0.17 if not saia else 0.25, -comp),
           (-0.17 if not saia else -0.25, -comp), (-0.15 if not saia else -0.13, -0.42), (-0.165, -0.22), (-0.19, -0.33), (-0.27, -0.30), (-0.2, -0.12)]
    meio = [(0, -0.2), (0, -0.45)]
    vs = [Vector((x, y, 0.028 - abs(x) * 0.05 + 0.012 * math.sin(x * 40 + y * 9))) for x, y in pts + meio]
    fs = [(14, 1, 0), (14, 2, 1), (14, 5, 2), (5, 3, 2), (5, 4, 3), (14, 6, 5), (14, 15, 6), (15, 7, 6), (15, 8, 7), (15, 9, 8), (15, 14, 9), (14, 10, 9), (14, 13, 10), (10, 13, 12), (10, 12, 11), (14, 0, 13)]
    frente = []
    for f in fs:                                                  # todas viradas para +Z
        n = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
        frente.append(f if n.z > 0 else f[::-1])
    m.peca(vs, frente, TIN, tom=k, liso=60)
    m.peca([(p.x, p.y, -p.z) for p in vs], [f[::-1] for f in frente], TIN, tom=tuple(v * 0.8 for v in k), liso=60)
    return m


def presente(l, h, p, c1, c2, sem=1):
    m = nova(sem)
    m.ext(G, "b", ret(-p, p, -l, l), 0, h, TIN, tampas="+", tom=cor(c1))
    d = 0.0015
    m.ext(G, "b", ret(-p - d, p + d, -0.014, 0.014), 0, h + d, TIN, tampas="+", tom=cor(c2))
    m.ext(G, "b", ret(-0.014, 0.014, -l - d, l + d), 0, h + 2 * d, TIN, tampas="+", tom=cor(c2))
    for a in (0.4, 1.9, 3.5, 5.0):
        c, s = math.cos(a), math.sin(a)
        vs = [(0, h + 0.003, 0), (c * 0.05 - s * 0.018, h + 0.032, s * 0.05 + c * 0.018), (c * 0.066, h + 0.014, s * 0.066), (c * 0.05 + s * 0.018, h + 0.008, s * 0.05 - c * 0.018)]
        m.peca(vs, [(0, 1, 2, 3), (3, 2, 1, 0)], TIN, tom=cor(c2, 0.92))
    return m


def rolo_fita(c, r=0.03):
    m = nova(3)
    m.torno((0, 0, 0), [(r, 0.022), (r, 0)], TIN, 12, tom=cor(c), liso=30)
    m.torno((0, 0, 0), [(r * 0.5, 0.022), (r, 0.022)], TIN, 12, tom=cor(c, 1.1), liso=30)
    m.torno((0, 0, 0), [(0, 0.012), (r * 0.5, 0.012)], TIN, 12, tom=cor("#3a2a20"), liso=30)
    return m


def tomada():
    """Espelho de tomada de parede, frente em +Z."""
    m = nova(3)
    simples(m, (-0.035, 0.035), (-0.055, 0.055), (0, 0.008), BRI, cor("#e4dcc8"), "z-")
    for x in (-0.010, 0.010):
        simples(m, (x - 0.004, x + 0.004), (-0.004, 0.004), (0.008, 0.0086), BRI, cor("#24201c"), "z-")
    return m


def globo(m):
    """A luz do teto: globo pendurado da linha, no meio do quarto."""
    m.tubo([(0, 2.42, -1.65), (0, 2.24, -1.65)], 0.008, LAT, 4)
    m.torno((0, 2.12, -1.65), [(0.03, 0.125), (0.045, 0.11), (0.04, 0.10)], LAT, 8)
    m.torno((0, 2.12, -1.65), [(0.04, 0.10), (0.095, 0.05), (0.105, 0.0), (0.08, -0.06), (0, -0.085)], LAMP, 12, tom=0.95)


# ==================================================================== quem mora em cada um

RETALHOS = {1: ("#7d3b33", "#c9a86a", "#3f5a52", "#e2d6bb"), 2: ("#49606f", "#d8c9a4", "#8a5a44", "#dcd6c6"), 3: ("#4f5d46", "#c4a35f", "#6b4a3a", "#ddd2b6"),
            4: ("#8f4a5a", "#e0c7a0", "#5d6f7d", "#efe3cd"), 5: ("#3d4f63", "#b08a52", "#5a4636", "#d4cbb4")}
CORTINA = {1: "#a8553f", 2: "#6f8290", 3: "#77805a", 4: "#b7788a", 5: "#5d6b7c"}


def base(n, casal=False):
    """O que a pousada pos: camas, criado-mudo, abajur, aquecedor, guarda-roupa, tapete, cortinas e quadros."""
    m = Malha("moveis", semente=400 + n)
    r = RETALHOS[n]
    cols = []
    if casal:
        junta(m, cama(1.4, r, n, 0.0, 2), -0.95, 0, ZB)
        cols.append(((-1.7, -0.2), (0, 0.5), (ZB, ZB + 2.04)))
        for x in (-1.98, 0.12):
            junta(m, criado_mudo(), x, 0, ZB + 0.2)
            cols.append(((x - 0.21, x + 0.21), (0, 0.53), (ZB, ZB + 0.37)))
        junta(m, luminaria(), 0.12, 0.53, ZB + 0.17, 0, 0.82)
    else:
        for x, s in ((-1.98, n), (-0.12, n + 3)):
            junta(m, cama(0.9, r, s), x, 0, ZB)
            cols.append(((x - 0.49, x + 0.49), (0, 0.5), (ZB, ZB + 2.04)))
        junta(m, criado_mudo(), -1.05, 0, ZB + 0.2)
        cols.append(((-1.27, -0.83), (0, 0.53), (ZB, ZB + 0.37)))
        junta(m, luminaria(), -1.05, 0.53, ZB + 0.15, 0, 0.82)
    junta(m, aquecedor(), 2.42, 0, -2.75, -90)
    cols.append(((2.27, XI), (0, 0.65), (-3.08, -2.40)))
    junta(m, guarda_roupa(), XI, 0, -1.55, -90)
    cols.append(((XI - 0.55, XI), (0, 1.95), (-2.05, -1.05)))
    junta(m, tapete(1.7, 1.0, (r[0], r[3], r[1], r[2]), n), -0.2, 0, -1.72)
    cortinas(m, CORTINA[n])
    quadro(m, FU, "quadro%d" % (n % 3 + 1), -1.05 if not casal else -0.95, 1.62, 0.56, 0.38)
    quadro(m, LE, "quadro%d" % ((n + 1) % 3 + 1), -0.62, 1.55, 0.36, 0.26)
    globo(m)
    return m, cols


def fechar(nome, m, cols, soltos=()):
    ms = [m] + list(soltos)
    oclusao(ms, chao=True, alcance=0.45, forca=0.55, raios=20)
    for o in ms:
        o.objeto()
    for i, c in enumerate(cols):
        colisao("col_%d" % i, *c)
    exportar(nome + ".glb")
    print(f"== {nome} {sum(o.triangulos() for o in ms)} tri  desenhos {sum(len(set(o.m)) for o in ms)}  {sorted(set(m.m))}  nos {[o.nome for o in ms]}")


def estojo_guitarra():
    """Estojo preto aberto no chao, tampa para tras; a guitarra e outro no."""
    m = nova(31)
    k = cor("#1f1e20")
    fofo(m, (-0.52, 0.52), (0, 0.10), (-0.17, 0.17), 0.03, TIN, tom=k, n=(4, 4, 4))
    simples(m, (-0.49, 0.49), (0.098, 0.104), (-0.145, 0.145), TIN, cor("#6a2230"), "y-")
    q = Quadro((0, 0.10, -0.18), (1, 0, 0), Vector((0, 1, -0.28)).normalized(), Vector((0, 0.28, 1)).normalized())
    m.caixa(q, (-0.52, 0.52), (0, 0.34), (-0.05, 0), TIN, 0.012, tom=k)
    m.placa(q, -0.49, 0.49, 0.03, 0.31, 0.001, TIN, tom=cor("#6a2230", 0.9))
    papel(m, Quadro(q.p(0, 0, -0.051), -q.a, q.b, -q.c), "guitarra", 0, 0.17, 0.24, 0.30, 0.001)
    papel(m, q, "bilhete", 0.27, 0.17, 0.13, 0.16, 0.004)
    return m


def guitarra():
    """Stratocaster deitada no estojo: corpo para -X, braco para +X."""
    m = nova(33)
    y0, y1 = 0.106, 0.142
    ctr = [(-0.45, 0.0), (-0.44, 0.09), (-0.38, 0.13), (-0.30, 0.115), (-0.24, 0.10), (-0.17, 0.125), (-0.09, 0.125), (-0.085, 0.09), (-0.14, 0.05),
           (-0.145, -0.05), (-0.11, -0.085), (-0.10, -0.115), (-0.15, -0.125), (-0.24, -0.10), (-0.31, -0.115), (-0.39, -0.13), (-0.44, -0.09)]
    n = len(ctr)
    c1, c2 = cor("#b4502c"), cor("#5a2316")
    m.peca([Vector((-0.27, y1, 0))] + [Vector((x, y1, z)) for x, z in ctr], [(0, i + 1, (i + 1) % n + 1) for i in range(n)], BRI, tom=c1, liso=30)
    m.peca([Vector((x, y, z)) for y in (y1, y0) for x, z in ctr], [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], BRI, tom=c2, liso=60)
    pg = [(-0.40, 0.02), (-0.33, 0.085), (-0.20, 0.085), (-0.12, 0.05), (-0.13, -0.05), (-0.20, -0.06), (-0.30, -0.03)]
    m.peca([Vector((x, y1 + 0.002, z)) for x, z in pg], [tuple(range(len(pg)))], BRI, tom=cor("#e8e2d2"))
    for x in (-0.33, -0.27, -0.21):
        simples(m, (x - 0.009, x + 0.009), (y1 + 0.002, y1 + 0.009), (-0.036, 0.036), BRI, cor("#f4f0e4"))
    simples(m, (-0.375, -0.355), (y1, y1 + 0.012), (-0.034, 0.034), BRI, cor("#9a9a98"))
    simples(m, (-0.16, 0.34), (y1 - 0.002, y1 + 0.012), (-0.026, 0.026), CLA, 1.0, "y-")
    for i in range(11):
        x = -0.13 + 0.47 * (1 - 0.9 ** i) / (1 - 0.9 ** 11)
        simples(m, (x - 0.0015, x + 0.0015), (y1 + 0.012, y1 + 0.0135), (-0.026, 0.026), BRI, cor("#c9c7be"), "y-")
    hd = [(0.34, -0.026), (0.40, -0.045), (0.49, -0.03), (0.495, 0.005), (0.42, 0.028), (0.34, 0.026)]
    m.peca([Vector((x, y1 + 0.006, z)) for x, z in hd], [tuple(range(6))[::-1]], CLA, (1, 0, 0), 1.0)
    for i in range(6):
        simples(m, (0.36 + i * 0.022, 0.37 + i * 0.022), (y1 - 0.004, y1 + 0.006), (-0.066 + 0.002 * i, -0.036), BRI, cor("#b9b7b0"))
        z = -0.019 + i * 0.0076
        m.tubo([(-0.365, y1 + 0.015, z), (0.40, y1 + 0.015, z * 0.8)], 0.0007, BRI, 3, tampas=False, tom=cor("#d8d6ce"))
    for k in range(len(m.f)):                                      # todo tampo olha para cima
        if len(m.f[k]) in (3, 6, 7) and m.n[k][0].y < -0.9:
            m.f[k], m.uv[k] = m.f[k][::-1], m.uv[k][::-1]
            m.n[k] = [-v for v in m.n[k]]
    return m


def chale_01():
    """Kaio (cama da janela, a oeste) e Leroy (cama do meio)."""
    m, cols = base(1)
    # a bancada do Kaio: um radio de pilha aberto, com tudo em ordem
    junta(m, mesa(1.15, 0.55), -1.1, 0, -0.52, 180)
    cols.append(((-1.7, -0.5), (0, 0.76), (-0.82, -0.2)))
    junta(m, cadeira()[0], -1.1, 0, -1.02, 180)
    cols.append(((-1.33, -0.87), (0, 0.9), (-1.25, -0.8)))
    y = 0.741
    s = nova(41)
    fofo(s, (-0.13, 0.13), (0, 0.035), (-0.08, 0.08), 0.012, BRI, tom=cor("#3c3a36"), n=(4, 4, 4))
    simples(s, (-0.115, 0.115), (0.034, 0.038), (-0.065, 0.065), BRI, cor("#4f6b4a"), "y-")
    r = s.rnd
    for i in range(12):
        x, z = r.uniform(-0.1, 0.1), r.uniform(-0.05, 0.05)
        simples(s, (x - 0.008, x + 0.008), (0.038, 0.038 + r.uniform(.006, .018)), (z - 0.006, z + 0.006), BRI, cor(r.choice(("#c9b04a", "#2a2826", "#a34a34", "#8c9aa0"))), "y-")
    s.torno((0.07, 0.038, 0.03), [(0.02, 0.01), (0.026, 0.0)], BRI, 8, tom=cor("#9a9a98"))
    junta(m, s, -1.32, y, -0.50, 170)
    t = nova(42)                                              # a tampa de tras, virada, com os parafusos dentro
    fofo(t, (-0.13, 0.13), (0, 0.02), (-0.08, 0.08), 0.01, BRI, tom=cor("#46433e"), n=(4, 4, 4))
    for i in range(4):
        t.torno((-0.06 + 0.035 * i, 0.02, 0.02 * (i % 2)), [(0, 0.006), (0.006, 0.006), (0.004, 0)], BRI, 6, tom=cor("#c9c7be"))
    junta(m, t, -0.98, y, -0.40, 195)
    for i, c in enumerate(("#b34a34", "#3f6b8a", "#c9a23c")):   # chaves de fenda, da menor para a maior
        x = -1.52 - 0.035 * i
        m.tubo([(x, y + 0.009, -0.42), (x, y + 0.009, -0.50 - 0.01 * i)], 0.009, BRI, 5, tom=cor(c))
        m.tubo([(x, y + 0.009, -0.50 - 0.01 * i), (x, y + 0.009, -0.58 - 0.02 * i)], 0.0028, BRI, 4, tom=cor("#c9c7be"))
    papel(m, deitado(-1.08, y, -0.62, 172), "contagem", 0, 0, 0.15, 0.19, 0.0015)
    papel(m, deitado(-0.72, y, -0.55, 186), "laudo", 0, 0, 0.15, 0.19, 0.0015, dobra=0.012)
    junta(m, luminaria("#3a4a52", "#c9b98a"), -0.62, y, -0.36, 0, 0.62)
    # na cabeceira: protetor de ouvido na caixinha
    c = nova(43)
    fofo(c, (-0.045, 0.045), (0, 0.022), (-0.03, 0.03), 0.01, BRI, tom=cor("#d8dcd8"), n=(4, 4, 4))
    for x in (-0.017, 0.017):
        c.torno((x, 0.022, 0), [(0, 0.022), (0.007, 0.018), (0.0085, 0.0)], BRI, 7, tom=cor("#e88a2e"))
    junta(m, c, -1.16, 0.531, ZB + 0.27, 20)
    junta(m, manta_dobrada("#3f4a5c"), -1.98, 0.50, ZB + 1.45, 4)
    junta(m, mala("#4a5058"), -2.18, 0, -2.25, 90)
    cols.append(((-2.42, -1.93), (0, 0.23), (-2.58, -1.92)))
    # Leroy: o estojo aberto no chao, a letra na cama
    junta(m, estojo_guitarra(), 0.20, 0, -2.25, 4)
    cols.append(((-0.34, 0.74), (0, 0.4), (-2.6, -2.06)))
    g = Malha("guitarra", semente=33)
    junta(g, guitarra(), 0.20, 0, -2.25, 4)
    papel(m, deitado(-0.02, 0.512, ZB + 1.32, 12), "letra", 0, 0, 0.15, 0.19, 0.002, dobra=0.006)
    m.tubo([(0.16, 0.514, ZB + 1.30), (0.20, 0.514, ZB + 1.43)], 0.004, BRI, 5, tom=cor("#c9a23c"))
    junta(m, manta_dobrada("#7a5a46"), -0.12, 0.50, ZB + 1.72, -3)
    junta(m, tomada(), -0.18, 0.32, ZF - 0.002, 180)
    fechar("moveis_01", m, cols, [g])


def chale_02():
    """Caio (cama do meio) e Agnes (cama da janela)."""
    m, cols = base(2)
    # o radio-relogio, na cabeceira entre as camas
    s = nova(51)
    fofo(s, (-0.11, 0.11), (0, 0.075), (-0.06, 0.06), 0.012, BRI, tom=cor("#2c2422"), n=(4, 4, 4))
    simples(s, (-0.085, 0.085), (0.074, 0.08), (-0.03, 0.0), BRI, cor("#4a3e3a"), "y-")
    junta(m, s, -1.13, 0.531, ZB + 0.245, 12)
    v = Malha("mostrador")
    sv = nova(52)
    papel(sv, Quadro((0, 0, 0.0615)), "mostrador", 0, 0.038, 0.15, 0.052)
    junta(v, sv, -1.13, 0.531, ZB + 0.245, 12)
    # Agnes: roupa etiquetada em ganchos, sal no peitoril
    m.caixa(FU, (-2.5, -1.5), (1.72, 1.78), (0, 0.025), ESC, 0.004, tom=0.9)
    for i, (c, s_, e) in enumerate((("#a34a5e", True, "etiqueta_foto"), ("#3d3650", True, "etiqueta_jantar"), ("#8a7a5c", False, "etiqueta_frio"))):
        x = -2.32 + 0.33 * i
        m.tubo([(x, 1.75, ZB + 0.02), (x, 1.75, ZB + 0.07), (x, 1.77, ZB + 0.075)], 0.006, LAT, 4)
        junta(m, roupa(c, s_, 0.78 if s_ else 0.62), x, 1.75, ZB + 0.075, -8 + 8 * i, 0.62)
        papel(m, Quadro((x + 0.03, 1.60 - 0.02 * i, ZB + 0.115)), e, 0, 0, 0.10, 0.044)
    r = m.rnd
    for i in range(34):                                         # a linha de sal, de ponta a ponta
        a = -JAN_L[1] + 0.03 + (JAN_L[1] - JAN_L[0] - 0.06) * i / 33
        p = OE.p(a, JAN_L[2] + 0.001, 0.0 + r.uniform(-.004, .004))
        m.torno(p, [(0, r.uniform(.006, .011)), (r.uniform(.013, .02), 0)], TIN, 5, tom=cor("#f2f0ea"), fase=r.random())
    junta(m, mala("#6a3f63", 0.58, 0.40, 0.24, True, ("#c9a86a", "#6a3f63", "#e4dcc8")), -1.98, 0.50, ZB + 1.35, 4)
    # Caio: a mala que e metade comida
    junta(m, mala("#9a4a2c", 0.66, 0.44, 0.24, True, ("#d9b44a", "#8d2f2a", "#4f7a5a")), 0.20, 0, -2.30, 0)
    cols.append(((-0.16, 0.56), (0, 0.4), (-2.62, -2.05)))
    p = nova(53)
    for i, (x, z, c, g) in enumerate(((-0.2, 0.02, "#e0a92e", 12), (-0.08, -0.05, "#c23a2a", -20), (0.05, 0.05, "#2f6b4a", 34), (0.17, -0.03, "#d8d0bd", -8), (0.22, 0.08, "#3f5a8a", 50), (-0.02, 0.10, "#a5602c", 80))):
        t = nova(60 + i)
        fofo(t, (-0.065, 0.065), (0, 0.035), (-0.09, 0.09), 0.016, BRI, (0, 0.006, 0), cor(c), n=(4, 4, 4))
        simples(t, (-0.05, 0.05), (0.0385, 0.0415), (-0.03, 0.03), BRI, cor("#f0e8d4"), "y-")
        junta(p, t, x, 0.03 * (i % 3), z, g)
    junta(m, p, 0.20, 0.17, -2.28)
    # a mesa: pilhas, cartao do hospital, urso da maquininha de pegar
    junta(m, mesa(1.05, 0.5), -1.1, 0, -0.50, 180)
    cols.append(((-1.65, -0.55), (0, 0.76), (-0.77, -0.2)))
    junta(m, cadeira()[0], -0.75, 0, -1.0, 200)
    cols.append(((-0.99, -0.51), (0, 0.9), (-1.24, -0.77)))
    y = 0.741
    papel(m, deitado(-1.36, y, -0.52, 168), "pilhas", 0, 0, 0.085, 0.12, 0.004)
    q = Quadro((-0.98, y, -0.40), (-1, 0, 0), Vector((0, 1, 0.22)).normalized(), Vector((0, 0.22, -1)).normalized())
    papel(m, q, "hospital", 0, 0.095, 0.145, 0.19, 0.002)
    m.placa(Quadro(q.p(0, 0, 0.001), -q.a, q.b, -q.c), -0.0725, 0.0725, 0, 0.19, 0, TIN, tom=cor("#d8dcd8"))
    u = nova(54)
    fofo(u, (-0.05, 0.05), (0, 0.10), (-0.04, 0.04), 0.035, TIN, tom=cor("#a57a4a"), n=(4, 4, 4))
    fofo(u, (-0.045, 0.045), (0.09, 0.17), (-0.035, 0.045), 0.034, TIN, tom=cor("#b08654"), n=(4, 4, 4))
    for x in (-0.035, 0.035):
        fofo(u, (x - 0.016, x + 0.016), (0.155, 0.185), (-0.01, 0.01), 0.009, TIN, tom=cor("#8a6238"), n=(4, 4, 4))
        fofo(u, (x - 0.018, x + 0.018), (0.0, 0.035), (0.02, 0.085), 0.015, TIN, tom=cor("#a57a4a"), n=(4, 4, 4))
        simples(u, (x * 0.5 - 0.004, x * 0.5 + 0.004), (0.13, 0.138), (0.0455, 0.0475), BRI, cor("#1a1614"))
    junta(m, u, -1.56, y, -0.40, 160)
    junta(m, manta_dobrada("#5d6f7d"), -0.12, 0.50, ZB + 1.62, 3)
    junta(m, tomada(), -0.18, 0.32, ZF - 0.002, 180)
    fechar("moveis_02", m, cols, [v])


def escrivaninha_antiga():
    """Madeira clara, tampo gasto, gaveta larga. Senta-se em +Z."""
    m = nova(61)
    l, p = 1.02, 0.56
    m.caixa(G, (-l / 2, l / 2), (0.735, 0.765), (-p / 2, p / 2), CLA, 0.01, segs=2, tom=0.92)
    m.caixa(G, (-l / 2 + 0.03, l / 2 - 0.03), (0.60, 0.735), (-p / 2 + 0.03, p / 2 - 0.03), CLA, 0, tom=0.8)
    for x in (-l / 2 + 0.06, l / 2 - 0.06):
        for z in (-p / 2 + 0.06, p / 2 - 0.06):
            m.torno((x, 0, z), [(0.028, 0.60), (0.030, 0.54), (0.020, 0.50), (0.027, 0.42), (0.022, 0.16), (0.027, 0.12), (0.016, 0.0)], CLA, 7, tom=m.tom(0.1) * 0.9)
    # escaninhos no fundo do tampo
    for x in (-0.48, -0.16, 0.16, 0.47):
        m.caixa(G, (x - 0.008, x + 0.008), (0.765, 0.88), (-p / 2 + 0.01, -p / 2 + 0.17), CLA, 0, eixo="b", tom=0.85)
    m.caixa(G, (-0.50, 0.50), (0.88, 0.898), (-p / 2, -p / 2 + 0.18), CLA, 0.004, tom=0.95)
    m.placa(Quadro((0, 0, -p / 2 + 0.012)), -0.48, 0.48, 0.765, 0.88, 0, CLA, tom=0.5)
    return m


def chale_03():
    """Kim (cama do meio, virada para a porta) e voce (cama da janela)."""
    m, cols = base(3)
    junta(m, escrivaninha_antiga(), -0.12, 0, -0.50, 180)
    cols.append(((-0.65, 0.42), (0, 0.78), (-0.80, -0.2)))
    junta(m, cadeira()[0], -0.12, 0, -1.02, 172)
    cols.append(((-0.36, 0.12), (0, 0.9), (-1.26, -0.8)))
    y = 0.766
    gv = Malha("gaveta_cartas")
    s = nova(62)
    s.caixa(G, (-0.30, 0.30), (0.615, 0.72), (0.245, 0.265), CLA, 0.004, tom=1.0)
    concha(s, Quadro((0, 0, 0.265)), 0, 0.665, 0.0)
    simples(s, (-0.28, 0.28), (0.62, 0.628), (-0.15, 0.245), CLA, 0.6)
    for x in (-0.285, 0.277):
        simples(s, (x, x + 0.008), (0.62, 0.70), (-0.15, 0.245), CLA, 0.7)
    simples(s, (-0.28, 0.28), (0.62, 0.70), (-0.158, -0.15), CLA, 0.6)
    for i in range(4):
        papel(s, deitado(-0.14 + 0.01 * i, 0.632 + 0.004 * i, 0.10, 3 * i), "timbrado", 0, 0, 0.16, 0.21, 0.001)
    for i in range(5):
        simples(s, (0.04 + 0.006 * i, 0.24 + 0.006 * i), (0.629 + 0.005 * i, 0.633 + 0.005 * i), (0.02 - 0.004 * i, 0.15 - 0.004 * i), TIN, cor("#efe6cf", 1 - 0.03 * (i % 2)))
    junta(gv, s, -0.12, 0, -0.50, 180)
    junta(m, luminaria("#6b5a3a", "#4f5d46"), 0.27, y, -0.52, 0, 0.62)
    # o lapis e a folha em cima da madeira marcada
    papel(m, deitado(-0.14, y, -0.60, 184), "timbrado", 0, 0, 0.17, 0.22, 0.002)
    m.tubo([(-0.30, y + 0.005, -0.56), (-0.33, y + 0.005, -0.70)], 0.0045, BRI, 6, tom=cor("#c9a23c"))
    junta(m, espelho(), -1.42, 0, ZF - 0.02, 180)
    cols.append(((-1.68, -1.16), (0, 1.6), (-0.42, ZF)))
    # Kim: mochila fechada ao lado da porta, botas de cadarco solto, travesseiro virado para a porta, postal
    junta(m, mochila("#33393a", "#22282a"), 2.12, 0, ZF - 0.02, 176)
    cols.append(((1.93, 2.32), (0, 0.5), (-0.48, ZF)))
    junta(m, bota("#2e2a28"), 0.52, 0, -2.42, 28)
    junta(m, bota("#2e2a28"), 0.66, 0, -2.46, 14)
    papel(m, FU, "postal", -0.36, 1.13, 0.15, 0.105, 0.006)
    papel(m, FU, "postal_verso", -0.18, 1.10, 0.15, 0.105, 0.006)
    fofo(m, (-0.40, 0.16), (0.50, 0.61), (ZB + 1.52, ZB + 1.86), 0.05, TIN, (0.01, 0.02, 0.01), cor("#ebe4d2"))
    junta(m, manta_dobrada("#4a4f55"), -0.12, 0.50, ZB + 0.86, 0)
    # voce: a mala com a etiqueta em branco, em cima da cama
    junta(m, mala("#7b6a52", 0.62, 0.42, 0.23), -1.98, 0.50, ZB + 1.35, -6)
    m.tubo([(-1.90, 0.63, ZB + 1.60), (-1.86, 0.60, ZB + 1.66), (-1.84, 0.54, ZB + 1.70)], 0.003, TIN, 3, tom=cor("#3a2a1c"))
    papel(m, deitado(-1.80, 0.515, ZB + 1.74, -14), "etiqueta_vazia", 0, 0, 0.14, 0.07, 0.004)
    junta(m, tomada(), 0.52, 0.32, ZF - 0.002, 180)
    fechar("moveis_03", m, cols, [gv])


def chale_04():
    """Helena: papel de presente por todo lado, fotos no espelho, lista, reserva, carta."""
    m, cols = base(4, True)
    junta(m, luminaria("#8a5a66", "#e0c7a0"), -1.98, 0.53, ZB + 0.17, 0, 0.82)
    for i, (x, z, l, h, p, c1, c2, g) in enumerate(((-1.35, 1.15, .13, .16, .10, "#7d2b2b", "#d9b44a", 12), (-1.02, 1.35, .10, .10, .13, "#35574a", "#e8dcc0", -24), (-0.62, 1.12, .12, .08, .09, "#2f4a6b", "#d8d2c4", 40),
                                                 (-0.55, 1.58, .09, .19, .09, "#c9a26a", "#8d2f2a", -8), (-1.40, 1.66, .14, .06, .10, "#6a3f63", "#e0c7a0", 5))):
        junta(m, presente(l, h, p, c1, c2, 70 + i), x, 0.5, ZB + z, g)
    for x, z, c in ((-1.12, 0.92, "#c23a4a"), (-0.98, 0.98, "#d9b44a"), (-0.84, 0.90, "#4f7a5a"), (-0.92, 1.66, "#5d7d9a")):
        junta(m, rolo_fita(c, 0.034), x, 0.5, ZB + z)
        m.tubo([(x + 0.03, 0.503, ZB + z), (x + 0.09, 0.504, ZB + z + 0.05), (x + 0.11, 0.503, ZB + z + 0.13), (x + 0.19, 0.502, ZB + z + 0.15)], 0.003, TIN, 3, tom=cor(c))
    m.tubo([(-1.55, 0.515, ZB + 1.40), (-1.55, 0.515, ZB + 1.98)], 0.026, TIN, 8, tom=cor("#d8b0a0"))     # rolo de papel
    # o espelho com as fotos
    e = espelho(1.62, 0.56)
    qe = plano_do_espelho()
    for i, (x, y_, g) in enumerate(((-0.13, 1.40, 6), (0.12, 1.30, -5), (-0.12, 1.14, -8), (0.13, 1.03, 4), (0.0, 0.84, -3))):
        a = math.radians(g)
        q = Quadro(qe.p(x, y_, 0.010), qe.a * math.cos(a) + qe.b * math.sin(a), qe.b * math.cos(a) - qe.a * math.sin(a), qe.c)
        papel(e, q, "p%d" % (i + 1), 0, 0, 0.10, 0.12)
    junta(m, e, -2.32, 0, -1.15, 68)
    cols.append(((-XI, -2.05), (0, 1.6), (-1.45, -0.85)))
    # a mesa
    junta(m, mesa(1.15, 0.55), -1.1, 0, -0.52, 180)
    cols.append(((-1.7, -0.5), (0, 0.76), (-0.82, -0.2)))
    junta(m, cadeira()[0], -1.15, 0, -1.05, 165)
    cols.append(((-1.39, -0.91), (0, 0.9), (-1.29, -0.82)))
    y = 0.741
    papel(m, deitado(-1.42, y, -0.55, 176), "lista", 0, 0, 0.17, 0.24, 0.002)
    papel(m, deitado(-1.14, y, -0.60, 186), "reserva", 0, 0, 0.16, 0.21, 0.002)
    papel(m, deitado(-0.86, y, -0.56, 174), "carta", 0, 0, 0.16, 0.21, 0.002, dobra=0.014)
    simples(m, (-0.80, -0.62), (y, y + 0.004), (-0.36, -0.26), TIN, cor("#e6d2bc"))
    v = nova(75)                                               # vela de canela no pote
    v.torno((0, 0, 0), [(0.036, 0.075), (0.038, 0.07), (0.038, 0.0)], BRI, 10, tom=cor("#8d4a34"))
    v.torno((0, 0, 0), [(0.0, 0.0755), (0.036, 0.075)], TIN, 10, tom=cor("#e4d2b4"))
    v.tubo([(0, 0.074, 0), (0.001, 0.09, 0)], 0.0015, TIN, 3, tom=cor("#1a1614"))
    junta(m, v, -0.60, y, -0.44)
    c = Malha("chama")
    sc = nova(76)
    sc.torno((0, 0.088, 0), [(0.0, 0.03), (0.005, 0.010), (0.0035, 0.002), (0, 0.0)], "mat_cor_brasa", 6)
    junta(c, sc, -0.60, y, -0.44)
    # equipamento: mochila aberta ao pe da cama, lanterna e caderno
    junta(m, mochila("#6a5a48", "#3a3228"), 0.62, 0, -2.45, 20)
    cols.append(((0.42, 0.86), (0, 0.5), (-2.5, -2.1)))
    m.tubo([(0.42, 0.024, -1.98), (0.56, 0.024, -1.90)], [0.018, 0.018], BRI, 8, tom=cor("#26282a"))
    m.torno((0.56, 0.024, -1.90), [(0.0, 0.031), (0.024, 0.03), (0.024, 0.0), (0.018, -0.005)], BRI, 8, Vector((0.14, 0, 0.08)).normalized(), tom=cor("#3a3d40"))
    livro(m, 0.86, 0, -1.96, 0.13, 0.022, 0.18, 0.4, "#5a4a34")
    junta(m, tomada(), -0.18, 0.32, ZF - 0.002, 180)
    fechar("moveis_04", m, cols, [c])


def chale_05():
    """Gustavo: a mala tomou metade da cama e a cadeira virou guarda-roupa. So o envelope esta arrumado."""
    m, cols = base(5, True)
    junta(m, mala("#3a4a3e", 0.68, 0.46, 0.25, True, ("#a4574a", "#c9b27a", "#4a5a72")), -0.62, 0.50, ZB + 1.42, 6)
    for x, z, c in ((-1.30, 1.10, "#a4574a"), (-1.42, 1.48, "#c9b27a"), (-1.15, 1.72, "#4a5a72")):
        fofo(m, (x - 0.15, x + 0.15), (0.49, 0.545), (ZB + z - 0.12, ZB + z + 0.12), 0.028, TIN, (0.02, 0.012, 0.02), cor(c), n=(4, 4, 4))
    junta(m, mesa(1.05, 0.52), -1.1, 0, -0.51, 180)
    cols.append(((-1.65, -0.55), (0, 0.76), (-0.79, -0.2)))
    junta(m, cadeira()[0], -0.10, 0, -0.62, 215)
    cols.append(((-0.36, 0.16), (0, 0.9), (-0.88, -0.36)))
    for i, (c, y0, dx) in enumerate((("#5a6a4a", 0.46, 0.0), ("#a5803c", 0.52, 0.03), ("#4a4550", 0.57, -0.03))):      # a pilha na cadeira
        t = nova(80 + i)
        fofo(t, (-0.19, 0.19), (0, 0.075), (-0.17, 0.17), 0.034, TIN, (0.015, 0.015, 0.02), cor(c), n=(4, 4, 4))
        junta(m, t, -0.10 + dx, y0, -0.62, 215 + 20 * i)
    t = nova(84)
    fofo(t, (-0.20, 0.20), (-0.30, 0.02), (-0.03, 0.03), 0.02, TIN, (0, 0.0, 0.01), cor("#7d3b33"), n=(4, 4, 4))
    junta(m, t, 0.035, 0.93, -0.425, 215)
    y = 0.741
    ev = Malha("envelope")
    s = nova(85)
    simples(s, (-0.11, 0.11), (0, 0.004), (-0.055, 0.055), TIN, cor("#f4f1ea"), "y-")
    s.peca([(-0.108, 0.0046, -0.054), (0.108, 0.0046, -0.054), (0, 0.0046, 0.012)], [(0, 2, 1)], TIN, tom=cor("#dedad0"))
    junta(ev, s, -1.10, y, -0.56, 180)
    # carregador com o led; recibo do posto; carteira com a foto; kit; faca na bainha
    simples(m, (-1.56, -1.50), (y, y + 0.03), (-0.42, -0.36), BRI, cor("#26282a"))
    m.tubo([(-1.53, y + 0.01, -0.36), (-1.55, y + 0.008, -0.30), (-1.60, 0.6, -0.22), (-0.9, 0.05, -0.19), (-0.20, 0.30, -0.17)], 0.0035, BRI, 3, tom=cor("#1d1d1d"))
    led = Malha("led")
    simples(led, (-1.535, -1.525), (y + 0.03, y + 0.034), (-0.395, -0.385), "mat_cor_led", 1.0, "y-")
    papel(m, deitado(-1.40, y, -0.62, 160), "recibo", 0, 0, 0.065, 0.14, 0.002, dobra=0.008)
    simples(m, (-0.86, -0.75), (y, y + 0.018), (-0.46, -0.36), TIN, cor("#4a3020"))
    papel(m, deitado(-0.80, y + 0.004, -0.55, 172), "retrato", 0, 0, 0.09, 0.11, 0.003, dobra=0.008)
    k = nova(86)
    fofo(k, (-0.15, 0.15), (0, 0.10), (-0.10, 0.10), 0.02, BRI, tom=cor("#dcd8cc"), n=(4, 4, 4))
    simples(k, (-0.035, 0.035), (0.1005, 0.1025), (-0.012, 0.012), BRI, cor("#b3302a"), "y-")
    simples(k, (-0.012, 0.012), (0.1005, 0.1025), (-0.035, 0.035), BRI, cor("#b3302a"), "y-")
    simples(k, (-0.03, 0.03), (0.04, 0.055), (0.10, 0.108), BRI, cor("#8a8a86"))
    junta(m, k, -1.98, 0.531, ZB + 0.18, 8)
    # a maleta preta de dois cadeados, meio debaixo da cama
    b = nova(87)
    b.caixa(G, (-0.42, 0.42), (0, 0.14), (-0.16, 0.16), BRI, 0.012, tom=cor("#1c1d1f"))
    for x in (-0.25, 0.25):
        simples(b, (x - 0.02, x + 0.02), (0.05, 0.09), (0.16, 0.172), BRI, cor("#b08a3c"))
        b.tubo([(x - 0.012, 0.09, 0.166), (x - 0.012, 0.11, 0.166), (x + 0.012, 0.11, 0.166), (x + 0.012, 0.09, 0.166)], 0.003, BRI, 4, tom=cor("#c9c7be"))
    b.tubo([(-0.07, 0.07, 0.16), (-0.065, 0.075, 0.195), (0.065, 0.075, 0.195), (0.07, 0.07, 0.16)], 0.009, BRI, 5, tom=cor("#2c2e30"))
    junta(m, b, -0.95, 0, -2.50, 3)
    cols.append(((-1.38, -0.52), (0, 0.2), (-2.62, -2.30)))
    f = nova(88)
    fofo(f, (-0.10, 0.045), (0, 0.022), (-0.02, 0.02), 0.009, TIN, tom=cor("#4a3020"), n=(4, 4, 4))
    fofo(f, (0.045, 0.135), (0.002, 0.022), (-0.012, 0.012), 0.008, BRI, tom=cor("#26282a"), n=(4, 4, 4))
    junta(m, f, 0.13, 0.531, ZB + 0.30, -14)
    # toalha molhada no chao e o par de tenis
    fofo(m, (0.35, 0.80), (0.0, 0.05), (-2.35, -2.05), 0.024, TIN, (0.02, 0.01, 0.02), cor("#c9c3b2"), n=(4, 4, 4))
    junta(m, bota("#7a7466"), 0.62, 0, -1.30, 130)
    junta(m, bota("#7a7466"), 0.42, 0, -1.55, 60)
    junta(m, tomada(), -0.18, 0.32, ZF - 0.002, 180)
    fechar("moveis_05", m, cols, [ev, led])


def chale_06():
    """O que cabe no vao da cortina: movel coberto de lencol, chao seco, pegadas de barro. So existe de perto."""
    m = Malha("fresta", semente=406)
    z0, z1, x0, x1 = -4.5, -0.16, -2.5, 1.0
    m.placa(CHAO, x0, x1, -z1, -z0, 0.0, PISO, passo=0.9, tom=0.55)
    m.placa(Quadro((0, 0, z0)), x0, x1, 0, 2.3, 0, PAR, passo=1.2, tom=(0.34, 0.35, 0.36))
    m.placa(Quadro((x0, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), -z1, -z0, 0, 2.3, 0, PAR, passo=1.2, tom=(0.28, 0.29, 0.30))
    m.placa(Quadro((x1, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), z0, z1, 0, 2.3, 0, PAR, passo=1.2, tom=(0.24, 0.25, 0.26))

    def lencol(xa, xb, za, zb, h, sem):
        """pano jogado: topo irregular, barra que abre no chao"""
        n = 9
        topo = lambda u, v: h * (0.86 + 0.14 * math.sin(u * 5 + sem) * math.cos(v * 4 + sem)) - 0.12 * (abs(2 * u - 1) ** 4 + abs(2 * v - 1) ** 4)
        vs = [(xa + (xb - xa) * i / n, topo(i / n, j / n), za + (zb - za) * j / n) for j in range(n + 1) for i in range(n + 1)]
        w = n + 1
        m.peca(vs, [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(n) for i in range(n)], TIN, tom=(0.62, 0.64, 0.66), liso=80)
        borda = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(n - i, n) for i in range(n)] + [(0, n - j) for j in range(n)]
        cx, cz = (xa + xb) / 2, (za + zb) / 2
        k = len(borda)
        v2 = []
        for t, (i, j) in enumerate(borda):
            p = Vector(vs[j * w + i])
            o = 1.06 + 0.07 * math.sin(t * 2.1 + sem)
            v2 += [p, Vector((cx + (p.x - cx) * o, 0.01, cz + (p.z - cz) * o))]
        m.peca(v2, [(2 * t, 2 * ((t + 1) % k), 2 * ((t + 1) % k) + 1, 2 * t + 1) for t in range(k)], TIN, tom=(0.46, 0.48, 0.50), liso=80)
    lencol(-1.9, -0.5, -4.4, -2.6, 0.62, 1)
    lencol(-2.4, -1.75, -1.7, -1.0, 1.02, 3)
    lencol(0.05, 0.55, -3.0, -2.5, 1.20, 5)                      # este parece alguem sentado
    for i in range(9):                                            # as pegadas entram da porta e param no meio
        t = i / 8
        x, z = 0.85 - 1.05 * t + (0.09 if i % 2 else -0.09), -0.5 - 1.75 * t
        a = 0.55
        for dz, l, w in ((0.0, 0.085, 0.045), (0.115, 0.04, 0.038)):
            cx, cz = x + dz * math.sin(a), z + dz * math.cos(a)
            vs = [Vector((cx + l * math.cos(k) * math.sin(a) + w * math.sin(k) * math.cos(a), 0.003, cz + l * math.cos(k) * math.cos(a) - w * math.sin(k) * math.sin(a))) for k in [math.tau * j / 8 for j in range(8)]]
            f = tuple(range(8))
            if (vs[1] - vs[0]).cross(vs[2] - vs[0]).y < 0:
                f = f[::-1]
            m.peca(vs, [f], TIN, tom=(0.10, 0.075, 0.05))
    q = Quadro((0, 0, -0.10), (1, 0, 0), (0, 1, 0), (0, 0, 1))      # fechada, com um vao de quatro dedos
    c = Malha("cortina_a", semente=9)
    cortina(c, q, JAN[0] - 0.02, -1.26, JAN[2] - 0.05, JAN[3] + 0.03, 0.0, "#8a8578", 5, 1)
    c2 = Malha("cortina_b", semente=9)
    cortina(c2, q, -1.17, JAN[1] + 0.02, JAN[2] - 0.05, JAN[3] + 0.03, 0.0, "#8a8578", 6, 2)
    oclusao([m], alcance=0.6, forca=0.6, raios=18)
    for o in (m, c, c2):
        o.objeto()
    exportar("moveis_06.glb")
    print("== moveis_06", m.triangulos() + c.triangulos() + c2.triangulos(), sorted(set(m.m)))


TUDO = {"casca": casca, "01": chale_01, "02": chale_02, "03": chale_03, "04": chale_04, "05": chale_05, "06": chale_06}
if __name__ == "__main__":
    for n in sys.argv[1:] or TUDO:
        limpar()
        TUDO[n]()
