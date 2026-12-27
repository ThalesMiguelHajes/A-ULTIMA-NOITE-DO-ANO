"""mata_fundo.glb: a mata em volta do patio e da estrada, em camadas de cartoes que a neblina separa.

mata_patio e mata_estrada, um material cada. O exterior.gd repete a mata_estrada a cada 80 m na abertura,
por isso ela nao fecha a estrada no fim: quem fecha e a neblina.
uso: python obj_mata.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_folhagem import *  # noqa: E402,F403
from ext_relevo import altura, estrada_x  # noqa: E402


def no_chao(x, z, y=0.0):
    return Vector((x, altura(x, z) + y, z))


def pinheiro(m, x, z, alt, olha, tom):
    n = m.rnd.choice(("pinheiro_a", "pinheiro_a", "pinheiro_b"))
    w = alt * RECORTES[n][2] / RECORTES[n][3] * 1.12
    cartao(m, n, no_chao(x, z, -.6), w, alt, olha, 0, 1, 0, tom, .8, (.95, 1, .95), m.rnd.random() < .5)


def patio():
    m = Folhas("mata_patio", semente=91)
    r = m.rnd
    def linhas(e):
        return [(-6 - e * .3, 37 + e), (-17 - e, 36 + e), (-19 - e, 20), (-19 - e, 3), (-20 - e, -12)], \
               [(20 + e, -12), (20 + e, 3), (20 + e, 20), (18 + e, 36 + e), (6 + e * .3, 37 + e)]
    def ao_longo(e, passo, solto=.3):
        for li in linhas(e):
            for a, b in zip(li, li[1:]):
                n = max(1, round(math.dist(a, b) / passo))
                for i in range(n):
                    t = (i + .5 + r.uniform(-solto, solto)) / n
                    x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    yield x, z, (-x * .9, 18 - z)
    for x, z, o in ao_longo(0, 3.7):
        arbusto(m, no_chao(x, z, -.25), r.uniform(4.2, 5.6), r.uniform(1.9, 3.0), o, r.uniform(.8, 1.0), 2)
    for x, z, o in ao_longo(-2.4, 2.6, .45):          # o que cresce junto da cerca
        if z < 4:
            continue
        k, p = r.random(), no_chao(x, z, -.05)
        if k < .30:
            samambaia(m, p, r.uniform(.6, .9), 6, r.uniform(.8, 1))
        elif k < .46:
            xaxim(m, p, r.uniform(.7, 1.5), r.uniform(1.0, 1.3), 8)
        elif k < .62:
            hortensia(m, p, r.uniform(.8, 1.1), o)
        else:
            tufo(m, "capim", p, r.uniform(.8, 1.1), r.uniform(.7, 1.1), 2, 1, SECO if k > .85 else (1, 1, 1))
    for x, z, o in ao_longo(5.5, 5.0):
        cartao(m, r.choice(("massa_a", "massa_b")), no_chao(x, z, -.5), r.uniform(7, 9), r.uniform(4.2, 6), o, 1.0, 2, .05, r.uniform(.68, .85), .6, (.9, 1, .95), r.random() < .5)
        pinheiro(m, x + r.uniform(-1, 1), z + r.uniform(-1, 1), r.uniform(10, 16), o, r.uniform(.75, .95))
    for x, z, o in ao_longo(13, 5.5, .45):
        cartao(m, r.choice(("massa_a", "massa_b")), no_chao(x, z, -.5), 11, r.uniform(6, 8.5), o, 0, 1, 0, .72, .8, (.85, 1, 1), r.random() < .5)
        pinheiro(m, x, z, r.uniform(15, 22), o, .85)
    for i in range(18):                                # copas por cima do telhado
        pinheiro(m, -34 + i * 4.1 + r.uniform(-1, 1), -20 - r.uniform(0, 7), r.uniform(15, 22), (0, 1), r.uniform(.8, .95))
    return m


def estrada():
    m = Folhas("mata_estrada", semente=17)
    r = m.rnd
    fim = 119.5                                        # emenda com a copia seguinte, 80 m adiante
    def fila(d, passo, solto, folga):
        for s in (-1, 1):
            n = round((fim - 40) / passo)
            for i in range(n):
                z = 40 + (fim - 40) * (i + .5 + r.uniform(-folga, folga)) / n
                x = estrada_x(z) + s * (d + r.uniform(-solto, solto))
                yield s, x, z, Vector((x, altura(x, z), z)), (-s, .55 * suave(60, 75, z))    # perto do portao se olha dos dois lados
    for s, x, z, p, o in fila(8.9, 3.7, .9, .3):
        arbusto(m, p - CIMA * .25, r.uniform(4.4, 5.8), r.uniform(1.8, 3.0), o, r.uniform(.8, 1.0), 2)
    for s, x, z, p, o in fila(14.8, 5.2, 1, .3):
        cartao(m, r.choice(("massa_a", "massa_b")), p - CIMA * .5, r.uniform(7.5, 9.5), r.uniform(4.2, 6.4), o, 1.2, 2, .05, r.uniform(.7, .85), .6, (.9, 1, .95), r.random() < .5)
        pinheiro(m, x + s * r.uniform(1, 3), z + r.uniform(-1.5, 1.5), r.uniform(12, 18), (-s, 1.0 * suave(66, 80, z)), r.uniform(.75, .95))
    for s, x, z, p, o in fila(5.6, 1.9, 1.7, .4):      # beira: samambaia, capim, xaxim e hortensia
        k = r.random()
        p = p - CIMA * .05
        if k < .34:
            samambaia(m, p, r.uniform(.6, 1.0), 6, r.uniform(.8, 1))
        elif k < .44 and abs(x - estrada_x(z)) > 5:
            xaxim(m, p, r.uniform(.8, 1.7), r.uniform(1.1, 1.4), 8)
        elif k < .56:
            hortensia(m, p, r.uniform(.8, 1.15), o)
        elif k < .72:
            tufo(m, "touceira", p, r.uniform(1.0, 1.4), r.uniform(.7, .95), 2)
        else:
            tufo(m, "capim", p, r.uniform(.7, 1.1), r.uniform(.6, 1.0), 2, 1, SECO if k > .88 else (1, 1, 1))
    for s, x, z, p, o in fila(3.75, 2.3, .15, .3):     # relva rente a vala
        cartao(m, "relva", p - CIMA * .04, r.uniform(1.3, 1.9), r.uniform(.22, .42), (-s, .3), 0, 1, -.2, 1, .6)
    return m


if __name__ == "__main__":
    limpar()
    ms = [patio(), estrada()]
    for m in ms:
        m.objeto()
    salvar("mata_fundo.glb", ms)
