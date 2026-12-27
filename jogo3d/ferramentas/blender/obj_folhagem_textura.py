"""Atlas unico de folhas do exterior: texturas/folhagem.png (1024 px, com recorte).

Recorta ramos das texturas CC0 que ja estao em externos/ (samambaia e abeto do Poly Haven, arbustos do Yughues;
veja externos/ORIGEM.md) e monta com eles moitas, araucarias de longe, rosetas e touceiras. Capim, flor e folha
de hortensia sao desenhados aqui. O obj_mata.py usa RECORTES para as UV.
uso: python obj_folhagem_textura.py
"""
import math
import os
import random

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", ".."))
L = 1024
# nome: (x, y, largura, altura) em pixels, y para baixo
RECORTES = {
    "massa_a": (0, 0, 512, 384), "massa_b": (512, 0, 512, 384),
    "pinheiro_a": (0, 384, 240, 512), "pinheiro_b": (240, 384, 200, 512),
    "fronde_a": (440, 384, 88, 512), "fronde_b": (528, 384, 72, 512),
    "ramo": (600, 384, 212, 256), "touceira": (812, 384, 212, 256),
    "capim": (600, 640, 212, 256), "roseta": (812, 640, 212, 256),
    "grimpa": (0, 896, 256, 128), "flor": (256, 896, 128, 128), "folha": (384, 896, 96, 128),
    "miuda": (480, 896, 288, 128), "relva": (768, 896, 256, 128),
}
E = 2                                   # desenha no dobro e reduz


