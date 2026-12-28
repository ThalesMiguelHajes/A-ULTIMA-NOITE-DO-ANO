"""Area dos chales vista de fora: chale de perto e de longe, passarela coberta, lanterna, caminho, mata, numeros e fita.

Uso: python chales_fora.py [nome ...]. Mesmas convencoes de ext_base.py; saida em modelos/chales/.
Chale em coordenadas proprias: X ao longo da fachada, frente em +Z com a parede em Z = 0, Y = 0 no assoalho.
O chao de fora fica em Y = -0,30. O caminho e a mata ja estao no lugar, em coordenadas do mundo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ext_base  # noqa: E402
from ext_base import *  # noqa: E402,F403
from ext_casa import tabuas, guarnicao, janela  # noqa: E402

ext_base.SAIDA = os.path.normpath(os.path.join(AQUI, "..", "..", "modelos", "chales"))
MATERIAIS["mat_cor_longe"] = ((1.0, 1.0, 1.0), 0.9, 0.0, None)       # branco: a cor vem do vertice
MATERIAIS["mat_cor_fita"] = ((1.0, 1.0, 1.0), 0.5, 0.0, None)        # textura posta no jogo
ESC, CLA, CREME, TELHA, PEDRA, FERRO = "mat_madeira_escura", "mat_madeira_clara", "mat_cor_creme", "mat_cor_telha", "mat_cor_pedra", "mat_metal_escuro"
G = GLOBAL

L, P, V = 2.7, 4.8, 1.5                      # meia largura, fundo, varanda
CH = -0.30                                   # o chao, visto do assoalho
BEIRA, CUME = 2.45, 4.15                     # altura da parede no beiral e na cumeeira
INC = (CUME - BEIRA) / L
PORTA = (0.75, 1.65, 0.0, 2.1)
JAN = (-1.85, -0.35, 0.9, 2.0)
JAN_L = (-2.9, -1.7, 0.95, 2.0)              # no lado -X, em Z
FRENTE = Quadro((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
FUNDO = Quadro((0, 0, -P), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
OESTE = Quadro((-L, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
LESTE = Quadro((L, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))
CIMA = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
PILARES = (-2.6, -0.1, 0.62, 1.78, 2.6)


def telhado_y(x):
    return CUME - abs(x) * INC


def casca():
    m, v = Malha("chale", semente=311), Malha("vidro_frente")
    vl = Malha("vidro_lado")
    empena = lambda a: telhado_y(a) - 0.02
    # a empena sobe ate a cumeeira: duas metades para a linha do telhado ficar certa
    for i, j in ((-L, 0), (0, L)):
        fs = [f for f in (PORTA, JAN) if f[0] < j and f[1] > i]
        tabuas(m, FRENTE, i, j, CH + 0.12, empena, fs, 0.0, passo=0.3, corte=(1.15, 2.3))
        tabuas(m, FUNDO, i, j, CH + 0.12, empena, [], 0.0, passo=0.45, corte=())
    tabuas(m, OESTE, -P, 0, CH + 0.12, BEIRA, [JAN_L], 0.0, passo=0.34, corte=())
    tabuas(m, LESTE, 0, P, CH + 0.12, BEIRA, [], 0.0, passo=0.45, corte=())
    guarnicao(m, FRENTE, PORTA, 0.0, porta=True)
    guarnicao(m, FRENTE, JAN, 0.0)
    guarnicao(m, OESTE, JAN_L, 0.0)
    janela(m, v, FRENTE, JAN, 3, 0.0)
    janela(m, vl, OESTE, JAN_L, 2, 0.0)
    m.moldura(FRENTE, *PORTA, [(0, 0.03), (0, -0.16)], CREME, "esd", tom=0.8)
    # cantos e pes de pedra
    for x in (-L, L):
        for z in (0, -P):
            m.caixa(G, (x - 0.09, x + 0.09), (CH, BEIRA), (z - 0.09, z + 0.09), ESC, 0, eixo="b", tampas="", topo=False, tom=0.8)
    for q, a0, a1 in ((FRENTE, -L, L), (FUNDO, -L, L), (OESTE, -P, 0), (LESTE, 0, P)):
        m.placa(q, a0, a1, CH - 0.1, CH + 0.16, 0.03, PEDRA, passo=1.8, tom=0.85)
        m.placa(Quadro(q.p(0, CH + 0.16, 0), q.a, -q.c, q.b), a0, a1, -0.03, 0, 0, PEDRA)
    # telhado: duas aguas que seguem ate cobrir a varanda
    zf, zt, ab = V + 0.35, -P - 0.4, L + 0.42
    esp = 0.05
    n = 7
    for s in (-1, 1):
        for k in range(n):
            z0, z1 = zt + (zf - zt) * k / n, zt + (zf - zt) * (k + 1) / n
            t = m.tom(0.18)
            vs = [(s * d, CUME + 0.06 - d * INC, z) for z in (z0, z1) for d in (0, ab / 2, ab)]
            fs = [(0, 1, 4, 3), (1, 2, 5, 4)]
            m.peca(vs, fs if s < 0 else [f[::-1] for f in fs], TELHA, (s, -INC, 0), t, 80)
        vs = [(s * d, CUME - d * INC, z) for z in (zt, zf) for d in (0, ab)]
        m.peca(vs, [(0, 2, 3, 1)[::1] if s < 0 else (1, 3, 2, 0)], ESC, (0, 0, 1), 0.7)     # forro do beiral
        for z, c in ((zf, 1), (zt, -1)):                                                    # tabeira
            q0, q1 = (0, CUME + 0.09), (ab + 0.02, CUME + 0.09 - (ab + 0.02) * INC)
            a = [(s * q0[0], q0[1], z), (s * q1[0], q1[1], z), (s * q1[0], q1[1] - 0.2, z), (s * q0[0], q0[1] - 0.2, z)]
            b = [(x, y, zz - 0.035 * c) for x, y, zz in a]
            fr = (0, 3, 2, 1) if s * c > 0 else (0, 1, 2, 3)
            m.peca(a + b, [fr, tuple(i + 4 for i in fr[::-1])] + ([(3, 7, 6, 2)] if s * c > 0 else [(3, 2, 6, 7)]), CREME, (s, -INC, 0), 0.93, 30)
    m.tubo([(0, CUME + 0.07, zt), (0, CUME + 0.07, zf)], 0.075, TELHA, 6, tom=0.85)
    # varanda
    k = 14
    w = 2 * L / k
    for i in range(k):
        x = -L + i * w
        m.placa(CIMA, x + 0.004, x + w - 0.004, -V - 0.03, 0, -0.012, "mat_piso", tom=m.tom(0.22) * 0.85)
    m.ext(FRENTE, "a", ret(-0.17, -0.014, V - 0.03, V + 0.015), -L, L, ESC, segs=2, tampas="-+", tom=0.7)
    for x0, x1 in ((-L, PORTA[0] - 0.1), (PORTA[1] + 0.1, L)):
        m.placa(FRENTE, x0, x1, CH - 0.1, -0.16, V - 0.05, ESC, passo=0.9, tom=0.4)
    for q, a0, a1 in ((OESTE, 0, V), (LESTE, -V, 0)):
        m.placa(q, a0, a1, CH - 0.1, 0, 0.0, ESC, passo=0.9, tom=0.45)
    zp = V - 0.09
    for x in PILARES:
        alto = telhado_y(x) - 0.02 if abs(x) > 2 else BEIRA
        m.caixa(G, (x - 0.06, x + 0.06), (-0.01, alto), (zp - 0.06, zp + 0.06), ESC, 0, eixo="b", tampas="", topo=False, tom=m.tom(0.15) * 0.92)
    m.caixa(G, (-L - 0.1, L + 0.1), (BEIRA - 0.02, BEIRA + 0.14), (zp - 0.06, zp + 0.06), ESC, 0, tampas="-+", tom=0.85)
    m.ext(FRENTE, "b", ret(zp - 0.05, zp + 0.05, -0.05, 0.05), BEIRA + 0.14, CUME - 0.05, ESC, tampas="", tom=0.85)
    for s in (-1, 1):                                       # escora em leque na empena
        m.tubo([(s * 0.05, BEIRA + 0.2, zp), (s * 1.0, telhado_y(1.0) - 0.05, zp)], 0.04, ESC, 4, tampas=False, tom=0.85)
    grade = [(PILARES[0] + 0.06, PILARES[1] - 0.06), (PILARES[1] + 0.06, PILARES[2] - 0.06), (PILARES[3] + 0.06, PILARES[4] - 0.06)]

    def lance(q, a0, a1, c):
        m.ext(q, "a", ret(0.86, 0.91, c - 0.05, c + 0.05), a0, a1, ESC, tom=m.tom(0.1))
        m.ext(q, "a", ret(0.10, 0.15, c - 0.025, c + 0.025), a0, a1, ESC, tom=m.tom(0.1))
        n = max(1, round((a1 - a0) / 0.24))
        for i in range(n):
            x = a0 + (i + 0.5) * (a1 - a0) / n
            m.ext(q, "b", ret(c - 0.016, c + 0.016, x - 0.028, x + 0.028), 0.15, 0.86, ESC, tampas="", tom=m.tom(0.15) * 0.95)
    for a0, a1 in grade:
        lance(G, a0, a1, zp)
    lance(Quadro((-L + 0.1, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), 0.06, zp - 0.06, 0)
    lance(Quadro((L - 0.1, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), -zp + 0.06, -0.06, 0)
    # um degrau largo de pedra e um de madeira
    m.caixa(G, (0.62, 1.78), (CH - 0.05, CH + 0.15), (V + 0.02, V + 0.42), PEDRA, 0.02, tom=0.95)
    # banco encostado na parede, debaixo da janela
    for x in (-1.75, -0.45):
        m.caixa(G, (x - 0.03, x + 0.03), (0, 0.4), (0.10, 0.42), ESC, 0, tampas="-+", tom=0.8)
    m.caixa(G, (-1.9, -0.3), (0.4, 0.445), (0.07, 0.46), CLA, 0.006, tom=0.8)
    return m, v, vl


def luz_da_porta():
    """Arandela de ferro ao lado da porta. `lampada_porta` e separada: apaga em chale vazio."""
    m, v = Malha("arandela", semente=5), Malha("lampada_porta")
    x, y, z = 0.42, 1.82, 0.16
    m.caixa(G, (x - 0.05, x + 0.05), (y - 0.12, y + 0.16), (0.03, 0.05), FERRO, 0)
    m.tubo([(x, y + 0.1, 0.04), (x, y + 0.19, 0.1), (x, y + 0.16, z)], 0.01, FERRO, 4)
    m.torno((x, y, z), [(0, 0.17), (0.02, 0.15), (0.085, 0.10), (0.085, 0.09)], FERRO, 6, liso=30)
    m.torno((x, y, z), [(0.055, -0.08), (0.05, -0.1), (0, -0.1)], FERRO, 6, liso=30)
    v.torno((x, y, z), [(0.065, 0.09), (0.05, -0.08)], "mat_lampada", 6, liso=20)
    return m, v


def chale_fora():
    m, v, vl = casca()
    a, lp = luz_da_porta()
    oclusao([m], alcance=1.4, forca=0.45, raios=24, chao=CH)
    # colisao: assoalho, varanda, rampa do degrau, paredes com vao, grade e teto baixo o bastante
    for o in (m, v, vl, a, lp):
        o.objeto()
    e = 0.15
    colisao("col_piso", (-L, L), (CH - 0.1, 0), (-P, V))
    colisao_malha("col_rampa", [(0.55, CH, V + 0.62), (1.85, CH, V + 0.62), (0.55, CH, V), (1.85, CH, V), (0.55, 0, V), (1.85, 0, V)],
                  [(0, 1, 5, 4), (0, 2, 3, 1), (2, 4, 5, 3), (0, 4, 2), (1, 3, 5)], convexa=True)
    colisao("col_frente_a", (-L, PORTA[0]), (CH, 2.6), (-e, 0.03))
    colisao("col_frente_b", (PORTA[1], L), (CH, 2.6), (-e, 0.03))
    colisao("col_verga", (PORTA[0], PORTA[1]), (2.1, 2.6), (-e, 0.03))
    colisao("col_fundo", (-L, L), (CH, 2.6), (-P - 0.03, -P + e))
    colisao("col_oeste", (-L - 0.03, -L + e), (CH, 2.6), (-P, 0))
    colisao("col_leste", (L - e, L + 0.03), (CH, 2.6), (-P, 0))
    for i, (a0, a1) in enumerate(((-L, PILARES[2] + 0.06), (PILARES[3] - 0.06, L))):
        colisao("col_grade%d" % i, (a0, a1), (CH, 1.0), (V - 0.16, V + 0.03))
    colisao("col_grade2", (-L, -L + 0.16), (CH, 1.0), (0, V))
    colisao("col_grade3", (L - 0.16, L), (CH, 1.0), (0, V))
    colisao("col_banco", (-1.9, -0.3), (0, 0.44), (0.0, 0.46))
    exportar("chale_fora.glb")
    resumo("chale_fora.glb", [m, v, vl, a, lp])


def chale_longe():
    """Uma malha de um material so: cor no vertice. As janelas sao os mesmos vidros do modelo de perto."""
    m = Malha("chale_longe", semente=3)
    M = "mat_cor_longe"
    c = {"t": (0.25, 0.17, 0.12), "r": (0.27, 0.165, 0.13), "f": (0.16, 0.11, 0.08), "b": (0.62, 0.57, 0.47), "p": (0.32, 0.31, 0.29)}
    cores = []

    def pc(vs, fs, k, tom=1.0):
        m.peca(vs, fs, M, tom=tom)
        cores.extend([c[k]] * (len(m.f) - len(cores)))
    y0 = CH - 0.05
    for q, s in ((FRENTE, 1), (FUNDO, 1)):
        pc([q.p(-L, y0, 0), q.p(L, y0, 0), q.p(L, BEIRA, 0), q.p(0, CUME, 0), q.p(-L, BEIRA, 0)], [(0, 1, 2, 3, 4)], "t")
    pc([OESTE.p(a, b, 0) for a, b in ((-P, y0), (0, y0), (0, BEIRA), (-P, BEIRA))], [(0, 1, 2, 3)], "t", 0.9)
    pc([LESTE.p(a, b, 0) for a, b in ((0, y0), (P, y0), (P, BEIRA), (0, BEIRA))], [(0, 1, 2, 3)], "t", 0.9)
    zf, zt, ab = V + 0.35, -P - 0.4, L + 0.42
    for s in (-1, 1):
        vs = [(s * d, CUME + 0.06 - d * INC, z) for z in (zt, zf) for d in (0, ab)]
        f = (0, 1, 3, 2)
        pc(vs, [f if s < 0 else f[::-1]], "r")
        pc([(x, y - 0.06, z) for x, y, z in vs], [f[::-1] if s < 0 else f], "f")
        a = [(0, CUME + 0.09, zf), (s * ab, CUME + 0.09 - ab * INC, zf), (s * ab, CUME - 0.11 - ab * INC, zf), (0, CUME - 0.11, zf)]
        pc(a, [(0, 3, 2, 1) if s > 0 else (0, 1, 2, 3)], "b")
    pc([(-L, 0, V), (L, 0, V), (L, 0, 0), (-L, 0, 0)], [(0, 1, 2, 3)], "f", 1.6)
    pc([(-L, y0, V), (L, y0, V), (L, 0, V), (-L, 0, V)], [(0, 1, 2, 3)], "f")
    for x in PILARES:
        t = telhado_y(x) if abs(x) > 2 else BEIRA
        pc([(x - 0.06, 0, V - 0.05), (x + 0.06, 0, V - 0.05), (x + 0.06, t, V - 0.05), (x - 0.06, t, V - 0.05)], [(0, 1, 2, 3)], "f", 1.2)
    for a, b in ((PILARES[0], PILARES[2]), (PILARES[3], PILARES[4])):
        for y in (0.12, 0.88):
            pc([(a, y - 0.03, V - 0.07), (b, y - 0.03, V - 0.07), (b, y + 0.04, V - 0.07), (a, y + 0.04, V - 0.07)], [(0, 1, 2, 3)], "f", 1.2)
        k = int((b - a) / 0.24)
        for i in range(k):
            x = a + (i + 0.5) * (b - a) / k
            pc([(x - 0.028, 0.12, V - 0.08), (x + 0.028, 0.12, V - 0.08), (x + 0.028, 0.88, V - 0.08), (x - 0.028, 0.88, V - 0.08)], [(0, 1, 2, 3)], "f", 1.1)
    pc([(-L, BEIRA, V - 0.05), (L, BEIRA, V - 0.05), (L, BEIRA + 0.14, V - 0.05), (-L, BEIRA + 0.14, V - 0.05)], [(0, 1, 2, 3)], "f")
    # contorno creme da porta e das janelas, e a folha da porta
    for q, (a0, a1, b0, b1) in ((FRENTE, PORTA), (FRENTE, JAN), (OESTE, JAN_L)):
        g = 0.115
        pc([q.p(a, b, 0.02) for a, b in ((a0 - g, b0 - 0.05), (a1 + g, b0 - 0.05), (a1 + g, b1 + 0.17), (a0 - g, b1 + 0.17))], [(0, 1, 2, 3)], "b", 0.9)
    pc([FRENTE.p(a, b, 0.03) for a, b in ((PORTA[0], 0), (PORTA[1], 0), (PORTA[1], 2.1), (PORTA[0], 2.1))], [(0, 1, 2, 3)], "t", 1.15)
    v, vl = Malha("vidro_frente"), Malha("vidro_lado")
    for o, q, (a0, a1, b0, b1) in ((v, FRENTE, JAN), (vl, OESTE, JAN_L)):
        o.peca([q.p(a0, b0, 0.03), q.p(a1, b0, 0.03), q.p(a1, b1, 0.03), q.p(a0, b1, 0.03)], [(0, 1, 2, 3)], "mat_janela_acesa", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    oclusao([m], alcance=1.4, forca=0.5, raios=20, chao=CH)
    for k in range(len(m.f)):
        m.ao[k] = [x for x in m.ao[k]]
    # a cor entra pela tinta: por face
    cor_de = {}
    for f, k in zip(m.f, cores):
        for i in f:
            cor_de[tuple(round(x, 4) for x in m.v[i]) + (i,)] = k
    ind = {}
    for f, k in zip(m.f, cores):
        for i in f:
            ind[i] = k
    pos = {id(m.v[i]): k for i, k in ind.items()}
    m.tinta = lambda p, mat: tuple(min(1.0, x * 1.9) for x in pos[id(p)])
    for o in (m, v, vl):
        o.objeto()
    exportar("chale_longe.glb")
    resumo("chale_longe.glb", [m, v, vl])


def passarela():
    """Um modulo de 2,6 m de passarela coberta: dois esteios em X = 0 e o telhadinho de X = 0 a 2,6, um pouco sobreposto."""
    m = Malha("passarela", semente=17)
    c, meia, yt = 2.6, 0.92, 2.32
    for s in (-1, 1):
        m.tubo([(0, -0.1, s * meia), (0, yt, s * meia)], 0.06, ESC, 5, tampas=False, tom=m.tom(0.15))
        m.caixa(G, (-0.05, c + 0.05), (yt - 0.05, yt + 0.05), (s * meia - 0.04, s * meia + 0.04), ESC, 0, tampas="", tom=0.85)
        m.tubo([(0, yt - 0.5, s * meia), (0.45, yt - 0.03, s * meia)], 0.03, ESC, 3, tampas=False, tom=0.8)
    m.caixa(G, (-0.045, 0.045), (yt - 0.02, yt + 0.08), (-meia - 0.1, meia + 0.1), ESC, 0, eixo="c", tampas="-+", tom=0.8)
    ab, yc = 1.22, yt + 0.60
    inc = (yc - yt - 0.07) / meia
    for s in (-1, 1):
        for k in range(4):
            x0, x1 = k * c / 4 - (0.06 if k == 0 else 0), (k + 1) * c / 4 + (0.06 if k == 3 else 0)
            vs = [(x, yc - d * inc, s * d) for x in (x0, x1) for d in (0, ab)]
            f = (0, 1, 3, 2)
            m.peca(vs, [f if s > 0 else f[::-1]], "mat_cor_zinco", (0, -inc, s), m.tom(0.3) * 0.8, 60)
            m.peca([(x, y - 0.012, z) for x, y, z in vs], [f[::-1] if s > 0 else f], "mat_cor_zinco", (0, -inc, s), 0.42, 60)
    oclusao([m], alcance=0.9, forca=0.35, raios=16)
    m.objeto()
    exportar("passarela.glb")
    resumo("passarela.glb", [m])


def lanterna():
    """Lanterna de ferro pendurada: origem no gancho. A lampada tem material proprio, para acender uma por uma."""
    m = Malha("lanterna_ferro", semente=9)
    m.tubo([(0, 0.02, 0), (0, -0.14, 0)], 0.006, FERRO, 4)
    m.torno((0, -0.14, 0), [(0, 0.02), (0.03, 0.0), (0.105, -0.07), (0.105, -0.08)], FERRO, 6, liso=30)
    m.torno((0, -0.14, 0), [(0.075, -0.27), (0.08, -0.285), (0, -0.29)], FERRO, 6, liso=30)
    for k in range(6):
        a = k * math.pi / 3
        m.tubo([(0.094 * math.cos(a), -0.215, 0.094 * math.sin(a)), (0.076 * math.cos(a), -0.415, 0.076 * math.sin(a))], 0.006, FERRO, 3, tampas=False)
    v = Malha("lampada")
    v.torno((0, -0.14, 0), [(0.088, -0.08), (0.070, -0.27)], "mat_cor_longe", 6, liso=20)
    for o in (m, v):
        o.objeto()
    exportar("lanterna_ferro.glb")
    resumo("lanterna_ferro.glb", [m, v])


# ==================================================================== o chao

Y = -0.45
TRONCO = [(-17.35, 6.35), (-18.35, 4.4), (-19.4, 2.6), (-21.3, 2.0), (-41.2, 2.0), (-42.0, 2.9), (-42.0, 8.4)]
RAMOS = [([(-23.9, 1.7), (-23.9, 2.8)], 1.0), ([(-21.5, 2.3), (-21.5, 0.1)], 1.0), ([(-29.3, 2.3), (-29.3, 0.1)], 1.0),
         ([(-39.1, 2.3), (-39.1, -1.5)], 1.0), ([(-42.4, 7.8), (-40.6, 7.8)], 1.0),
         ([(-34.4, 2.4), (-34.4, -5.6), (-34.0, -8.4)], 0.95),
         ([(-34.4, -5.2), (-32.0, -7.2), (-30.8, -9.4), (-30.0, -12.2), (-30.0, -14.0)], 1.0),
         ([(-42.0, 2.6), (-43.2, 0.6), (-44.2, -1.4), (-45.0, -2.0)], 1.0)]


def perto_do_caminho(x, z):
    d = 99.0
    for pts, _ in [(TRONCO, 0)] + RAMOS:
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            t = max(0, min(1, ((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2)))
            d = min(d, math.hypot(x - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0)))
    return d


CASAS = [(-22.7, 3.3, 2, 6.4), (-22.7, 0.7, 0, 0), (-30.5, 0.7, 0, 0), (-40.3, -1.0, 0, 0), (-35.2, -7.9, 0, 0)]


def relevo(x, z):
    """Quase plano: ondula longe do caminho e volta a -0,45 exato nas divisas."""
    borda = min(suave(0, 1.6, x + 45), suave(0, 1.6, -15 - x), suave(0, 1.6, z + 14), suave(0, 1.6, 10 - z))
    k = suave(1.1, 3.0, perto_do_caminho(x, z)) * borda
    return Y + 0.012 * borda + k * 0.055 * (ruido(x * 0.45, z * 0.45) + 0.6 * ruido(x * 1.1, z * 1.1, 4))


def caminho():
    m = Malha("chales_chao", semente=77)
    nx, nz = 38, 30
    xs = [-45 + 30 * i / nx for i in range(nx + 1)]
    zs = [-14 + 24 * i / nz for i in range(nz + 1)]
    vs = [(x, relevo(x, z), z) for z in zs for x in xs]
    w = nx + 1
    m.peca(vs, [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(nz) for i in range(nx)], "mat_grama", (0, 0, 1), 0.9, 80)

    def tinta(p, mat):
        if mat == "mat_grama":
            d = perto_do_caminho(p.x, p.z)
            t = 0.62 + 0.30 * suave(0.6, 2.4, d) + 0.16 * ruido(p.x * 0.3, p.z * 0.3, 9)
            return (t * 1.0, t * 0.98, t * 0.86)
        return (1, 1, 1)
    m.tinta = tinta
    c = Malha("chales_caminho", semente=78)

    def faixa(pts, meia, y):
        # reparte o eixo a cada 0,8 m e abre a borda com ruido, sem linha reta
        eixo = []
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 0.8))
            eixo += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
        eixo.append(pts[-1])
        v = []
        for i, (x, z) in enumerate(eixo):
            a, b = eixo[max(0, i - 1)], eixo[min(len(eixo) - 1, i + 1)]
            d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
            l = Vector((-d.z, 0, d.x))
            for s in (-1, 0, 1):
                k = meia * (1 + 0.16 * ruido(x * 1.3 + s * 5, z * 1.3)) * s
                v.append((x + l.x * k, y + (0.02 if s == 0 else 0.0), z + l.z * k))
        c.peca(v, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(len(eixo) - 1) for j in (0, 1)], "mat_cascalho", (0, 0, 1), 0.86, 80)
        return eixo
    # o ramo do 06 e o comeco da trilha ficam um fio abaixo, para nao brigar com o tronco
    for k, (pts, meia) in enumerate(RAMOS):
        faixa(pts, meia * 0.8, Y + 0.030 + 0.0015 * k)
    faixa(TRONCO, 0.98, Y + 0.045)
    # lajes de pedra no tronco, meio enterradas
    r = c.rnd
    eixo = []
    for (x0, z0), (x1, z1) in zip(TRONCO, TRONCO[1:]):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 0.62))
        eixo += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, math.atan2(z1 - z0, x1 - x0)) for i in range(n)]
    for i, (x, z, ang) in enumerate(eixo):
        lado = 0.27 if i % 2 else -0.24
        px, pz = x - math.sin(ang) * lado, z + math.cos(ang) * lado
        k, f, rx, rz = 7, r.random() * 6, r.uniform(0.27, 0.34), r.uniform(0.22, 0.30)
        vs = []
        for esc, y in ((1.06, Y + 0.035), (0.93, Y + 0.078)):
            for j in range(k):
                a = f + math.tau * j / k
                d = 1 + 0.12 * math.sin(3 * a + i)
                u, w2 = rx * d * esc * math.cos(a), rz * d * esc * math.sin(a)
                vs.append((px + u * math.cos(ang) - w2 * math.sin(ang), y, pz + u * math.sin(ang) + w2 * math.cos(ang)))
        c.peca(vs, [(j, j + k, (j + 1) % k + k, (j + 1) % k) for j in range(k)] + [tuple(range(k, 2 * k))[::-1]], PEDRA, (0, 0, 1), m.tom(0.3) * 0.92, 40)
    # as tabuas sobre a parte alagada, com travessas por baixo
    t = Malha("chales_tabuas", semente=79)
    a, b = Vector((-13.7, 0, 8.95)), Vector((-17.25, 0, 6.55))
    comp = (b - a).length
    d = (b - a).normalized()
    q = Quadro(a, d, (0, 1, 0), d.cross(Vector((0, 1, 0))))
    n = round(comp / 0.2)
    for i in range(n):
        k = i * comp / n
        t.caixa(q, (k + 0.008, k + comp / n - 0.008), (Y + 0.075 + t.rnd.uniform(-.004, .004), Y + 0.108), (-0.78 + t.rnd.uniform(-.05, .05), 0.78 + t.rnd.uniform(-.05, .05)), CLA, 0, eixo="c", tampas="-+", tom=t.tom(0.4) * 0.8)
    for s in (-0.55, 0.55):
        t.caixa(q, (-0.1, comp + 0.1), (Y - 0.03, Y + 0.075), (s - 0.04, s + 0.04), ESC, 0, tampas="-+", tom=0.6)
    oclusao([c, t], alcance=0.4, forca=0.35, raios=14, chao=Y - 0.02)
    for o in (m, c, t):
        o.objeto()
    colisao("col_chao", (-45, -15), (Y - 0.6, Y), (-14, 10))
    colisao_malha("col_tabuas", [tuple(q.p(k, y, s)) for k, y in ((-0.55, Y - 0.02), (0.0, Y + 0.10), (comp, Y + 0.10), (comp + 0.55, Y - 0.02)) for s in (-0.8, 0.8)],
                  [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (0, 6, 7, 1), (0, 2, 4, 6), (1, 7, 5, 3)], convexa=True)
    exportar("chales_chao.glb")
    resumo("chales_chao.glb", [m, c, t])


# ==================================================================== a mata em volta

def mata():
    """Silhuetas viradas para dentro, como as do patio (ext_arvores.py), mais samambaias em volume junto da cerca."""
    MATA = "mat_cor_mata"
    m = Malha("chales_mata", semente=93)
    r = m.rnd

    def recorte(x, z, d, pts, faces, tom):
        a = Vector((0, 1, 0)).cross(d)
        v = [Vector((x, Y - 0.6, z)) + a * p[0] + Vector((0, p[1], 0)) for p in pts]
        m.peca(v, faces, MATA, tom=tom, normais_v=[d * 0.6 + Vector((0, 0.8, 0)) + a * p[0] * 0.08 for p in pts])

    def pinheiro(x, z, d, h, tom):
        w = 0.012 * h
        recorte(x, z, d, [(-w * 1.5, 0), (w * 1.5, 0), (w * .6, h * .95), (-w * .6, h * .95)], [(0, 1, 2, 3)], tom * 0.75)
        for f, l, s, t in ((.72, .23, .10, .058), (.80, .15, .085, .052), (.86, .20, .075, .056), (.95, 0, .03, .07)):
            for e0 in ((-1, 1) if l else (1,)):
                e = h * l * r.uniform(.75, 1.15) * e0
                y0, y1, q = h * f, h * (f + s), h * t * r.uniform(.85, 1.2)
                if l > .1:
                    g = w * .3
                    recorte(x, z, d, [(0, y0 - g), (e, y1 - g), (e, y1 + g), (0, y0 + g)], [(0, 1, 2, 3) if e0 > 0 else (3, 2, 1, 0)], tom * .75)
                p = [(e - q * 1.15, y1), (e - q * .55, y1 - q * .3), (e + q * .5, y1 - q * .26), (e + q * 1.2, y1 + q * .06), (e + q * .62, y1 + q * .5), (e - q * .5, y1 + q * .55)]
                recorte(x, z, d, p, [(0, 1, 2, 3), (0, 3, 4, 5)], tom * r.uniform(.85, 1.05))

    def moita(x, z, d, w, h, tom, k=11):
        p, fs = [], r.random() * 6
        for i in range(k):
            t = i / (k - 1)
            env = math.sin(math.pi * t) ** 0.8
            j = (1.0 if i % 2 else 0.9) * r.uniform(.93, 1.06) * (1 + .16 * math.sin(8 * t + fs))
            p.append(((t - .5) * w + r.uniform(-.02, .02) * w, h * env * j + 0.6 * env))
        p = [(-w * .5, 0), (w * .5, 0)] + p[::-1]
        meio = len(p)
        p.append((0, h * .3))
        recorte(x, z, d, p, [(meio, i, i + 1) for i in range(1, meio - 1)] + [(meio, 0, 1), (meio, meio - 1, 0)], tom)

    def touceira(x, z, h, tom, n=7, abre=0.42):
        f = r.random() * 6
        for i in range(n):
            a = f + 6.283 * (i + r.uniform(-.2, .2)) / n
            d, l = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            b = Vector((x, Y - .08, z))
            c = b + d * h * abre + Vector((0, h * r.uniform(.6, .85), 0))
            e = l * h * .12
            v = [b, c + e, b + d * h * abre * r.uniform(2.0, 2.7) + Vector((0, h * r.uniform(.45, .85), 0)), c - e]
            m.peca(v, [(0, 1, 2), (0, 2, 3)], "mat_planta", tom=tom * r.uniform(.7, 1.1), normais_v=[(d.x * .3, 1, d.z * .3)] * 4)

    # (inicio, fim, para onde olha): sul atras do 01 e do 02; leste atras do 05; norte entre as divisas
    lados = [((-15.5, 12.2), (-46.0, 12.2), (0, -1)), ((-14.6, -14.6), (-14.6, 5.0), (-1, 0)), ((-28.6, -15.4), (-14.0, -15.4), (0, 1)),
             ((-46.6, -0.3), (-46.6, 12.5), (1, 0))]
    for a, b, d in lados:
        d = Vector((d[0], 0, d[1]))
        n = max(2, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.0))
        for i in range(n + 1):
            t = i / n
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            atras = d * -3.4
            moita(x + r.uniform(-.4, .4), z + r.uniform(-.4, .4), d, r.uniform(3.0, 4.2), r.uniform(1.7, 2.9), r.uniform(.55, .8))
            if i % 2 == 0:
                moita(x + atras.x, z + atras.z, d, 7.0, r.uniform(3.6, 5.2), .5, 13)
            if i % 2 == 1:
                pinheiro(x + atras.x * r.uniform(.5, 1.2), z + atras.z * r.uniform(.5, 1.2), d, r.uniform(9, 13), .55)
            touceira(x + d.x * r.uniform(.5, 1.1), z + d.z * r.uniform(.5, 1.1), r.uniform(.5, .95), r.uniform(.45, .75))
    # samambaia e capim entre os chales, longe do caminho e das paredes
    for x, z, h in ((-26.4, -2.6, .7), (-26.6, 5.2, .6), (-19.4, 7.4, .7), (-19.3, -3.4, .6), (-26.9, 8.2, .8), (-34.0, 0.3, .45), (-36.9, 0.1, .5), (-33.0, -4.4, .6), (-36.4, -3.2, .75),
                    (-35.9, -5.9, .5), (-32.6, -9.6, .5), (-43.8, -4.2, .8), (-43.9, 1.9, .5), (-31.0, 4.4, .6), (-33.0, 6.8, .8), (-28.6, 6.4, .6), (-28.6, -8.5, .8), (-24.5, -8.0, .7),
                    (-37.0, 3.9, .45), (-20.2, -8.6, .7), (-17.2, 0.6, .7), (-16.6, -3.2, .6), (-38.4, -10.2, .7), (-39.8, -8.6, .8)):
        touceira(x, z, h, .72, 8, .36)
        touceira(x + r.uniform(-.7, .7), z + r.uniform(-.5, .5), h * .7, .6, 6, .4)

    def tinta(p, mat):
        if mat != MATA:
            return (1, 1, 1)
        t = 0.35 + 0.65 * suave(0.0, 3.0, p.y - Y)
        return (t, t, t * 0.97)
    m.tinta = tinta
    m.objeto()
    exportar("chales_mata.glb")
    resumo("chales_mata.glb", [m])


# ==================================================================== numeros e fita

TRACOS = {"0": [[(0, 1), (0, 0), (1, 0), (1, 1), (0, 1)]], "1": [[(0.15, .78), (.55, 1), (.55, 0)]], "2": [[(0, .8), (.2, 1), (.8, 1), (1, .8), (1, .6), (0, 0), (1, 0)]],
          "3": [[(0, 1), (1, 1), (.45, .58), (1, .36), (.85, 0), (0, 0)]], "4": [[(.8, 0), (.8, 1), (0, .3), (1, .3)]], "5": [[(1, 1), (.1, 1), (0, .55), (.8, .58), (1, .3), (.8, 0), (0, 0)]],
          "6": [[(.9, 1), (.3, .85), (0, .4), (.15, 0), (.85, 0), (1, .3), (.8, .52), (.05, .5)]]}


def numeros():
    """Uma placa por chale, no batente ao lado da porta. Origem no centro da face de tras, frente em +Z."""
    ms = []
    for n in "123456":
        m = Malha("numero_" + n, semente=int(n))
        m.caixa(G, (-0.105, 0.105), (-0.085, 0.085), (0, 0.018), ESC, 0.006, tom=0.7)
        for k, d in enumerate("0" + n):
            x0 = -0.075 + 0.08 * k
            if n == "6" and k == 1:
                x0 += 0.004                             # o 6 esta solto de um lado, um pouco torto
            for tr in TRACOS[d]:
                pts = [(x0 + 0.07 * 0.82 * u, -0.055 + 0.11 * v, 0.022) for u, v in tr]
                if n == "6" and k == 1:
                    pts = [(x + (y + .05) * .16, y - (x - x0) * .16, z) for x, y, z in pts]
                m.tubo(pts, 0.0075, "mat_latao", 4, liso=40)
        m.objeto()
        ms.append(m)
    exportar("numeros.glb")
    resumo("numeros.glb", ms)


def material_da_fita():
    """Amarelo e preto na diagonal, com NAO ULTRAPASSE entre as listras. Uma repeticao = 0,9 m x 7 cm."""
    import tempfile
    from PIL import Image, ImageDraw, ImageFont
    w, h = 1024, 80
    im = Image.new("RGB", (w, h), (226, 176, 28))
    d = ImageDraw.Draw(im)
    for k in range(-1, 6):
        x = k * 42
        d.polygon([(x, h), (x + 21, h), (x + 21 + 40, 0), (x + 40, 0)], fill=(24, 22, 20))
    d.rectangle((232, 0, w, h), fill=(226, 176, 28))
    d.text((628, h // 2 + 1), "NÃO ULTRAPASSE", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 66), fill=(24, 22, 20), anchor="mm")
    d.line((0, 1, w, 1), fill=(190, 146, 22), width=3)
    d.line((0, h - 2, w, h - 2), fill=(190, 146, 22), width=3)
    arq = os.path.join(tempfile.gettempdir(), "fita_zebrada.jpg")
    im.save(arq, quality=88)
    m = bpy.data.materials.new("mat_cor_fita")
    m.use_nodes = True
    m.use_backface_culling = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tx = m.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(arq)
    m.node_tree.links.new(tx.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.45
    p.inputs["Metallic"].default_value = 0.0


def tira(m, a, b, larg, cai=0.0, torce=0.0, n=8, u0=0.0, passo=0.9):
    """Fita zebrada de a ate b, com barriga e torcao. UV: 1 repeticao a cada `passo` metros."""
    a, b = Vector(a), Vector(b)
    d = (b - a)
    comp = d.length
    d.normalize()
    cima = Vector((0, 1, 0)) - d * d.y
    cima.normalize()
    lado = d.cross(cima)
    vs, uv = [], []
    for i in range(n + 1):
        t = i / n
        c = a + (b - a) * t + Vector((0, -cai * 4 * t * (1 - t), 0))
        g = torce * math.sin(math.pi * t * 1.5) * math.sin(math.pi * t)
        w = cima * math.cos(g) + lado * math.sin(g)
        for s in (-1, 1):
            vs.append(c + w * larg * s / 2)
            uv.append((u0 + t * comp / passo, 0.5 + s * 0.5))
    fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
    m.peca(vs, fs, "mat_cor_fita", tom=0.95, liso=80, uv=uv)
    vs2 = [v + Vector((0, 0, 0)) for v in vs]
    m.peca(vs2, [f[::-1] for f in fs], "mat_cor_fita", tom=0.8, liso=80, uv=uv)


def fita():
    material_da_fita()
    m = Malha("fita_06", semente=6)
    zp = V - 0.02
    tira(m, (0.60, 1.05, zp), (1.80, 0.82, zp), 0.07, 0.05, 0.5, 10)                 # fecha a entrada da varanda
    tira(m, (0.60, 0.62, zp), (1.80, 0.95, zp), 0.07, 0.04, -0.4, 10, 0.3)
    tira(m, (-2.55, 1.06, zp + 0.03), (0.6, 1.02, zp + 0.03), 0.07, 0.10, 0.6, 14, 0.1)
    tira(m, (0.66, 1.75, 0.045), (1.74, 0.55, 0.045), 0.07, 0.0, 0.0, 6)             # o X da porta
    tira(m, (0.66, 0.55, 0.052), (1.74, 1.75, 0.052), 0.07, 0.0, 0.0, 6, 0.5)
    tira(m, (1.80, 0.92, zp + 0.02), (2.55, 1.05, zp + 0.02), 0.07, 0.04, 0.4, 6, 0.7)
    p = Malha("ponta", semente=8)                                                     # a ponta solta que balanca, e que da para levar
    tira(p, (0, 0, 0), (0.05, -0.42, 0.04), 0.07, 0.0, 0.9, 8, 0.2)
    m.objeto()
    p.objeto()
    exportar("fita_06.glb")
    # o pedaco na mao: curto, enrolado numa ponta, cortado com o dente
    limpar()
    material_da_fita()
    m = Malha("fita_pedaco", semente=8)
    vs, uv, n = [], [], 14
    x = y = 0.0
    ang = 0.0
    for i in range(n + 1):
        t = i / n
        for s in (-1, 1):
            dente = 0.006 * (1 if s > 0 else -1) * (1 if i in (0, n) else 0)
            vs.append((x - 0.10 + dente, y + 0.004, s * 0.035))
            uv.append((0.34 + t * 0.28, 0.5 - s * 0.5))
        ang += 0.02 if t < 0.55 else 0.42
        x += math.cos(ang) * 0.25 / n
        y += math.sin(ang) * 0.25 / n
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
    m.peca(vs, fs, "mat_cor_fita", liso=80, uv=uv)
    m.peca(vs, [f[::-1] for f in fs], "mat_cor_fita", tom=0.85, liso=80, uv=uv)
    m.objeto()
    guarda, ext_base.SAIDA = ext_base.SAIDA, os.path.join(os.path.dirname(ext_base.SAIDA), "exterior")     # a lista de itens procura la
    exportar("fita_pedaco.glb")
    ext_base.SAIDA = guarda
    resumo("fita_pedaco.glb", [m])


TUDO = {"chale_fora": chale_fora, "chale_longe": chale_longe, "passarela": passarela, "lanterna": lanterna, "caminho": caminho, "mata": mata, "numeros": numeros, "fita": fita}
if __name__ == "__main__":
    for nome in sys.argv[1:] or TUDO:
        limpar()
        TUDO[nome]()
