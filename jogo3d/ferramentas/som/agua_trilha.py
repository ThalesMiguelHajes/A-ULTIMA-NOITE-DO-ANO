"""Sons de agua do trecho 5, gerados: marola na beira do lago e chuva nas folhas. Dois lacos sem emenda.
uso: python agua_trilha.py   (precisa de numpy e do ffmpeg)"""
import os
import subprocess

import numpy as np

SONS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sons"))
T = 32000


def faixa(x, a, b):
    f = np.fft.rfft(x)
    h = np.fft.rfftfreq(len(x), 1 / T)
    return np.fft.irfft(f * np.clip((h - a * .7) / (a * .3 + 1), 0, 1) * np.clip((b * 1.3 - h) / (b * .3), 0, 1), len(x))


def gravar(nome, x):
    x = np.clip(x / np.abs(x).max() * .8, -1, 1)
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(T), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "2", os.path.join(SONS, nome + ".ogg")],
                       input=(x * 32767).astype("<i2").tobytes())
    print(nome, p.returncode, len(x) / T, "s")


def solta(x, onde, som):
    """soma dando a volta: o laco nao tem emenda"""
    x[(int(onde * T) + np.arange(len(som))) % len(x)] += som


def lago(r):
    n = 14 * T
    t = np.arange(n) / T
    x = faixa(r.normal(size=n), 60, 380) * .10 * (1 + .4 * np.sin(2 * np.pi * t / 7))
    for i in range(9):                                         # marola: sobe, quebra na estaca, escorre
        d = r.uniform(1.4, 2.6)
        k = np.arange(int(d * T)) / T
        env = np.sin(np.pi * np.clip(k / d, 0, 1)) ** 2 * np.exp(-1.2 * k)
        solta(x, i * 14 / 9 + r.uniform(-.3, .3), faixa(r.normal(size=len(k)), 180, r.uniform(700, 1300)) * env * r.uniform(.35, .7))
    for i in range(46):                                        # glub: a nota sobe quando a bolha fecha
        d = r.uniform(.05, .14)
        k = np.arange(int(d * T)) / T
        f = r.uniform(260, 700)
        solta(x, r.uniform(0, 14), np.sin(2 * np.pi * (f * k + f * r.uniform(1.5, 4) * k * k)) * np.exp(-k * 32) * np.minimum(k * 400, 1) * r.uniform(.03, .12))
    return x


def folhas(r):
    n = 12 * T
    t = np.arange(n) / T
    x = faixa(r.normal(size=n), 900, 6500) * .06 * (1 + .25 * np.sin(2 * np.pi * t / 6) + .15 * np.sin(2 * np.pi * t / 4 + 1))
    x += faixa(r.normal(size=n), 150, 700) * .05
    for _ in range(1500):                                      # gota grossa que cai da arvore na folha
        d = r.uniform(.008, .03)
        k = np.arange(int(d * T)) / T
        f = r.uniform(500, 2600)
        solta(x, r.uniform(0, 12), (np.sin(2 * np.pi * f * k) + r.normal(size=len(k)) * .6) * np.exp(-k * r.uniform(160, 380)) * r.uniform(.02, .16) ** 1.3)
    return x


if __name__ == "__main__":
    gravar("agua_lago", lago(np.random.default_rng(12)))
    gravar("chuva_folhas", folhas(np.random.default_rng(5)))
