"""recepcao_casca.glb: piso, paredes, lambri, forro com vigas, batentes, janela e colisoes."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403

ESC, CLA = "mat_madeira_escura", "mat_madeira_clara"
X, Z, H, ESP = 4.0, 3.0, 2.9, 0.15

# Olhando de dentro para cada parede: A = esquerda->direita, B = altura, C = para dentro da sala.
N = Quadro((-X, 0, -Z), (1, 0, 0), (0, 1, 0), (0, 0, 1))
S = Quadro((X, 0, Z), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
O = Quadro((-X, 0, Z), (0, 0, -1), (0, 1, 0), (1, 0, 0))
L = Quadro((X, 0, -Z), (0, 0, 1), (0, 1, 0), (-1, 0, 0))

# vaos em coordenada local (a0, a1, b0, b1)
VAO_VARANDA = (X + 2.2 - 0.5, X + 2.2 + 0.5, 0, 2.15)
VAO_JANELA = (X - 1.4 - 1.1, X - 1.4 + 1.1, 0.9, 2.1)
VAO_SALA = (Z - 0.4 - 0.7, Z - 0.4 + 0.7, 0, 2.2)
VAO_ESCR = (X - 3.1 - 0.45, X - 3.1 + 0.45, 0, 2.1)
VAO_SALAO = (Z + 2.0 - 0.45, Z + 2.0 + 0.45, 0, 2.1)
PAREDES = {"n": (N, 2 * X, [VAO_ESCR]), "s": (S, 2 * X, [VAO_VARANDA, VAO_JANELA]),
           "o": (O, 2 * Z, [VAO_SALA]), "l": (L, 2 * Z, [VAO_SALAO])}
ALISAR = 0.082  # a guarnicao tem 0,086: o lambri entra 4 mm por baixo dela
VIGAS = (-3.0, -1.0, 1.0, 3.0)


def livres(larg, vaos, folga):
    """Trechos de parede que sobram entre os vaos."""
    x, r = 0.0, []
    for v in sorted(vaos):
        r.append((x, v[0] - folga))
        x = v[1] + folga
    return r + [(x, larg)]


def piso():
    m = Malha("piso", semente=3)
    cols = 50
    w = 2 * X / cols
    for i in range(cols):
        x0 = -X + i * w
        juntas = [-Z]
        p = -Z + 0.5 + m.rnd.random() * 1.6
        while p < Z - 0.4:
            juntas.append(p)
            p += 1.5 + m.rnd.random() * 1.2
        juntas.append(Z)
        for z0, z1 in zip(juntas, juntas[1:]):
            m.placa(Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), x0, x0 + w, -z1, -z0, 0, "mat_piso",
                    passo=1.05, tom=m.tom(0.2), cortes_b=(-Z + 0.35, Z - 0.35))
    # fundo logo abaixo: evita pontinhos pretos nas emendas entre tabuas (vertices que nao coincidem)
    m.placa(Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -X, X, -Z, Z, -0.004, "mat_piso", passo=2, tom=0.8)
    return m


def parede():
    m = Malha("parede")
    for q, larg, vaos in PAREDES.values():
        m.placa(q, 0, larg, 0.93, H, 0, "mat_parede", passo=0.62, furos=vaos, cortes_b=(1.25, 2.6),
                cortes_a=[0.25, larg - 0.25] + [x for v in vaos for x in (v[0] - 0.3, v[1] + 0.3)])
    return m


def lambri():
    m = Malha("lambri", semente=11)
    for q, larg, vaos in PAREDES.values():
        portas = [v for v in vaos if v[2] == 0]
        jan = [v for v in vaos if v[2] > 0]
        for a0, a1 in livres(larg, portas, ALISAR):
            # rodape alto, com quina arredondada
            m.ext(q, "a", [(0.15, 0), (0.15, 0.016), (0.135, 0.028), (0, 0.028)], a0, a1, ESC,
                  segs=max(1, round(a1 - a0)), fechado=False, tom=m.tom(0.05), desl=m.rnd.random())
            # partes com e sem janela em cima
            cortes = [(a0, a1, 0.94, False)]
            for v in jan:
                if a0 < v[0] < a1:
                    cortes = [(a0, v[0] - ALISAR, 0.94, False), (v[0] - ALISAR, v[1] + ALISAR, 0.865, True), (v[1] + ALISAR, a1, 0.94, False)]
            for c0, c1, topo, sob_janela in cortes:
                k = max(1, round((c1 - c0) / 0.118))
                w = (c1 - c0) / k
                for i in range(k):
                    a, b = c0 + i * w, c0 + (i + 1) * w
                    f = 0.017 + m.rnd.random() * 0.0025
                    m.ext(q, "b", [(0.008, a), (f, a + 0.009), (f, b - 0.009), (0.008, b)], 0.14, topo - 0.06, CLA,
                          segs=2, fechado=False, tom=m.tom(0.18), desl=m.rnd.random() * 2)
                # travessa e chapeu
                n = max(1, round(c1 - c0))
                m.ext(q, "a", [(topo, 0.024), (topo - 0.062, 0.024), (topo - 0.07, 0.016)], c0, c1, ESC, segs=n,
                      fechado=False, tom=m.tom(0.06), desl=m.rnd.random())
                if not sob_janela:
                    m.ext(q, "a", [(1.0, 0), (1.0, 0.042), (0.99, 0.052), (0.968, 0.052), (0.94, 0.03), (0.94, 0)],
                          c0, c1, ESC, segs=n, fechado=True, tampas="-+", tom=m.tom(0.05), desl=m.rnd.random())
    return m


def forro():
    m = Malha("forro", semente=5)
    q = Quadro((0, H, 0), (0, 0, -1), (1, 0, 0), (0, -1, 0))  # olhando para baixo; veio em X
    k = 30
    w = 2 * Z / k
    for i in range(k):
        a, b = -Z + i * w, -Z + (i + 1) * w
        m.ext(q, "b", [(-0.007, a), (0, a + 0.008), (0, b - 0.008), (-0.007, b)], -X, X, "mat_teto", segs=8,
              fechado=False, tom=m.tom(0.10), desl=m.rnd.random() * 2)
    return m


def vigas():
    m = Malha("vigas", semente=9)
    lv, av = 0.08, 0.18
    for x in VIGAS:
        c = 0.022
        m.ext(GLOBAL, "c", [(x - lv, H), (x - lv, H - av + c), (x - lv + c, H - av), (x + lv - c, H - av),
                            (x + lv, H - av + c), (x + lv, H)], -Z, Z, ESC, segs=6, fechado=False,
              tom=m.tom(0.12), desl=m.rnd.random())
        # maos-francesas curvas nas duas pontas
        for q, a in ((N, x + X), (S, X - x)):
            topo, desce, sai, e = H - av, 0.40, 0.44, 0.052
            arco = []
            for i in range(6):
                t = math.pi / 2 * i / 5
                arco.append((topo - desce + (desce - 0.055) * (1 - math.cos(t)), 0.055 + (sai - 0.055) * math.sin(t)))
            m.ext(q, "a", [(topo, 0), (topo - desce, 0)] + arco + [(topo, sai)], a - e, a + e, ESC, tampas="-+",
                  tom=m.tom(0.1), liso=40)
    # roda-teto
    for q, larg, _ in PAREDES.values():
        m.ext(q, "a", [(H, 0.055), (H - 0.03, 0.055), (H - 0.085, 0.02), (H - 0.085, 0)], 0, larg, ESC,
              segs=round(larg), fechado=False, tom=m.tom(0.08), liso=30)
    # esteios nos quatro cantos
    e = 0.085
    for sx in (-1, 1):
        for sz in (-1, 1):
            xs, zs = sorted((sx * X, sx * (X - e))), sorted((sz * Z, sz * (Z - e)))
            ch = [0.016 if (cx * sx < X - 0.01 and cz * sz < Z - 0.01) else 0
                  for cz, cx in ((zs[0], xs[0]), (zs[1], xs[0]), (zs[1], xs[1]), (zs[0], xs[1]))]
            m.ext(GLOBAL, "b", ret(*zs, *xs, ch), 0, H - 0.02, ESC, segs=3, tom=m.tom(0.1))
    return m


def batentes():
    m = Malha("batentes", semente=13)
    for q, larg, vaos in PAREDES.values():
        for a0, a1, b0, b1 in vaos:
            t = m.tom(0.1)
            porta = b0 == 0
            # forra do vao (a medida livre da tabela e exatamente entre estas faces)
            m.moldura(q, a0, a1, b0, b1, [(0, 0.004), (0, -ESP)], ESC, lados="esd" if porta else "besd", tom=t)
            fr = 0.032  # espessura da guarnicao
            for lado in (0, 1):
                i0, i1 = (a0 - 0.086, a0) if lado == 0 else (a1, a1 + 0.086)
                m.ext(q, "b", ret(0, fr, i0, i1, (0, 0.009, 0.009, 0)), 0.17 if porta else b0, b1, ESC, segs=2,
                      tom=m.tom(0.08), desl=m.rnd.random())
                if porta:  # soco no pe
                    # (entra 2 cm na parede: o chanfro de tras nao pode abrir fresta junto da forra)
                    m.caixa(q, (i0 - 0.007, i1 - 0.001) if lado == 0 else (i0 + 0.001, i1 + 0.007), (0, 0.172), (-0.02, fr + 0.008), ESC, 0.006,
                            eixo="b", tom=m.tom(0.08))
            # verga mais larga que as ombreiras, com pingadeira
            m.caixa(q, (a0 - 0.11, a1 + 0.11), (b1 + 0.001, b1 + 0.105), (-0.02, fr + 0.006), ESC, 0.007, segs=2, tom=m.tom(0.08))
            m.caixa(q, (a0 - 0.13, a1 + 0.13), (b1 + 0.105, b1 + 0.13), (0, fr + 0.024), ESC, 0.007, segs=2, tom=m.tom(0.08))
            if porta:
                # encosto da folha (1 cm) e soleira
                m.moldura(q, a0, a1, b0 - 0.02, b1, [(0, -0.0425), (0.010, -0.0425), (0.010, -0.060), (0, -0.060)], ESC, "esd", tom=t)
                m.ext(q, "a", [(0, -ESP), (0.006, -ESP + 0.012), (0.006, -0.012), (0, 0.004)], a0, a1, ESC,
                      fechado=False, tom=m.tom(0.1))
            else:
                m.caixa(q, (a0 - 0.12, a1 + 0.12), (b0 - 0.036, b0), (0, 0.085), ESC, 0.008, segs=3, tom=m.tom(0.05))
                m.placa(Quadro(q.p(0, b0 + 0.0005, 0), q.a, -q.c, q.b), a0, a1, -0.03, ESP, 0, ESC, passo=1, veio=q.a, tom=t)
    return m


def janela():
    """Quatro folhas com tres vidros cada, em moldura fixa; cremona de latao no encontro do meio."""
    m = Malha("janela", semente=17)
    v = Malha("janela_vidro")
    q = S
    a0, a1, b0, b1 = VAO_JANELA
    f, t = -0.050, -0.098  # frente e tras do quadro fixo
    qd = [(0, f), (0.028, f), (0.034, f - 0.006), (0.034, t), (0, t)]
    m.moldura(q, a0, a1, b0, b1, qd, ESC, tom=0.95)
    a0, a1, b0, b1 = a0 + 0.034, a1 - 0.034, b0 + 0.034, b1 - 0.034
    w = (a1 - a0) / 4
    ff, ft, l = -0.056, -0.092, 0.042
    for i in range(4):
        x0, x1 = a0 + i * w + 0.0015, a0 + (i + 1) * w - 0.0015
        tom = m.tom(0.12)
        m.moldura(q, x0, x1, b0, b1, [(0, ff - 0.004), (0.004, ff), (l - 0.007, ff), (l, ff - 0.007), (l, ft + 0.005), (l - 0.005, ft), (0, ft)],
                  ESC, tom=tom)
        for k in (1, 2):
            y = b0 + l + (b1 - b0 - 2 * l) * k / 3
            m.ext(q, "a", ret(y - 0.010, y + 0.010, ft + 0.006, ff - 0.006, 0.006), x0 + l, x1 - l, ESC, tom=tom)
        g = (x0 + l, x1 - l, b0 + l, b1 - l)
        v.placa(q, *g, -0.072, "mat_vidro")
        qt = Quadro(q.p(0, 0, 0), -q.a, q.b, -q.c)
        v.placa(qt, -g[1], -g[0], g[2], g[3], 0.076, "mat_vidro")
    # cremona: vareta, guias e punho
    xm = (a0 + a1) / 2
    m.ext(q, "b", ret(ff, ff + 0.008, xm - 0.006, xm + 0.006, 0.002), b0 + 0.03, b1 - 0.03, "mat_latao")
    for y in (b0 + 0.12, b1 - 0.12):
        m.caixa(q, (xm - 0.014, xm + 0.014), (y - 0.012, y + 0.012), (ff, ff + 0.012), "mat_latao", 0.003)
    y = 1.42
    m.caixa(q, (xm - 0.017, xm + 0.017), (y - 0.05, y + 0.05), (ff, ff + 0.014), "mat_latao", 0.004, eixo="b")
    m.torno(q.p(xm, y, ff + 0.014), [(0, 0.032), (0.009, 0.030), (0.009, 0)], "mat_latao", 8, q.c)
    m.caixa(q, (xm - 0.008, xm + 0.008), (y - 0.085, y + 0.012), (ff + 0.036, ff + 0.048), "mat_latao", 0.004, eixo="b")
    # dobradicas das folhas de fora e do meio
    for x in (a0, a0 + 2 * w - w, a1 - w, a1):
        for yy in (b0 + 0.16, b1 - 0.16):
            m.torno(q.p(x, yy, ff + 0.002), [(0, 0.032), (0.006, 0.030), (0.006, -0.030), (0, -0.032)], "mat_metal_escuro", 6)
    return m, v


def fora():
    """Faces de fora e topo: tampam a luz da lua/farois nas sombras e servem de fachada na varanda."""
    m = Malha("paredes_fora")
    for q, larg, vaos in PAREDES.values():
        qf = Quadro(q.p(0, 0, 0), -q.a, q.b, -q.c)
        m.placa(qf, -larg - ESP, ESP, -0.05, H + 0.1, ESP, "mat_parede", passo=2.2,
                furos=[(-v[1], -v[0], v[2] if v[2] else -0.06, v[3]) for v in vaos])
    m.placa(Quadro((0, H + 0.1, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -X - ESP, X + ESP, -Z - ESP, Z + ESP, 0, "mat_teto", passo=3)
    return m


def colisoes():
    colisao("col_piso", (-X - ESP, X + ESP), (-0.2, 0), (-Z - ESP, Z + ESP))
    for nome, (q, larg, vaos) in PAREDES.items():
        portas = [v for v in vaos if v[2] == 0]  # a janela fica fechada na colisao
        def caixa(n, a0, a1, b0, b1):
            p, r = q.p(a0, b0, -ESP), q.p(a1, b1, 0)
            colisao(n, *(tuple(sorted((p[i], r[i]))) for i in range(3)))
        for i, (a0, a1) in enumerate(livres(larg, portas, 0)):
            caixa(f"col_parede_{nome}{i + 1}", a0 - (ESP if a0 == 0 else 0), a1 + (ESP if a1 == larg else 0), 0, H)
        for i, v in enumerate(portas):
            caixa(f"col_verga_{nome}{i + 1}", v[0], v[1], v[3], H)


if __name__ == "__main__":
    limpar()
    jan, vid = janela()
    partes = [piso(), parede(), lambri(), forro(), vigas(), batentes(), jan]
    oclusao(partes + [fora()], alcance=0.55, forca=0.5)
    for p in partes + [vid, fora()]:
        p.objeto()
        print(f"{p.nome:14s}", p.triangulos())
    colisoes()
    exportar("recepcao_casca.glb")
