"""Relógio de pêndulo da recepção: tique, taque e a batida das horas.

Síntese modal: cada som é a soma dos modos de vibração das partes do relógio.
Uso: python relogio.py <pasta de saída> [<demonstração.wav>]
"""
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
rng = np.random.default_rng(1733)


def modos(dur, lista, ataque=0.0002):
    """lista: (frequência, amplitude, tempo para cair 60 dB)."""
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 0.6)) * np.exp(-6.9 * t / d) for f, a, d in lista)
    return s * np.minimum(t / ataque, 1.0)


def ruido(dur, baixo, alto, queda):
    n = int(dur * SR)
    s = sosfilt(butter(2, [baixo, alto], "bandpass", fs=SR, output="sos"), rng.standard_normal(n))
    return s * np.exp(-6.9 * np.arange(n) / SR / queda)


def soma(dur, *partes):
    s = np.zeros(int(dur * SR))
    for quando, p in partes:
        i = int(quando * SR)
        p = p[: len(s) - i]
        s[i:i + len(p)] += p
    return s


def sala(s, dur=0.35, mistura=0.16):
    """Sala pequena de madeira: primeiras reflexões e uma cauda curta e escura."""
    n = int(dur * SR)
    ri = sosfilt(butter(2, [180, 3200], "bandpass", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-6.9 * np.arange(n) / SR / dur)
    ri *= mistura / np.sqrt(np.sum(ri ** 2))
    for ms, g in ((4.1, 0.16), (7.3, 0.12), (11.9, 0.08)):
        ri[int(ms * SR / 1000)] += g
    ri[0] += 1.0
    return fftconvolve(s, ri)


def pancada(tom, forca):
    """Dente da roda batendo na âncora, e a caixa respondendo."""
    metal = modos(0.09, [(2140 * tom, 0.50, 0.030), (3310 * tom, 0.34, 0.022), (4870 * tom, 0.20, 0.014), (7350 * tom, 0.09, 0.008)])
    caixa = modos(0.32, [(118 * tom, 0.55, 0.16), (196 * tom, 0.75, 0.14), (327 * tom, 0.62, 0.10), (538 * tom, 0.44, 0.07), (905 * tom, 0.30, 0.045)], 0.0009)
    estalo = ruido(0.02, 1200, 6500, 0.007) * 0.5
    return forca * soma(0.34, (0.0, metal * 0.62), (0.0006, caixa * 0.80), (0.0, estalo))


def tique():
    # o dente solta, cai na outra ponta da âncora e assenta
    return soma(0.42, (0.0, pancada(1.05, 0.16)), (0.017, pancada(1.0, 1.0)), (0.044, pancada(1.18, 0.10)))


def taque():
    return soma(0.42, (0.0, pancada(0.93, 0.13)), (0.021, pancada(0.84, 0.92)), (0.052, pancada(1.02, 0.08)))


def batida():
    """Martelo de feltro numa espiral de aço: parciais desafinados, longos, com batimento."""
    f = 196.0
    parciais = [(1.0, 0.42, 5.0), (1.004, 0.30, 4.6), (2.02, 0.50, 4.2), (2.77, 0.36, 3.4), (2.784, 0.22, 3.2),
                (4.08, 0.26, 2.2), (5.43, 0.17, 1.5), (6.81, 0.10, 0.9), (8.9, 0.05, 0.5)]
    gongo = modos(5.2, [(f * r, a, d) for r, a, d in parciais], 0.003)
    martelo = modos(0.25, [(150, 0.7, 0.09), (290, 0.4, 0.06)], 0.001)
    s = soma(5.2, (0.0, gongo), (0.0, martelo * 0.8), (0.0, ruido(0.03, 400, 2500, 0.015) * 0.25))
    return s * np.minimum(1.0, np.linspace(5.2, 0, len(s)) / 0.6)


def acabar(s, pico_db):
    s = sosfilt(butter(2, 70, "highpass", fs=SR, output="sos"), s)
    fim = int(0.03 * SR)
    s[-fim:] *= np.linspace(1, 0, fim)
    return (s / np.max(np.abs(s)) * 10 ** (pico_db / 20)).astype(np.float32)


if __name__ == "__main__":
    pasta = sys.argv[1]
    a, b = sala(tique()), sala(taque())
    ref = max(np.max(np.abs(a)), np.max(np.abs(b)))
    sons = {"relogio_tique": acabar(a, -5.0), "relogio_taque": acabar(b, -5.0 + 20 * np.log10(np.max(np.abs(b)) / ref) - 0.8),
            "relogio_bate": acabar(sala(batida(), 0.7, 0.22), -4.0)}
    for nome, s in sons.items():
        sf.write(f"{pasta}/{nome}.ogg", s, SR, format="OGG", subtype="VORBIS")
        ini = np.argmax(np.abs(s) > np.max(np.abs(s)) * 0.05) / SR * 1000
        print(f"{nome}: {len(s) / SR:.2f} s, pico {20 * np.log10(np.max(np.abs(s))):.1f} dBFS, começa em {ini:.1f} ms")
    if len(sys.argv) > 2:
        eventos = [(i * 1.0, sons["relogio_tique" if i % 2 == 0 else "relogio_taque"] * (1 + rng.uniform(-.06, .06))) for i in range(26)]
        eventos += [(10.4 + i * 2.0, sons["relogio_bate"] * 0.75) for i in range(6)]
        demo = soma(28.0, *eventos)
        sf.write(sys.argv[2], demo / np.max(np.abs(demo)) * 0.8, SR)
