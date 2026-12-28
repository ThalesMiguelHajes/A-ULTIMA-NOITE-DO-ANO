"""Desenha (PIL) as duas imagens do trecho 2: papeis do quadro de avisos e fotografias antigas.

Sao temporarias: vao embutidas nos GLB. Nada aqui revela o que a mesa ainda nao jogou.
fotos.jpg e uma folha de 2 x 2: construcao da casa | casa pronta / vale com torre | duas meninas no deque.
"""
import math
import os
import random
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

PASTA = os.path.join(tempfile.gettempdir(), "arq_texturas") if not os.environ.get("ARQ_TMP") else os.environ["ARQ_TMP"]
CAL = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
CAL_I = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"
MAO = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"


def letra(f, t):
    return ImageFont.truetype(f, t)


def graos(im, forca, semente, sepia=(1.0, 0.93, 0.80)):
    """Preto e branco amarelado, com grao, bordas claras e desfoque de camera velha."""
    r = random.Random(semente)
    w, h = im.size
    g = im.convert("L").filter(ImageFilter.GaussianBlur(1.2))
    ru = Image.new("L", (w // 2, h // 2))
    ru.putdata([int(128 + r.gauss(0, forca)) for _ in range((w // 2) * (h // 2))])
    ru = ru.resize((w, h))
    px, rx = g.load(), ru.load()
    out = Image.new("RGB", (w, h))
    o = out.load()
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - w / 2) / w, (y - h / 2) / h)
            v = (px[x, y] * 0.82 + 26 + rx[x, y] - 128) * (1.06 - 0.75 * max(0, d - 0.3))
            o[x, y] = tuple(max(0, min(255, int(v * s))) for s in sepia)
    return out


def ceu(d, w, h, c0, c1, ate):
    for y in range(ate):
        k = y / ate
        d.line((0, y, w, y), fill=int(c0 + (c1 - c0) * k))


def serra(d, w, base, alt, cor, semente, passo=6):
    r = random.Random(semente)
    f = [(r.uniform(0.6, 3.2), r.uniform(0, 6.3), r.uniform(0.3, 1)) for _ in range(5)]
    pts = [(x, base - alt * (0.5 + sum(a * math.sin(k * x / w * 6.3 + p) for k, p, a in f) / 6)) for x in range(0, w + passo, passo)]
    d.polygon([(0, 999), *pts, (w, 999)], fill=cor)


def araucaria(d, x, y, h, cor):
    d.line((x, y, x, y - h), fill=cor, width=max(2, h // 26))
    for k in range(4):
        yy, l = y - h * (0.72 + 0.09 * k), h * (0.30 - 0.055 * k)
        d.arc((x - l, yy - l * 0.6, x + l, yy + l * 0.25), 10, 170, fill=cor, width=max(3, h // 20))


def pessoa(d, x, y, h, cor):
    r = h * 0.075
    d.ellipse((x - r, y - h, x + r, y - h + 2 * r), fill=cor)
    d.ellipse((x - r * .7, y - h + r * .55, x + r * .7, y - h + 2 * r), fill=min(255, cor + 85))
    d.polygon([(x - h * .10, y - h * .82), (x + h * .10, y - h * .82), (x + h * .085, y - h * .42), (x + h * .07, y), (x - h * .07, y), (x - h * .085, y - h * .42)], fill=cor)


def fotos():
    w, h = 512, 384
    folha = Image.new("RGB", (w * 2, h * 2))
    # 1. a armacao de madeira da pousada, com quatro homens na frente
    im = Image.new("L", (w, h), 200)
    d = ImageDraw.Draw(im)
    ceu(d, w, h, 225, 190, 260)
    serra(d, w, 215, 80, 150, 3)
    d.rectangle((0, 275, w, h), fill=120)
    for k in range(9):
        x = 90 + k * 42
        d.line((x, 285, x, 180), fill=45, width=6)
    d.line((84, 182, 432, 182), fill=45, width=8)
    d.line((84, 235, 432, 235), fill=55, width=4)
    for x0, x1 in ((70, 258), (446, 258)):
        d.line((x0, 184, x1, 92), fill=45, width=8)
    for k in range(1, 9):
        x = 70 + k * 42
        d.line((x, 182, x, 184 - 92 * (1 - abs(x - 258) / 188)), fill=60, width=4)
    d.polygon([(330, 320), (470, 320), (450, 296), (346, 296)], fill=80)
    for x, t in ((140, 88), (176, 94), (214, 86), (286, 92)):
        pessoa(d, x, 335, t, 38)
    folha.paste(graos(im, 9, 1), (0, 0))
    # 2. a casa pronta: empena, varanda, chamine
    im = Image.new("L", (w, h), 200)
    d = ImageDraw.Draw(im)
    ceu(d, w, h, 215, 235, 260)
    serra(d, w, 200, 90, 165, 8)
    for x, t in ((60, 190), (455, 220), (410, 150)):
        araucaria(d, x, 290, t, 70)
    d.rectangle((0, 285, w, h), fill=135)
    d.rectangle((95, 205, 425, 295), fill=88)
    d.polygon([(75, 208), (125, 135), (400, 135), (445, 208)], fill=58)
    d.polygon([(165, 208), (228, 140), (291, 208)], fill=100)
    d.line((165, 208, 228, 140, 291, 208), fill=205, width=5)
    d.rectangle((150, 98, 176, 140), fill=95)
    d.rectangle((95, 226, 425, 232), fill=185)
    for x in range(98, 430, 54):
        d.line((x, 230, x, 295), fill=195, width=5)
    for x in (112, 166, 300, 356):
        d.rectangle((x, 243, x + 34, 268), fill=215)
    d.rectangle((216, 240, 240, 295), fill=40)
    folha.paste(graos(im, 9, 2), (w, 0))
    # 3. o vale antes de tudo: mato e uma torre ao longe
    im = Image.new("L", (w, h), 200)
    d = ImageDraw.Draw(im)
    ceu(d, w, h, 200, 236, 250)
    serra(d, w, 175, 100, 178, 5)
    serra(d, w, 225, 70, 140, 9)
    d.rectangle((0, 262, w, h), fill=112)
    d.polygon([(0, 330), (250, 285), (w, 300), (w, 318), (260, 306), (0, 372)], fill=165)
    for a, b in (((330, 268), (345, 96)), ((362, 268), (347, 96))):
        d.line((*a, *b), fill=62, width=4)
    for k in range(8):
        y0, y1 = 262 - k * 21, 262 - (k + 1) * 21
        l0, l1 = 15.5 * (1 - k / 8.4), 15.5 * (1 - (k + 1) / 8.4)
        d.line((346 - l0, y0, 346 + l1, y1), fill=78, width=2)
        d.line((346 + l0, y0, 346 - l1, y1), fill=78, width=2)
    for x, t in ((60, 150), (120, 110), (450, 170), (230, 80)):
        araucaria(d, x, 285, t, 66)
    folha.paste(graos(im, 10, 3), (0, h))
    # 4. duas meninas na margem do lago (de costas para a luz, sem rosto reconhecivel)
    im = Image.new("L", (w, h), 200)
    d = ImageDraw.Draw(im)
    ceu(d, w, h, 238, 215, 190)
    serra(d, w, 170, 70, 150, 12)
    d.rectangle((0, 168, w, h), fill=178)
    r = random.Random(4)
    for _ in range(90):
        x, y = r.randrange(w), r.randrange(172, 300)
        d.line((x, y, x + r.randrange(10, 60), y), fill=r.choice((160, 196, 205)))
    d.polygon([(130, h), (400, h), (330, 262), (205, 262)], fill=112)
    for k in range(9):
        y = 262 + (h - 262) * (k / 9) ** 1.4
        d.line((130 + 75 * (h - y) / 122, y, 400 - 70 * (h - y) / 122, y), fill=74, width=3)
    for x, t, l in ((244, 150, 1), (296, 126, -1)):
        pessoa(d, x, 330, t, 58)
        d.polygon([(x - t * .15, 330 - t * .28), (x + t * .15, 330 - t * .28), (x + t * .09, 330 - t * .62), (x - t * .09, 330 - t * .62)], fill=215 if l > 0 else 90)
        d.ellipse((x - t * .05, 330 - t * .955, x + t * .05, 330 - t * .87), fill=188)
    d.line((256, 236, 284, 246), fill=62, width=8)
    folha.paste(graos(im, 8, 4, (1.0, 0.90, 0.74)), (w, h))
    return folha


def avisos():
    """Cortica com a programacao da confraternizacao e recados da casa. 1024 x 704 (0,96 x 0,66 m)."""
    w, h = 1024, 704
    r = random.Random(6)
    im = Image.new("RGB", (w, h), (166, 122, 78))
    d = ImageDraw.Draw(im)
    for _ in range(9000):
        x, y, t = r.randrange(w), r.randrange(h), r.randrange(1, 5)
        k = r.choice(((140, 98, 60), (186, 142, 96), (120, 82, 50), (174, 130, 84)))
        d.ellipse((x, y, x + t, y + t * r.uniform(.5, 1)), fill=k)
    im = im.filter(ImageFilter.GaussianBlur(0.7))

    def papel(tam, cor, giro, pos, desenho, tacha=(150, 40, 34)):
        p = Image.new("RGBA", tam, cor + (255,))
        desenho(ImageDraw.Draw(p), *tam)
        q = p.rotate(giro, Image.BICUBIC, expand=True)
        s = Image.new("RGBA", q.size, (0, 0, 0, 0))
        s.putalpha(q.getchannel("A").point(lambda v: int(v * 0.4)))
        im.paste(s.convert("RGB"), (pos[0] + 5, pos[1] + 7), s.getchannel("A").filter(ImageFilter.GaussianBlur(3)))
        im.paste(q.convert("RGB"), pos, q.getchannel("A"))
        c = (pos[0] + q.width // 2, pos[1] + 14)
        ImageDraw.Draw(im).ellipse((c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9), fill=tacha, outline=(60, 20, 18))

    def meio(d, w, y, t, f, c=(58, 42, 34)):
        d.text(((w - d.textlength(t, f)) / 2, y), t, font=f, fill=c)

    def programa(d, w, h):
        d.rectangle((14, 14, w - 15, h - 15), outline=(120, 70, 50), width=3)
        meio(d, w, 36, "CONFRATERNIZAÇÃO", letra(CAL, 42), (120, 46, 36))
        meio(d, w, 86, "Sexta, 19 de dezembro", letra(CAL_I, 31))
        d.line((60, 134, w - 60, 134), fill=(120, 70, 50), width=2)
        for i, (a, t, l) in enumerate((("18h30", "Campeonato de sinuca", "sala de jogos"), ("18h50", "Foto do grupo", "sala de estar"),
                                       ("19h40", "Jantar", "salão"), ("20h30", "Amigo secreto", "sala de estar"))):
            y = 154 + i * 84
            d.text((34, y + 2), a, font=letra(CAL, 33), fill=(120, 46, 36))
            d.text((138, y), t, font=letra(CAL, 32), fill=(50, 38, 32))
            d.text((138, y + 37), l, font=letra(CAL_I, 27), fill=(110, 90, 76))
        meio(d, w, h - 62, "Pousada Vale do Cedro", letra(CAL_I, 28), (110, 90, 76))
    papel((500, 570), (240, 230, 206), 1.2, (54, 58), programa)

    def cafe(d, w, h):
        meio(d, w, 30, "CAFÉ DA MANHÃ", letra(CAL, 33), (52, 74, 58))
        meio(d, w, 78, "das 7h às 10h", letra(CAL_I, 34))
    papel((330, 150), (222, 226, 204), -2.5, (620, 52), cafe, (44, 80, 120))

    def rolha(d, w, h):
        for i, t in enumerate(("Não alimentem", "o cachorro.", "Ele já jantou.")):
            d.text((24, 26 + i * 46), t, font=letra(MAO, 41), fill=(34, 44, 92))
    papel((300, 190), (244, 226, 140), 3, (690, 236), rolha)

    def trilha(d, w, h):
        meio(d, w, 20, "TRILHA", letra(CAL, 27), (52, 74, 58))
        d.line((30, 150, 90, 112, 140, 128, 200, 84, 262, 92, 316, 62), fill=(120, 46, 36), width=5)
        for x, y in ((60, 104), (120, 92), (236, 128), (290, 118)):
            d.polygon([(x, y - 22), (x - 12, y + 10), (x + 12, y + 10)], fill=(74, 100, 76))
        meio(d, w, 164, "fechada em dias de chuva", letra(CAL_I, 26))
    papel((350, 210), (232, 220, 192), -1, (596, 452), trilha, (60, 60, 60))
    return im


def azulejo():
    """Azulejo branco 15 x 15 cm, 8 x 8 pecas (1,2 m). Emenda sem marca."""
    n, t = 512, 64
    r = random.Random(11)
    im = Image.new("RGB", (n, n), (168, 162, 150))
    d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(8):
            k = r.uniform(0.93, 1.0)
            c = tuple(int(v * k) for v in (238, 236, 226))
            x, y = i * t, j * t
            d.rectangle((x + 2, y + 2, x + t - 3, y + t - 3), fill=c)
            d.line((x + 3, y + 3, x + t - 4, y + 3), fill=(250, 249, 244))
            d.line((x + 3, y + t - 4, x + t - 4, y + t - 4), fill=tuple(int(v * .90) for v in c))
            if r.random() < 0.05:           # trinca de cabelo
                a, b = x + r.randint(8, 56), y + 4
                for _ in range(5):
                    e, f = a + r.randint(-7, 7), b + 11
                    d.line((a, b, e, f), fill=(196, 190, 178))
                    a, b = e, f
    return im


def ladrilho():
    """Ladrilho hidraulico em xadrez, 20 cm, 8 x 8 pecas (1,6 m)."""
    n, t = 512, 64
    r = random.Random(12)
    im = Image.new("RGB", (n, n), (98, 92, 84))
    d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(8):
            k = r.uniform(0.90, 1.0)
            c = tuple(int(v * k) for v in ((190, 180, 160) if (i + j) % 2 else (92, 104, 100)))
            x, y = i * t, j * t
            d.rectangle((x + 1, y + 1, x + t - 2, y + t - 2), fill=c)
            for _ in range(70):
                a, b = x + r.randint(3, t - 5), y + r.randint(3, t - 5)
                d.point((a, b), fill=tuple(int(v * r.choice((.86, .93, 1.07))) for v in c))
    return im.filter(ImageFilter.GaussianBlur(0.5))


def escala():
    """Quadro branco da cozinha: os horarios de Livia, Mauro e Beatriz. 1024 x 704."""
    w, h = 1024, 704
    im = Image.new("RGB", (w, h), (232, 234, 230))
    d = ImageDraw.Draw(im)
    r = random.Random(13)
    for _ in range(14):                 # restos de apagador
        x, y = r.randrange(w), r.randrange(h)
        d.line((x, y, x + r.randint(-160, 160), y + r.randint(-30, 30)), fill=(222, 225, 223), width=26)
    im = im.filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(im)
    azul, verm, pret = (34, 52, 120), (160, 38, 34), (40, 42, 46)
    d.text((40, 22), "ESCALA  15 a 21 de dezembro", font=letra(MAO, 62), fill=azul)
    cols = ("seg", "ter", "qua", "qui", "sex", "sáb", "dom")
    x0, dx, y0, dy = 206, 114, 128, 132
    for i, c in enumerate(cols):
        d.text((x0 + dx * i + 22, y0), c, font=letra(MAO, 44), fill=verm if i == 4 else pret)
    gente = (("Lívia", ("14-22", "14-22", "folga", "14-22", "14-24", "14-22", "folga")), ("Mauro", ("8-17", "8-17", "8-17", "folga", "8-24", "8-17", "8-12")),
             ("Beatriz", ("9-18", "9-18", "9-18", "9-18", "9-24", "folga", "folga")))
    for j, (n, hs) in enumerate(gente):
        y = y0 + 66 + j * dy
        d.line((34, y + r.randint(-2, 2), w - 34, y + r.randint(-3, 3)), fill=(120, 126, 134), width=3)
        d.text((36, y + 34), n, font=letra(MAO, 54), fill=azul)
        for i, t in enumerate(hs):
            d.text((x0 + dx * i + 8 + r.randint(-3, 5), y + 42 + r.randint(-4, 4)), t, font=letra(MAO, 40), fill=(110, 116, 122) if t == "folga" else pret)
    for i in range(7):
        d.line((x0 + dx * i - 4, y0 + 8, x0 + dx * i - 4 + r.randint(-2, 2), y0 + 66 + 3 * dy), fill=(170, 176, 182), width=2)
    y = y0 + 66 + 3 * dy
    d.line((34, y, w - 34, y), fill=(120, 126, 134), width=3)
    d.text((40, y + 22), "sexta: jantar às 19h40, oito pessoas", font=letra(MAO, 46), fill=verm)
    return im


def jogos():
    """Folha 2 x 2 da sala de jogos: lousa do placar (em cima, inteira) | duas fotos de vitoria (embaixo)."""
    w, h = 512, 384
    folha = Image.new("RGB", (w * 2, h * 2))
    im = Image.new("RGB", (w * 2, h), (38, 46, 42))
    d = ImageDraw.Draw(im)
    r = random.Random(14)
    for _ in range(26):
        x, y = r.randrange(w * 2), r.randrange(h)
        d.line((x, y, x + r.randint(-200, 200), y + r.randint(-24, 24)), fill=(50, 59, 54), width=r.randint(14, 40))
    im = im.filter(ImageFilter.GaussianBlur(9))
    d = ImageDraw.Draw(im)
    giz = (214, 214, 200)
    d.text((56, 20), "SINUCA", font=letra(CAL, 62), fill=giz)
    d.text((560, 32), "melhores do ano", font=letra(MAO, 48), fill=(196, 178, 120))
    d.line((50, 100, 974, 96), fill=giz, width=4)
    for i, (n, p) in enumerate((("Neusa", 11), ("Seu Ivo", 9), ("Cláudio", 9), ("Tânia", 4))):
        y = 112 + i * 64
        d.text((70, y), n, font=letra(MAO, 54), fill=giz)
        x = 400
        for k in range(p):               # risquinhos de cinco em cinco
            if k % 5 == 4:
                d.line((x - 92, y + 50, x - 10, y + 16), fill=giz, width=5)
                x += 26
            else:
                d.line((x + r.randint(-2, 2), y + 12, x + r.randint(-2, 2), y + 54), fill=giz, width=5)
                x += 22
        d.text((880, y), str(p), font=letra(MAO, 54), fill=giz)
    ru = Image.new("L", (w, h // 2))
    ru.putdata([max(0, min(255, int(210 + r.gauss(0, 34)))) for _ in range(w * h // 2)])
    im = Image.composite(im, Image.new("RGB", im.size, (44, 52, 48)), ru.resize(im.size))
    folha.paste(im, (0, 0))
    for k, (gente, sem) in enumerate(((((150, 210), (236, 226), (330, 200)), 21), (((200, 214), (300, 224)), 22))):
        im = Image.new("L", (w, h), 120)
        d = ImageDraw.Draw(im)
        ceu(d, w, h, 92, 150, h)
        for x in range(0, w, 34):
            d.line((x, 170, x, h), fill=112, width=2)
        d.line((0, 170, w, 170), fill=70, width=7)
        for i, (x, t) in enumerate(gente):
            pessoa(d, x, 330, t, 44 + 18 * i)
            s = -1 if i % 2 else 1            # braco para cima com o taco ou a taca
            d.line((x + s * t * .08, 330 - t * .78, x + s * t * .20, 330 - t * 1.06), fill=60 + 18 * i, width=15)
            if i == 0:
                d.line((x + t * .20 - 60, 330 - t * 1.02, x + t * .20 + 120, 330 - t * 1.12), fill=226, width=6)
            elif i == 1:
                a, b = x + s * t * .20, 330 - t * 1.08
                d.polygon([(a - 15, b - 34), (a + 15, b - 34), (a + 5, b), (a - 5, b)], fill=232)
                d.rectangle((a - 11, b, a + 11, b + 6), fill=210)
        d.polygon([(40, 318), (470, 318), (512, 384), (0, 384)], fill=84)
        d.polygon([(40, 318), (470, 318), (474, 326), (36, 326)], fill=44)
        for x in (120, 260, 372, 410):
            d.ellipse((x, 338, x + 18, 354), fill=r.choice((230, 60, 160)))
        folha.paste(graos(im, 10, sem, (1.0, 0.92, 0.78)), (k * w, h))
    return folha


def nuvem(n, celulas, semente):
    """Ruido suave de `celulas` x `celulas` nos, que emenda nas quatro bordas (0 a 255)."""
    r = random.Random(semente)
    k = celulas
    g = [[r.uniform(0, 255) for _ in range(k)] for _ in range(k)]
    im = Image.new("F", (k * 3, k * 3))
    im.putdata([g[j % k][i % k] for j in range(k * 3) for i in range(k * 3)])
    return im.resize((n * 3, n * 3), Image.BICUBIC).crop((n, n, 2 * n, 2 * n))


def cimento():
    """Cimento queimado gasto (2 x 2 m), sem emenda."""
    n = 512
    a, b, c = nuvem(n, 5, 21).load(), nuvem(n, 17, 22).load(), nuvem(n, 200, 23).load()
    im = Image.new("RGB", (n, n))
    p = im.load()
    for y in range(n):
        for x in range(n):
            v = 158 + (a[x, y] - 128) * 0.15 + (b[x, y] - 128) * 0.12 + (c[x, y] - 128) * 0.07
            p[x, y] = (int(v), int(v * 0.985), int(v * 0.945))
    d = ImageDraw.Draw(im)
    r = random.Random(24)
    for _ in range(5):                      # trincas finas, longe das bordas
        x, y, t = r.randint(120, 390), r.randint(120, 390), r.uniform(0, 6.3)
        for _ in range(r.randint(8, 18)):
            t += r.uniform(-0.5, 0.5)
            u, w = x + 9 * math.cos(t), y + 9 * math.sin(t)
            if not (6 < u < n - 6 and 6 < w < n - 6):
                break
            d.line((x, y, u, w), fill=(104, 101, 95))
            x, y = u, w
    for _ in range(26):                     # riscos de arrastar coisa
        x, y, t = r.randint(40, 470), r.randint(40, 470), r.uniform(-0.4, 0.4)
        l = r.randint(12, 60)
        d.line((x, y, x + l * math.cos(t), y + l * math.sin(t)), fill=(176, 173, 165))
    return im.filter(ImageFilter.GaussianBlur(0.4))


def papeis():
    """1024 x 512. Esquerda: caderno espiral aberto (rabiscos e tres frequencias). Direita: planta antiga, sem nomes."""
    im = Image.new("RGB", (1024, 512), (226, 218, 194))
    d = ImageDraw.Draw(im)
    r = random.Random(31)
    grafite = (74, 72, 74)
    for pg in range(2):
        x0 = 256 * pg
        d.rectangle((x0, 0, x0 + 255, 511), fill=(228, 221, 200) if pg else (222, 214, 192))
        for y in range(40, 512, 25):
            d.line((x0 + 8, y, x0 + 248, y), fill=(176, 188, 200))
        d.line((x0 + (30 if pg else 226), 0, x0 + (30 if pg else 226), 511), fill=(206, 150, 140))

    def rabisco(x, y, l, alt=8):
        """linha de letra ilegivel"""
        pts, u = [], x
        while u < x + l:
            if r.random() < 0.16:
                if len(pts) > 1:
                    d.line(pts, fill=grafite, width=2)
                pts, u = [], u + 9
            pts.append((u, y - r.uniform(0, alt)))
            u += r.uniform(3, 6)
        if len(pts) > 1:
            d.line(pts, fill=grafite, width=2)
    f = letra(MAO, 46)
    for i, t in enumerate(("101.37", "104.73", "106.66")):
        y = 34 + i * 104
        d.text((52, y), t, font=f, fill=(52, 50, 54))
        for k in range(3):                  # circulada varias vezes
            e = [r.randint(-5, 5) for _ in range(4)]
            d.ellipse((34 + e[0], y - 6 + e[1], 196 + e[2], y + 58 + e[3]), outline=grafite, width=2)
        rabisco(30, y + 82, 180)
    for y in range(372, 500, 25):
        rabisco(22, y - 3, r.randint(110, 200))
    for y in (62, 87, 112, 137):
        rabisco(296, y - 3, r.randint(120, 190))
    pts = [(292 + i * 2.1, 226 - 34 * math.sin(i * 0.22) * (0.35 + 0.65 * abs(math.sin(i * 0.043)))) for i in range(100)]
    d.line(pts, fill=grafite, width=2)
    d.line((292, 226, 502, 226), fill=grafite)
    for y in range(275, 425, 25):
        rabisco(296, y - 3, r.randint(90, 200))
    for k in range(16):                     # canto riscado com forca
        d.line((420 + r.randint(-6, 6), 448 + k * 3, 492 + r.randint(-6, 6), 440 + k * 3), fill=(92, 90, 92), width=2)
    # planta: papel azulado velho, traco claro
    p = Image.new("RGB", (512, 512), (58, 86, 108))
    q = ImageDraw.Draw(p)
    cl, fr = (196, 208, 206), (122, 146, 158)
    for k in range(0, 512, 32):
        q.line((k, 0, k, 511), fill=(66, 95, 117))
        q.line((0, k, 511, k), fill=(66, 95, 117))
    q.rectangle((20, 20, 491, 491), outline=cl, width=3)
    for a in ((70, 80, 230, 210), (230, 80, 300, 210), (300, 110, 440, 210), (70, 300, 190, 420), (320, 300, 440, 420)):
        q.rectangle(a, outline=cl, width=4)
        q.rectangle((a[0] + 7, a[1] + 7, a[2] - 7, a[3] - 7), outline=fr)
    for a in ((190, 340, 320, 340), (190, 372, 320, 372)):
        q.line(a, fill=cl, width=4)
    for x, y in ((150, 210), (370, 210), (130, 300), (380, 300)):     # portas
        q.rectangle((x - 14, y - 3, x + 14, y + 3), fill=(58, 86, 108))
        q.arc((x - 14, y - 28, x + 42, y + 28), 180, 270, fill=fr, width=2)
    for y, a, b in ((54, 70, 440), (448, 70, 190), (448, 320, 440)):  # cotas sem numero
        q.line((a, y, b, y), fill=fr, width=2)
        for x in (a, b):
            q.line((x - 6, y + 6, x + 6, y - 6), fill=cl, width=2)
    q.rectangle((342, 446 + 14, 484, 484), outline=cl, width=2)
    for k in range(3):
        q.line((350, 466 + 6 * k, 350 + r.randint(60, 120), 466 + 6 * k), fill=fr)
    m = nuvem(512, 7, 33).convert("L")
    p = Image.composite(p, Image.new("RGB", p.size, (120, 122, 104)), m.point(lambda v: 160 + v * 95 // 255))
    q = ImageDraw.Draw(p)
    for k in (170, 341):                    # dobras
        q.line((k, 0, k, 511), fill=(136, 146, 142), width=2)
    q.line((0, 256, 511, 256), fill=(136, 146, 142), width=2)
    im.paste(p, (512, 0))
    return im


def arquivo(nome):
    os.makedirs(PASTA, exist_ok=True)
    c = os.path.join(PASTA, nome)
    if not os.path.exists(c) or os.path.getmtime(c) < os.path.getmtime(os.path.abspath(__file__)):
        {"fotos.jpg": fotos, "avisos.jpg": avisos, "azulejo.jpg": azulejo, "ladrilho.jpg": ladrilho, "jogos.jpg": jogos, "escala.jpg": escala, "cimento.jpg": cimento, "papeis.jpg": papeis}[nome]().save(c, quality=88)
    return c


if __name__ == "__main__":
    for n in ("fotos", "avisos", "azulejo", "ladrilho", "escala", "jogos", "cimento", "papeis"):
        print(arquivo(n + ".jpg"))
