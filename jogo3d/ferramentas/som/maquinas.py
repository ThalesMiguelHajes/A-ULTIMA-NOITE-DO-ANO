"""Sons da casa de máquinas: gerador (laço), gerador_pega, disjuntor, viga_range.
Uso: python maquinas.py <pasta de saída>"""
import sys
import numpy as np
import soundfile as sf
from scipy import signal
from relogio import SR, modos, ruido, soma, sala, acabar

rnd = np.random.default_rng(87)
GIRO = 25.0                                    # 1500 rpm

def motor(giros, carga):
    """Diesel de dois cilindros: uma explosão por volta, cada uma um pouco diferente. giros e carga: por amostra."""
    n = len(giros)
    fase = np.cumsum(giros) / SR
    s = np.zeros(n + SR)
    corpo = modos(.16, [(52, 1.0, .10), (97, .8, .08), (171, .55, .05), (318, .30, .03)], .002)
    corpo2 = modos(.16, [(47, .9, .10), (104, .7, .08), (188, .5, .05), (290, .3, .03)], .002)
    quando = np.searchsorted(fase, np.arange(np.ceil(fase[0]), np.floor(fase[-1]) + 1e-6))
    for k, i in enumerate(quando):
        if i >= n: continue
        g = carga[i] * (1 + rnd.normal(0, .07)) * (1 if k % 2 else .86)
        s[i:i + len(corpo)] += (corpo2 if k % 2 else corpo) * g
        bate = ruido(.02, 1100, 3800, .010) * .30 * g           # batida seca do diesel
        s[i:i + len(bate)] += bate
        for v in (.38, .71):                                      # válvulas
            j = i + int(v * SR / max(giros[i], 4))
            c = modos(.03, [(1850, .06, .015), (2900, .04, .01)]) * g
            s[j:j + len(c)] += c
    return s

def gerador(voltas=200):
    n = int(voltas / GIRO * SR)
    s = motor(np.full(n, GIRO), np.ones(n))
    s[:SR] += s[n:n + SR]; s = s[:n]                             # a cauda entra pelo começo: laço sem emenda
    t = np.arange(n) / SR
    zumbe = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(60, .16, 0), (120, .12, 1), (240, .05, 2)])
    e = np.fft.rfft(rnd.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR)
    ar = np.fft.irfft(e * (f > 120) * np.exp(-f / 700), n)
    s = s / np.abs(s).max() + zumbe + ar / np.abs(ar).max() * .16
    return np.tanh(s * 1.2)

def pega():
    """Tosse duas vezes, engata e sobe até o giro."""
    d = 3.4; t = np.arange(int(d * SR)) / SR
    giros = np.interp(t, [0, .5, .9, 1.3, 1.5, 2.6, d], [5, 7, 5, 8, 11, 24, GIRO])
    carga = np.interp(t, [0, .1, .5, .9, 1.3, 1.6, 3.0, d], [.2, .5, .7, .45, .9, 1.0, .9, .0])
    s = motor(giros, carga)[:len(t)]
    arranque = signal.lfilter(*signal.butter(2, [300, 1500], 'band', fs=SR), signal.sawtooth(2 * np.pi * np.cumsum(90 + 25 * np.sin(2 * np.pi * 5 * t)) / SR)) * np.interp(t, [0, .05, 1.3, 1.5], [0, .25, .25, 0])
    return s / np.abs(s).max() + arranque

def celular(s, ganho):
    """O alto-falante do celular não toca grave: o motor precisa existir também nos médios."""
    m = signal.sosfilt(signal.butter(2, [230, 2600], 'band', fs=SR, output='sos'), np.tile(s, 2))[len(s):]
    x = s * .55 + m * ganho
    return np.tanh(x / np.abs(x).max() * 1.5)

def viga():
    """Aço sob peso: estica, para, estala."""
    d = 3.2; t = np.arange(int(d * SR)) / SR
    f0 = 74 + 16 * np.interp(t, [0, 1.4, 2.0, d], [0, .5, 1, .6]) + 3 * np.sin(2 * np.pi * 2.7 * t)
    gruda = signal.sawtooth(2 * np.pi * np.cumsum(f0 * (1 + .02 * signal.lfilter([.002], [1, -.998], rnd.normal(size=len(t))))) / SR)
    g = sum(a * signal.lfilter(*signal.iirpeak(f, 14, fs=SR), gruda) for f, a in [(212, 1), (467, .8), (811, .5), (1390, .25)])
    g *= np.interp(t, [0, .3, .9, 1.2, 1.5, 2.05, 2.1], [0, .5, .9, .2, .7, 1.0, 0])
    est = soma(1.1, (0, modos(1.0, [(63, 1, .7), (141, .8, .5), (388, .5, .3), (913, .3, .2), (2210, .15, .08)])), (0, ruido(.04, 800, 6000, .012) * .7))
    return soma(d, (0, g / np.abs(g).max() * .55), (2.1, est))

disj = sala(soma(.4, (0, modos(.05, [(1250, .5, .02), (2700, .35, .012), (5200, .2, .006)])), (.018, modos(.12, [(240, .7, .05), (610, .4, .03)]))), .2, .1)
s = celular(gerador(), 4.5); sf.write(f"{sys.argv[1]}/gerador.ogg", s / np.abs(s).max() * 10 ** (-8 / 20), SR, format="OGG", subtype="VORBIS")
for nome, x, p in [("gerador_pega", celular(pega(), 2.0), -6), ("disjuntor", disj, -8), ("viga_range", sala(viga(), .9, .25), -6)]:
    sf.write(f"{sys.argv[1]}/{nome}.ogg", acabar(x, p), SR, format="OGG", subtype="VORBIS")
