"""casa_fora.glb: a pousada vista do estacionamento. Fachada sul, laterais, telhado, frontao, chamine e janelas acesas."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import *  # noqa: E402,F403

ESC, CLA, CREME, TELHA, PEDRA = "mat_madeira_escura", "mat_madeira_clara", "mat_cor_creme", "mat_cor_telha", "mat_cor_pedra"
X0, X1, ZS, ZN = -12.5, 13.5, 3.15, -10.0
HP = 3.45                                   # topo da parede na fachada
INC = math.tan(math.radians(30))            # caimento do telhado
ZC = (ZS + ZN) / 2                          # cumeeira
YC = HP + (ZS - ZC) * INC
BEIRAL = 0.62
SUL = Quadro((0, 0, ZS), (1, 0, 0), (0, 1, 0), (0, 0, 1))
OESTE = Quadro((X0, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))     # a = Z
LESTE = Quadro((X1, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))     # a = -Z
NORTE = Quadro((0, 0, ZN), (-1, 0, 0), (0, 1, 0), (0, 0, -1))    # a = -X
PORTA = (-2.7, -1.7, 0, 2.15)
JAN_REC = (0.3, 2.5, 0.9, 2.1)
JAN_SALA = [(-11.45, -9.45, 0.9, 2.15), (-7.55, -5.55, 0.9, 2.15)]
JAN_SALAO = [(5.05, 7.45, 0.9, 2.15), (9.75, 12.15, 0.9, 2.15)]
JAN_OESTE = [(-1.9, 1.3, 0.75, 2.2)]        # janela principal da sala, virada para o lago
JAN_LESTE = [(-1.2, 1.2, 0.9, 2.15)]
XG, MG, IG = -2.2, 3.35, math.tan(math.radians(38))   # frontao: eixo, meia largura, caimento
ZG = ZS + 0.16


def tabuas(m, q, a0, a1, b0, topo, furos, c, passo=0.262, corte=(1.15,), tom=1.0):
    """Tabuas verticais com mata-junta. topo: altura ou funcao(a)."""
    alt = topo if callable(topo) else (lambda a: topo)
    marcas = sorted({a0, a1} | {x for f in furos for x in f[:2] if a0 < x < a1})
    juntas = []
    for i, j in zip(marcas, marcas[1:]):
        n = max(1, round((j - i) / passo))
        juntas += [i + (j - i) * k / n for k in range(n)]
    juntas.append(a1)

    def trechos(x, pe):
        """partes livres [y0, y1] na coluna x; y1 None = ate o topo"""
        fs = [f for f in furos if f[0] - 1e-4 < x < f[1] + 1e-4]
        if not fs:
            return [(b0, None)]
        f = fs[0]
        return ([(b0, f[2])] if f[2] > b0 + 0.05 else []) + [(f[3], None)]
    for i, j in zip(juntas, juntas[1:]):
        t = m.tom(0.2) * tom
        d = m.rnd.random() * 3
        for y0, y1 in trechos((i + j) / 2, 0):
            ti, tj = (y1, y1) if y1 is not None else (alt(i), alt(j))
            ys = [y0] + [y for y in corte if y0 + 0.2 < y < min(ti, tj) - 0.2]
            vs, fc = [], []
            for y in ys:
                vs += [q.p(i, y, c), q.p(j, y, c)]
            vs += [q.p(i, ti, c), q.p(j, tj, c)]
            fc = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(ys))]
            m.peca(vs, fc, ESC, q.b, t, desl=d)
    l, e = 0.026, 0.016
    for x in juntas[1:-1]:
        for y0, y1 in trechos(x + 1e-3, 0) if any(abs(x - f[0]) < 1e-3 for f in furos) else trechos(x - 1e-3, 0):
            yt = y1 if y1 is not None else alt(x)
            if yt - y0 < 0.1:
                continue
            p = [(x - l, c), (x - l * 0.7, c + e), (x + l * 0.7, c + e), (x + l, c)]
            vs = [q.p(a, y, cc) for y in (y0, yt) for a, cc in p]
            m.peca(vs, [(k, k + 1, k + 5, k + 4) for k in range(3)], ESC, q.b, m.tom(0.25) * tom, 20, m.rnd.random())


def guarnicao(m, q, v, c, porta=False, peitoril=True):
    """Alizar creme com verga mais larga e peitoril com pingadeira."""
    a0, a1, b0, b1 = v
    w, e = 0.115, 0.035
    for x0, x1 in ((a0 - w, a0), (a1, a1 + w)):
        m.ext(q, "b", [(c, x0), (c + e, x0), (c + e, x1), (c, x1)], b0, b1, CREME, fechado=True, tom=m.tom(0.06), liso=30)
    m.caixa(q, (a0 - w - 0.04, a1 + w + 0.04), (b1, b1 + 0.14), (c, c + e + 0.012), CREME, 0, tampas="-+", tom=0.97)
    m.caixa(q, (a0 - w - 0.07, a1 + w + 0.07), (b1 + 0.14, b1 + 0.17), (c, c + e + 0.05), CREME, 0, tampas="-+", tom=0.92)
    if not porta and peitoril:
        m.caixa(q, (a0 - w - 0.05, a1 + w + 0.05), (b0 - 0.055, b0), (c - 0.01, c + 0.11), CREME, 0, tampas="-+", tom=0.95)


def janela(m, v, q, vao, folhas, c):
    """Quadro creme, folhas com travessas e o vidro aceso atras."""
    a0, a1, b0, b1 = vao
    m.moldura(q, a0, a1, b0, b1, [(0, c), (0, -0.03)], CREME, tom=0.8)
    m.moldura(q, a0, a1, b0, b1, [(0, 0.012), (0.05, 0.012), (0.05, -0.03)], CREME, tom=0.9)
    w = (a1 - a0 - 0.1) / folhas
    for i in range(1, folhas):
        x = a0 + 0.05 + i * w
        m.ext(q, "b", [(-0.03, x - 0.03), (0.01, x - 0.03), (0.01, x + 0.03), (-0.03, x + 0.03)], b0 + 0.05, b1 - 0.05, CREME, fechado=False, tom=0.9, liso=30)
    for k in (1, 2):
        y = b0 + 0.05 + (b1 - b0 - 0.1) * k / 3
        m.ext(q, "a", [(y - 0.012, -0.03), (y - 0.012, 0), (y + 0.012, 0), (y + 0.012, -0.03)][::-1], a0 + 0.05, a1 - 0.05, CREME, fechado=False, tom=0.88, liso=30)
    v.peca([q.p(a0 + 0.04, b0 + 0.04, -0.03), q.p(a1 - 0.04, b0 + 0.04, -0.03), q.p(a1 - 0.04, b1 - 0.04, -0.03), q.p(a0 + 0.04, b1 - 0.04, -0.03)],
           [(0, 1, 2, 3)], "mat_janela_acesa", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def fachada():
    m = Malha("casa_fachada", semente=41)
    furos = [PORTA, JAN_REC] + JAN_SALA + JAN_SALAO
    tabuas(m, SUL, X0, X1, 0, HP + 0.05, furos, 0.02)
    guarnicao(m, SUL, PORTA, 0.02, porta=True)
    guarnicao(m, SUL, JAN_REC, 0.02)
    # retorno do vao da recepcao: fecha o espaco entre a tabua e a parede de dentro, sem invadir o vao
    for (a0, a1, b0, b1), lados in ((PORTA, "esd"), (JAN_REC, "besd")):
        m.moldura(SUL, a0, a1, b0, b1, [(0, 0.055), (0, 0.002)], CREME, lados, tom=0.8)
    for x in (X0 + 0.07, X1 - 0.07, -4.15, 4.15):
        l = 0.07
        m.ext(SUL, "b", [(0.02, x - l), (0.055, x - l), (0.055, x + l), (0.02, x + l)], 0, HP, ESC, segs=2, tom=0.72, liso=30, fechado=False)
    # testeira de encosto do zinco
    m.caixa(SUL, (X0, X1), (2.93, 3.02), (0.02, 0.07), ESC, 0, tampas="", tom=0.6)
    return m


def laterais():
    m = Malha("casa_laterais", semente=43)
    def alt_o(a):
        return HP + 0.05 + (min(ZS - a, a - ZN)) * INC
    for q, f, sinal in ((OESTE, JAN_OESTE, 1), (LESTE, JAN_LESTE, -1)):
        a0, a1 = sorted((sinal * ZS, sinal * ZN))
        meio = (a0 + a1) / 2
        fu = lambda a, s=sinal: alt_o(a * s)
        for i, j in ((a0, meio), (meio, a1)):
            fs = [g for g in f if g[0] < j and g[1] > i]
            tabuas(m, q, i, j, 0, fu, [(max(i, g[0]), min(j, g[1]), g[2], g[3]) for g in fs], 0.0, passo=0.45)
        m.placa(q, a0, a1, -0.6, 0.0, 0.04, PEDRA, passo=1.6, tom=0.85)
        m.placa(Quadro(q.p(0, 0, 0), q.a, -q.c, q.b), a0, a1, -0.04, 0, 0, PEDRA)
        for v in f:
            guarnicao(m, q, v, 0.0)
        for x in (a0 + 0.07, a1 - 0.07):
            m.ext(q, "b", [(0.0, x - 0.07), (0.035, x - 0.07), (0.035, x + 0.07), (0.0, x + 0.07)], 0, HP, ESC, tom=0.75, liso=30, fechado=False)
    # norte: so fecha o volume (os trechos 2 e 3 refinam)
    m.placa(NORTE, -X1, -X0, -0.6, HP + 0.05, 0, ESC, passo=2.2, tom=0.75)
    return m


def telhado():
    m = Malha("casa_telhado", semente=45)
    xa, xb = X0 - 0.6, X1 + 0.6
    normal = Vector((0, 1, INC)).normalized()
    def ponto(x, z, h=0.0):
        return Vector((x, HP + (ZS - z) * INC, z)) + normal * h
    fiadas, cols = 21, 17
    zb = ZS + BEIRAL
    ga, gb = XG - MG - 0.02, XG + MG + 0.02
    for i in range(fiadas):
        z1 = zb - (zb - ZC) * i / fiadas
        z0 = zb - (zb - ZC) * (i + 1) / fiadas
        # onde o frontao cruza, so interessa o que fica fora dele
        meio_g = MG + 0.5 - max(0.0, (HP + (ZS - z1) * INC) - (HP - 0.35)) / IG
        xs = [xa + (xb - xa) * (k + (0.5 if i % 2 else 0)) / cols for k in range(cols + 1)]
        xs = [xa] + [x for x in xs if xa + 0.2 < x < xb - 0.2] + [xb]
        corte = [(xa, xb)] if meio_g < 0.5 or z1 < ZS - 3.4 else [(xa, XG - meio_g + 0.45), (XG + meio_g - 0.45, xb)]
        for c0, c1 in corte:
            pts = [c0] + [x for x in xs if c0 + 0.15 < x < c1 - 0.15] + [c1]
            for a, b in zip(pts, pts[1:]):
                t = m.tom(0.28)
                m.peca([ponto(a, z1, 0.05), ponto(b, z1, 0.05), ponto(b, z0, 0.012), ponto(a, z0, 0.012)], [(0, 1, 2, 3)], TELHA, (0, -INC, 1), t)
            m.peca([ponto(c0, z1, 0.0), ponto(c1, z1, 0.0), ponto(c1, z1, 0.05), ponto(c0, z1, 0.05)], [(0, 1, 2, 3)], TELHA, (0, 1, 0), 0.45)
    # agua de tras
    zt = ZN - BEIRAL
    def tras(x, z, h=0.0):
        return Vector((x, HP + (z - ZN) * INC, z)) + Vector((0, h, 0))
    for k in range(8):
        a, b = xa + (xb - xa) * k / 8, xa + (xb - xa) * (k + 1) / 8
        for i in range(4):
            z0, z1 = zt + (ZC - zt) * i / 4, zt + (ZC - zt) * (i + 1) / 4
            m.peca([tras(b, z0, .04), tras(a, z0, .04), tras(a, z1, .04), tras(b, z1, .04)], [(0, 1, 2, 3)], TELHA, (0, 1, 1), m.tom(0.2))
    # cumeeira
    n = 14
    for k in range(n):
        a, b = xa + (xb - xa) * k / n, xa + (xb - xa) * (k + 1) / n
        p = [(-0.2, -0.05), (-0.09, 0.09), (0.09, 0.09), (0.2, -0.05)]
        vs = [(x, YC + 0.03 + y, ZC - z) for x in (a + 0.01, b) for z, y in p]
        m.peca(vs, [(j + 1, j, j + 4, j + 5) for j in range(3)][0:0] + [(j, j + 1, j + 5, j + 4)[::-1] for j in range(3)], TELHA, (1, 0, 0), m.tom(0.25), 80)
    # forro do beiral, testeira e calha
    m.peca([(xa, ponto(0, zb).y - 0.02, zb), (xa, HP - 0.02, ZS), (xb, HP - 0.02, ZS), (xb, ponto(0, zb).y - 0.02, zb)], [(0, 1, 2, 3)], ESC, (0, 0, 1), 0.55)
    ye = ponto(0, zb).y
    for a, b in ((xa, XG - MG - 0.62), (XG + MG + 0.62, xb)):
        m.ext(GLOBAL, "a", [(ye - 0.13, zb), (ye - 0.13, zb + 0.02), (ye + 0.04, zb + 0.02), (ye + 0.04, zb)], a, b, CREME, segs=4, tampas="-+", tom=0.85, liso=30)
        arco = [(ye + 0.02 - 0.06 * math.sin(math.pi * i / 4), zb + 0.08 - 0.06 * math.cos(math.pi * i / 4)) for i in range(5)]
        m.ext(GLOBAL, "a", arco, a, b, "mat_metal_escuro", fechado=False, tom=0.9, liso=80)
    # tabeiras dos oitoes
    for x, s in ((xa, -1), (xb, 1)):
        for d in (1, -1):
            zf = zb if d > 0 else zt
            yb = HP - BEIRAL * INC
            p = [(zf, yb + 0.07), (zf, yb - 0.15), (ZC, YC - 0.17), (ZC, YC + 0.08)]
            vs = [(xx, y, z) for xx in (x + 0.02 * s, x - 0.03 * s) for z, y in p]
            fs = [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2)]
            m.peca(vs, fs if s * d > 0 else [f[::-1] for f in fs], CREME, (0, INC * d, -1), 0.85, 30)
        lado = X0 if s < 0 else X1
        for d in (1, -1):
            zf, yb = (zb if d > 0 else zt), HP - BEIRAL * INC
            vs = [(x, yb - 0.02, zf), (lado, yb - 0.02, zf), (lado, YC - 0.03, ZC), (x, YC - 0.03, ZC)]
            f = (0, 1, 2, 3)
            m.peca(vs, [f if s * d < 0 else f[::-1]], ESC, (0, INC * d, -1), 0.5)
    return m


def frontao():
    """Empena central, no eixo da porta: e ela que da rosto a pousada."""
    m = Malha("casa_frontao", semente=47)
    ya = HP - 0.03
    yc = ya + MG * IG
    q = Quadro((0, 0, ZG), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    vent = (XG - 0.42, XG + 0.42, ya + 0.62, ya + 1.5)
    base = 3.02
    alt = lambda a: ya + (MG - abs(a - XG)) * IG
    for i, j in ((XG - MG, XG), (XG, XG + MG)):
        tabuas(m, q, i, j, base, alt, [(max(i, vent[0]), min(j, vent[1]), vent[2], vent[3])], 0, passo=0.28, corte=(), tom=0.98)
    m.placa(Quadro((XG - MG, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), ZS, ZG, base, ya + 0.02, 0, ESC, tom=0.7)
    m.placa(Quadro((XG + MG, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), -ZG, -ZS, base, ya + 0.02, 0, ESC, tom=0.7)
    # respiro com venezianas (sotao fechado, sem luz)
    m.moldura(q, vent[0] - 0.1, vent[1] + 0.1, vent[2] - 0.1, vent[3] + 0.1, [(0, 0), (0, 0.045), (0.1, 0.045), (0.1, -0.04)], CREME, tom=0.95, liso=30)
    m.placa(q, *vent, -0.04, "mat_preto")
    for k in range(7):
        y = vent[2] + 0.02 + k * (vent[3] - vent[2] - 0.02) / 7
        m.peca([q.p(vent[0], y, 0.02), q.p(vent[1], y, 0.02), q.p(vent[1], y + 0.1, -0.035), q.p(vent[0], y + 0.1, -0.035)], [(0, 1, 2, 3)], ESC, q.a, m.tom(0.2) * 0.8)
    # telhado
    aba, zf = 0.5, ZS + 0.98
    meia = MG + aba
    yr = yc + 0.05
    n = Vector((IG, 1, 0)).normalized()
    fiadas = 11
    for s in (-1, 1):
        nn = Vector((n.x * s, n.y, 0))
        def pt(d, z, h=0.0):
            return Vector((XG + s * d, yr - d * IG, z)) + nn * h
        def fundo(d):          # onde encontra a agua principal
            return ZS - (yr - d * IG - HP) / INC - 0.25
        for i in range(fiadas):
            d1, d0 = meia * (1 - i / fiadas), meia * (1 - (i + 1) / fiadas)
            cz = [zf - k * 1.15 - (0.5 if i % 2 else 0) for k in range(1, 6)]
            f1, f0 = fundo(d1), fundo(d0)
            zs = [zf] + [z for z in cz if z > f1 + 0.3]
            for a, b in zip(zs, zs[1:] + [None]):
                ini, fim = a, b if b is not None else f1
                fim0 = b if b is not None else f0
                f = [pt(d1, ini, .05), pt(d1, fim, .05), pt(d0, fim0, .012), pt(d0, ini, .012)]
                m.peca(f, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], TELHA, (s, -IG, 0), m.tom(0.28))
            r = [pt(d1, zf, 0), pt(d1, f1, 0), pt(d1, f1, .05), pt(d1, zf, .05)]
            m.peca(r, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], TELHA, (0, 1, 0), 0.45)
        # forro do beiral e tabeira
        f = [pt(meia, zf, -0.02), pt(meia, ZG, -0.02), pt(0, ZG, -0.02), pt(0, zf, -0.02)]
        m.peca(f, [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], ESC, (0, 0, 1), 0.5)
        f = [pt(meia, ZG, -0.02), pt(meia, ZS - 0.1, -0.02), pt(MG, ZS - 0.1, -0.02), pt(MG, ZG, -0.02)]
        m.peca(f, [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], ESC, (0, 0, 1), 0.5)
        p = [(0, 0.08), (0, -0.2), (meia + 0.04, -0.17), (meia + 0.04, 0.08)]
        vs = [(XG + s * d, yr - d * IG + y, z) for z in (zf + 0.03, zf - 0.02) for d, y in p]
        fs = [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (2, 6, 7, 3), (0, 3, 7, 4)]
        m.peca(vs, fs if s > 0 else [x[::-1] for x in fs], CREME, (s, -IG, 0), 0.97, 30)
    # tesoura aparente
    z0, z1 = zf - 0.12, zf - 0.03
    yl = ya + 1.8
    xl = (yr - yl) / IG
    m.caixa(GLOBAL, (XG - xl, XG + xl), (yl - 0.07, yl + 0.07), (z0, z1), CREME, 0, tampas="", tom=0.95)
    m.caixa(GLOBAL, (XG - 0.07, XG + 0.07), (yl - 0.12, yr - 0.1), (z0, z1 + 0.01), CREME, 0, eixo="b", tom=0.97)
    m.torno((XG, yl - 0.12, (z0 + z1) / 2), [(0.06, 0), (0.085, -0.06), (0, -0.2)], CREME, 6, tom=0.95)
    return m


def chamine():
    m = Malha("casa_chamine", semente=49)
    x, z = -8.2, -4.3
    a, b = 0.62, 0.45
    y0, y1 = 5.9, 8.75
    n = 7
    for i in range(n):
        ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        e = 0.02 * m.rnd.random()
        for q, l, c in ((Quadro((x, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)), a, b), (Quadro((x, 0, z), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), b, a),
                        (Quadro((x, 0, z), (0, 0, -1), (0, 1, 0), (1, 0, 0)), b, a)):
            k = 0.1 + m.rnd.random() * 0.4
            m.placa(q, -l, -l + 2 * l * k, ya, yb, c, PEDRA, tom=m.tom(0.4))
            m.placa(q, -l + 2 * l * k, l, ya, yb, c, PEDRA, tom=m.tom(0.4))
    m.caixa(GLOBAL, (x - a - 0.1, x + a + 0.1), (y1, y1 + 0.14), (z - b - 0.1, z + b + 0.1), PEDRA, 0.03, tom=0.95)
    for dx in (-0.28, 0.28):
        m.torno((x + dx, y1 + 0.14, z), [(0.0, 0.3), (0.11, 0.3), (0.14, 0.42), (0.17, 0.42), (0.14, 0)], "mat_ceramica", 8, tom=0.8)
    return m


def janelas():
    m, v = Malha("casa_janelas", semente=51), Malha("casa_janelas_acesas")
    for vao in JAN_SALA:
        janela(m, v, SUL, vao, 3, 0.02)
        guarnicao(m, SUL, vao, 0.02)
    for vao in JAN_SALAO:
        janela(m, v, SUL, vao, 4, 0.02)
        guarnicao(m, SUL, vao, 0.02)
    janela(m, v, OESTE, JAN_OESTE[0], 5, 0.0)
    janela(m, v, LESTE, JAN_LESTE[0], 4, 0.0)
    return m, v


def colisoes():
    colisao("col_fachada_o", (X0, -4.15), (-0.6, 3.4), (2.95, 3.21))
    colisao("col_fachada_l", (4.15, X1), (-0.6, 3.4), (2.95, 3.21))
    colisao("col_lateral_o", (X0 - 0.04, X0 + 0.2), (-0.6, 3.4), (ZN, ZS))
    colisao("col_lateral_l", (X1 - 0.2, X1 + 0.04), (-0.6, 3.4), (ZN, ZS))
    colisao("col_norte", (X0, X1), (-0.6, 3.4), (ZN - 0.02, ZN + 0.18))


if __name__ == "__main__":
    limpar()
    import ext_varanda
    j, v = janelas()
    ms = [fachada(), laterais(), telhado(), frontao(), chamine(), j]
    vz = ext_varanda.malhas()
    oclusao(ms, alcance=2.6, forca=0.27, raios=24, outras=vz, chao=-0.45)
    oclusao(ms, alcance=0.3, forca=0.3, raios=16)
    for m in ms + [v]:
        m.objeto()
    colisoes()
    exportar("casa_fora.glb")
    resumo("casa_fora.glb", ms + [v])
