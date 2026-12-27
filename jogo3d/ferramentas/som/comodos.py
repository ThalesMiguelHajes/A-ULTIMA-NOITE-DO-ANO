"""Sons do trecho 2: lareira (laço), radio_chiado, camera_flash, gaveta.
Uso: python comodos.py <pasta de saída>"""
import sys
import numpy as np
import soundfile as sf
from scipy import signal
from relogio import SR, modos, ruido, soma, sala, acabar

rnd = np.random.default_rng(7)

def lareira(dur=14.0):
    n = int(dur * SR)
    # sopro grave que respira, emendado em círculo (filtro no espectro: sem costura no laço)
    e = np.fft.rfft(rnd.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR)
    fogo = np.fft.irfft(e / np.maximum(f, 40) ** .85 * (f > 45) * np.exp(-f / 900), n)
    fogo /= np.abs(fogo).max()
    t = np.arange(n) / n * 2 * np.pi
    s = fogo * (.55 + .18 * np.sin(5 * t) + .12 * np.sin(13 * t + 1))
    for _ in range(int(dur * 13)):                       # estalos: muitos pequenos, poucos grandes
        forte = rnd.random() ** 5
        d = int(SR * (.002 + .012 * forte))
        c = rnd.normal(size=d) * np.exp(-np.arange(d) / (d * .22))
        b, a = signal.butter(2, [rnd.uniform(700, 2500), rnd.uniform(3500, 9000)], "band", fs=SR)
        c = signal.lfilter(b, a, np.r_[c, np.zeros(400)]) * (.10 + 1.1 * forte)
        i = (rnd.integers(n) + np.arange(len(c))) % n
        s[i] += c
    return s

def chiado(dur=2.2):
    t = np.arange(int(dur * SR)) / SR
    r = ruido(dur, 350, 4200, 9)[: len(t)]
    assobio = np.sin(2 * np.pi * np.cumsum(900 + 700 * np.sin(2 * np.pi * .7 * t) + 300 * np.sin(2 * np.pi * 3.1 * t)) / SR) * .16
    corte = .6 + .4 * (np.sin(2 * np.pi * 2.3 * t) > -.3)
    return (r * corte + assobio) * np.minimum(t / .03, 1) * np.minimum((dur - t) / .5, 1)

flash = soma(1.5, (0, modos(.05, [(2100, .6, .012), (3400, .4, .008)])), (.012, ruido(.05, 1500, 9000, .015) * .9),
             (.35, ruido(.9, 500, 2600, .8) * .20), (.35, modos(.9, [(118, .3, .8), (236, .16, .8)], .05)))
gav = soma(1.0, (0, modos(.08, [(1900, .5, .03), (3100, .25, .02)])), (.22, ruido(.5, 180, 1400, .35) * .7), (.70, modos(.2, [(140, .8, .08), (310, .35, .05)])))
for nome, s, pico in [("lareira", lareira(), -7), ("radio_chiado", chiado(), -9), ("camera_flash", flash, -7), ("gaveta", sala(gav), -9)]:
    if nome == "lareira":                                # laço: nada de aparar as pontas
        s = s / np.abs(s).max() * 10 ** (pico / 20)
        sf.write(f"{sys.argv[1]}/{nome}.ogg", s, SR, format="OGG", subtype="VORBIS")
    else:
        sf.write(f"{sys.argv[1]}/{nome}.ogg", acabar(s, pico), SR, format="OGG", subtype="VORBIS")
