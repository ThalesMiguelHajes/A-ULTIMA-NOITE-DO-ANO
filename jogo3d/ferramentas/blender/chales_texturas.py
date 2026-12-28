"""Desenha (PIL) a folha de papeis e fotos dos chales. Vai embutida nos GLB. REG diz onde esta cada coisa (x, y, l, a), em pixels de 1024."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import arq_texturas
from arq_texturas import CAL, CAL_I, MAO, araucaria, graos, letra, pessoa, serra

T = 1024
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
REG = {
    "bilhete": (0, 0, 190, 240), "letra": (194, 0, 190, 240), "contagem": (388, 0, 190, 240), "laudo": (582, 0, 190, 240), "lista": (776, 0, 200, 290),
    "reserva": (0, 244, 190, 250), "carta": (194, 244, 190, 250), "hospital": (388, 244, 190, 250), "timbrado": (582, 244, 190, 250), "recibo": (776, 294, 110, 236), "pilhas": (890, 294, 120, 170),
    "postal": (0, 500, 260, 180), "postal_verso": (264, 500, 260, 180), "retrato": (528, 500, 150, 180), "etiqueta_foto": (682, 500, 130, 56), "etiqueta_jantar": (682, 560, 130, 56),
    "etiqueta_frio": (682, 620, 130, 56), "etiqueta_vazia": (816, 534, 200, 100), "mostrador": (816, 640, 200, 84),
    "p1": (0, 690, 130, 156), "p2": (134, 690, 130, 156), "p3": (268, 690, 130, 156), "p4": (402, 690, 130, 156), "p5": (536, 690, 130, 156),
    "quadro1": (0, 852, 260, 168), "quadro2": (264, 852, 260, 168), "quadro3": (528, 852, 260, 168), "guitarra": (820, 740, 200, 270),
}


def folha():
    im = Image.new("RGB", (T, T), (225, 216, 192))
    d = ImageDraw.Draw(im)
    r = random.Random(41)

    def papel(nome, cor=(233, 225, 203), pauta=0):
        x, y, l, a = REG[nome]
        d.rectangle((x, y, x + l, y + a), fill=cor)
        for k in range(pauta, a, pauta or 9999):
            d.line((x + 6, y + k, x + l - 6, y + k), fill=tuple(int(c * 0.86) for c in cor))
        return x, y, l, a

    def mao(x, y, txt, t=20, cor=(44, 48, 84), inc=1.0):
        for k, li in enumerate(txt.split("\n")):
            d.text((x + r.uniform(-1.5, 1.5), y + k * t * 1.18), li, font=letra(MAO, t), fill=cor)

    x, y, l, a = papel("bilhete", (238, 226, 198), 24)
    mao(x + 14, y + 20, "Pro meu filho.\n\nToca alto.\nDepois das dez,\ntoca baixo.\nMas toca.\n\n        Mãe", 23)
    x, y, l, a = papel("letra", (230, 226, 214), 22)
    mao(x + 12, y + 12, "A. (não mostrar)\n\nEla ri antes da piada\ne eu perco o tempo\nda música inteira\n", 20, (40, 40, 44))
    mao(x + 12, y + 140, "refrão ???\nrima com Agnes:\nnada", 20, (120, 40, 36))
    d.line((x + 12, y + 151, x + 92, y + 153), fill=(120, 40, 36), width=2)
    x, y, l, a = papel("contagem", (228, 230, 222), 20)
    mao(x + 12, y + 8, "18h16", 18)
    for k in range(9):
        yy = y + 36 + k * 21
        for g in (0, 1):
            for i in range(3):
                xx = x + 16 + g * 84 + i * 11 + r.uniform(-1, 1)
                d.line((xx, yy, xx + r.uniform(-2, 2), yy + 14), fill=(44, 48, 84), width=3)
        d.line((x + 56, yy + 8, x + 88, yy + 8), fill=(150, 60, 50), width=2)
    x, y, l, a = papel("laudo", (240, 238, 230))
    d.text((x + 14, y + 14), "LAUDO TÉCNICO", font=letra(CAL, 17), fill=(50, 50, 50))
    for k in range(13):
        w = r.uniform(0.6, 1.0) * (l - 28)
        d.line((x + 14, y + 46 + k * 14, x + 14 + w, y + 46 + k * 14), fill=(140, 138, 132), width=4)
    d.line((x + 12, y + 46 + 7 * 14 + 7, x + l - 16, y + 46 + 7 * 14 + 5), fill=(170, 40, 34), width=3)
    d.line((x + 12, y + 46 + 7 * 14 + 10, x + l - 30, y + 46 + 7 * 14 + 9), fill=(170, 40, 34), width=3)
    x, y, l, a = papel("lista", (240, 228, 204), 27)
    mao(x + 14, y + 6, "Quem vem", 25, (120, 40, 60))
    for k, n in enumerate(("Gustavo", "Kaio", "Leroy", "Caio (amendoim!)", "Agnes", "Kim", "eu")):
        mao(x + 34, y + 40 + k * 29, n, 23)
        d.line((x + 14, y + 56 + k * 29, x + 19, y + 62 + k * 29, x + 29, y + 48 + k * 29), fill=(60, 110, 70), width=3)
    yy = y + 40 + 7 * 29                       # o oitavo nome, escrito por cima de um apagado
    d.ellipse((x + 30, yy, x + 150, yy + 28), fill=(222, 208, 182))
    for k in range(26):
        xx = x + 36 + k * 4
        d.line((xx, yy + 16 + 5 * math.sin(k * 1.7), xx + 4, yy + 16 + 5 * math.sin(k * 1.7 + 1.7)), fill=(70, 72, 100), width=3)
    x, y, l, a = papel("reserva", (244, 242, 236))
    d.text((x + 14, y + 12), "Pousada Vale do Cedro", font=letra(CAL, 16), fill=(60, 80, 62))
    d.text((x + 14, y + 38), "RESERVA CONFIRMADA\n19 de dezembro, 17h40", font=letra(CAL, 13), fill=(60, 60, 60), spacing=5)
    for k in range(4):
        d.line((x + 14, y + 86 + k * 13, x + 14 + r.uniform(.6, .95) * 160, y + 86 + k * 13), fill=(150, 148, 142), width=3)
    d.rectangle((x + 10, y + 144, x + l - 10, y + 212), outline=(120, 40, 60), width=2)
    d.text((x + 16, y + 150), "Recomendação de\num hóspede:\n(sem assinatura)", font=letra(CAL_I, 15), fill=(60, 60, 60), spacing=4)
    mao(x + 118, y + 214, "quem??", 22, (120, 40, 60))
    x, y, l, a = papel("carta", (246, 232, 214), 21)
    mao(x + 12, y + 12, "Helena,\n\nquando você achar que\nesta gente toda cansa,\nlê isto de novo.\nVocê esperou a vida\ninteira por uma mesa\ncheia.\n\n        Helena", 18, (120, 40, 60))
    x, y, l, a = papel("hospital", (232, 238, 236))
    d.text((x + 12, y + 10), "VISITANTE  4º andar", font=letra(CAL, 16), fill=(40, 90, 110))
    for k in range(28):
        cx, cy = x + 26 + (k % 7) * 23, y + 56 + (k // 7) * 30
        d.rectangle((cx - 9, cy - 10, cx + 10, cy + 12), outline=(150, 170, 172))
        if k < 25:
            d.line((cx - 5, cy - 4, cx + 6, cy + 7), fill=(40, 90, 110), width=3)
            d.line((cx + 6, cy - 4, cx - 5, cy + 7), fill=(40, 90, 110), width=3)
    mao(x + 22, y + 178, "abriu o olho!!!", 27, (180, 60, 60))
    x, y, l, a = papel("timbrado", (240, 234, 216))
    araucaria(d, x + 95, y + 62, 46, (70, 96, 72))
    d.text((x + 95, y + 78), "Pousada Vale do Cedro", font=letra(CAL, 15), fill=(70, 96, 72), anchor="mm")
    d.line((x + 40, y + 92, x + 150, y + 92), fill=(70, 96, 72))
    x, y, l, a = papel("recibo", (244, 242, 236))
    d.text((x + 55, y + 10), "AUTO POSTO\nSERRA ABAIXO", font=letra(CAL, 12), fill=(60, 60, 60), anchor="ma", align="center")
    for k in range(8):
        d.line((x + 8, y + 56 + k * 13, x + 8 + r.uniform(.4, .65) * 94, y + 56 + k * 13), fill=(120, 120, 118), width=3)
        d.line((x + 84, y + 56 + k * 13, x + 102, y + 56 + k * 13), fill=(120, 120, 118), width=3)
    d.text((x + 8, y + 170), "MANUAL   1,00", font=letra(MONO, 11), fill=(50, 50, 50))
    d.text((x + 8, y + 188), "SACOLA   0,10", font=letra(MONO, 11), fill=(50, 50, 50))
    x, y, l, a = papel("pilhas", (196, 62, 48))                                # cartela de pilhas miudas: seis lugares, duas faltando
    d.rectangle((x, y, x + l, y + 34), fill=(236, 200, 60))
    d.text((x + 60, y + 17), "LR44", font=letra(CAL, 24), fill=(60, 30, 26), anchor="mm")
    for k in range(6):
        cx, cy = x + 34 + (k % 2) * 52, y + 58 + (k // 2) * 38
        d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=(206, 208, 206) if k not in (4, 5) else (92, 30, 26))
        d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=(226, 228, 226) if k not in (4, 5) else (70, 24, 22))

    # cartao-postal: cidade a beira de um rio, de noite, com ponte
    x, y, l, a = REG["postal"]
    for k in range(a):
        d.line((x, y + k, x + l, y + k), fill=(24 + k // 5, 32 + k // 4, 70 + k // 3))
    for k in range(30):
        w, h = r.randint(7, 17), r.randint(22, 82)
        xx = x + k * 9 - 3
        d.rectangle((max(x, xx), y + 112 - h, min(x + l, xx + w), y + 112), fill=(18, 22, 44))
        for j in range(h // 9):
            if r.random() < .6 and x < xx + 2 < x + l - 4:
                d.rectangle((xx + 2, y + 114 - h + j * 9, xx + 5, y + 117 - h + j * 9), fill=(244, 204, 120))
    d.line((x, y + 122, x + l, y + 116), fill=(210, 190, 140), width=4)
    for k in range(22):
        xx = x + 6 + k * 12
        d.line((xx, y + 126, xx + r.uniform(-3, 3), y + 126 + r.uniform(14, 48)), fill=(196, 160, 96), width=2)
    d.rectangle((x, y, x + l - 1, y + a - 1), outline=(240, 236, 224), width=7)
    x, y, l, a = papel("postal_verso", (238, 232, 216))
    d.line((x + 150, y + 14, x + 150, y + 166), fill=(150, 146, 134), width=2)
    d.rectangle((x + 208, y + 12, x + 246, y + 58), fill=(90, 130, 150), outline=(240, 240, 236), width=3)
    for k in range(4):
        d.line((x + 162, y + 92 + k * 20, x + 246, y + 92 + k * 20), fill=(150, 146, 134))
    mao(x + 12, y + 18, "Kim,\nvocê disse que\nvinha no Natal.\nQual Natal?\n\nVolta inteiro.", 20)
    # retrato dobrado: dois homens de farda sem insignia, um rindo
    x, y, l, a = REG["retrato"]
    g = Image.new("L", (l, a), 150)
    gd = ImageDraw.Draw(g)
    serra(gd, l, 96, 40, 110, 5)
    gd.rectangle((0, 120, l, a), fill=92)
    pessoa(gd, 52, 172, 128, 48)
    pessoa(gd, 96, 174, 122, 66)
    g = graos(g, 10, 5)
    im.paste(g, (x, y))
    d.line((x + 74, y, x + 78, y + a), fill=(236, 226, 204), width=3)
    for n, t in (("foto", "FOTO"), ("jantar", "JANTAR"), ("frio", "SE ESFRIAR")):
        x, y, l, a = papel("etiqueta_" + n, (244, 236, 210))
        d.ellipse((x + 5, y + 21, x + 17, y + 33), fill=(120, 96, 70))
        d.text((x + 72, y + 28), t, font=letra(CAL, 24 if len(t) < 8 else 17), fill=(110, 46, 92), anchor="mm")
    x, y, l, a = papel("etiqueta_vazia", (214, 204, 176))
    d.rectangle((x + 6, y + 6, x + l - 7, y + a - 7), outline=(120, 96, 70), width=3)
    d.text((x + 16, y + 14), "NOME", font=letra(CAL, 17), fill=(120, 96, 70))
    d.line((x + 18, y + 72, x + l - 20, y + 72), fill=(120, 96, 70), width=2)
    d.ellipse((x + 50, y + 40, x + 150, y + 70), fill=(205, 194, 164))
    x, y, l, a = REG["mostrador"]
    d.rectangle((x, y, x + l, y + a), fill=(16, 6, 6))
    d.text((x + l // 2, y + a // 2), "17:40", font=letra(MONO, 60), fill=(255, 44, 30), anchor="mm")

    # polaroides da viagem. Rostos sem detalhe, como toda foto pequena vista de longe
    cenas = [((112, 138, 150), (70, 92, 64), 3), ((156, 120, 84), (84, 58, 40), 2), ((96, 104, 118), (58, 66, 60), 5), ((170, 150, 110), (96, 78, 56), 1), ((60, 66, 84), (40, 44, 48), 0)]
    roupas = [(160, 70, 60), (60, 84, 120), (110, 120, 76), (150, 110, 150), (190, 160, 90)]
    for k, (ceu_, chao, n) in enumerate(cenas):
        x, y, l, a = REG["p%d" % (k + 1)]
        d.rectangle((x, y, x + l, y + a), fill=(240, 236, 226))
        f = Image.new("RGB", (l - 18, 106), ceu_)
        fd = ImageDraw.Draw(f)
        fd.rectangle((0, 72, l, 106), fill=chao)
        if k == 0:
            fd.polygon([(20, 74), (20, 40), (50, 22), (80, 40), (80, 74)], fill=(96, 66, 46))
        if k == 4:                              # a varanda, sem ninguem: alguem tremeu na hora
            fd.rectangle((14, 34, 98, 74), fill=(84, 62, 46))
            fd.rectangle((44, 42, 60, 74), fill=(230, 186, 110))
        for i in range(n):
            cx = (i + 1) * (l - 18) / (n + 1)
            fd.ellipse((cx - 7, 40, cx + 7, 56), fill=(200, 160, 130))
            fd.pieslice((cx - 8, 37, cx + 8, 55), 180, 360, fill=(44, 34, 30))
            fd.polygon([(cx - 12, 106), (cx - 11, 60), (cx, 55), (cx + 11, 60), (cx + 12, 106)], fill=roupas[(i + k) % 5])
        im.paste(f.filter(ImageFilter.GaussianBlur(0.8 if k < 4 else 2.2)), (x + 9, y + 9))
        mao(x + 12, y + 122, ("chegamos!", "eles dois", "todos", "Gu dormindo", "?")[k], 21, (120, 40, 60))
    # tres quadrinhos da pousada
    for k, (c0, c1, s) in enumerate((((150, 166, 176), (92, 112, 96), 7), ((196, 160, 120), (92, 74, 60), 12), ((120, 136, 150), (62, 82, 88), 21))):
        x, y, l, a = REG["quadro%d" % (k + 1)]
        f = Image.new("RGB", (l, a), c0)
        fd = ImageDraw.Draw(f)
        rr = random.Random(s)
        for j in range(3):
            t = j / 2
            cor = tuple(int(c0[i] + (c1[i] - c0[i]) * (0.35 + 0.65 * t)) for i in range(3))
            pts = [(xx, 60 + 34 * j + 16 * math.sin(xx / 43 + s + j * 2) + rr.uniform(-3, 3)) for xx in range(0, l + 8, 8)]
            fd.polygon([(0, a), *pts, (l, a)], fill=cor)
        for j in range(4 if k != 2 else 1):
            araucaria(fd, 30 + j * 64 + rr.randint(-12, 12), 150 - rr.randint(0, 20), rr.randint(60, 96), tuple(int(c * 0.55) for c in c1))
        im.paste(f.filter(ImageFilter.GaussianBlur(1.1)), (x, y))
    # adesivos do estojo da guitarra
    x, y, l, a = REG["guitarra"]
    d.rectangle((x, y, x + l, y + a), fill=(26, 25, 26))
    for t, px, py, c, g in (("NÃO MEXE", 100, 40, (222, 214, 190), 0), ("ok, mexe", 118, 74, (190, 70, 60), 0), ("TOCA BAIXO", 96, 140, (90, 140, 150), 0), ("!!!", 60, 200, (220, 180, 70), 0)):
        w = 16 * len(t) * 0.36 + 16
        d.rounded_rectangle((x + px - w, y + py - 15, x + px + w, y + py + 15), 6, fill=c)
        d.text((x + px, y + py), t, font=letra(CAL, 22), fill=(28, 26, 26), anchor="mm")
    return im.filter(ImageFilter.GaussianBlur(0.35))


arq_texturas.chales = folha
_antes = arq_texturas.arquivo


def _arquivo(nome):
    if nome != "chales.jpg":
        return _antes(nome)
    import os
    os.makedirs(arq_texturas.PASTA, exist_ok=True)
    c = os.path.join(arq_texturas.PASTA, nome)
    folha().save(c, quality=86)
    return c


arq_texturas.arquivo = _arquivo
