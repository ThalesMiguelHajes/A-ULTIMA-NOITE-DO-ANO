"""trilha_chao.glb, trilha_mata.glb e montagem.json do trecho 5.

Chao e mata em blocos de 30 m (o jogo so desenha os de perto); arvores soltas vao para o json, em MultiMesh.
Cor do vertice do chao: R = tom, G = quanto e terra batida, B = quanto esta molhado (lido por chao_mata.gdshader).
uso: python tri_chao.py [olhar mapa.png]   (olhar: so desenha o mapa)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_folhagem import *  # noqa: E402,F403
import ext_base as EB  # noqa: E402
import numpy as np  # noqa: E402
import tri_relevo as R  # noqa: E402

DEST = os.path.normpath(os.path.join(AQUI, "..", "..", "modelos", "trilha"))
EB.SAIDA = DEST
PASSO, BLOCO = 0.8, 30.0
X0, X1, Z0, Z1 = -84.0, 36.0, -76.0, 12.0
EB.MATERIAIS["mat_mata_chao"] = ((.40, .36, .26), .95, 0.0, None)


def grade():
    return np.meshgrid(np.arange(X0, X1 + .01, PASSO), np.arange(Z0, Z1 + .01, PASSO))


def contorno():
    """segmentos onde folga = 0; passo fino"""
    p = .4
    gx, gz = np.meshgrid(np.arange(X0, X1, p), np.arange(Z0, 11, p))
    d = R.folga(gx, gz)
    cantos = [d[:-1, :-1], d[1:, :-1], d[:-1, 1:], d[1:, 1:]]
    segs = []
    for j, i in np.argwhere((np.minimum.reduce(cantos) < 0) & (np.maximum.reduce(cantos) >= 0)):
        c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
        v = [float(d[k]) for k in c]
        q = [(float(gx[k]), float(gz[k])) for k in c]
        for tri in ((0, 1, 2), (0, 2, 3)):
            cruz = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                a, b = tri[a], tri[b]
                if (v[a] < 0) != (v[b] < 0):
                    t = v[a] / (v[a] - v[b])
                    cruz.append((q[a][0] + (q[b][0] - q[a][0]) * t, q[a][1] + (q[b][1] - q[a][1]) * t))
            if len(cruz) == 2 and math.dist(*cruz) > 1e-4:
                segs.append(cruz)
    return segs


def aberta(x, z):
    """onde a nossa area termina na de outro: chales (norte e oeste) e patio"""
    return (z > -14.05 and -45 < x < -14) or (-45.05 < x < -40 and -6 < z < 4) or (z > 6 and x < 15.1)


def borda(segs):
    vs, fs = [], []
    for a, b in segs:
        if aberta(*a) and aberta(*b):
            continue
        k = len(vs)
        vs += [(a[0], -4, a[1]), (b[0], -4, b[1]), (b[0], 9, b[1]), (a[0], 9, a[1])]
        fs.append((k, k + 1, k + 2, k + 3))
    return vs, fs


def chao():
    gx, gz = grade()
    y, d, ok = R.altura(gx, gz), R.folga(gx, gz), R.area(gx, gz)
    ri, g = R.riacho(gx, gz), R.lago(gx, gz)
    blocos = {}
    nz, nx = gx.shape
    for j in range(nz - 1):
        for i in range(nx - 1):
            if ok[j:j + 2, i:i + 2].all():
                blocos.setdefault((int(gx[j, i] // BLOCO), int(gz[j, i] // BLOCO)), []).append((j, i))
    ny = np.gradient(y, PASSO)
    ms, col = [], ([], [])
    for ch, l in sorted(blocos.items()):
        m = Folhas("chao_%d_%d" % ch, semente=1)
        idx, pts, ns, cs, uvs = {}, [], [], [], []

        def v(j, i):
            if (j, i) not in idx:
                idx[(j, i)] = len(pts)
                x, z = float(gx[j, i]), float(gz[j, i])
                pts.append((x, float(y[j, i]), z))
                ns.append((-float(ny[1][j, i]), 1, -float(ny[0][j, i])))
                uvs.append((x, z))
                terra = float(np.clip(.75 - d[j, i] * .95 + .35 * ruido(x * .8, z * .8), 0, 1))
                molhado = float(np.clip(max(ri[j, i] * 2.4, 1 + g[j, i] * .6, terra * (.35 + .5 * ruido(x * .5, z * .5, 4))), 0, 1))
                tom = .80 + .22 * ruido(x * .3, z * .3, 6) + .14 * ruido(x * 1.1, z * 1.1, 2)
                cs.append((tom * (1 - .25 * float(np.clip(d[j, i] / 5, 0, 1))), terra, molhado))
            return idx[(j, i)]
        fs = []
        for j, i in l:
            a, b, c, e = v(j, i), v(j + 1, i), v(j + 1, i + 1), v(j, i + 1)
            fs += [(a, b, c), (a, c, e)] if abs(pts[a][1] - pts[c][1]) <= abs(pts[b][1] - pts[e][1]) else [(a, b, e), (b, c, e)]
        m.peca(pts, fs, "mat_mata_chao", uv=uvs, normais_v=ns)
        m.c = [[cs[i] for i in f] for f in fs]
        ms.append(m)
        k = len(col[0])
        col[0].extend(pts)
        anda = R.folga(np.array([p[0] for p in pts]), np.array([p[2] for p in pts])) < 2.0
        col[1].extend(tuple(i + k for i in f) for f in fs if any(anda[i] for i in f))
    return ms, col


def mata(segs):
    """a mata que se ve do caminho: samambaia na beira, parede de folhas atras, vultos de pinheiro no fundo"""
    ms, postos, mapa = {}, [], Mapa()
    r = random.Random(41)

    def bloco(x, z):
        k = (int(x // BLOCO), int(z // BLOCO))
        if k not in ms:
            ms[k] = Folhas("mata_%d_%d" % k, semente=(k[0] * 31 + k[1] * 7) % 997)
        return ms[k]

    def onde(px, pz, nx, nz, d):
        """anda para fora ate a folga pedida; None se ali ja e outro caminho"""
        for k in range(26):
            q = d * k / 13
            x, z = px + nx * q, pz + nz * q
            if mapa.le("folga", x, z) >= d * .86:
                return x, z
        return None

    def cabe(x, z, pe=.0):
        if (z > -14.4 and -45.4 < x < -14.6) or (x > -46 and -4 < z < 0) or mapa.le("lago", x, z) > pe:
            return False
        return not (13 < x < 15.7 and z > 3 or z > 11 or -14.5 < x < 14.2 and z > -11 or 6.4 < x < 14.3 and z > -21.4)

    def y(x, z):
        return mapa.le("altura", x, z)

    def longe(x, z, dist, camada):
        if any(c == camada and (x - a) ** 2 + (z - b) ** 2 < dist * dist for a, b, c in postos):
            return False
        postos.append((x, z, camada))
        return True
    segs = segs[:]
    r.shuffle(segs)
    for a, b in segs:
        px, pz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        e = .3
        nx = (mapa.le("folga", px + e, pz) - mapa.le("folga", px - e, pz))
        nz = (mapa.le("folga", px, pz + e) - mapa.le("folga", px, pz - e))
        n = math.hypot(nx, nz)
        if n < 1e-3 or aberta(px, pz) or R.DEQUE[1] - 1 < px < R.DEQUE[0] - 1.5 and abs(pz - R.DEQUE[2]) < 1.2:
            continue
        nx, nz = nx / n, nz / n
        olha = (-nx, -nz)
        agua = mapa.le("lago", px + nx * .7, pz + nz * .7) > -.25
        baixo = px < -44.5 and pz > -7                      # diante do chale 02 so ha capim
        q = onde(px, pz, nx, nz, r.uniform(.12, .55))       # 1. beira
        if q and longe(*q, .72, 1) and cabe(*q, .5):
            m, p = bloco(*q), Vector((q[0], y(*q) - .05, q[1]))
            if agua:
                p.y = max(p.y, R.AGUA - .15)
                tufo(m, "touceira", p, r.uniform(.8, 1.2), r.uniform(.7, 1.15), 2, 1, SECO if r.random() > .6 else (1, 1, 1))
            else:
                k = r.random()
                if k < .46:
                    samambaia(m, p, r.uniform(.55, .95), 6, r.uniform(.75, 1))
                elif k < .60:
                    tufo(m, "touceira", p, r.uniform(.8, 1.2), r.uniform(.5, .8), 2)
                elif k < .76:
                    cartao(m, "miuda", p, r.uniform(1.4, 2.0), r.uniform(.5, .8), olha, 1.4, 2, .1, r.uniform(.8, 1), .55)
                else:
                    tufo(m, "capim", p, r.uniform(.7, 1.0), r.uniform(.45, .8), 2, 1, SECO if k > .92 else (1, 1, 1))
        if agua:
            continue
        q = onde(px, pz, nx, nz, r.uniform(1.0, 1.35))      # 2. parede de folhas: e ela que fecha a passagem
        if q and longe(*q, 1.75, 2) and cabe(*q, -.3):
            m, p = bloco(*q), Vector((q[0], y(*q) - .3, q[1]))
            if baixo:
                cartao(m, "miuda", p, r.uniform(2.2, 2.8), r.uniform(.8, 1.05), olha, 1.4, 3, .1, .9, .55)
            else:
                moita(m, p, r.uniform(2.9, 3.7), r.uniform(1.7, 2.6), olha, r.uniform(.72, .95))
                if r.random() < .16:
                    xaxim(m, p + Vector((-nx * .5, .2, -nz * .5)), r.uniform(1.2, 2.2), r.uniform(1.1, 1.5), 8)
        if baixo:
            continue
        q = onde(px, pz, nx, nz, .7)                        # 3. por cima da cabeca, ramos que fecham o ceu
        na_obra = R.OBRA[0] - 2 < px < R.OBRA[1] + 2 and pz < -50
        if q and longe(*q, 3.2, 3) and cabe(*q, -1) and not na_obra and math.hypot(px - 2, pz + 46.4) > 8.5:
            for k in range(3):                              # ramos caidos, de contorno irregular dos quatro lados
                c = Vector((q[0] + nx * r.uniform(.1, 1.2) - nz * (k - 1) * 1.1, y(*q) + r.uniform(2.9, 4.0), q[1] + nz * r.uniform(.1, 1.2) + nx * (k - 1) * 1.1))
                g = r.uniform(-.7, .7)
                o = (olha[0] * math.cos(g) - olha[1] * math.sin(g), olha[1] * math.cos(g) + olha[0] * math.sin(g))
                n, e = r.choice((("ramo", 1.0), ("grimpa", .5), ("grimpa", .5)))
                w = r.uniform(1.7, 2.7)
                cartao(bloco(*q), n, c, w, w * e, o, 0, 1, r.uniform(-.7, .3), r.uniform(.42, .6), .9, (.85, .95, .9), r.random() < .5)
        q = onde(px, pz, nx, nz, r.uniform(3.2, 4.4))       # 4. fundo: massa alta e pinheiro, que a neblina separa
        if q and longe(*q, 3.6, 4) and cabe(*q, -1.5):
            p = Vector((q[0], y(*q) - .6, q[1]))
            cartao(bloco(*q), r.choice(("massa_a", "massa_b")), p, r.uniform(5.5, 7), r.uniform(3.6, 5), olha, 1.0, 2, .05, r.uniform(.5, .68), .6, (.88, 1, .95), r.random() < .5)
        q = onde(px, pz, nx, nz, r.uniform(6.5, 9))
        if q and longe(*q, 4.4, 5) and cabe(*q, -3):
            pinheiro(bloco(*q), Vector((q[0], y(*q) - .6, q[1])), r, olha)
    for i in range(46):                                     # a outra margem do lago: so vultos
        a = 1.05 + (2 * math.pi - 2.45) * (i + r.uniform(-.3, .3)) / 45
        for raio, alta in ((1.08, False), (1.22, True)):
            x, z = R.LAGO[0] + math.cos(a) * R.LAGO[2] * raio, R.LAGO[1] + math.sin(a) * R.LAGO[3] * raio
            if mapa.le("folga", x, z) < 3.5 or not cabe(x, z, -.8) or x > -50 and z > -8:
                continue
            m, o = bloco(x, z), (R.LAGO[0] - x, R.LAGO[1] - z)
            p = Vector((x, max(y(x, z), R.AGUA) - .5, z))
            if alta:
                pinheiro(m, p, r, o)
            else:
                cartao(m, r.choice(("massa_a", "massa_b")), p, r.uniform(5, 6.5), r.uniform(2.6, 4), o, 1.0, 2, .05, .62, .6, (.9, 1, .95), r.random() < .5)
    return [m for _, m in sorted(ms.items())]


class Mapa:
    """folga, lago e altura pre-calculadas a cada 25 cm: a mata pergunta dezenas de milhares de vezes"""
    P = .25

    def __init__(self):
        xs, zs = np.arange(X0 - 8, X1 + 8, self.P), np.arange(Z0 - 8, Z1 + 8, self.P)
        gx, gz = np.meshgrid(xs, zs)
        self.g = {"folga": R.folga(gx, gz), "lago": R.lago(gx, gz), "altura": R.altura(gx, gz)}

    def le(self, qual, x, z):
        u, v = (x - X0 + 8) / self.P, (z - Z0 + 8) / self.P
        i, j = int(u), int(v)
        u, v, g = u - i, v - j, self.g[qual]
        return float((g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v)


def moita(m, pe, larg, alt, olha, tom):
    """parede de folhas que tambem fecha para quem olha de lado, andando pela trilha"""
    r, a = m.rnd, Vector((-olha[1], 0, olha[0]))
    cor = [r.uniform(.92, 1.06)] * 3
    cartao(m, r.choice(("massa_a", "massa_b")), pe, larg, alt, olha, .8, 2, .10, tom * .86, .55, cor, r.random() < .5)
    for s in (-1, 1):
        g = s * r.uniform(.8, 1.1)
        o = (olha[0] * math.cos(g) - olha[1] * math.sin(g), olha[1] * math.cos(g) + olha[0] * math.sin(g))
        cartao(m, r.choice(("massa_a", "massa_b", "miuda")), pe - a * larg * .16 * s, larg * r.uniform(.62, .8), alt * r.uniform(.55, .85), o, .5, 2, .08, tom * .9, .55, cor, r.random() < .5)
    q = r.uniform(-.4, .4)
    cartao(m, "ramo", pe + a * larg * q + Vector((olha[0], 0, olha[1])) * r.uniform(.2, .5) + Vector((0, alt * .1, 0)), alt * .6, alt * .66, olha, 0, 1, -.08, tom * 1.05, .5, cor)


def pinheiro(m, p, r, olha):
    n = r.choice(("pinheiro_a", "pinheiro_a", "pinheiro_b"))
    alt = r.uniform(9, 18)
    cartao(m, n, p, alt * RECORTES[n][2] / RECORTES[n][3] * 1.12, alt, olha, 0, 1, 0, r.uniform(.6, .8), .8, (.9, 1, .95), r.random() < .5)


def arvores():
    """troncos de verdade; o jogo poe colisao nos que ficam na beira"""
    r = random.Random(77)
    l = {"araucaria_1": [], "araucaria_2": [], "arvore": []}
    postos = []
    n = 22000
    xs, zs = np.array([r.uniform(-60, 27) for _ in range(n)]), np.array([r.uniform(-72, 6) for _ in range(n)])
    ds, oks, gs, ys = R.folga(xs, zs), R.area(xs, zs), R.lago(xs, zs), R.altura(xs, zs)
    for x, z, d, ok, g, y in zip(xs.tolist(), zs.tolist(), ds.tolist(), oks, gs.tolist(), ys.tolist()):
        if not ok or d < .55 or d > 11 or g > -2.5:
            continue
        if x < -44 and z > -6 or -46 < x < -13 and z > -15.5 or 5 < x < 15.2 and z > -22 or x > 13 and z > 9 or -14.5 < x < 14 and z > -13:
            continue
        if R.OBRA[0] - 1 < x < R.OBRA[1] + 1 and R.OBRA[2] - 1 < z < -48:
            continue
        perto = 2.5 if d < 3 else 3.6
        if any((x - a) ** 2 + (z - b) ** 2 < perto ** 2 for a, b in postos):
            continue
        postos.append((x, z))
        q = "arvore" if r.random() < (.62 if d < 3 else .3) else r.choice(("araucaria_1", "araucaria_2"))
        l[q].append([round(x, 2), round(y - .05, 3), round(z, 2), round(r.uniform(0, 360)), round(r.uniform(.8, 1.2), 2), round(r.uniform(-4, 4), 1), round(d, 2)])
    return l


def olhar(segs, arquivo):
    from PIL import Image, ImageDraw
    k = 10
    im = Image.new("RGB", (int((X1 - X0) * k), int((Z1 - Z0) * k)), (30, 40, 34))
    gx, gz = grade()
    y, d, ok = R.altura(gx, gz), R.folga(gx, gz), R.area(gx, gz)
    dr = ImageDraw.Draw(im)
    for j in range(gx.shape[0]):
        for i in range(gx.shape[1]):
            if ok[j, i]:
                v = int(np.clip(90 + y[j, i] * 45, 0, 255))
                x, z = (gx[j, i] - X0) * k, (gz[j, i] - Z0) * k
                c = (v, int(v * .8), 50) if d[j, i] < 0 else (v // 3, v // 2, v // 3)
                if y[j, i] < R.AGUA:
                    c = (30, 60, 120)
                dr.rectangle([x, z, x + 7, z + 7], fill=c)
    for a, b in segs:
        dr.line([(a[0] - X0) * k, (a[1] - Z0) * k, (b[0] - X0) * k, (b[1] - Z0) * k], fill=(60, 255, 80) if aberta(*a) and aberta(*b) else (255, 60, 40), width=2)
    for t in range(-80, 40, 10):
        dr.text(((t - X0) * k, 2), str(t), fill=(255, 255, 255))
        if Z0 < t < Z1:
            dr.text((2, (t - Z0) * k), str(t), fill=(255, 255, 255))
    im.save(arquivo)


if __name__ == "__main__":
    s = contorno()
    if len(sys.argv) > 2:
        olhar(s, sys.argv[2])
        sys.exit()
    limpar()
    ms, col = chao()
    for m in ms:
        m.objeto()
    colisao_malha("col_chao", *col)
    colisao_malha("col_borda", *borda(s))
    exportar("trilha_chao.glb")
    print("chao", len(ms), "blocos", sum(m.triangulos() for m in ms), "tri; colisao", len(col[1]), "borda", len(s))
    limpar()
    ms = mata(s)
    for m in ms:
        m.objeto()
    exportar("trilha_mata.glb")
    ligar_atlas(os.path.join(DEST, "trilha_mata.glb"))
    print("mata", len(ms), "blocos", sum(m.triangulos() for m in ms), "tri; maior", max(m.triangulos() for m in ms))
    a = arvores()
    print({k: len(v) for k, v in a.items()})
    json.dump(a, open(os.path.join(DEST, "montagem.json"), "w"), separators=(",", ":"))
