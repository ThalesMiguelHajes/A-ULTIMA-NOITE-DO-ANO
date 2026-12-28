"""Cota do chao e limites do trecho 5 (trilha, lago, antena, obra). Fonte unica para terreno, mata, pecas e colisao.

Coordenadas do Godot (x, z). `folga(x, z)` e a distancia ate a borda por onde se anda: negativa dentro, positiva na mata.
Tudo aceita vetores do numpy.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_relevo import altura as altura_patio  # noqa: E402

AGUA = -0.72
# cada ponto: x, z, cota, meia largura
CAMINHOS = {
    "entrada": [(-30, -12, -.45, 1.35), (-30, -14, -.45, 1.35), (-29.6, -18, -.30, 1.35), (-26.8, -22.5, .15, 1.3), (-27, -27, .5, 2.4)],
    "lago": [(-27, -27, .5, 2.0), (-33, -29.5, .6, 1.3), (-38, -28.1, .35, 1.4), (-42, -25.6, .22, 1.7), (-46, -23.1, .05, 1.4), (-50.5, -19.5, -.35, 1.8)],
    "mochila": [(-27, -27, .5, 2.0), (-31.6, -32.5, .9, 1.2), (-30.6, -38, 1.1, 1.3), (-25, -42, 1.2, 2.2)],
    "guarda_chuva": [(-27, -27, .5, 2.0), (-21, -30.5, .9, 1.2), (-19.3, -36.5, 1.2, 1.25), (-25, -42, 1.2, 2.2)],
    "obra": [(-25, -42, 1.2, 2.0), (-23.4, -45.5, 1.3, 1.3), (-25.4, -49.2, 1.4, 1.5), (-31.5, -49.3, 1.4, 1.3)],
    "obra_leste": [(-25.4, -49.2, 1.4, 1.5), (-20.2, -49.4, 1.4, 1.3)],
    "antena": [(-25, -42, 1.2, 2.0), (-17.5, -44.5, 1.5, 1.3), (-10.8, -41, 1.9, 1.3), (-5, -43.5, 2.4, 1.6), (0, -45, 2.5, 2.0)],
    "mirante": [(-10.8, -41, 1.9, 1.3), (-8.4, -35.5, 1.6, 1.2), (-10.4, -29.6, 1.2, 1.7)],
    "leste": [(5, -45, 2.5, 2.0), (9, -43.6, 2.45, 1.6), (12.6, -41.2, 2.2, 1.45), (17, -36, 1.4, 1.3), (18.8, -27, .5, 1.3), (19.3, -15, -.25, 1.4),
              (18.6, -4, -.42, 1.4), (17.6, 4.5, -.42, 1.5), (16.9, 8.3, -.42, 1.3), (14.5, 8.4, -.44, 1.15)],
    "norte": [(-34.5, -56, 1.4, 1.5), (-38.5, -55.6, 1.6, 1.3), (-45, -50.4, 1.85, 1.3), (-50.4, -42.6, 1.85, 1.3), (-53, -36.5, 1.75, 1.45),
              (-53.15, -36.1, -.10, 1.45), (-54, -31, -.35, 1.6), (-53.6, -26, -.40, 1.7)],
    "margem": [(-44, -2, -.45, 1.35), (-46, -2, -.45, 1.4), (-48.6, -4, -.45, 2.0), (-49.7, -9, -.34, 2.0), (-49.9, -14.5, -.46, 1.9), (-50.6, -19.5, -.40, 1.8), (-53.6, -26, -.40, 1.7)],
}
CLAREIRAS = [(2.0, -46.4, 2.5, 7.0)]                     # x, z, cota, raio
OBRA = (-36.0, -17.8, -62.0, -50.0, 1.4)                 # patio da obra, dentro do tapume
PREDIO = (-33.0, -21.0, -61.0, -54.5)
TAPUME = -51.0
DEQUE = (-50.4, -60.2, -9.0, 1.0)                        # x da margem, x da ponta, z, meia largura
DEQUE_Y = -0.27
LAGO = (-66.0, -12.0, 15.0, 18.0)
RIACHO = [(-39.5, -41, .9, 1.3), (-41.4, -33.5, 1.0, 1.7), (-42, -25.6, 1.0, 2.2), (-44.6, -18.5, .55, 1.7), (-48, -14.8, .24, 1.3), (-52, -13.6, .22, 1.3)]  # x, z, fundura, meia largura
TRONCO = ((-39.0, -27.5), (-45.0, -23.7))


def _r(x, z, k, s):
    """ruido barato e continuo, igual em qualquer maquina"""
    return (np.sin(x * k + s * 1.7 + 1.3 * np.sin(z * k * .8 + s)) + np.sin(z * k * 1.13 + s * 2.9 + 1.1 * np.sin(x * k * .7 + s * .6))) * .5


def _seg(a, b, x, z):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(x - a[0] - dx * t, z - a[1] - dz * t), t


def _suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _caixa(x, z, x0, x1, z0, z1):
    qx, qz = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2
    return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0)


def lago(x, z):
    """distancia ate a margem; positiva dentro da agua"""
    a = np.arctan2((z - LAGO[1]) / LAGO[3], (x - LAGO[0]) / LAGO[2])
    raio = 1 + .035 * np.sin(3 * a + 1) + .025 * np.sin(5 * a + 4)
    return (raio - np.hypot((x - LAGO[0]) / LAGO[2], (z - LAGO[1]) / LAGO[3])) * 15.0


def folga(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    d = np.full(np.broadcast(x, z).shape, 1e9)
    for pts in CAMINHOS.values():
        for a, b in zip(pts, pts[1:]):
            e, t = _seg(a, b, x, z)
            d = np.minimum(d, e - (a[3] + (b[3] - a[3]) * t))
    for cx, cz, _, r in CLAREIRAS:
        d = np.minimum(d, np.hypot(x - cx, z - cz) - r)
    livre = d + .22 * _r(x, z, .9, 3)                    # a beira nunca e reta
    livre = np.minimum(livre, _caixa(x, z, *OBRA[:4]))
    livre = np.maximum(livre, lago(x, z) - .25)          # ate a agua bater no tornozelo
    no_deque = np.maximum(np.abs(z - DEQUE[2]) - DEQUE[3] + .12, np.maximum(DEQUE[1] + .12 - x, x - DEQUE[0] - 1.2))
    return np.minimum(livre, no_deque)


def riacho(x, z):
    """0 fora, ate a fundura do leito no meio"""
    x, z = np.asarray(x, float), np.asarray(z, float)
    f = np.zeros(np.broadcast(x, z).shape)
    for a, b in zip(RIACHO, RIACHO[1:]):
        e, t = _seg(a, b, x, z)
        f = np.maximum(f, (a[2] + (b[2] - a[2]) * t) * (1 - _suave(.12, 1, e / (a[3] + (b[3] - a[3]) * t))))
    return f


def base(x, z):
    """a cota do caminho mais perto, misturada com a dos outros"""
    x, z = np.asarray(x, float), np.asarray(z, float)
    acum = [np.zeros(np.broadcast(x, z).shape), np.zeros(np.broadcast(x, z).shape)]

    def soma(d, h):
        k = 1 / (np.maximum(d, 0) + .12) ** 4
        acum[0] = acum[0] + k * h
        acum[1] = acum[1] + k
    for pts in CAMINHOS.values():
        melhor, cota = np.full(acum[0].shape, 1e9), np.zeros(acum[0].shape)
        for a, b in zip(pts, pts[1:]):
            e, t = _seg(a, b, x, z)
            q = e < melhor
            melhor, cota = np.where(q, e, melhor), np.where(q, a[2] + (b[2] - a[2]) * t, cota)
        soma(melhor - .7, cota)
    for cx, cz, h, r in CLAREIRAS:
        soma(np.hypot(x - cx, z - cz) - r, h)
    soma(_caixa(x, z, *OBRA[:4]), OBRA[4])
    return acum[0] / acum[1]


def altura(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    d = folga(x, z)
    y = base(x, z)
    plano = np.minimum(_caixa(x, z, *OBRA[:4]), np.hypot(x - 2, z + 46.4) - 6)
    y = y + .05 * _r(x, z, 1.6, 9) * _suave(0, 1.5, plano)
    y = y + _suave(.1, 1.6, d) * (.28 + .12 * _r(x, z, .8, 5)) + _suave(1.5, 9, d) * (.7 + .55 * _r(x, z, .22, 1))
    y = y - riacho(x, z)
    g = lago(x, z)
    aberto = _suave(-9, -3, z)                           # diante do chale 02 a margem e baixa
    y = y + (np.minimum(y, -.42) - y) * _suave(-7, -2, g) * np.maximum(aberto, _suave(-3, -1, g))
    y = np.where(g > -1.6, np.minimum(y, AGUA + .27 - (np.maximum(g, -1.6) + 1.6) * .17 - np.maximum(g, 0) * .22), y)
    y = np.where(_caixa(x, z, *PREDIO) < .1, OBRA[4] - .07, y)
    # emendas com os vizinhos: chales em z = -14 e em x = -45, faixa de servico com o patio
    k = np.maximum(_suave(-17, -14.3, z) * (x < -14.5) * (x > -46), _suave(-47, -45.3, x) * (z > -14.2) * (x < -44))
    y = y + (-.45 - y) * k
    leste = np.broadcast_arrays(x > 13, z)[0]
    if np.any(leste & (z > -13)):
        p = np.vectorize(lambda a, b: altura_patio(float(a), float(b)) if a > 13 and b > -13 else 0.0)(*np.broadcast_arrays(x, z))
        y = y + (p + .03 - .14 * _suave(6.0, 6.8, z) - y) * _suave(-13, -8, z) * leste
    return y


def area(x, z):
    """o que tem chao nosso: perto de onde se anda, fora da casa, dos chales e do patio"""
    d = folga(x, z)
    ok = (d < 13) | ((lago(x, z) > -9) & (lago(x, z) < 4.5))
    ok &= ~((x > -45.01) & (x < -14.6) & (z > -14.01))
    ok &= ~((x > -14.7) & (x < 13.9) & (z > -10.6)) & ~((x > 6.6) & (x < 13.9) & (z > -20.6))
    ok &= ~((x > 13) & (z > 7.2)) & (z < 12) & (x > -84)
    return ok
