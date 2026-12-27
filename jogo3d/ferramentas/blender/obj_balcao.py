"""Objetos pequenos do balcão: livro de hóspedes, caneca, vaso de flores secas e sineta."""
import math
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obj_texturas  # noqa: E402
from obj_comum import Peca, exportar, material, mover, nova_cena, rot  # noqa: E402

LAT, PRE = 'mat_latao', 'mat_preto'
FONTE = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'


def livro():
    nova_cena()
    tmp = os.path.join(tempfile.gettempdir(), 'livro_hospedes.png')
    obj_texturas.livro(tmp)
    couro = material('mat_cor_couro', '#5a1f1b', .55)
    paginas = material('mat_cor_paginas', rugosidade=.9, imagem=tmp)
    p = Peca('livro_hospedes')
    MX, MZ = .215, .151               # meia largura e meia profundidade das folhas
    for s in (-1, 1):
        p.caixa((s * .117, .004, 0), (.222, .008, .322), couro, .003)
    p.caixa((0, .003, 0), (.03, .006, .322), couro)
    def alt(t):                       # perfil do miolo aberto, da dobra (0) até a borda (1)
        return .012 + .021 * math.sin(math.pi * min(1, t * 2.6) / 2) ** .8 - .012 * t ** 2.2
    ts = [0, .03, .08, .16, .28, .44, .62, .82, 1]
    for s in (-1, 1):
        v, f, uv = [], [], []
        for t in ts:
            for z in (MZ, -MZ):
                v.append((s * t * MX, alt(t), z))
        for i in range(len(ts) - 1):
            a, b = 2 * i, 2 * i + 2
            q = (a, b, b + 1, a + 1) if s > 0 else (b, a, a + 1, b + 1)
            f.append(q)
            uv.append([(.5 + v[k][0] / MX * .5, 0 if k % 2 == 0 else 1) for k in q])
        p._juntar(v, f, paginas, uvs=uv, recalcular=False)
        # laterais do bloco de folhas
        for z, sentido in ((MZ, 1), (-MZ, -1)):
            pts = [(s * t * MX, alt(t), z) for t in ts] + [(s * MX, .007, z), (0, .007, z)]
            ordem = list(range(len(pts)))
            if s * sentido > 0:
                ordem.reverse()
            p._juntar(pts, [ordem], 'mat_papel', recalcular=False)
        b = [(s * MX, .007, MZ), (s * MX, .007, -MZ), (s * MX, alt(1), -MZ), (s * MX, alt(1), MZ)]
        p._juntar(b, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 'mat_papel', recalcular=False)
    # fita marcadora saindo pela frente
    fita = [(.004, alt(.02) + .001, -.05), (.006, alt(.03) + .0012, .10), (.007, alt(.03) + .0012, .152), (.010, .004, .166),
            (.016, .0012, .195)]
    l = .0045
    p._juntar([(x + d, y, z) for x, y, z in fita for d in (-l, l)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(4)],
              couro, recalcular=False)
    p.objeto()
    exportar('livro_hospedes.glb')


def caneca():
    nova_cena()
    amarelo = material('mat_cor_caneca', '#d9a520', .3)
    cafe = material('mat_cor_cafe', '#2a1409', .15)
    R = .041
    p = Peca('caneca')
    p.torno([(0, .003), (.030, .003), (.031, 0), (.036, 0), (R, .006), (R, .091), (R - .0012, .0945), (R - .0032, .0945),
             (R - .0044, .091), (R - .0044, .078)], amarelo, 28)
    p.torno([(R - .0044, .078), (0, .078)], cafe, 28)
    asa = []                          # alça em D, arredondada
    for k in range(12):
        a = math.pi * (k / 11)
        asa.append((R * .96 + .031 * math.sin(a) ** .8, .050 + .0285 * math.cos(a) * (1 + .12 * math.sin(a)), 0))
    p.tubo(asa, [.0062, .0058, .0054, .0052, .005, .005, .005, .005, .0052, .0054, .0058, .0062], amarelo, 7)
    p.objeto()
    t = Peca('inscricao')
    def dobrar(v):                    # enrola o texto no cilindro
        a, r = v.x / R, R + .0006
        return (r * math.sin(a), v.y, r * math.cos(a))
    for i, linha in enumerate(('Hoje vai', 'ser um', 'bom dia.')):
        dy = .068 - i * .0205
        t.texto(linha, .0118, PRE, mover(0, dy, 0), fonte=FONTE, res=1, funcao=dobrar)
    t.objeto()
    exportar('caneca.glb')


