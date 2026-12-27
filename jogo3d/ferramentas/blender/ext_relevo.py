"""Cota do chao em qualquer ponto do exterior. Fonte unica: terreno, arvores, cercas e render usam daqui."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import ruido, suave  # noqa: E402

BASE = -0.45
# pocas: (x, z, raio x, raio z, giro, semente, fundo)
POCAS = [
    (-15.6, 8.0, 3.0, 1.75, 0.15, 1, -0.10),     # alaga o caminho dos chales
    (0.9, 28.6, 1.05, 1.9, 0.2, 2, -0.05),
    (-0.7, 12.9, 1.7, 1.0, -0.3, 3, -0.045),
    (4.6, 17.6, 1.5, 0.95, 0.5, 4, -0.045),
    (-1.55, 32.2, 0.5, 1.3, 0.05, 5, -0.05),
    (-8.9, 21.4, 1.3, 0.8, 0.9, 6, -0.04),
    (9.2, 22.6, 1.0, 0.7, 0.2, 7, -0.04),
    (0.75, 47.0, 0.6, 1.8, 0.0, 8, -0.05),
    (-0.9, 61.0, 0.55, 1.5, 0.0, 9, -0.05),
]


def raio_poca(p, ang):
    s = p[5]
    return 1 + 0.16 * math.sin(2 * ang + s) + 0.11 * math.sin(3 * ang + 2.3 * s) + 0.06 * math.sin(5 * ang + s * 4)


def dist_poca(p, x, z):
    """0 no centro, 1 na margem"""
    c, s = math.cos(p[4]), math.sin(p[4])
    u, v = ((x - p[0]) * c + (z - p[1]) * s) / p[2], (-(x - p[0]) * s + (z - p[1]) * c) / p[3]
    return math.hypot(u, v) / raio_poca(p, math.atan2(v, u))


def contorno_poca(p, n, f=1.0):
    c, s = math.cos(p[4]), math.sin(p[4])
    r = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = raio_poca(p, a) * f
        u, v = math.cos(a) * k * p[2], math.sin(a) * k * p[3]
        r.append((p[0] + u * c - v * s, p[1] + u * s + v * c))
    return r


def estrada_x(z):
    """Eixo da estrada: serpenteia ate 1 m para cada lado (um carro no eixo X = 0 continua na pista)."""
    return 1.0 * math.sin((z - 40) / 13.0) * suave(40, 56, z)


def estrada_y(z):
    d = max(0.0, z - 34)
    return -0.12 + 0.088 * d * d / (d + 22)


def _liso(x, z):
    """relevo sem pocas"""
    y = BASE + (estrada_y(z) - BASE if z >= 34 else (-0.12 - BASE) * suave(25, 34.5, z))
    if z > 34:
        dx = abs(x - estrada_x(z))
        k = suave(34, 42, z)
        vala = -0.16 * math.exp(-((dx - 3.3) / 0.55) ** 2) * k
        barr = (1.5 + 0.7 * ruido(x * 0.1, z * 0.09, 3)) * suave(3.7, 8.5, dx) * k
        y += vala + barr + 0.6 * suave(8, 25, dx) * k
    # em volta do patio o chao sobe um pouco
    fora = max(0.0, -14.5 - x, x - 15.5)
    sobe = suave(0, 14, fora)
    oeste = x < 0
    y += sobe * (1.3 + 0.8 * ruido(x * 0.07, z * 0.07, 9)) * (suave(8, 22, z) if oeste else suave(7, 20, z)) * (1 - 0.6 * suave(38, 60, z))
    plano = 0.018 if (-14 < x < 16 and z < 26) else 0.045
    y += plano * ruido(x * 0.55, z * 0.55) * suave(6.5, 9, z)
    return y


def nivel_poca(p):
    return min(_liso(x, z) for x, z in contorno_poca(p, 10)) - 0.012


_nivel = {}


def altura(x, z):
    y = _liso(x, z)
    # vagas dos veiculos: planas
    for vx, vz, a, b in ((-6, 15, 1.4, 2.8), (10, 12, 2.0, 3.0)):
        d = max(abs(x - vx) / a, abs(z - vz) / b)
        y += (BASE - y) * (1 - suave(1.0, 1.6, d))
    for i, p in enumerate(POCAS):
        d = dist_poca(p, x, z)
        if d < 1.9:
            if i not in _nivel:
                _nivel[i] = nivel_poca(p)
            alvo = _nivel[i]
            y += (alvo - y) * (1 - suave(1.0, 1.9, d))
    return y


# trilhas de pneu: portao -> vaga dos agentes, e portao -> caminhonete
def _curva(pts, passo=0.9):
    """Catmull-Rom"""
    r = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        n = max(1, int(math.dist(p1, p2) / passo))
        for k in range(n):
            t = k / n
            r.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                           for a, b, c, d in zip(p0, p1, p2, p3)))
    return r + [pts[-1]]


CARRO = _curva([(0, 38), (0, 34), (-0.1, 30), (-1.2, 26), (-3.8, 22), (-5.7, 19), (-6, 15)])
CAMINHONETE = _curva([(0.1, 30), (1.6, 25.5), (5.2, 21), (8.8, 17), (10, 12)])
