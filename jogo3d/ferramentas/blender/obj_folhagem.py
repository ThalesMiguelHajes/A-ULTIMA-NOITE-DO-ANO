"""Plantas de cartoes com recorte, todas no material mat_folhagem (atlas texturas/folhagem.png).

As normais apontam para fora do volume da planta, nao da folha, e a cor varia por vertice.
Coordenadas do Godot, como em ext_base.py. Depois de exportar, ligar_atlas(arquivo) aponta o GLB para o atlas
em texturas/ (uma textura so para o jogo inteiro, em vez de uma copia dentro de cada GLB).
"""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import *  # noqa: E402,F403
import ext_base  # noqa: E402
from obj_folhagem_textura import L, RECORTES  # noqa: E402

FOLHA = "mat_folhagem"
ext_base.MATERIAIS[FOLHA] = ((1, 1, 1), 0.95, 0.0, "duplo")
CIMA = Vector((0, 1, 0))
FRIO, QUENTE, SECO = (.80, .95, .88), (1.0, .98, .72), (1.0, .86, .62)


def uv(nome, u, v):
    """u, v de 0 a 1 dentro do recorte; v = 0 no pe"""
    x, y, w, h = RECORTES[nome]
    return (x + 1 + u * (w - 2)) / L, 1 - (y + h - 1 - v * (h - 2)) / L


class Folhas(Malha):
    """Malha que guarda uma cor por canto."""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.c = []

    def folha(self, pts, faces, recorte, uvs, normais, tons, cor=(1, 1, 1)):
        self.peca(pts, faces, FOLHA, uv=[uv(recorte, *q) for q in uvs], normais_v=normais)
        n = len(self.f) - len(self.c)
        for f in faces[-n:] if n else ():
            linha = []
            for i in f:
                p = Vector(pts[i])
                q = .5 + .5 * ruido(p.x * .23, p.y * .3, p.z * .23)         # manchas frias e quentes
                k = tons[i] * (1 + .16 * ruido(p.x * .9 + 7, p.y * .9, p.z * .9))
                linha.append([k * c * (a + (b - a) * q) for c, a, b in zip(cor, FRIO, QUENTE)])
            self.c.append(linha)

    def objeto(self, pai=None):
        o = super().objeto(pai)
        cor = o.data.color_attributes["Color"].data
        assert len(o.data.polygons) == len(self.c), self.nome
        for p in o.data.polygons:
            for i, li in enumerate(p.loop_indices):
                s = self.ao[p.index][i] if hasattr(self, "ao") else 1.0
                cor[li].color = (*(max(0.0, min(1.0, s * x)) for x in self.c[p.index][i]), 1.0)
        return o


def lados(olha):
    d = Vector((olha[0], 0, olha[1])).normalized()
    return d, CIMA.cross(d)


def cartao(m, nome, pe, larg, alt, olha, arco=0.0, cols=1, deita=0.0, tom=1.0, pe_tom=.6, cor=(1, 1, 1), espelho=False, linhas=1):
    """Cartao em pe, com a barriga virada para quem olha; as bordas recuam (arco em radianos) e o topo deita para tras."""
    d, a = lados(olha)
    pe = Vector(pe)
    r = larg / arco if arco else 0
    centro = pe + CIMA * alt * .2 - d * larg * .32
    pts, uvs, ns, ts = [], [], [], []
    for j in range(linhas + 1):
        v = j / linhas
        for i in range(cols + 1):
            u = i / cols
            if arco:
                w = (u - .5) * arco
                q = a * r * math.sin(w) + d * r * (math.cos(w) - 1) * (1 - .25 * v)
            else:
                q = a * larg * (u - .5)
            p = pe + q + CIMA * alt * v * math.cos(deita) - d * alt * math.sin(deita) * v ** 1.6
            pts.append(p)
            uvs.append((1 - u if espelho else u, v))
            ns.append((p - centro).normalized() + CIMA * .5 + d * .35)
            ts.append(tom * (pe_tom + (1 - pe_tom) * v))
    c = cols + 1
    m.folha(pts, [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(linhas) for i in range(cols)], nome, uvs, ns, ts, cor)


def tufo(m, nome, pe, larg, alt, n=2, tom=1.0, cor=(1, 1, 1), giro=None, pe_tom=.55):
    """cartoes cruzados: capim, samambaia de longe"""
    g = m.rnd.random() * 3 if giro is None else giro
    for i in range(n):
        w = g + math.pi * i / n
        d = (math.sin(w), math.cos(w))
        cartao(m, nome, pe, larg, alt, d, 0, 1, m.rnd.uniform(-.15, .15), tom * m.rnd.uniform(.85, 1.1), pe_tom, cor, i % 2 == 1)


def fronde(m, nome, base, ang, comp, larg, sobe, cai, tom, cor=(1, 1, 1), segs=2):
    """uma folha de samambaia em arco: sai para cima e verga na ponta"""
    d, l = Vector((math.cos(ang), 0, math.sin(ang))), Vector((-math.sin(ang), 0, math.cos(ang)))
    pts, uvs, ns, ts = [], [], [], []
    for j in range(segs + 1):
        t = j / segs
        p = base + d * comp * (t * .92) + CIMA * comp * (sobe * math.sin(math.pi * .62 * t) - cai * t * t)
        for s in (-1, 1):
            pts.append(p + l * s * larg * .5 + CIMA * larg * .10)
            uvs.append((.5 + .5 * s, t))
            ns.append(CIMA + d * (.2 + .7 * t) + l * s * .25)
            ts.append(tom * (.5 + .5 * min(1, t * 1.6)))
    m.folha(pts, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(segs)], nome, uvs, ns, ts, cor)


