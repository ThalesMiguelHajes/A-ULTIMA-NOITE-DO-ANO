"""montagem.json: sugestao de onde por as pecas soltas. Cada linha: [x, y, z, giro em graus, escala, inclinacao em graus]."""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import SAIDA  # noqa: E402
from ext_relevo import altura, estrada_x  # noqa: E402

R = random.Random(12)
M = {}


def por(peca, x, z, giro=0, escala=1.0, y=None, inclina=0):
    M.setdefault(peca, []).append([round(x, 3), round(altura(x, z) if y is None else y, 3), round(z, 3), round(giro, 1), round(escala, 3), inclina])


def arvore(tipo, x, z, e=1.0, inclina=0, giro=None):
    por(f"araucaria_{tipo}", x, z, R.uniform(0, 360) if giro is None else giro, e, inclina=inclina)


# atras da casa: a copa aparece por cima do telhado para quem chega
for t, x, z, e in ((1, -15.5, -15, 1.05), (2, -6.5, -15.5, 1.15), (1, 1.5, -18, 1.2), (1, 10.5, -15, 1.0), (2, 17, -16, 1.2), (1, 22.5, -21, 1.15)):
    arvore(t, x, z, e)
# dos lados do patio
for t, x, z, e in ((1, -18.6, 13.5, 1.0), (2, -17.6, 20.5, 1.05), (1, -20.5, 26.5, 1.1), (2, -17.4, 31.5, 1.0), (1, -23.5, 5.5, 1.1), (2, -25, 18, 1.2),
                   (1, 19.5, 14.5, 1.05), (2, 18.0, 21.0, 1.0), (1, 21.0, 27.5, 1.1), (2, 17.8, 32.5, 1.1), (2, 26, 10, 1.1), (1, 26.5, 20, 1.15),
                   (2, -12.9, 29.8, 0.82), (1, 12.4, 30.6, 0.9)):
    arvore(t, x, z, e)
# moldura do portao e as duas margens da estrada
for t, x, z, e in ((1, -7.6, 37.5, 1.0), (1, 7.9, 38.6, 1.08), (2, -12, 41, 1.1), (2, 13, 42, 1.0)):
    arvore(t, x, z, e)
z, i = 45.0, 0
while z < 113:
    for s in (-1, 1):
        if i == 3 and s == 1:
            continue
        arvore(R.choice((1, 1, 2)), estrada_x(z) + s * R.uniform(4.9, 8.0), z + R.uniform(-1.5, 1.5), R.uniform(0.85, 1.2))
        if i % 2 == (s > 0):
            arvore(R.choice((1, 2)), estrada_x(z) + s * R.uniform(10.5, 14), z + 2 + R.uniform(-1.5, 1.5), R.uniform(0.9, 1.25))
    z += 6.2
    i += 1
# a araucaria inclinada sobre a estrada (cai as 22h17)
arvore(1, 5.2, 62.5, 1.1, inclina=14, giro=0)

# cerca: do portao para os lados e subindo ate as passagens
for s in (-1, 1):
    for k in range(4):
        por("cerca_modulo", s * (2.72 + 1.5 + 3 * k), 34.0, 180 if s > 0 else 0)
    for k in range(8):
        por("cerca_modulo", s * 14.75, 34 - 1.5 - 3 * k, 270)

for x, z in ((-3.75, 8.9), (-0.45, 8.9), (-11.7, 11.6), (-11.9, 18.4), (-11.3, 25.6), (-3.5, 27.4), (4.0, 27.2), (13.4, 25.2), (14.0, 17.6), (13.9, 10.6)):
    por("luminaria_jardim", x, z)

for x, z, g, e, y in ((-3.72, 6.75, 0, 1.0, None), (-0.68, 6.75, 140, 1.05, None), (-6.36, 5.4, 60, .95, 0), (1.86, 5.42, 200, .95, 0), (7.62, 5.4, 20, 1.0, 0),
                      (-11.9, 3.75, 90, 1.05, 0), (12.9, 3.75, 250, 1.0, 0), (-9.4, 6.7, 10, 1.1, None), (4.9, 6.7, 80, 1.1, None), (10.6, 6.75, 160, 1.0, None)):
    por("vaso_hortensia", x, z, g, e, y)
for x, z, g in ((-4.75, 4.05, 14), (-8.5, 4.0, -8), (4.1, 4.05, -12), (8.6, 4.0, 6)):
    por("cadeira_balanco", x, z, g, y=0)
por("banquinho", 3.05, 3.75, 20, y=0)
for x, z, g in ((1.7, 30.4, 0), (-4.9, 27.9, 80), (-12.4, 27.4, 200), (3.4, 36.6, 40), (-2.0, 43.5, 10), (11.4, 28.6, 300)):
    por("pinha", x, z, g)

with open(os.path.join(SAIDA, "montagem.json"), "w") as f:
    f.write("{\n" + ",\n".join(f'"{k}": [\n' + ",\n".join("  " + json.dumps(l) for l in v) + "\n]" for k, v in M.items()) + "\n}\n")
print({k: len(v) for k, v in M.items()})
