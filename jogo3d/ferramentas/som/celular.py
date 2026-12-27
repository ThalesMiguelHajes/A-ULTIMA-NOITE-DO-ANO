"""Sons do celular: mensagem (vibração), digitar, ligar_ok, ligar_erro.
Uso: python celular.py <pasta de saída>"""
import sys
import numpy as np
import soundfile as sf
from relogio import SR, modos, ruido, soma, sala, acabar

def vibra(dur):
    t = np.arange(int(dur * SR)) / SR
    fase = 2 * np.pi * np.cumsum(158 + 10 * np.minimum(t / 0.05, 1)) / SR
    s = sum(np.sin(k * fase) / k ** 0.8 for k in (1, 2, 3, 5, 7))          # motorzinho contra o tecido
    return s * np.minimum(t / 0.03, 1) * np.minimum((dur - t) / 0.05, 1)

papel = lambda: ruido(0.16, 900, 5200, 0.09) * 0.35
sons = {
    "mensagem": (soma(0.75, (0, vibra(0.22)), (0.36, vibra(0.26))), -9),
    "digitar": (soma(0.06, (0, modos(0.05, [(1450, .5, .012), (2700, .3, .008)])), (0, ruido(0.01, 1500, 6000, .005) * .3)), -16),
    "ligar_ok": (sala(soma(2.6, (0, papel()), (0.05, modos(2.4, [(392, .5, 2.2), (784.6, .22, 1.5), (1177, .08, .8)], .01)),
                               (0.34, modos(2.2, [(587.3, .5, 2.1), (1175, .2, 1.3), (1763, .07, .7)], .01))), .7, .3), -10),
    "ligar_erro": (sala(soma(0.4, (0, papel()), (0.02, modos(0.3, [(170, .7, .12), (254, .4, .09)], .002)))), -13),
}
for nome, (s, pico) in sons.items():
    sf.write(f"{sys.argv[1]}/{nome}.ogg", acabar(s, pico), SR, format="OGG", subtype="VORBIS")
