"""porta_varanda.glb, porta_simples.glb e porta_dupla.glb.

Origem de cada folha: eixo da dobradica, no chao, na face da frente (+Z). A folha ocupa Z de -0,04 a 0
e X de 0 ate a largura do vao, com 4 mm de folga. Abre para +Z girando em Y de 0 a -90 graus
(folha_d, com dobradica na direita, de 0 a +90).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403

ESC, LAT, FER = "mat_madeira_escura", "mat_latao", "mat_metal_escuro"
E = 0.04
FOLGA, PISO = 0.004, 0.008


def almofada(m, q, a0, a1, b0, b1, tom, mat=ESC):
    """Almofada: friso para dentro, canal e campo levantado."""
    m.moldura(q, a0, a1, b0, b1, [(0, 0), (0.012, -0.010), (0.030, -0.011), (0.058, -0.003)], mat, tom=tom * 0.94, liso=20)
    m.placa(q, a0 + 0.058, a1 - 0.058, b0 + 0.058, b1 - 0.058, -0.003, mat, passo=0.7, tom=tom)


def macaneta(m, x, y, sentido):
    """Bola de latao com espelho e buraco de chave, dos dois lados da folha."""
    for q, xx in ((Quadro(), x), (Quadro((0, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), -x)):
        m.caixa(q, (xx - 0.021, xx + 0.021), (y - 0.13, y + 0.055), (-0.001, 0.005), LAT, 0.003, eixo="b")
        m.torno(q.p(xx, y, 0.005), [(0, 0.058), (0.015, 0.056), (0.026, 0.045), (0.027, 0.036), (0.018, 0.026), (0.010, 0.020),
                                    (0.010, 0.008), (0.019, 0.004), (0.019, 0)], LAT, 12, q.c)
        m.placa(q, xx - 0.003, xx + 0.003, y - 0.095, y - 0.078, 0.0055, "mat_preto")
        m.torno(q.p(xx, y - 0.076, 0.005), [(0, 0.0006), (0.0055, 0.0005)], "mat_preto", 8, q.c)


def folha(m, x0, larg, alt, paineis, vidros=(), dobradica=0.0, punho=None, lados=1, tom=1.0, montante=0.105):
    """paineis e vidros: (a0, a1, b0, b1) em coordenadas da folha (0..larg, 0..alt)."""
    w, h0, h1 = larg - 2 * FOLGA, PISO, alt - FOLGA
    furos = [*paineis, *vidros]
    for q, esp in ((Quadro((x0, 0, 0)), False), (Quadro((x0 + larg, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), True)):
        r = lambda f: (larg - f[1], larg - f[0], f[2], f[3]) if esp else f
        fs = [r(f) for f in furos]
        a0, a1, c = FOLGA + 0.004, larg - FOLGA - 0.004, 0.004
        # montantes (veio vertical) e travessas (veio horizontal), com tons proprios
        me = min(f[0] for f in fs)
        md = max(f[1] for f in fs)
        m.placa(q, a0, me, h0 + c, h1 - c, 0, ESC, passo=0.75, tom=tom * m.tom(0.08))
        m.placa(q, md, a1, h0 + c, h1 - c, 0, ESC, passo=0.75, tom=tom * m.tom(0.08))
        m.placa(q, me, md, h0 + c, h1 - c, 0, ESC, passo=0.9, veio=q.a, tom=tom * m.tom(0.08), furos=fs)
        # quina da folha
        m.moldura(q, FOLGA, larg - FOLGA, h0, h1, [(0, -E / 2), (0, -c), (c, 0)], ESC, tom=tom * 0.92, liso=20)
        for f in paineis:
            almofada(m, q, *r(f), tom * m.tom(0.08))
        for f in vidros:
            g = r(f)
            m.moldura(q, *g, [(0, 0), (0.012, -0.009), (0.012, -E / 2)], ESC, tom=tom * 0.92, liso=20)
            m.placa(q, g[0] + 0.01, g[1] - 0.01, g[2] + 0.01, g[3] - 0.01, -E / 2 + 0.002, "mat_vidro")
    for f in vidros:
        q = Quadro((x0, 0, 0))
        nc, nl = max(1, round((f[1] - f[0]) / 0.26)), max(1, round((f[3] - f[2]) / 0.34))
        for i in range(1, nc):
            x = f[0] + (f[1] - f[0]) * i / nc
            m.ext(q, "b", ret(-E + 0.008, -0.008, x - 0.011, x + 0.011, 0.006), f[2] + 0.005, f[3] - 0.005, ESC, tom=tom)
        for i in range(1, nl):
            y = f[2] + (f[3] - f[2]) * i / nl
            m.ext(q, "a", ret(y - 0.011, y + 0.011, -E + 0.009, -0.009, 0.006), f[0] + 0.005, f[1] - 0.005, ESC, tom=tom)
    # tres dobradicas de ferro no eixo
    s = 1 if dobradica <= x0 + 1e-6 else -1
    for y in (0.24, alt * 0.52, alt - 0.22):
        m.torno((dobradica + s * 0.002, y, 0.005), [(0, 0.056), (0.005, 0.053), (0.0075, 0.047), (0.0075, -0.047), (0.005, -0.053), (0, -0.056)], FER, 8)
        x = sorted((dobradica + s * 0.006, dobradica + s * 0.045))
        m.caixa(GLOBAL, x, (y - 0.045, y + 0.045), (-0.001, 0.003), FER, 0.0015, eixo="b")
    if punho:
        macaneta(m, *punho, s)


def grade_paineis(larg, linhas, colunas=2, mont=0.105, meio=0.09):
    w = (larg - 2 * mont - (colunas - 1) * meio) / colunas
    return [(mont + i * (w + meio), mont + i * (w + meio) + w, b0, b1) for b0, b1 in linhas for i in range(colunas)]


def salvar(arq, folhas, cols):
    oclusao(folhas, chao=False, alcance=0.09, forca=0.55)
    objs = {}
    for m in folhas:
        objs[m.nome] = m.objeto()
        print(f"{arq:22s}{m.nome:16s}", m.triangulos())
    for nome, pai, a, b in cols:
        colisao(nome, (a[0] + FOLGA, a[1] - FOLGA), (PISO, b[1] - FOLGA), (-E, 0), objs[pai])
    exportar(arq)


def simples():
    limpar()
    m = Malha("porta_simples", semente=21)
    folha(m, 0, 0.9, 2.1, grade_paineis(0.9, [(0.20, 0.86), (1.04, 1.99)]), punho=(0.838, 1.0))
    salvar("porta_simples.glb", [m], [("col_porta_simples", "porta_simples", (0, 0.9), (0, 2.1))])


def varanda():
    limpar()
    m = Malha("porta_varanda", semente=23)
    folha(m, 0, 1.0, 2.15, grade_paineis(1.0, [(0.21, 0.80)], mont=0.115), [(0.115, 0.885, 0.97, 2.03)], punho=(0.935, 1.0))
    # pingadeira do lado de fora, para a chuva da serra
    m.ext(Quadro((1, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), "a", [(0.05, 0), (0.05, 0.028), (0.062, 0.03), (0.095, 0.0)],
          0.03, 0.97, ESC, tampas="-+")
    salvar("porta_varanda.glb", [m], [("col_porta_varanda", "porta_varanda", (0, 1.0), (0, 2.15))])


def dupla():
    """Origem do arquivo no centro do vao; cada folha tem a propria dobradica em X = -0,7 e +0,7."""
    limpar()
    e, d = Malha("folha_e", (-0.7, 0, 0), 25), Malha("folha_d", (0.7, 0, 0), 27)
    linhas = [(0.21, 0.80), (0.97, 1.62), (1.74, 2.09)]
    folha(e, -0.7, 0.7, 2.2, grade_paineis(0.7, linhas, 1, 0.115), dobradica=-0.7, punho=(-0.058, 1.0))
    folha(d, 0, 0.7, 2.2, grade_paineis(0.7, linhas, 1, 0.115), dobradica=0.7, punho=(0.058, 1.0))
    # bate-fecha que cobre a fresta entre as folhas
    d.ext(GLOBAL, "b", [(0, -0.016), (0.009, -0.011), (0.009, 0.011), (0, 0.018)], 0.012, 2.194, ESC, segs=2, fechado=False, liso=20, tom=0.95)
    salvar("porta_dupla.glb", [e, d], [("col_folha_e", "folha_e", (-0.7, 0), (0, 2.2)), ("col_folha_d", "folha_d", (0, 0.7), (0, 2.2))])


if __name__ == "__main__":
    simples()
    varanda()
    dupla()