def vaso():
    nova_cena()
    flor = material('mat_cor_flor_seca', '#a5614f', .95)
    palha = material('mat_cor_palha', '#c9a468', .95)
    p = Peca('vaso_flores')
    p.torno([(0, 0), (.034, 0), (.038, .006), (.053, .040), (.055, .065), (.044, .098), (.027, .118), (.026, .128),
             (.033, .140), (.030, .141), (.022, .128), (0, .122)], 'mat_ceramica', 20)
    p.torno([(.0539, .052), (.0549, .055), (.0557, .0645), (.0534, .0725), (.0518, .074)], 'mat_cor_flor_seca', 20)
    rng = random.Random(4)
    n = 15
    for i in range(n):
        a = i * 2.399 + .4            # ângulo áureo: espalha sem amontoar
        abre = math.sqrt((i + .5) / n)
        h = .300 - .105 * abre + rng.uniform(-.018, .018)
        r = .115 * abre
        x, z = math.sin(a), math.cos(a)
        topo = (x * r, h, z * r)
        meio = (x * r * .38, .125 + (h - .125) * .55, z * r * .38)
        p.tubo([(x * .012, .118, z * .012), meio, topo], .0013, 'mat_planta', 3, tampas=False)
        m = mover(*topo) @ rot(x=math.degrees(math.atan2(r * z, .2)) * .9, z=-math.degrees(math.atan2(r * x, .2)) * .9)
        tipo = i % 3
        if tipo == 0:                 # flor em botão, com pétalas secas
            p.torno([(0, -.008), (.010, -.002), (.0175, .010), (.011, .012), (0, .008)], flor, 7, m)
            p.torno([(0, .006), (.007, .010), (.005, .016), (0, .018)], palha, 6, m)
        elif tipo == 1:               # espiga
            p.torno([(0, -.030), (.0065, -.022), (.0085, -.002), (.0055, .022), (0, .040)], palha, 5, m)
        else:                         # ramo de lavanda
            for k in range(3):
                p.torno([(0, 0), (.0068 - k * .0014, .007), (0, .017)], flor, 5, m @ mover(0, -.020 + k * .014, 0))
    for i in range(6):                # folhas compridas, já enroladas de secas
        a = i * 1.047 + .2
        x, z = math.sin(a), math.cos(a)
        def pt(r, y, l):
            return (x * r - z * l, y, z * r + x * l), (x * r + z * l, y, z * r - x * l)
        secs = [pt(.016, .125, .003), pt(.050, .178, .0085), pt(.092, .186, .007), pt(.118, .158, .001)]
        v = [q for s in secs for q in s]
        fs = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(3)]
        for fl, dy in ((fs, 0), ([tuple(reversed(q)) for q in fs], -.0004)):
            p._juntar([(q[0], q[1] + dy, q[2]) for q in v], fl, 'mat_planta', recalcular=False)
    p.objeto()
    exportar('vaso_flores.glb')


def sineta():
    nova_cena()
    p = Peca('sineta')
    p.torno([(0, 0), (.044, 0), (.044, .005), (.040, .009), (0, .009)], PRE, 28)
    p.torno([(0, .009), (.010, .009), (.010, .014), (0, .014)], 'mat_metal_escuro', 10)
    p.torno([(0, .015), (.034, .015), (.0395, .012), (.0400, .0145), (.0385, .021), (.0345, .030), (.0275, .038), (.0175, .044), (.008, .0465), (0, .047)],
            LAT, 28)
    p.torno([(0, .046), (.0045, .046), (.0045, .054), (.0085, .055), (.0085, .058), (.005, .061), (0, .0615)], LAT, 12)
    p.objeto()
    exportar('sineta.glb')


if __name__ == '__main__':
    for q in sys.argv[1:] or ['livro', 'caneca', 'vaso', 'sineta']:
        globals()[q]()