def samambaia(m, pe, tam, n=7, tom=1.0, cor=(1, 1, 1)):
    f, r = m.rnd.random() * 6, m.rnd
    for i in range(n):
        alto = r.uniform(.55, 1.0)
        fronde(m, r.choice(("fronde_a", "fronde_b")), Vector(pe) - CIMA * .04, f + 6.283 * (i + r.uniform(-.25, .25)) / n, tam * r.uniform(.8, 1.15), tam * .27, alto, .42, tom * r.uniform(.8, 1.1), cor, 3)


def xaxim(m, pe, alt, tam, n=9, tom=1.0):
    """samambaiacu: tronco fibroso e uma coroa de frondes caidas"""
    pe, r, k = Vector(pe), m.rnd, 5
    topo = pe + Vector((r.uniform(-.12, .12), alt, r.uniform(-.12, .12)))
    pts, uvs, ns, ts = [], [], [], []
    for q, e, v in ((pe - CIMA * .2, .15, .05), (topo, .10, .30)):
        for i in range(k + 1):
            a = 6.283 * i / k
            d = Vector((math.cos(a), 0, math.sin(a)))
            pts.append(q + d * e)
            uvs.append((.482 + .036 * i / k, v))
            ns.append(d)
            ts.append(.75 if v < .1 else .5)
    c = k + 1
    m.folha(pts, [(i, c + i, c + i + 1, i + 1) for i in range(k)], "pinheiro_a", uvs, ns, ts, (.95, .85, .75))
    f = r.random() * 6
    for i in range(n):
        fronde(m, ("fronde_a", "fronde_b")[i % 2], topo - CIMA * .05, f + 6.283 * (i + r.uniform(-.2, .2)) / n, tam * r.uniform(.85, 1.15), tam * .24, r.uniform(.5, .85), .62, tom * r.uniform(.8, 1.1))


def arbusto(m, pe, larg, alt, olha, tom=1.0, detalhe=2):
    """massa de folhagem com barriga, moita baixa na frente e ramos soltos quebrando o contorno"""
    r = m.rnd
    d, a = lados(olha)
    pe = Vector(pe)
    cor = [c * r.uniform(.92, 1.06) for c in (1, 1, 1)]
    cartao(m, r.choice(("massa_a", "massa_b")), pe, larg, alt, olha, 1.7, 4, .12, tom * .86, .55, cor, r.random() < .5)
    if detalhe:
        s = r.choice((-1, 1))
        cartao(m, "miuda", pe + a * larg * .2 * s + d * r.uniform(.5, .9), larg * .62, larg * .62 * .46, olha, 1.5, 3, .1, tom, .6, cor, s > 0)
    for i in range(detalhe - 1):
        q = r.uniform(-.38, .38)
        cartao(m, "ramo", pe + a * larg * q + d * r.uniform(.15, .5), alt * .55, alt * r.uniform(.5, .72), (olha[0] + a.x * q, olha[1] + a.z * q), 0, 1, -.08, tom * 1.05, .5, cor)


def hortensia(m, pe, tam, olha, tom=1.0, q=5, azul=(.62, .72, 1.0)):
    r = m.rnd
    d, a = lados(olha)
    pe = Vector(pe)
    cartao(m, "miuda", pe, tam * 1.9, tam * .95, olha, 1.8, 3, .1, tom * .9, .55, (.9, 1.05, .9))
    for i in range(q):
        u = (i + r.uniform(.2, .8)) / q - .5
        p = pe + a * tam * 1.5 * u + d * tam * (.22 - 1.0 * u * u) + CIMA * tam * (r.uniform(.42, .80) - .7 * u * u)
        e = tam * r.uniform(.24, .32)
        c = [x * r.uniform(.9, 1.05) for x in azul]
        cartao(m, "flor", p, e, e, (d.x + a.x * u * 1.6, d.z + a.z * u * 1.6), 0, 1, .35, tom, .72, c)


def ligar_atlas(caminho, corte=0.4):
    """troca o material liso mat_folhagem do GLB pelo atlas externo, com recorte (alphaMode MASK)"""
    b = open(caminho, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, resto = json.loads(b[20:20 + n]), b[20 + n:]
    rel = os.path.relpath(os.path.join(AQUI, "..", "..", "texturas", "folhagem.png"), os.path.dirname(os.path.abspath(caminho)))
    for chave, item in (("images", {"uri": rel.replace(os.sep, "/"), "name": "folhagem"}), ("samplers", {"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071})):
        j.setdefault(chave, []).append(item)
    j.setdefault("textures", []).append({"source": len(j["images"]) - 1, "sampler": len(j["samplers"]) - 1})
    for m in j["materials"]:
        if m["name"] == FOLHA:
            m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(j["textures"]) - 1}
            m.update(alphaMode="MASK", alphaCutoff=corte, doubleSided=True)
    t = json.dumps(j, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    open(caminho, "wb").write(b[:8] + struct.pack("<II", 20 + len(t) + len(resto), len(t)) + b[16:20] + t + resto)


def salvar(arquivo, malhas):
    exportar(arquivo)
    ligar_atlas(os.path.join(SAIDA, arquivo))
    resumo(arquivo, malhas)
