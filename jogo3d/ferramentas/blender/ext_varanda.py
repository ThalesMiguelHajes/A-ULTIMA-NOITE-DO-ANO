"""varanda.glb: assoalho, pilares, guarda-corpo, telhado de zinco, escada (colisao em rampa), capacho e luminarias."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import *  # noqa: E402,F403

ESC, CLA, CREME = "mat_madeira_escura", "mat_madeira_clara", "mat_cor_creme"
X0, X1, Z0, Z1, CHAO = -12.5, 13.5, 3.15, 6.0, -0.45
ESX0, ESX1, ESZ = -3.2, -1.2, 7.2          # escada
ZP = 5.88                                  # eixo dos pilares
PILARES = [-12.38, -9.37, -6.36, -3.35, -1.05, 1.86, 4.74, 7.62, 10.5, 13.38]
XG = -2.2                                  # eixo da porta, da escada e do frontao
CIMA = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))   # a = X, b = -Z, normal para cima
BAIXO = Quadro((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))  # a = X, b = Z, normal para baixo
SUL = Quadro((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))     # a = X, b = Y, c = Z
LUZES = [(-3.32, 1.98, 3.19), (-1.08, 1.98, 3.19)]


def zinco_y(z):
    return 2.99 - 0.195 * (z - Z0)


def assoalho():
    m = Malha("varanda_piso", semente=21)
    k = round((X1 - X0) / 0.155)
    w = (X1 - X0) / k
    m.placa(CIMA, X0, X1, -Z1, -Z0, -0.012, ESC, passo=9, tom=0.25)
    for i in range(k):
        x = X0 + i * w
        # mais gasto e claro no caminho da porta; mais escuro na beirada, onde a chuva bate
        gasto = math.exp(-((x + w / 2 - XG) / 0.7) ** 2) * 0.12
        m.placa(CIMA, x + 0.004, x + w - 0.004, -Z1 - 0.03, -Z0, 0, "mat_piso", tom=m.tom(0.22) * (0.88 + gasto))
    # testeira e saia
    m.ext(SUL, "a", ret(-0.17, -0.004, Z1 - 0.04, Z1 + 0.012, 0.004), X0, X1, ESC, segs=6, tampas="-+", tom=0.8)
    for x0, x1 in ((X0, ESX0), (ESX1, X1)):
        n = round((x1 - x0) / 0.19)
        w = (x1 - x0) / n
        for i in range(n):
            m.placa(SUL, x0 + i * w + 0.006, x0 + (i + 1) * w - 0.006, CHAO - 0.1, -0.16, Z1 - 0.03, ESC, tom=m.tom(0.3) * 0.62)
    m.placa(SUL, X0, X1, CHAO - 0.1, -0.16, Z1 - 0.05, ESC, passo=99, tom=0.1)
    for q, a0, a1 in ((Quadro((X0, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), Z0, Z1),
                      (Quadro((X1, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), -Z1, -Z0)):
        m.placa(q, a0, a1, CHAO - 0.1, 0, 0, ESC, tom=0.5)
    # pes de pedra debaixo dos pilares
    for x in PILARES:
        m.caixa(GLOBAL, (x - 0.17, x + 0.17), (CHAO - 0.12, -0.17), (Z1 - 0.2, Z1 + 0.05), "mat_cor_pedra", 0.02, eixo="b",
                tampas="+", topo=False, tom=m.tom(0.2))
    return m


def estrutura():
    m = Malha("varanda_estrutura", semente=23)
    l = 0.07
    for x in PILARES:
        yt = zinco_y(ZP) - 0.03
        t = m.tom(0.12)
        m.ext(GLOBAL, "b", ret(ZP - l, ZP + l, x - l, x + l, 0.016), 0, yt - 0.14, ESC, segs=1, tampas="", tom=t)
        m.caixa(GLOBAL, (x - l - 0.02, x + l + 0.02), (0, 0.16), (ZP - l - 0.02, ZP + l + 0.02), ESC, 0.01, eixo="b",
                tampas="+", topo=False, tom=t * 0.95)
        for s in (-1, 1):   # maos-francesas curvas ao longo da fachada
            if (x < -12 and s < 0) or (x > 13 and s > 0):
                continue
            pts = [(yt - 0.62 + 0.48 * (1 - math.cos(a)), 0.07 + 0.42 * math.sin(a)) for a in (0, 0.8, math.pi / 2)]
            vs, e = [], 0.03
            for y, d in pts:
                for dy, dd in ((0.045, -0.02), (-0.03, 0.05)):
                    for z in (ZP - e, ZP + e):
                        vs.append((x + s * (d + dd * (y < yt - 0.2)), y + dy, z))
            fs = []
            for i in range(len(pts) - 1):
                b = i * 4
                for p, q in ((0, 1), (1, 3), (3, 2), (2, 0)):
                    f = (b + p, b + q, b + q + 4, b + p + 4)
                    fs.append(f if s > 0 else f[::-1])
            m.peca(vs, fs, ESC, (0, 1, 0), t, 40)
    yv = zinco_y(ZP) - 0.03
    m.ext(GLOBAL, "a", ret(yv - 0.15, yv + 0.03, ZP - 0.055, ZP + 0.055), X0 - 0.05, X1 + 0.05, ESC, segs=5, tampas="-+", tom=0.9)
    # caibros e ripas
    n = 27
    for i in range(n + 1):
        x = X0 + 0.05 + (X1 - X0 - 0.1) * i / n
        p = [(x - 0.03, 0), (x - 0.03, -0.09), (x + 0.03, -0.09), (x + 0.03, 0)]
        vs = [(px, zinco_y(z) - 0.02 + py, z) for z in (Z0, 6.4) for px, py in p]
        fs = [(j, j + 4, j + 5, j + 1) for j in range(3)] + [(4, 7, 6, 5)]
        m.peca(vs, [f[::-1] for f in fs[:3]] + [(4, 5, 6, 7)], ESC, (0, 0, 1), m.tom(0.2) * 0.9)
    return m


def zinco():
    m = Malha("varanda_telhado", semente=25)
    zf = 6.5
    passo = 0.3
    k = round((X1 - X0 + 0.5) / passo)
    w = (X1 - X0 + 0.5) / k
    onda = [0.0, 0.014, 0.0, -0.014]
    for i0 in range(0, k, 3):   # chapas de 3 ondas, cada uma com seu tom
        pts = []
        for i in range(i0, min(k, i0 + 3)):
            pts += [(X0 - 0.25 + (i + 0.25 + j / 2) * w, onda[1 + 2 * j]) for j in range(2)]
        pts = [(X0 - 0.25 + i0 * w, 0.0)] + pts + [(X0 - 0.25 + min(k, i0 + 3) * w, 0.0)]
        t = m.tom(0.25)
        vs = [(x, zinco_y(z) + y, z) for z in (Z0, zf) for x, y in pts]
        n = len(pts)
        fs = [(r * n + i, (r + 1) * n + i, (r + 1) * n + i + 1, r * n + i + 1) for r in range(1) for i in range(n - 1)]
        m.peca(vs, fs, "mat_cor_zinco", (0, 0, 1), t, 80)
        # por baixo
        pb = pts
        vs = [(x, zinco_y(z) + y - 0.004, z) for z in (Z0, zf) for x, y in pb]
        n = len(pb)
        m.peca(vs, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], "mat_cor_zinco", (0, 0, 1), t * 0.8, 80)
    # lambrequim: rendilhado de madeira no beiral, tipico das casas da serra
    k = round((X1 - X0 + 0.4) / 0.24)
    w = (X1 - X0 + 0.4) / k
    y, z = zinco_y(zf) - 0.022, zf - 0.03
    for i in range(k):
        x = X0 - 0.2 + i * w
        if ESX0 - 0.42 < x + w / 2 < ESX1 + 0.42:
            continue
        p = [(x, y), (x, y - 0.085), (x + w * 0.5, y - 0.185), (x + w, y - 0.085), (x + w, y)]
        t = m.tom(0.08)
        m.peca([(a, b, z) for a, b in p], [(0, 1, 2, 3, 4)], CREME, tom=t)
        m.peca([(a, b, z - 0.012) for a, b in p], [(4, 3, 2, 1, 0)], CREME, tom=t * 0.8)
    return m


def portico():
    """Telhadinho de duas aguas sobre a escada: diz, de longe, por onde se entra."""
    m = Malha("varanda_portico", semente=27)
    meia, zf, zt = 1.62, 7.0, 3.3
    yb, yc = 2.33, 3.36
    inc = (yc - yb) / meia
    onda = [0.0, 0.014, 0.0, -0.014]
    n = 8
    for s in (-1, 1):
        # por baixo so existe o que fica acima do zinco da varanda, senao a aba atravessa o forro
        cols = [zt, 4.4, 5.5, 6.48, 6.5, zf]
        lim = [min(meia, (yc - zinco_y(z)) / inc) if z < 6.49 else meia for z in cols]
        vs = [(XG + s * d, yc - inc * d - 0.03, z) for z, l in zip(cols, lim) for d in (0, l)]
        fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(cols) - 1)]
        m.peca(vs, [f[::-1] for f in fs] if s > 0 else fs, "mat_cor_zinco", (s, -inc, 0), 0.7, 80)
        k = 4 * int((zf - zt) / 0.3)
        zs = [(zt + (zf - zt) * i / k, onda[i % 4]) for i in range(k + 1)]
        lim = [min(meia, (yc + o - zinco_y(z) + 0.02) / inc) if z < 6.5 else meia for z, o in zs]
        vs = [(XG + s * d, yc - inc * d + o, z) for (z, o), l in zip(zs, lim) for d in (0, l)]
        fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)]
        m.peca(vs, fs if s > 0 else [f[::-1] for f in fs], "mat_cor_zinco", (s, -inc, 0), 0.92, 80)
        # tabeira
        z0, z1 = zf - 0.02, zf + 0.02
        a = [(0, yc + 0.03), (0, yc - 0.12), (meia + 0.05, yb - 0.155), (meia + 0.05, yb + 0.005)]
        vs = [(XG + s * d, y, z) for z in (z1, z0) for d, y in a]
        fs = [(0, 1, 2, 3), (4, 7, 6, 5), (1, 5, 6, 2), (2, 6, 7, 3)]
        m.peca(vs, fs if s > 0 else [f[::-1] for f in fs], CREME, (s, -inc, 0), 0.95, 30)
        # mao-francesa que segura o balanco
        x = PILARES[3] if s < 0 else PILARES[4]
        m.tubo([(x, 1.62, ZP + 0.05), (x, 2.0, ZP + 0.32), (x, 2.27, zf - 0.12)], 0.042, ESC, 4, tom=0.9)
        m.ext(GLOBAL, "c", ret(x - 0.05, x + 0.05, 2.2, 2.33, 0.008), ZP - 0.05, zf - 0.03, ESC, tampas="-+", tom=0.92)
    # raios de sol no triangulo: tabuas em leque
    z = zf - 0.05
    yv = yb + 0.04
    m.ext(GLOBAL, "a", ret(yv - 0.1, yv, z - 0.04, z + 0.03, 0.008), XG - meia + 0.06, XG + meia - 0.06, CREME, tampas="-+", tom=0.95)
    for g in (30, 60, 90, 120, 150):
        a = math.radians(g)
        r1 = (yc - 0.1 - yv) / (math.sin(a) + inc * abs(math.cos(a)))
        d, p = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        vs = [(XG + d[0] * r + p[0] * e, yv + d[1] * r + p[1] * e, z) for r, e in ((0.12, -0.02), (r1, -0.045), (r1, 0.045), (0.12, 0.02))]
        m.peca(vs, [(0, 1, 2, 3), (3, 2, 1, 0)], CREME, (*d, 0), m.tom(0.08))
    m.torno((XG, yv, z + 0.02), [(0, 0.0), (0.16, -0.0), (0.16, -0.04)], CREME, 12, (0, 0, 1), tom=0.95)
    return m


def guarda_corpo():
    m = Malha("varanda_guarda_corpo", semente=29)
    vaos = [(a + 0.07, b - 0.07) for a, b in zip(PILARES, PILARES[1:]) if a != PILARES[3]]
    def lance(q, a0, a1, c):
        t = m.tom(0.08)
        m.ext(q, "a", [(0.9, c - 0.045), (0.945, c - 0.05), (0.96, c), (0.945, c + 0.05), (0.9, c + 0.045)][::-1],
              a0, a1, ESC, segs=1, tom=t, liso=30)
        m.ext(q, "a", ret(0.09, 0.14, c - 0.025, c + 0.025, 0), a0, a1, ESC, tom=t)
        n = max(1, round((a1 - a0) / 0.21))
        for i in range(n):
            x = a0 + (i + 0.5) * (a1 - a0) / n
            m.ext(q, "b", ret(c - 0.016, c + 0.016, x - 0.016, x + 0.016), 0.14, 0.9, ESC, segs=1, tampas="", tom=m.tom(0.15) * 0.95)
    for a0, a1 in vaos:
        lance(GLOBAL, a0, a1, ZP)
    lance(Quadro((X0 + 0.12, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), Z0 + 0.05, ZP - 0.07, 0)
    lance(Quadro((X1 - 0.12, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), -ZP + 0.07, -Z0 - 0.05, 0)
    return m


def escada():
    m = Malha("varanda_escada", semente=31)
    n, h = 3, 0.45 / 4
    for i in range(n):
        z0, z1, y = Z1 + 0.4 * i, Z1 + 0.4 * (i + 1), -h * (i + 1)
        for j in range(3):   # tres tabuas por degrau
            a, b = z0 + 0.4 * j / 3 + (0.004 if j else -0.02), z0 + 0.4 * (j + 1) / 3 + (0.025 if j == 2 else -0.004)
            m.caixa(GLOBAL, (ESX0 + 0.05, ESX1 - 0.05), (y - 0.035, y), (a, b), "mat_piso", 0, tampas="", topo=False, tom=m.tom(0.2) * 0.9)
        m.placa(CIMA, ESX0 + 0.05, ESX1 - 0.05, -z1, -z0 + 0.03, y - 0.034, ESC, tom=0.2)   # fundo escuro das frestas
        m.placa(SUL, ESX0 + 0.05, ESX1 - 0.05, y - h - (0.1 if i == 2 else 0), y - 0.03, z1 - 0.01, ESC, tom=0.5)
    # longarinas
    for x in (ESX0, ESX1 - 0.05):
        p = [(Z1, 0.02), (Z1, -0.6), (ESZ + 0.03, -0.6), (ESZ + 0.03, CHAO + 0.13)]
        vs = [(xx, y, z) for xx in (x, x + 0.05) for z, y in p]
        m.peca(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 4, 7, 3), (3, 7, 6, 2)], ESC, (0, -0.35, 1), 0.85)
    # corrimao
    for x in (ESX0 - 0.04, ESX1 + 0.04):   # encostado na face de dentro dos pilares
        zc = ESZ - 0.05
        m.ext(GLOBAL, "b", ret(zc - 0.045, zc + 0.045, x - 0.045, x + 0.045, 0.01), CHAO - 0.1, 0.52, ESC, tampas="+", tom=0.92)
        m.torno((x, 0.52, zc), [(0, 0.09), (0.045, 0.045), (0.02, 0)], ESC, 8, tom=0.95)
        ya, yb = 0.93, 0.46
        for dy, hh, ww in ((0, 0.045, 0.045), (-0.55, 0.035, 0.03)):
            vs = [(x + sx * ww, y + dy + sy, z) for z, y in ((ZP - 0.03, ya + 0.04), (zc - 0.045, yb)) for sx, sy in ((-1, 0), (1, 0), (1, hh), (-1, hh))]
            m.peca(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ESC, (0, -0.4, 1), 0.92)
        for i in range(1, 7):
            z = ZP + 0.07 + (zc - 0.045 - ZP - 0.07) * i / 7
            y = ya + (yb - ya) * i / 7
            m.ext(GLOBAL, "b", ret(z - 0.015, z + 0.015, x - 0.015, x + 0.015), y - 0.52, y, ESC, tampas="", tom=m.tom(0.12))
    return m


def capacho():
    m = Malha("capacho", semente=33)
    x0, x1, z0, z1 = XG - 0.42, XG + 0.42, 3.36, 3.86
    m.ext(CIMA, "c", ret(x0, x1, -z1, -z0, 0.02), 0, 0.016, "mat_cor_capacho", tampas="+", tom=0.75)
    q = Quadro((0, 0.0165, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    m.moldura(q, x0 + 0.03, x1 - 0.03, -z1 + 0.03, -z0 - 0.03, [(0, 0.001), (0.014, 0.001)], "mat_preto")
    c = bpy.data.curves.new("txt", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.resolution_u = "Bem-vindos", 0.155, "CENTER", "CENTER", 1
    o = bpy.data.objects.new("txt", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    vs = [(XG + v.co.x, 0.018, (z0 + z1) / 2 - v.co.y) for v in me.vertices]   # lido por quem chega
    m.peca(vs, [tuple(p.vertices) for p in me.polygons], "mat_preto")
    bpy.data.objects.remove(o)
    return m


def luminaria(nome, pos):
    m = Malha(nome, pos)
    x, y, z = pos
    m.torno((x, y + 0.02, z), [(0, 0.022), (0.05, 0.018), (0.058, 0)], "mat_metal_escuro", 8, (0, 0, 1))
    m.tubo([(x, y + 0.03, z + 0.01), (x, y + 0.10, z + 0.07), (x, y + 0.11, z + 0.15), (x, y + 0.06, z + 0.19)], 0.009, "mat_metal_escuro", 5)
    c = (x, y, z + 0.19)
    m.torno(c, [(0.012, 0.085), (0.03, 0.06), (0.125, 0.0), (0.12, -0.004), (0.028, 0.045), (0, 0.045)], "mat_metal_escuro", 10, liso=40)
    m.torno(c, [(0.02, 0.045), (0.042, 0.0), (0.048, -0.03), (0.03, -0.07), (0, -0.082)], "mat_lampada", 8)
    return m


def malhas():
    return [assoalho(), estrutura(), zinco(), portico(), guarda_corpo(), escada()]


def colisoes():
    colisao("col_varanda_piso", (X0, X1), (CHAO - 0.15, 0), (Z0, Z1))
    colisao_malha("col_varanda_rampa", [(x, y, z) for x in (ESX0, ESX1) for y, z in
                  ((0, Z1 - 0.02), (CHAO - 0.15, Z1 - 0.02), (CHAO - 0.15, ESZ + 0.4), (CHAO, ESZ))],
                  [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6), (1, 0, 4, 5)], convexa=True)
    colisao("col_guarda_o", (X0, PILARES[3] + 0.08), (0, 1.0), (ZP - 0.08, Z1))
    colisao("col_guarda_l", (PILARES[4] - 0.08, X1), (0, 1.0), (ZP - 0.08, Z1))
    colisao("col_guarda_ponta_o", (X0, X0 + 0.17), (0, 1.0), (Z0, Z1))
    colisao("col_guarda_ponta_l", (X1 - 0.17, X1), (0, 1.0), (Z0, Z1))
    for i, x in enumerate(PILARES):
        colisao(f"col_pilar_{i}", (x - 0.08, x + 0.08), (0, 2.3), (ZP - 0.08, ZP + 0.08))
    for i, x in enumerate((ESX0 - 0.08, ESX1 - 0.01)):
        colisao(f"col_corrimao_{i}", (x, x + 0.09), (CHAO, 0.95), (Z1 - 0.05, ESZ))


if __name__ == "__main__":
    limpar()
    from ext_casa import fachada
    ms = malhas()
    cap = capacho()
    oclusao(ms, alcance=2.6, forca=0.36, raios=24, outras=[fachada()], chao=CHAO)
    oclusao(ms, alcance=0.35, forca=0.34, raios=16, chao=CHAO)
    lz = [luminaria(f"luminaria_varanda_{i + 1}", p) for i, p in enumerate(LUZES)]
    for m in ms + [cap] + lz:
        m.objeto()
    colisoes()
    exportar("varanda.glb")
    resumo("varanda.glb", ms + [cap] + lz)
