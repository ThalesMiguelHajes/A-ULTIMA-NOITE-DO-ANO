"""Batimento grave para o último minuto, em laço de 2 s. Uso: python coracao.py <pasta de saída>"""
import sys
import numpy as np
import soundfile as sf

SR = 44100
n = 2 * SR
t = np.arange(n) / SR
s = np.zeros(n)
for quando, forca in [(.05, 1.0), (.33, .7), (1.05, 1.0), (1.33, .7)]:
    k = np.clip(t - quando, 0, None)
    f = 46 + 60 * np.exp(-k * 30)
    # o meio, por volta de 160 Hz, é o que o alto-falante do celular consegue tocar
    s += forca * (k > 0) * (np.sin(2 * np.pi * f * k) + .7 * np.sin(2 * np.pi * f * 3.1 * k) * np.exp(-k * 9)) * np.exp(-k * 13) * np.clip(k * 400, 0, 1)
s = np.tanh(s * 1.6)
sf.write(sys.argv[1] + "/coracao.ogg", (s / np.abs(s).max() * .8).astype("float32"), SR, format="OGG", subtype="VORBIS")
