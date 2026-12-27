"""balcao.glb: balcao da recepcao (3,6 x 1,08 x 0,65). Frente em +Z, prateleiras e gaveta em -Z."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403
from arq_portas import almofada  # noqa: E402

ESC, CLA, LAT = "mat_madeira_escura", "mat_madeira_clara", "mat_latao"
LX, F, T = 1.75, 0.275, 0.275  # meia largura do corpo, face da frente, face de tras
TOPO, TAMPO = 1.08, 0.048
CORPO = TOPO - TAMPO


def frente(m, q, larg, n, mont):
    """Quadro de montantes e travessas com n almofadas."""
    b0, b1, y0, y1 = 0.12, CORPO, 0.225, 0.90
    w = (larg - (n + 1) * mont) / n
    pain = [(mont + i * (w + mont), mont + i * (w + mont) + w, y0, y1) for i in range(n)]
    m.placa(q, 0, larg, b0, y0, 0, ESC, passo=0.8, veio=q.a, tom=m.tom(0.08))
    m.placa(q, 0, larg, y1, b1, 0, ESC, passo=0.8, veio=q.a, tom=m.tom(0.08))
    for i in range(n + 1):
        m.placa(q, i * (w + mont), i * (w + mont) + mont, y0, y1, 0, ESC, passo=0.5, tom=m.tom(0.12))
    for p in pain:
        almofada(m, q, *p, m.tom(0.14), CLA)
    # rodape saliente e friso sob o tampo
    m.ext(q, "a", [(0.145, 0), (0.135, 0.014), (0.115, 0.018), (0, 0.018)], -0.018, larg + 0.018, ESC, segs=max(1, round(larg)),
          fechado=False, tom=m.tom(0.08), liso=60)
    m.ext(q, "a", [(CORPO, 0.034), (CORPO - 0.014, 0.032), (CORPO - 0.030, 0.014), (CORPO - 0.046, 0.012), (CORPO - 0.052, 0)],
          -0.03, larg + 0.03, ESC, segs=max(1, round(larg)), fechado=False, tom=m.tom(0.06), liso=60)


def corpo():
    m = Malha("balcao", semente=31)
    frente(m, Quadro((-LX, 0, F)), 2 * LX, 5, 0.085)
    frente(m, Quadro((LX, 0, F), (0, 0, -1), (0, 1, 0), (1, 0, 0)), F + T, 1, 0.085)
    frente(m, Quadro((-LX, 0, -T), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), F + T, 1, 0.085)
    # cantoneiras da frente
    for s in (-1, 1):
        x = sorted((s * (LX + 0.012), s * (LX - 0.052)))
        m.ext(GLOBAL, "b", ret(F - 0.052, F + 0.012, *x, 0.010), 0.14, CORPO - 0.045, ESC, segs=2, tom=m.tom(0.06))
    # tampo de madeira encerada, borda boleada
    c = 0.325
    perfil = [(CORPO, -c + 0.008), (CORPO, c - 0.012), (CORPO + 0.008, c - 0.003), (CORPO + 0.022, c), (TOPO - 0.012, c - 0.002), (TOPO - 0.003, c - 0.008),
              (TOPO, c - 0.018), (TOPO, -c + 0.012), (TOPO - 0.010, -c), (CORPO + 0.010, -c)]
    m.ext(GLOBAL, "a", perfil, -1.8, 1.8, CLA, segs=6, tampas="-+", tom=0.97, liso=46)

    # ---- lado de tras: caixa aberta com tres vaos
    e = 0.028
    xs = (-LX + 0.02, -0.40, 0.40, LX - 0.02)
    zf = F - 0.025  # costas (face interna do painel da frente)
    qt = Quadro((0, 0, zf), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    m.placa(qt, -LX + 0.02, LX - 0.02, 0.10, CORPO, 0, CLA, passo=0.9, tom=0.9)
    for i, x in enumerate(xs):
        a = (x - e / 2, x + e / 2) if 0 < i < 3 else ((x - 0.02, x + e) if i == 0 else (x - e, x + 0.02))
        m.caixa(GLOBAL, a, (0.0, CORPO), (-T, zf), ESC, 0.003, eixo="b", segs=2, tom=m.tom(0.08), topo=False, tampas="")
    zq = Quadro((0, 0, 0))
    def prateleira(x0, x1, y, rec=0.0, seg=1):
        m.ext(zq, "a", ret(y - 0.024, y, -T + rec, zf, (0.003, 0, 0, 0.003)), x0, x1, CLA, segs=seg, tom=m.tom(0.1))
    for x0, x1 in ((xs[0] + e, xs[1] - e / 2), (xs[2] + e / 2, xs[3] - e)):
        prateleira(x0, x1, 0.12, 0, 2)
        prateleira(x0, x1, 0.43, 0.03, 2)
        prateleira(x0, x1, 0.74, 0.03, 2)
    x0, x1 = xs[1] + e / 2, xs[2] - e / 2
    prateleira(x0, x1, 0.12)
    prateleira(x0, x1, 0.45, 0.03)
    prateleira(x0, x1, 0.765)
    # travessa sob o tampo e rodape recuado
    m.ext(zq, "a", ret(CORPO - 0.03, CORPO, -T + 0.002, -T + 0.03, (0.003, 0, 0, 0)), xs[0], xs[3], ESC, segs=3, tom=0.95)
    m.placa(Quadro((0, 0, -T + 0.04), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), -xs[3], -xs[0], 0, 0.10, 0, ESC, passo=1.2, veio=(1, 0, 0), tom=0.8)
    # trilhos da gaveta
    for s in (-1, 1):
        a = sorted((s * 0.386, s * 0.374))
        m.ext(GLOBAL, "c", ret(*a, 0.765, 0.782), -T + 0.03, zf - 0.02, "mat_metal_escuro", tampas="-")
    return m


GAV = (0, 0.768, -T)  # origem: no trilho, centro da frente


def gaveta():
    """Gaveta funda de objetos perdidos. Abre andando em -Z (curso util 0,36 m)."""
    m = Malha("gaveta", GAV, semente=37)
    w, y0, y1 = 0.380, 0.770, 0.998
    prof = 0.44
    q = Quadro((0, 0, -T), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    # frente
    m.caixa(q, (-w, w), (y0, y1), (-0.020, 0.004), ESC, 0.004, segs=2, tom=1.0)
    m.moldura(q, -w + 0.022, w - 0.022, y0 + 0.022, y1 - 0.022, [(0, 0.004), (0.004, 0.010), (0.012, 0.010), (0.018, 0.0045)], ESC, tom=0.9, liso=20)
    # caixa: laterais, fundo e costas (vazia, para receber os objetos)
    zi, zf = -T + 0.02, -T + prof
    for s in (-1, 1):
        a = sorted((s * 0.372, s * 0.358))
        m.ext(GLOBAL, "c", ret(*a, y0 + 0.004, y1 - 0.035), zi, zf, CLA, tampas="+", tom=0.9)
    m.ext(GLOBAL, "a", ret(y0 + 0.004, y1 - 0.035, zf - 0.014, zf), -0.358, 0.358, CLA, tom=0.86)
    m.ext(GLOBAL, "a", ret(y0 + 0.008, y0 + 0.018, zi, zf - 0.014), -0.358, 0.358, CLA, segs=2, tom=0.85)
    # puxadores em concha e porta-etiqueta de latao com papel em branco
    for x in (-0.20, 0.20):
        y = 0.872
        m.caixa(q, (x - 0.052, x + 0.052), (y - 0.004, y + 0.034), (0.003, 0.0075), LAT, 0.002)
        arco = [(y + 0.026, 0.0075), (y + 0.022, 0.020), (y + 0.010, 0.028), (y - 0.008, 0.029), (y - 0.008, 0.026), (y + 0.008, 0.025), (y + 0.018, 0.0075)]
        m.ext(q, "a", arco, x - 0.042, x + 0.042, LAT, tampas="", liso=60)
        for s in (-1, 1):  # faces laterais da concha
            k = x + s * 0.042
            pts = [q.p(k, *p) for p in [(y - 0.008, 0.004), (y - 0.008, 0.029), (y + 0.010, 0.028), (y + 0.022, 0.020), (y + 0.026, 0.004)]]
            m.peca(pts, [tuple(range(5)) if s > 0 else tuple(range(5))[::-1]], LAT)
            m.peca(pts, [tuple(range(5)) if s < 0 else tuple(range(5))[::-1]], LAT)
    m.moldura(q, -0.062, 0.062, 0.862, 0.906, [(0, 0.004), (0.001, 0.008), (0.006, 0.008), (0.007, 0.0055)], LAT, liso=20)
    m.placa(q, -0.056, 0.056, 0.868, 0.900, 0.0056, "mat_papel", veio=(1, 0, 0))
    return m


if __name__ == "__main__":
    limpar()
    c, g = corpo(), gaveta()
    oclusao([c, g], chao=True, alcance=0.35, forca=0.5)
    for m in (c, g):
        m.objeto()
        print("balcao.glb", m.nome, m.triangulos())
    colisao("col_balcao", (-1.8, 1.8), (0, TOPO), (-0.325, 0.325))
    exportar("balcao.glb")
