"""Sons da cozinha e da sala de jogos: viola (laço do rádio branco), pingo, bolas, geladeira.
Uso: python trecho3.py <pasta de saída>"""
import sys
import numpy as np
import soundfile as sf
from scipy import signal
from relogio import SR, modos, ruido, soma, sala, acabar

rnd = np.random.default_rng(3)

def corda(f, dur, forca):
    """Corda dedilhada (Karplus-Strong) com afinação fina por filtro passa-tudo."""
    p = SR / f - .5
    n = int(p); frac = p - n
    a_ = (1 - frac) / (1 + frac)
    linha = signal.lfilter([.45], [1, -.55], rnd.uniform(-1, 1, n))
    linha -= np.roll(linha, int(n * .18)) * .8            # dedilhada a 18% da corda
    x = np.zeros(int(dur * SR)); x[:n] = linha * forca
    perda = .9965 if f > 200 else .998
    # y[t] = x[t] + perda * passa_tudo(media(y[t-n]))
    den = np.zeros(n + 3); den[0] = 1; den[1] = a_
    num_f = np.convolve([.5, .5], [a_, 1]) * perda
    den[n:n + 3] -= num_f
    return signal.lfilter([1, a_], den, x)

def viola():
    nota = lambda m: 440 * 2 ** ((m - 69) / 12)
    # moda lenta em lá maior: baixo, terças e um respiro (composição própria)
    tempo = .30
    compassos = [(45, [(69, 73), None, (71, 74), (69, 73), None, (68, 71)]), (40, [(68, 71), None, (69, 73), (68, 71), None, (64, 68)]),
                 (45, [(64, 69), None, (66, 69), (68, 71), None, (69, 73)]), (38, [(66, 74), None, (69, 74), (73, 76), None, (71, 74)]),
                 (45, [(69, 73), None, (68, 71), (69, 73), None, (64, 69)]), (40, [(62, 68), None, (64, 71), (62, 68), None, (59, 64)]),
                 (40, [(64, 68), None, (66, 69), (68, 71), None, (62, 68)]), (45, [(64, 69), None, None, (61, 64), None, None])]
    n = int(len(compassos) * 6 * tempo * SR)
    s = np.zeros(n)
    def poe(t, som):
        i = (int(t * SR) + np.arange(len(som))) % n
        np.add.at(s, i, som)
    for c, (baixo, notas) in enumerate(compassos):
        t0 = c * 6 * tempo
        poe(t0, corda(nota(baixo), 2.2, .9)); poe(t0 + 3 * tempo, corda(nota(baixo + 7), 1.6, .6))
        for i, par in enumerate(notas):
            if par:
                h = rnd.normal(0, .008)
                for k, m in enumerate(par):               # pares de cordas, como na viola: quase o mesmo tom
                    for afina in (0, .04):
                        poe(max(t0 + i * tempo + h + k * .012 + afina * .2, 0), corda(nota(m + afina), 1.5, .42))
    # alto-falante pequeno, com um fio de chiado
    b, a = signal.butter(2, [260, 3400], "band", fs=SR)
    s = signal.lfilter(b, a, np.tile(s, 2))[n:]
    s = np.tanh(s / np.abs(s).max() * 1.6)
    e = np.fft.rfft(rnd.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR)
    ch = np.fft.irfft(e * ((f > 500) & (f < 4000)), n)
    return s + ch / np.abs(ch).max() * .05

def laco(nome, s, pico):
    s = s / np.abs(s).max() * 10 ** (pico / 20)
    sf.write(f"{sys.argv[1]}/{nome}.ogg", s, SR, format="OGG", subtype="VORBIS")

def geladeira(dur=8.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * round(f * dur) / dur * t + p) for f, a, p in [(60, .5, 0), (120, 1, 1), (180, .3, 2), (240, .35, .4), (360, .12, 1.3)])
    e = np.fft.rfft(rnd.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR)
    r = np.fft.irfft(e / np.maximum(f, 90) * (f > 90) * (f < 1500), n)
    return s * (1 + .08 * np.sin(2 * np.pi * 2 / dur * t)) + r / np.abs(r).max() * .5

# gota na cuba de aço: um "ploc" que sobe de tom e o anel curto do metal
t = np.arange(int(.09 * SR)) / SR
ploc = np.sin(2 * np.pi * np.cumsum(620 + 900 * (t / .09) ** 2) / SR) * np.exp(-t / .022)
pingo = sala(soma(.7, (0, ruido(.01, 2000, 8000, .003) * .35), (.004, ploc * .8), (.004, modos(.4, [(1430, .16, .10), (2670, .10, .07), (4100, .05, .04)]))))
# tacada, batida seca bola a bola, e a tabela
bate = lambda g: modos(.05, [(2350, g, .008), (4180, g * .7, .006), (6900, g * .4, .004)])
bolas = sala(soma(1.9, (0, modos(.05, [(780, .5, .010), (1650, .4, .007)])), (.42, bate(1.0)), (1.05, bate(.22)),
                  (.02, ruido(1.4, 90, 420, .7) * .10), (1.18, modos(.12, [(160, .35, .04), (310, .2, .03)]))), .5, .2)
laco("viola", viola(), -10)
laco("geladeira", geladeira(), -16)
sf.write(f"{sys.argv[1]}/pingo.ogg", acabar(pingo, -10), SR, format="OGG", subtype="VORBIS")
sf.write(f"{sys.argv[1]}/bolas.ogg", acabar(bolas, -5), SR, format="OGG", subtype="VORBIS")
