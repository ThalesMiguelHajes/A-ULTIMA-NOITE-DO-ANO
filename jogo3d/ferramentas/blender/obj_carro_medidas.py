"""Medidas e superfícies do carro dos agentes, usadas por dentro e por fora.

SUV genérico de 3 fileiras. Origem no chão, no centro. A FRENTE DO CARRO OLHA PARA -Z.
"""
import math

FRENTE, TRAS = -2.33, 2.35            # ponta dos para-choques
LADO_F, LADO_T = -2.13, 2.25          # onde a lateral termina e a frente/traseira começam
EIXO_F, EIXO_T, R_ARCO, Y_RODA = -1.42, 1.36, .425, .36
CINTURA, TETO = 1.06, 1.67
CAPO_Z = -1.20                        # base do para-brisa
PB_TOPO_Z = -.42
FIM_TETO = 2.06


def largura(z, y=.82):
    """Meia largura da lataria."""
    w = .925
    if y < .82:
        w -= .055 * (.82 - y) / .52
    else:
        w -= .022 * (y - .82) / .24
    if z < -1.5:
        w -= .105 * ((-1.5 - z) / .65) ** 2
    if z > 1.75:
        w -= .055 * ((z - 1.75) / .5) ** 2
    return w


def y_cintura(z):
    if z >= CAPO_Z:
        return CINTURA
    t = min(1, (CAPO_Z - z) / (CAPO_Z - LADO_F))
    return CINTURA - .10 * t ** 1.4


def vidro_x(y):
    """Meia largura da cabine (face de fora) acima da cintura."""
    return .900 - (y - CINTURA) / (TETO - CINTURA) * .195


def coluna_a(y):
    return CAPO_Z + (y - CINTURA) / (TETO - CINTURA) * (PB_TOPO_Z - CAPO_Z)


def coluna_d(y):
    return LADO_T - (y - CINTURA) / (TETO - CINTURA) * (LADO_T - FIM_TETO)


# janelas laterais, em (z, y)
JANELAS = [
    [(-1.02, 1.085), (-.09, 1.085), (-.09, 1.590), (-.36, 1.590)],
    [(.03, 1.085), (1.00, 1.085), (.98, 1.590), (.03, 1.590)],
    [(1.12, 1.085), (2.02, 1.085), (1.90, 1.560), (1.12, 1.590)],
]


def cantos(poligono, c=.05):
    """Corta os cantos de uma janela."""
    r = []
    n = len(poligono)
    for i in range(n):
        p, a, b = poligono[i], poligono[i - 1], poligono[(i + 1) % n]
        for q in (a, b):
            d = math.dist(p, q)
            r.append((p[0] + (q[0] - p[0]) * c / d, p[1] + (q[1] - p[1]) * c / d))
    return r


def moldura_lateral():
    """Contorno da lateral da cabine, da cintura ao teto, em (z, y)."""
    return [(coluna_a(CINTURA), CINTURA), (coluna_d(CINTURA), CINTURA), (coluna_d(TETO), TETO), (coluna_a(TETO), TETO)]


def para_brisa(u, v, dentro=0.0):
    """u: esquerda para direita de quem vê DE DENTRO (x cresce). v: de baixo para cima."""
    t = 2 * u - 1
    y = CINTURA + .035 * (1 - t * t) + v * (TETO - CINTURA + .025 * (1 - t * t)) - dentro * .6
    x = t * (vidro_x(CINTURA) + (vidro_x(TETO) - vidro_x(CINTURA)) * v - .012 - dentro)
    z = CAPO_Z + v * (PB_TOPO_Z - CAPO_Z) - .10 * (1 - t * t) + dentro
    return (x, y, z)


def vidro_tras(u, v, dentro=0.0):
    t = 2 * u - 1
    y = CINTURA + v * (TETO - CINTURA)
    x = t * (vidro_x(y) - .012 - dentro)
    return (x, y + .06 * (1 - t * t) * v, coluna_d(y) + .03 * (1 - t * t) - dentro)


def teto(u, v, dentro=0.0):
    t = 2 * u - 1
    z0 = PB_TOPO_Z - .10 * (1 - t * t) + dentro
    z1 = FIM_TETO + .03 * (1 - t * t) - dentro
    return (t * (vidro_x(TETO) - dentro), TETO + .06 * (1 - t * t) - dentro, z0 + v * (z1 - z0))