def montar():
    import numpy as np
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    ext = os.path.join(RAIZ, "externos")
    abre = lambda *p: Image.open(os.path.join(ext, *p)).convert("RGBA")
    arb = abre("arbustos", "arbustos_arbusto_b_cor.png")
    arb2 = abre("arbustos", "arbustos_arbusto_a_cor.png")
    sam = abre("samambaias_chao", "samambaias_chao_samambaia_cor.png")
    abeto = abre("araucaria", "araucaria_galho_abeto_cor.png")
    rnd = random.Random(12)

    def recorta(im, caixa):
        im = im.crop(caixa)
        # so o maior pedaco: as texturas originais tem lascas soltas em volta
        a = np.asarray(im.getchannel("A")) > 90
        falta, melhor = a.copy(), None
        while falta.sum() > (0 if melhor is None else melhor.sum()):
            y, x = np.argwhere(falta)[0]
            q = np.zeros_like(a)
            q[y, x] = True
            while True:
                g = q.copy()
                for _ in range(6):
                    g[1:] |= g[:-1]
                    g[:-1] |= g[1:]
                    g[:, 1:] |= g[:, :-1]
                    g[:, :-1] |= g[:, 1:]
                    g &= a
                if g.sum() == q.sum():
                    break
                q = g
            falta &= ~q
            if melhor is None or q.sum() > melhor.sum():
                melhor = q
        v = np.asarray(im).copy()
        v[..., 3] = np.where(melhor, 255, 0)
        m = Image.fromarray(v, "RGBA")
        return m.crop(m.getchannel("A").getbbox())

    def tinge(im, cor, forca=.6, luz=1.0):
        """puxa para uma cor media, guardando o claro e escuro do original"""
        v = np.asarray(im).astype(float)
        rgb, a = v[..., :3], v[..., 3:]
        g = rgb.mean(-1, keepdims=True)
        m = (g * (a > 128)).sum() / max(1, (a > 128).sum())
        rgb = rgb * (1 - forca) + (g / m) * np.array(cor, float) * forca
        return Image.fromarray(np.concatenate([np.clip(rgb * luz, 0, 255), a], -1).astype("uint8"), "RGBA")

    folha = tinge(recorta(arb, (290, 150, 512, 505)), (74, 100, 62), .8, 1.0)
    folha2 = tinge(recorta(arb2, (0, 0, 512, 330)), (82, 102, 56), .8)
    fr = [tinge(recorta(sam, c), (88, 118, 58), .55, 1.05) for c in ((40, 50, 125, 490), (155, 8, 235, 395), (270, 8, 342, 240))]
    gal = [tinge(recorta(abeto, c), (66, 92, 62), .6, 1.05) for c in ((0, 0, 490, 512), (520, 0, 1000, 512))]

    def luz(im, k):
        b = Image.merge("RGB", im.split()[:3]).point(lambda v: min(255, int(v * k)))
        return Image.merge("RGBA", (*b.split(), im.getchannel("A")))

    def cola(tela, im, x, y, tam, ang, k=1.0):
        """ramo com o pe em (x, y), crescendo na direcao ang (0 = para cima, graus horarios)"""
        s = tam / im.height
        q = im.resize((max(2, int(im.width * s)), max(2, int(tam))), Image.LANCZOS)
        d = int(tam * 2 + q.width)
        f = Image.new("RGBA", (d, d))
        f.paste(q, ((d - q.width) // 2, d // 2 - q.height))
        f = luz(f.rotate(-ang, Image.BICUBIC), k)
        px, py = int(x - d / 2), int(y - d / 2)
        x0, y0 = max(0, px), max(0, py)
        x1, y1 = min(tela.width, px + d), min(tela.height, py + d)
        if x1 > x0 and y1 > y0:
            tela.alpha_composite(f.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))

    def tela(nome):
        x, y, w, h = RECORTES[nome]
        return Image.new("RGBA", (w * E, h * E)), w * E, h * E

    def massa(nome, ramos, tufos, semente, pes=()):
        """moita: varios tufos redondos, cada um claro em cima e escuro embaixo, de tras para a frente"""
        t, w, h = tela(nome)
        r = random.Random(semente)
        # miolo escuro para nao ver buraco no meio
        mi = Image.new("L", (w, h))
        d = ImageDraw.Draw(mi)
        for cx, cy, ra in tufos:
            d.ellipse([(cx - ra * .78) * w, cy * h - ra * .78 * w, (cx + ra * .78) * w, cy * h + ra * .78 * w], fill=255)
        d.ellipse([w * .08, h * .72, w * .92, h * 1.5], fill=255)
        mi = mi.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 128 else 0)
        t.paste(Image.new("RGBA", (w, h), (34, 46, 34, 255)), (0, 0), mi)
        for cx, cy, ra in tufos:
            n = int(105 * (ra / .2) ** 1.2)
            for i in range(n):
                q = i / n                                    # primeiro a borda de tras, por fim o meio claro
                a = r.uniform(-115, 115) if q < .6 else r.uniform(-150, 150)
                di = ra * w * (r.uniform(.45, .80) if q < .6 else r.uniform(0, .72))
                x, y = cx * w + math.sin(math.radians(a)) * di, cy * h - math.cos(math.radians(a)) * di * .9
                alto = (cy * h - y) / (ra * w)               # -1 a 1 dentro do tufo
                k = .60 + .55 * alto + .24 * (1 - y / h) + r.uniform(-.10, .10)
                cola(t, r.choice(ramos), x, y, ra * w * r.uniform(.50, .80), a * .8 + r.uniform(-30, 30), max(.28, k))
        for i in range(40 if pes else 0):
            x = w * r.uniform(.12, .88)
            cola(t, r.choice(pes), x, h * 1.0, h * r.uniform(.24, .42), (x / w - .5) * 90 + r.uniform(-32, 32), r.uniform(.5, .95))
        return t

    pecas = {}
    pecas["massa_a"] = massa("massa_a", [folha, folha, folha2], [(.50, .42, .19), (.27, .55, .16), (.74, .53, .17), (.13, .74, .10), (.88, .74, .10), (.42, .68, .17), (.62, .72, .17), (.28, .82, .13), (.78, .83, .13)], 3, fr)
    pecas["massa_b"] = massa("massa_b", [folha2, folha, folha2], [(.34, .36, .16), (.60, .50, .18), (.80, .62, .13), (.17, .62, .13), (.45, .68, .17), (.70, .78, .14), (.27, .82, .14), (.88, .82, .09), (.11, .84, .08)], 5, fr)

    def araucaria(nome, coroas, semente, tronco):
        t, w, h = tela(nome)
        d = ImageDraw.Draw(t)
        r = random.Random(semente)
        cx, topo = w * .5, h * .075
        d.polygon([(cx - tronco * w, h), (cx + tronco * w, h), (cx + tronco * w * .45, topo), (cx - tronco * w * .45, topo)], fill=(74, 66, 58, 255))
        for y, alc, sobe, q, tam in coroas:
            for i in range(q):
                c = math.cos(math.pi * (i + .5) / q + r.uniform(-.1, .1))     # bracos em volta, vistos de lado
                xe, ye = cx + c * alc * w, (y - sobe * abs(c) ** .7) * h + r.uniform(-.008, .008) * h
                pts = [(cx, y * h), (cx + c * alc * w * .55, (y + .004) * h), (xe, ye)]
                d.line(pts, fill=(58, 52, 46, 255), width=max(3, int(w * .012)))
                for j in range(15):
                    a = -100 + 200 * (j + r.random()) / 15
                    cola(t, r.choice(gal), xe + r.uniform(-.2, .2) * tam * w, ye + tam * w * .12, tam * w * r.uniform(.55, .85), a, (.5 + .42 * math.cos(math.radians(a))) * r.uniform(.85, 1.1))
        return t
    pecas["pinheiro_a"] = araucaria("pinheiro_a", [(.30, .20, .02, 3, .13), (.235, .37, .085, 7, .17), (.185, .33, .085, 7, .17), (.14, .22, .06, 5, .16), (.10, .07, .03, 3, .15)], 4, .026)
    pecas["pinheiro_b"] = araucaria("pinheiro_b", [(.50, .16, .0, 2, .12), (.38, .27, .04, 5, .16), (.30, .36, .07, 6, .18), (.23, .34, .075, 6, .19), (.165, .25, .06, 5, .18), (.11, .08, .03, 3, .17)], 9, .030)

    for nome, k in (("fronde_a", 0), ("fronde_b", 1)):
        t, w, h = tela(nome)
        t.alpha_composite(fr[k].resize((w - 8, h - 8), Image.LANCZOS), (4, 4))
        pecas[nome] = t
    t, w, h = tela("ramo")
    for x, y, tam, a, k in ((.5, .98, .90, 0, .75), (.47, .86, .50, -50, .85), (.53, .86, .50, 50, .8), (.5, .62, .46, -22, .95), (.52, .58, .46, 24, 1.05)):
        cola(t, folha, w * x, h * y, h * tam, a, k)
    pecas["ramo"] = t
    t, w, h = tela("touceira")                    # samambaia inteira, de lado
    for i in range(26):
        q = i / 26
        a = rnd.uniform(-88, 88) if q < .55 else rnd.uniform(-58, 58)
        cola(t, rnd.choice(fr), w * (.5 + a / 1400), h * .97, h * rnd.uniform(.50, .60 + .32 * math.cos(math.radians(a))), a * .82, .55 + .5 * q)
    pecas["touceira"] = t
    t, w, h = tela("roseta")                      # tufo da araucaria visto de baixo ou de cima
    for v in (0, 1):
        for i in range(17):
            cola(t, rnd.choice(gal), w * .5, h * .5, w * (.47 - .10 * v) * rnd.uniform(.85, 1.08), i * 360 / 17 + v * 11, .62 + .38 * v)
    pecas["roseta"] = t
    t, w, h = tela("grimpa")                      # o mesmo tufo de lado: leque achatado
    for i in range(44):
        a = -98 + 196 * rnd.random()
        x = .5 + rnd.uniform(-.22, .22) + a / 900
        cola(t, rnd.choice(gal), w * x, h * rnd.uniform(.72, .90), w * rnd.uniform(.20, .32), a, .45 + .5 * i / 44 * (1.15 - abs(a) / 160))
    pecas["grimpa"] = t

    def laminas(nome, n, alto, larg, curva):
        t, w, h = tela(nome)
        d = ImageDraw.Draw(t)
        for i in range(n):
            q = i / n
            x0 = w * (.5 + rnd.uniform(-larg, larg))
            a = rnd.uniform(-1, 1)
            hh = h * alto * rnd.uniform(.55, 1) * (1 - .25 * abs(a))
            e = w * rnd.uniform(.009, .016)
            k = .5 + .55 * q
            c = rnd.choice([(116, 126, 66), (96, 116, 60), (142, 136, 82), (128, 118, 74)])
            lado = []
            for j in range(9):
                s = j / 8
                x, y = x0 + a * curva * w * s ** 1.9, h - hh * (s - .22 * abs(a) * s ** 3)
                lado.append((x, y, e * (1 - s) ** .7 + .8))
            d.polygon([(x - g, y) for x, y, g in lado] + [(x + g, y) for x, y, g in lado[::-1]], fill=tuple(int(v * k) for v in c) + (255,))
            d.line([(x + g * .3, y) for x, y, g in lado[:-1]], fill=tuple(min(255, int(v * k * 1.22)) for v in c) + (255,), width=2)
        return t
    pecas["capim"] = laminas("capim", 64, .97, .13, .44)
    pecas["relva"] = laminas("relva", 120, .92, .40, .12)
    pecas["miuda"] = massa("miuda", [folha, folha2, fr[2]], [(.5, .55, .13), (.28, .72, .11), (.72, .70, .12), (.12, .86, .07), (.88, .86, .07), (.42, .86, .11), (.62, .88, .10)], 8, fr[2:])

    t, w, h = tela("flor")                        # bola de florzinhas; a cor vem do vertice
    d = ImageDraw.Draw(t)
    pts = []
    for i in range(300):
        a, q = i * 2.39996, math.sqrt((i + .5) / 300)
        pts.append((w * .5 + math.cos(a) * q * w * .455, h * .5 + math.sin(a) * q * h * .455, q))
    d.ellipse([w * .07, h * .07, w * .93, h * .93], fill=(120, 122, 150, 255))
    rnd.shuffle(pts)
    for x, y, q in pts:
        f, k, e = rnd.random() * 1.6, rnd.uniform(.80, 1.0), w * rnd.uniform(.030, .040)
        for j in range(4):
            a = f + j * math.pi / 2
            px, py = x + math.cos(a) * e * .78, y + math.sin(a) * e * .78
            c = k * rnd.uniform(.94, 1.0)
            d.ellipse([px - e * .72, py - e * .72, px + e * .72, py + e * .72], fill=(int(236 * c), int(238 * c), int(255 * c), 255), outline=(150, 152, 190, 255))
        d.ellipse([x - e * .2, y - e * .2, x + e * .2, y + e * .2], fill=(186, 190, 170, 255))
    pecas["flor"] = t
    t, w, h = tela("folha")                       # folha de hortensia: oval serrilhada, nervuras claras
    d = ImageDraw.Draw(t)
    larg = lambda s: .47 * math.sin(math.pi * min(1, s ** .8)) ** .85
    n = 40
    borda = [(larg(i / n) * (1 if i % 2 else .93), i / n) for i in range(n + 1)]
    P = lambda x, s: (w * (.5 + x), h * (.985 - .97 * s))
    d.polygon([P(x, s) for x, s in borda] + [P(-x, s) for x, s in borda[::-1]], fill=(78, 104, 56, 255))
    for i in range(1, 9):
        s = i / 10
        for m in (-1, 1):
            f = min(.97, s + .16)
            d.polygon([P(0, s), P(m * larg(f) * .86, f), P(m * larg(min(1, f + .05)) * .6, f + .02), P(0, s + .055)], fill=(92, 120, 66, 255))
            d.line([P(0, s), P(m * larg(f) * .88, f)], fill=(132, 152, 96, 255), width=3)
    d.line([P(0, 0), P(0, .97)], fill=(150, 166, 112, 255), width=5)
    pecas["folha"] = t

    atlas = Image.new("RGBA", (L, L))
    for nome, t in pecas.items():
        x, y, w, h = RECORTES[nome]
        q = np.asarray(t.resize((w, h), Image.BOX)).astype(float) / 255
        pre = Image.fromarray((np.concatenate([q[..., :3] * q[..., 3:], q[..., 3:]], -1) * 255).astype("uint8"), "RGBA")
        # margem transparente de 2 px, menos no pe das plantas
        g = np.asarray(pre).copy()
        g[:2], g[:, :2], g[:, -2:] = 0, 0, 0
        if nome in ("roseta", "flor", "folha"):
            g[-2:] = 0
        atlas.paste(Image.fromarray(g, "RGBA"), (x, y))
    # a cor escorre para fora do recorte, para os mipmaps nao criarem halo
    v = np.asarray(atlas).astype(float) / 255
    a = v[..., 3:]
    soma, peso = v[..., :3].copy(), a.copy()
    for raio in (1, 2, 4, 8, 16, 32, 64):
        im = [np.asarray(Image.fromarray((c * 255).astype("uint8")).filter(ImageFilter.BoxBlur(raio))).astype(float) / 255 for c in (*np.moveaxis(v[..., :3], -1, 0), a[..., 0])]
        f = (peso < .02)[..., 0] & (im[3] > .015)
        for k in range(3):
            soma[..., k][f] = im[k][f]
        peso[..., 0][f] = im[3][f]
    rgb = soma / np.maximum(peso, 1e-3)
    # folha fina some nos mipmaps: engorda um pouco o alfa
    al = Image.fromarray((a[..., 0] * 255).astype("uint8"))
    gordo = ImageChops.lighter(al, al.filter(ImageFilter.GaussianBlur(1.2)).point(lambda q: min(255, int(q * 1.25))))
    fim = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8"), "RGB")
    fim.putalpha(gordo)
    fim.save(os.path.join(RAIZ, "texturas", "folhagem.png"), optimize=True)
    print("folhagem.png", os.path.getsize(os.path.join(RAIZ, "texturas", "folhagem.png")) // 1024, "KB")


if __name__ == "__main__":
    montar()
