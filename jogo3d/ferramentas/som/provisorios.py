#!/usr/bin/env python3
"""Sons PROVISÓRIOS, só para o jogo não ficar mudo até chegarem as gravações definitivas.

  python provisorios.py PASTA_DAS_FONTES

As fontes são pacotes CC0 do OpenGameArt; endereços e nomes das pastas estão em sons/ORIGEM.md.
O telefone é sintetizado aqui e não precisa delas.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import signal

from comum import SR, aparar, filtro, finalizar, ler
from sintetizar import modos, rng, tempo


def fonte(nome, corte=None, limiar=-30):
    x = ler(Path(sys.argv[1]) / nome).mean(axis=1)
    if corte:
        x = filtro(x, "lowpass", corte)
    return aparar(x / np.abs(x).max(), limiar=limiar)


def relogio():
    for nome, vel, corte in (("relogio_tique", 1.0, 5200), ("relogio_taque", 0.84, 3400)):
        x = fonte("relogio_bart/x/ticking clock - tick1.wav", corte, -20)
        x = signal.resample(x, int(len(x) / vel))[: int(0.12 * SR)]
        x += 0.10 * modos(1, [(410 * vel, 1, 0.03), (890 * vel, 0.5, 0.015)])[: len(x)]  # caixa de madeira
        finalizar(nome, x, -30)


def telefone():
    r = rng("telefone")
    # Martelo entre dois sinos, 20 idas e voltas por segundo durante 1 s; depois os sinos morrem.
    y = np.zeros(int(2.3 * SR))
    for k in range(40):
        f = 1130 if k % 2 else 1385
        e = modos(1.2, [(f, 1, 0.28), (f * 2.42, 0.55, 0.16), (f * 4.1, 0.3, 0.08), (f * 5.9, 0.12, 0.04), (350, 0.3, 0.01)])
        i = int((0.004 + k / 40 + r.uniform(-0.0012, 0.0012)) * SR)
        e = e[: len(y) - i]
        y[i : i + len(e)] += r.uniform(0.75, 1.0) * e
    finalizar("telefone_toque", y, -18, saida_ms=250)

    def clique(v, f, q):
        e = modos(0.18, [(f, 1, q), (f * 2.2, 0.6, q * 0.5), (f * 4.7, 0.3, q * 0.25)])
        return v * (e + 0.5 * filtro(r.standard_normal(len(e)), "bandpass", [600, 4500]) * np.exp(-tempo(0.18) / 0.004))

    def montar(eventos, dur, sino):
        y = np.zeros(int(dur * SR))
        for s, v, f, q in eventos:
            e, i = clique(v, f, q), int(s * SR)
            y[i : i + len(e)] += e
        return y + sino * modos(dur, [(1130, 1, 0.12), (1385, 0.6, 0.10)])

    finalizar("telefone_atende", montar([(0, 0.6, 520, 0.008), (0.07, 0.35, 900, 0.005), (0.19, 0.25, 340, 0.012)], 0.45, 0.03), -26)
    finalizar("telefone_desliga", montar([(0, 1.0, 310, 0.016), (0.055, 0.5, 480, 0.010), (0.12, 0.3, 700, 0.006)], 0.45, 0.08), -24)


def vidro():
    y = np.zeros(int(2.2 * SR))
    for nome, s, v in (("quebra75/x/bfh1_glass_breaking_06.ogg", 0.0, 1), ("vidro_tiny/glass_breaking.wav", 0.11, 0.8),
                       ("quebra75/x/bfh1_glass_falling_02.ogg", 0.62, 0.5)):
        x, i = fonte(nome), int(s * SR)
        y[i : i + len(x)] += v * x
    y = filtro(filtro(y, "lowpass", 1900), "highpass", 150)
    eco = rng("vidro").standard_normal(SR) * np.exp(-tempo(1) / 0.13)
    eco = signal.fftconvolve(y, eco)[: len(y)]
    finalizar("vidro_quebra", y + 0.5 * eco / eco.std() * y.std(), -23, saida_ms=250)


def porta():
    finalizar("porta_destranca", fonte("madeira100/x/lock_open_01.ogg"), -23)
    finalizar("porta_abre", fonte("rubber100/x/door_01.ogg"), -24, saida_ms=150)


def passos():
    for k in range(1, 5):
        x = fonte(f"rubber100b/x/sfx100v2_footstep_wood_0{k}.ogg", 1400, -18)
        finalizar(f"passos_madeira_{k}", x[: int(0.22 * SR)], -33, saida_ms=80)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    relogio(), telefone(), vidro(), porta(), passos()
