"""Desenha (PIL) as imagens do livro de hóspedes e do mapa turístico. Usado por obj_balcao.py e obj_parede.py.

Os PNG são temporários: vão embutidos no GLB. Fontes livres: Caladea e FreeSerif.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

CAL = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'
CAL_I = '/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf'
MAO = '/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf'


def papel(l, a, base, semente, manchas=26):
    rng = random.Random(semente)
    im = Image.new('RGB', (l, a), base)
    sombra = Image.new('L', (l, a), 0)
    d = ImageDraw.Draw(sombra)
    for _ in range(manchas):
        x, y, r = rng.randrange(l), rng.randrange(a), rng.randrange(l // 20, l // 5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rng.randrange(6, 22))
    d.rectangle((0, 0, l - 1, a - 1), outline=90, width=max(4, l // 100))
    sombra = sombra.filter(ImageFilter.GaussianBlur(l // 40))
    escuro = Image.new('RGB', (l, a), tuple(int(c * .55) for c in base))
    return Image.composite(escuro, im, sombra)


# (voltas, inclinação, letras altas, quanto treme, floreio final)
RUBRICAS = [(6, .55, (0, 4), .30, 'laco'), (9, .10, (0, 1, 6), .16, 'risco'), (4, .85, (0, 2), .55, 'seta'),
            (11, .30, (0,), .22, 'risco'), (5, -.25, (0, 3, 4), .42, 'laco')]


def rubrica(im, x, y, larg, alt, qual, cor):
    """Assinatura inventada e ilegível; o mesmo número dá sempre o mesmo traço."""
    voltas, inc, altas, base, fim = RUBRICAS[qual]
    e, m = 4, 30                                   # desenha 4x maior e reduz, para suavizar
    mask = Image.new('L', (int(larg + 2 * m) * e, int(alt + 2 * m) * e), 0)
    d = ImageDraw.Draw(mask)
    pts = []
    n = voltas * 20
    for i in range(n + 1):
        t = i / n
        k = min(int(t * voltas), voltas - 1)
        amp = 1.0 if k in altas else base * (.6 + .5 * ((qual * 5 + k * 7) % 6) / 5)
        if qual in (2, 4) and k == voltas - 1:
            amp = -.5
        f = 2 * math.pi * t * voltas
        h = alt * amp * (.5 - .5 * math.cos(f))
        px = larg * (t * .9 + .28 / voltas * math.sin(f)) + inc * h * .7
        pts.append(((m + px) * e, (m + alt - h) * e))
    ux, uy = pts[-1]
    if fim == 'laco':
        pts += [(ux - larg * e * .5 * math.sin(a / 10) * (a / 16), uy + alt * e * .22 * (1 - math.cos(a / 5))) for a in range(1, 17)]
    d.line(pts, fill=255, width=7, joint='curve')
    if fim == 'risco':
        d.line([((m - 6) * e, (m + alt + 5) * e), (ux * .6, uy + 2 * e), (ux + 14 * e, uy + 7 * e)], fill=255, width=6)
    if fim == 'seta':
        d.line([(ux, uy), (ux + 26 * e, uy - alt * e * .7), (m * e, (m + alt * .42) * e)], fill=255, width=6)
    mask = mask.resize((mask.width // e, mask.height // e), Image.LANCZOS)
    im.paste(cor, (int(x - m), int(y - alt - m)), mask)


def livro(destino):
    """Duas páginas abertas, 1024 x 720. As mesmas assinaturas se repetem, sempre em 19/12/2025."""
    im = papel(1024, 720, (236, 225, 197), 3)
    d = ImageDraw.Draw(im)
    tit, cab, mao = ImageFont.truetype(CAL, 30), ImageFont.truetype(CAL_I, 20), ImageFont.truetype(MAO, 27)
    tintas = [(28, 38, 84), (30, 28, 30), (28, 38, 84), (70, 28, 36), (30, 28, 30)]
    for pag in range(2):
        x0, x1 = (52, 478) if pag == 0 else (546, 972)
        d.text(((x0 + x1) / 2, 50), 'Livro de hóspedes', font=tit, fill=(74, 46, 28), anchor='mm')
        d.line((x0, 78, x1, 78), fill=(120, 86, 56), width=2)
        d.text((x0 + 6, 96), 'data', font=cab, fill=(120, 86, 56), anchor='lm')
        d.text((x0 + 158, 96), 'nome', font=cab, fill=(120, 86, 56), anchor='lm')
        d.line((x0 + 145, 84, x0 + 145, 680), fill=(196, 150, 130), width=2)
        for i in range(10):
            y = 158 + i * 56
            d.line((x0, y, x1, y), fill=(176, 172, 160), width=1)
            d.text((x0 + 4, y - 14), '19/12/2025', font=mao, fill=tintas[i % 5], anchor='lm')
            rubrica(im, x0 + 166, y - 7, (170, 225, 130, 205, 150)[i % 5], 32, i % 5, tintas[i % 5])
    # sombra da dobra
    s = Image.new('L', im.size, 0)
    ImageDraw.Draw(s).rectangle((500, 0, 524, 720), fill=150)
    s = s.filter(ImageFilter.GaussianBlur(16))
    im = Image.composite(Image.new('RGB', im.size, (110, 84, 58)), im, s)
    im.save(destino, optimize=True)


def araucaria(d, x, y, h, cor=(58, 84, 52), tronco=(96, 66, 42)):
    d.line((x, y, x, y - h), fill=tronco, width=max(2, int(h * .09)))
    for k, (f, l) in enumerate(((.62, .52), (.78, .42), (.93, .28))):
        yy = y - h * f
        d.pieslice((x - h * l, yy - h * .26, x + h * l, yy + h * .10), 10, 170, fill=cor)


def mapa(destino):
    """Mapa ilustrado, 1024 x 740. Sob a etiqueta fica a marcação do acesso à estação antiga."""
    L, A = 1024, 740
    im = papel(L, A, (232, 217, 178), 8, 40)
    d = ImageDraw.Draw(im)
    rng = random.Random(5)
    marrom, vinho = (84, 56, 36), (142, 44, 36)
    # morros
    for cx, cy, r, c in ((180, 235, 150, (190, 190, 138)), (420, 235, 180, (178, 182, 128)), (690, 235, 170, (190, 190, 138)),
                         (850, 235, 146, (178, 182, 128))):
        d.pieslice((cx - r, cy - r * .75, cx + r, cy + r * .75), 180, 360, fill=c, outline=(134, 138, 92), width=3)
    # campo
    d.rectangle((26, 232, L - 26, A - 28), fill=(206, 205, 152))
    # lago
    lago = [(610, 420), (650, 372), (730, 352), (820, 362), (880, 402), (890, 460), (850, 512), (770, 532), (690, 520), (630, 480)]
    li = Image.new('L', im.size, 0)
    ImageDraw.Draw(li).polygon(lago, fill=255)
    li = li.filter(ImageFilter.GaussianBlur(14)).point(lambda v: 255 if v > 120 else 0)
    im.paste((112, 150, 158), (0, 0), li)
    borda = li.filter(ImageFilter.MaxFilter(7))
    im.paste((74, 104, 112), (0, 0), Image.composite(Image.new('L', im.size, 0), borda, li))
    for x, y in ((690, 420), (760, 400), (800, 470), (720, 480), (830, 425)):
        d.arc((x, y, x + 34, y + 12), 200, 340, fill=(196, 214, 212), width=3)
    # estrada de terra e trilha
    est = [(40, 690), (120, 655), (190, 668), (262, 620), (330, 602), (392, 560), (432, 505)]
    d.line(est, fill=(150, 108, 66), width=22, joint='curve')
    d.line(est, fill=(222, 192, 140), width=15, joint='curve')
    tri = [(505, 432), (530, 392), (575, 350), (640, 312), (720, 286), (790, 284), (850, 296)]
    for a, b in zip(tri, tri[1:]):
        n = int(math.dist(a, b) // 17)
        for k in range(n):
            t, u = k / n, (k + .55) / n
            d.line((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u),
                   fill=vinho, width=5)
    # árvores
    for x, y, h in ((90, 400, 88), (150, 455, 74), (215, 392, 92), (292, 440, 70), (70, 545, 72), (170, 580, 64), (560, 640, 86),
                    (640, 612, 70), (940, 600, 92), (870, 648, 72), (945, 470, 66), (395, 372, 78), (480, 330, 60), (290, 330, 62)):
        araucaria(d, x, y, h * rng.uniform(.95, 1.1))
    # pousada
    d.rectangle((412, 440, 500, 492), fill=(168, 104, 62), outline=marrom, width=3)
    d.polygon([(398, 444), (456, 398), (514, 444)], fill=(122, 48, 38), outline=marrom)
    d.rectangle((446, 462, 466, 492), fill=marrom)
    for x in (424, 476):
        d.rectangle((x, 456, x + 14, 470), fill=(242, 212, 130), outline=marrom, width=2)
    # deque do lago
    d.line((604, 470, 662, 456), fill=marrom, width=9)
    # acesso à estação antiga (fica coberto pela etiqueta)
    ex, ey = 850, 285
    d.ellipse((ex - 9, ey + 2, ex + 9, ey + 20), fill=vinho)
    d.line((ex - 16, ey, ex, ey - 62), fill=marrom, width=4)
    d.line((ex + 16, ey, ex, ey - 62), fill=marrom, width=4)
    d.line((ex - 11, ey - 20, ex + 11, ey - 20), fill=marrom, width=3)
    d.line((ex - 6, ey - 40, ex + 6, ey - 40), fill=marrom, width=3)
    for r in (12, 22):
        d.arc((ex - r, ey - 62 - r, ex + r, ey - 62 + r), 215, 325, fill=vinho, width=3)
    f = lambda t, c=CAL: ImageFont.truetype(c, t)
    d.text((ex, ey + 36), 'Estação antiga', font=f(21), fill=marrom, anchor='mm')
    d.text((ex, ey + 56), 'acesso', font=f(18, CAL_I), fill=vinho, anchor='mm')
    # nomes
    def nome(x, y, t, tam=25, c=CAL):
        d.text((x, y), t, font=f(tam, c), fill=marrom, anchor='mm', stroke_width=3, stroke_fill=(222, 214, 166))
    nome(456, 520, 'Pousada Vale do Cedro', 25)
    d.text((742, 446), 'Lago', font=f(32, CAL_I), fill=(38, 62, 72), anchor='mm')
    nome(590, 300, 'Trilha', 24, CAL_I)
    nome(230, 700, 'Estrada de acesso', 24, CAL_I)
    # rosa dos ventos
    cx, cy = 800, 632
    for k in range(4):
        a = math.pi / 2 * k
        p = [(cx + 44 * math.sin(a), cy - 44 * math.cos(a)), (cx + 11 * math.sin(a + .8), cy - 11 * math.cos(a + .8)), (cx, cy),
             (cx + 11 * math.sin(a - .8), cy - 11 * math.cos(a - .8))]
        d.polygon(p, fill=vinho if k == 0 else marrom)
    d.text((cx, cy - 60), 'N', font=f(26), fill=marrom, anchor='mm')
    # faixa do título
    d.rounded_rectangle((238, 34, 786, 104), 12, fill=(122, 48, 38), outline=marrom, width=3)
    d.text((512, 69), 'VALE DO CEDRO', font=f(46), fill=(240, 226, 186), anchor='mm')
    d.text((512, 126), 'mapa turístico', font=f(28, CAL_I), fill=marrom, anchor='mm')
    d.rectangle((14, 14, L - 15, A - 15), outline=marrom, width=5)
    d.rectangle((24, 24, L - 25, A - 25), outline=marrom, width=2)
    # vincos de dobra
    v = Image.new('L', im.size, 0)
    dv = ImageDraw.Draw(v)
    for x in (L // 3, 2 * L // 3):
        dv.line((x, 0, x, A), fill=110, width=3)
    dv.line((0, A // 2, L, A // 2), fill=110, width=3)
    v = v.filter(ImageFilter.GaussianBlur(2))
    im = Image.composite(Image.new('RGB', im.size, (150, 128, 92)), im, v)
    im.save(destino, optimize=True)


def cartao(destino):
    """Cartão de visita da pousada, 512 x 300. O código é só desenho: não leva a lugar nenhum."""
    im = papel(512, 300, (240, 230, 206), 12, 10)
    d = ImageDraw.Draw(im)
    marrom, vinho = (74, 46, 28), (122, 48, 38)
    f = lambda t, c=CAL: ImageFont.truetype(c, t)
    d.rectangle((12, 12, 499, 287), outline=vinho, width=3)
    araucaria(d, 72, 132, 96)
    d.text((132, 56), 'Pousada', font=f(34, CAL_I), fill=marrom, anchor='lm')
    d.text((132, 98), 'Vale do Cedro', font=f(46), fill=vinho, anchor='lm')
    d.line((40, 148, 472, 148), fill=marrom, width=2)
    d.text((40, 184), 'Recepção', font=f(32), fill=marrom, anchor='lm')
    d.text((40, 222), 'Precisando de algo,', font=f(25, CAL_I), fill=marrom, anchor='lm')
    d.text((40, 252), 'mande mensagem.', font=f(25, CAL_I), fill=marrom, anchor='lm')
    rng, n, c = random.Random(106), 17, 7
    x0, y0 = 352, 162
    for i in range(n):
        for j in range(n):
            canto = any(a <= i < a + 5 and b <= j < b + 5 for a, b in ((0, 0), (n - 5, 0), (0, n - 5)))
            if not canto and rng.random() < .48:
                d.rectangle((x0 + i * c, y0 + j * c, x0 + i * c + c - 1, y0 + j * c + c - 1), fill=(30, 24, 20))
    for a, b in ((0, 0), (n - 5, 0), (0, n - 5)):
        x, y = x0 + a * c, y0 + b * c
        d.rectangle((x, y, x + 5 * c - 1, y + 5 * c - 1), fill=(30, 24, 20))
        d.rectangle((x + 6, y + 6, x + 5 * c - 7, y + 5 * c - 7), fill=(240, 230, 206))
        d.rectangle((x + 12, y + 12, x + 5 * c - 13, y + 5 * c - 13), fill=(30, 24, 20))
    im.save(destino, optimize=True)


if __name__ == '__main__':
    import sys
    livro(sys.argv[1] + '/livro.png')
    mapa(sys.argv[1] + '/mapa.png')
    cartao(sys.argv[1] + '/cartao.png')
