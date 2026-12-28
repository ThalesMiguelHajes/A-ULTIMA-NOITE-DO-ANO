"""Texturas do trecho 5: folha de placas e papeis (mat_tri_papeis), concreto (mat_concreto) e tela de arame (alambrado.png).
Tudo desenhado aqui; o concreto parte de ruido proprio. uso: python tri_texturas.py"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(AQUI, "..", "..", "texturas"))
CAL = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
MAO = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"
MONO = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"
L = 1024
# nome: (x, y, largura, altura), y para baixo
RECORTES = {
    "estacao": (0, 0, 512, 256), "nadar": (512, 0, 256, 192), "nadar_verso": (768, 0, 256, 192),
    "pendulo": (0, 256, 384, 192), "obra": (384, 256, 384, 256), "foto": (768, 192, 256, 192),
    "dial": (0, 448, 384, 128), "relogios": (0, 576, 256, 256), "ficha": (384, 512, 192, 256),
    "diario": (576, 512, 256, 192), "perigo": (832, 384, 192, 192), "entalhe": (576, 704, 384, 192),
    "fita": (0, 960, 1024, 64), "ferrugem": (256, 832, 320, 128), "calendario": (832, 576, 128, 128),
}


def onda(w, h, k, semente, oitavas=4):
    """ruido que emenda nas bordas, 0 a 1"""
    r = np.random.default_rng(semente)
    s = np.zeros((h, w))
    for o in range(oitavas):
        n = k * 2 ** o
        g = Image.fromarray((r.random((n, n)) * 255).astype("uint8"))
        g = np.asarray(Image.fromarray(np.tile(np.asarray(g), (3, 3))).resize((w * 3, h * 3), Image.BICUBIC), float)[h:2 * h, w:2 * w]
        s += g / 255 / 2 ** o
    return (s - s.min()) / (s.max() - s.min())


def ferrugem(im, forca=.5, semente=1):
    a = np.asarray(im.convert("RGB"), float)
    h, w = a.shape[:2]
    m = onda(w, h, 4, semente)
    borda = np.minimum.reduce([np.linspace(0, 1, w)[None].repeat(h, 0), np.linspace(1, 0, w)[None].repeat(h, 0),
                               np.linspace(0, 1, h)[:, None].repeat(w, 1), np.linspace(1, 0, h)[:, None].repeat(w, 1)])
    k = np.clip((m + (.12 - np.minimum(borda, .12)) * 4 - (1 - forca)) * 4, 0, 1)[..., None]
    cor = np.array([112, 62, 34]) * (.55 + .7 * onda(w, h, 16, semente + 3, 3)[..., None])
    return Image.fromarray((a * (1 - k) + cor * k).clip(0, 255).astype("uint8"))


def placa(tam, fundo, linhas, tinta, semente, forca=.5, moldura=True):
    """linhas: [(texto, fonte, corpo, y)] centradas"""
    im = Image.new("RGB", tam, fundo)
    d = ImageDraw.Draw(im)
    if moldura:
        d.rectangle([9, 9, tam[0] - 10, tam[1] - 10], outline=tinta, width=4)
    for t, f, c, y in linhas:
        ft = ImageFont.truetype(f, c)
        d.text((tam[0] / 2 - d.textlength(t, ft) / 2, y), t, tinta, ft)
    return ferrugem(im, forca, semente)


def foto():
    """cinco pessoas diante de uma torre, vidro trincado em cima de um rosto"""
    w, h = 512, 384
    im = Image.new("L", (w, h), 150)
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line([0, y, w, y], fill=int(175 - 50 * y / h))
    r = random.Random(5)
    for i in range(70):
        x, a = r.uniform(-20, w), r.uniform(60, 130)
        d.polygon([(x, 270), (x + 14, 270 - a), (x + 28, 270)], fill=r.randint(70, 95))
    d.rectangle([0, 268, w, h], fill=92)
    for a, b in ((300, 338), (390, 352)):
        d.line([a, 300, b, 0], fill=40, width=5)
    for k in range(9):
        y0, y1 = 300 - k * 34, 300 - (k + 1) * 34
        e = lambda y, q: (300 + (300 - y) / 300 * 38) if q == 0 else (390 - (300 - y) / 300 * 38)
        d.line([e(y0, 0), y0, e(y1, 1), y1], fill=48, width=3)
        d.line([e(y0, 1), y0, e(y1, 0), y1], fill=48, width=3)
    for i, (x, a, c) in enumerate(((92, 150, 200), (165, 162, 58), (238, 146, 205), (322, 158, 70), (408, 150, 190))):
        b = 345 + (i % 2) * 6
        t = b - a
        d.ellipse([x - 14, t, x + 14, t + 34], fill=168)
        d.pieslice([x - 16, t - 5, x + 16, t + 25], 180, 360, fill=38)
        d.polygon([(x - 28, t + 40), (x + 28, t + 40), (x + 25, t + 104), (x - 25, t + 104)], fill=c)
        d.rectangle([x - 19, t + 104, x - 3, b], fill=44)
        d.rectangle([x + 3, t + 104, x + 19, b], fill=44)
    im = im.filter(ImageFilter.GaussianBlur(1.6))
    a = np.asarray(im, float) + np.random.default_rng(2).normal(0, 7, (h, w))
    rgb = np.stack([a * 1.02, a * .96, a * .82], -1).clip(0, 255).astype("uint8")
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im)
    cx, cy = 322, 212
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(228, 226, 216))
    for i in range(13):
        g, n = i * 2 * math.pi / 13 + r.uniform(-.2, .2), r.uniform(60, 330)
        p = (cx + math.cos(g) * n * .4, cy + math.sin(g) * n * .4)
        d.line([cx, cy, *p, p[0] + math.cos(g + r.uniform(-.3, .3)) * n * .6, p[1] + math.sin(g + r.uniform(-.3, .3)) * n * .6], fill=(225, 222, 210), width=2)
    return im.resize((256, 192), Image.LANCZOS)


def dial():
    im = Image.new("RGB", (768, 256), (34, 36, 32))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 14, 754, 150], 14, fill=(206, 190, 140), outline=(20, 20, 18), width=5)
    f = ImageFont.truetype(SANS, 24)
    for i in range(41):
        x = 50 + i * 668 / 40
        d.line([x, 84, x, 124 if i % 4 == 0 else 106], fill=(50, 38, 24), width=3)
        if i % 8 == 0:
            t = str(88 + i // 2)
            d.text((x - d.textlength(t, f) / 2, 44), t, (50, 38, 24), f)
    x = 50 + 668 * (101.37 - 88) / 20
    d.line([x, 28, x, 138], fill=(196, 42, 26), width=6)
    f = ImageFont.truetype(SANS, 20)
    for i, t in enumerate(("GANHO", "SINTONIA", "SAÍDA")):
        c = 150 + i * 234
        d.ellipse([c - 34, 166, c + 34, 234], fill=(16, 16, 16), outline=(120, 118, 108), width=4)
        d.line([c, 200, c + 20 - i * 18, 174], fill=(230, 226, 210), width=5)
        d.text((c + 42, 190), t, (190, 186, 170), f)
    return im.resize((384, 128), Image.LANCZOS)


def relogios():
    """quatro mostradores; todos sete minutos atrasados em relacao as 17h40"""
    im = Image.new("RGB", (512, 512), (74, 82, 78))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS, 20)
    for i in range(4):
        cx, cy = 132 + (i % 2) * 248, 126 + (i // 2) * 248
        d.ellipse([cx - 104, cy - 104, cx + 104, cy + 104], fill=(24, 24, 24))
        d.ellipse([cx - 94, cy - 94, cx + 94, cy + 94], fill=(222, 214, 190))
        for k in range(60):
            g = k * math.pi / 30
            a = 72 if k % 5 == 0 else 82
            d.line([cx + math.sin(g) * a, cy - math.cos(g) * a, cx + math.sin(g) * 90, cy - math.cos(g) * 90], fill=(40, 36, 30), width=4 if k % 5 == 0 else 2)
        t = ("REDE", "FASE", "LINHA", "RETORNO")[i]
        d.text((cx - d.textlength(t, f) / 2, cy + 26), t, (70, 60, 48), f)
    return ferrugem(im, .30, 8).resize((256, 256), Image.LANCZOS)


def ficha():
    im = Image.new("RGB", (384, 512), (214, 200, 164))
    d = ImageDraw.Draw(im)
    f, g = ImageFont.truetype(MONO, 22), ImageFont.truetype(MAO, 26)
    d.text((30, 28), "MANUTENÇÃO", (40, 36, 30), ImageFont.truetype(SANS, 34))
    d.line([30, 74, 354, 74], fill=(60, 54, 44), width=3)
    for i, (a, b) in enumerate((("local", "linha externa"), ("serviço", "trocar cabo"), ("hora", "17:40"), ("hora", "17:40"), ("hora", "17:40"))):
        d.text((30, 100 + i * 52), a, (90, 82, 68), f)
        d.text((150, 96 + i * 52), b, (34, 44, 92), g)
        d.line([145, 128 + i * 52, 354, 128 + i * 52], fill=(150, 138, 110), width=2)
    s = Image.new("RGBA", (200, 110), (0, 0, 0, 0))
    e = ImageDraw.Draw(s)
    e.rectangle([5, 5, 194, 104], outline=(158, 32, 28, 220), width=7)
    e.text((38, 14), "P-2", (158, 32, 28, 220), ImageFont.truetype(SANS, 66))
    s = s.rotate(14, expand=True, resample=Image.BICUBIC)
    im.paste(s, (140, 360), s)
    m = onda(384, 512, 3, 4)[..., None]
    a = np.asarray(im, float)
    a = a * (1 - .45 * np.clip(m * 2 - 1, 0, 1))
    return Image.fromarray(a.clip(0, 255).astype("uint8")).resize((192, 256), Image.LANCZOS)


def diario():
    im = Image.new("RGB", (512, 384), (206, 194, 160))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(MAO, 22)
    r = random.Random(3)
    d.line([256, 0, 256, 384], fill=(120, 108, 84), width=5)
    dias = sorted(r.sample(range(60), 12))
    for i in range(12):
        y = 26 + i * 28
        d.line([18, y + 24, 238, y + 24], fill=(150, 160, 170), width=1)
        d.line([274, y + 24, 494, y + 24], fill=(150, 160, 170), width=1)
        d.text((22, y), f"{dias[i] % 30 + 1:02d}/{9 + dias[i] // 30:02d}  {r.choice(('sem falha', 'troca de fusível', 'ruído na linha', 'de novo', 'igual a ontem'))}", (36, 42, 80), f)
        if i < 3:
            d.text((278, y), f"{(5, 12, 19)[i]:02d}/11  {('igual a ontem', 'igual a ontem', 'igual')[i]}", (36, 42, 80), f)
    a = np.asarray(im, float) * (1 - .4 * np.clip(onda(512, 384, 3, 9)[..., None] * 2 - .9, 0, 1))
    return Image.fromarray(a.clip(0, 255).astype("uint8")).resize((256, 192), Image.LANCZOS)


def entalhe():
    """letras a canivete na tabua do deque"""
    w, h = 768, 384
    cor = Image.open(os.path.join(TEX, "mat_madeira_clara", "cor.jpg")).convert("RGB").crop((0, 0, w, h))
    a = np.asarray(cor, float) * np.array([.62, .60, .58])
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    r = random.Random(9)

    def risca(t, x, y, c):
        f = ImageFont.truetype(CAL, c)
        for ch in t:
            s = Image.new("L", (c * 2, c * 2), 0)
            ImageDraw.Draw(s).text((c * .4, c * .3), ch, 255, f)
            s = s.rotate(r.uniform(-7, 7), resample=Image.BICUBIC)
            m.paste(255, (int(x - c * .4), int(y + r.uniform(-4, 4))), s)
            x += d.textlength(ch, f) + 3
    risca("L + B", 210, 6, 120)
    risca("PRA SEMPRE", 178, 156, 56)
    for i, t in enumerate(("DEZ 09", "DEZ 10", "DEZ 11", "DEZ 13", "DEZ 16", "DEZ 19", "DEZ 22", "DEZ 24")):
        risca(t, 44 + (i % 4) * 180, 246 + (i // 4) * 58, 32)
    m = m.filter(ImageFilter.GaussianBlur(1))
    k = np.asarray(m, float)[..., None] / 255
    luz = np.roll(np.asarray(m, float), (3, 3), (0, 1))[..., None] / 255
    a = a * (1 - .72 * k) + 60 * np.clip(luz - k, 0, 1)
    return Image.fromarray(a.clip(0, 255).astype("uint8")).resize((384, 192), Image.LANCZOS)


def fita():
    im = Image.new("RGB", (1024, 64), (214, 172, 34))
    d = ImageDraw.Draw(im)
    for i in range(-1, 17):
        d.polygon([(i * 64, 64), (i * 64 + 32, 64), (i * 64 + 64, 0), (i * 64 + 32, 0)], fill=(22, 20, 18))
    return im


def folha():
    im = Image.new("RGB", (L, L), (60, 50, 40))
    creme, verm, escuro = (212, 204, 178), (150, 36, 28), (44, 42, 38)
    p = {
        "estacao": placa((512, 256), creme, [("ESTAÇÃO METEOROLÓGICA", SANS, 34, 42), ("EXPERIMENTAL", SANS, 34, 86), ("ÁREA RESTRITA", SANS, 46, 154)], escuro, 2, .50),
        "nadar": placa((256, 192), creme, [("PROIBIDO", SANS, 42, 42), ("NADAR", SANS, 52, 92)], verm, 5, .42),
        "nadar_verso": placa((256, 192), (120, 104, 84), [("ESTAÇÃO", SANS, 34, 46), ("400 m  >", SANS, 34, 96)], (58, 46, 36), 6, .5, False),
        "pendulo": placa((384, 192), (128, 132, 128), [("PROJETO PÊNDULO", SANS, 34, 26), ("TRANSMISSOR P-2", SANS, 30, 76), ("1987", SANS, 42, 122)], (30, 30, 30), 7, .34),
        "obra": placa((384, 256), (218, 212, 196), [("OBRA", SANS, 58, 22), ("EMBARGADA", SANS, 48, 86), ("proibida a entrada", CAL, 28, 152), ("sem data para retomar", CAL, 24, 194)], verm, 8, .36),
        "perigo": placa((192, 192), (206, 168, 40), [("PERIGO", SANS, 36, 20), ("ALTA", SANS, 40, 76), ("TENSÃO", SANS, 36, 126)], (24, 22, 20), 9, .36),
        "ferrugem": ferrugem(Image.new("RGB", (320, 128), (92, 84, 74)), .8, 12),
        "calendario": placa((128, 128), creme, [("NOV", SANS, 34, 12), ("1991", SANS, 40, 58)], escuro, 13, .3),
        "foto": foto(), "dial": dial(), "relogios": relogios(), "ficha": ficha(), "diario": diario(), "entalhe": entalhe(), "fita": fita(),
    }
    for n, q in p.items():
        x, y, w, h = RECORTES[n]
        assert q.size == (w, h), n
        im.paste(q, (x, y))
    return im


def concreto():
    n = 512
    a = 118 + 34 * (onda(n, n, 3, 21) - .5) + 26 * (onda(n, n, 24, 22, 3) - .5)
    mancha = np.clip(onda(n, n, 4, 23) * 2 - 1.05, 0, 1)
    musgo = np.clip(onda(n, n, 5, 24) * 2 - 1.15, 0, 1)
    rgb = np.stack([a, a * .985, a * .94], -1) * (1 - .45 * mancha[..., None])
    rgb = rgb * (1 - .6 * musgo[..., None]) + np.array([58, 70, 40]) * .6 * musgo[..., None]
    im = Image.fromarray(rgb.clip(0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    r = random.Random(4)
    for _ in range(90):
        x, y, e = r.randrange(n), r.randrange(n), r.uniform(.8, 2.6)
        d.ellipse([x - e, y - e, x + e, y + e], fill=(66, 64, 58))
    return im


def alambrado():
    n, e = 128, 4
    im = Image.new("RGBA", (n * e, n * e), (128, 130, 128, 0))
    d = ImageDraw.Draw(im)
    for i in range(-2, 5):
        x = i * n * e / 2
        for s, c in ((1, (120, 122, 118, 255)), (-1, (92, 92, 88, 255))):
            a = (x, 0, x + n * e, n * e) if s > 0 else (x + n * e, 0, x, n * e)
            d.line(a, fill=c, width=int(5.5 * e))
    return im.resize((n, n), Image.LANCZOS)


if __name__ == "__main__":
    for p, im in (("mat_tri_papeis", folha()), ("mat_concreto", concreto())):
        os.makedirs(os.path.join(TEX, p), exist_ok=True)
        im.save(os.path.join(TEX, p, "cor.jpg"), quality=88)
    alambrado().save(os.path.join(TEX, "alambrado.png"))
