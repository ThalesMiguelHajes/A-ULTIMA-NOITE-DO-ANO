"""Gira 90 graus as texturas de madeira: os modelos têm o veio no sentido V.
Uso (uma vez, sobre as texturas originais): python girar_veio.py texturas/mat_piso ..."""
import sys
from PIL import Image, ImageOps
for pasta in sys.argv[1:]:
    for nome in ("cor", "rugosidade", "normal"):
        p = f"{pasta}/{nome}.jpg"
        im = Image.open(p).transpose(Image.Transpose.ROTATE_90)
        if nome == "normal":                      # o vetor gira junto: x' = -y, y' = x
            r, g, b = im.convert("RGB").split()
            im = Image.merge("RGB", (ImageOps.invert(g), r, b))
        im.save(p, quality=88)
