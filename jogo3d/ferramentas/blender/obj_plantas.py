"""araucaria_1.glb, araucaria_2.glb e vaso_hortensia.glb com folhagem de cartoes (obj_folhagem.py).
Mesmos nomes de objeto, origem, altura e colisao dos modelos de ext_arvores.py e ext_pecas.py.
uso: python obj_plantas.py [araucaria] [vaso]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_folhagem import *  # noqa: E402,F403


def araucaria(nome, alto, coroas, raio, semente, tortura):
    """Tronco reto e copa em taca. coroas: [(altura, quantos bracos, alcance, quanto sobe na ponta, tamanho do tufo)]"""
    m, cp = Malha(nome + "_tronco", semente=semente), Folhas(nome + "_copa", semente=semente)
    r = m.rnd
    eixo = [(0, -0.4), (0, 0.0), (0.04, 0.9), (0.1 * tortura, alto * 0.35), (tortura, alto * 0.68), (tortura * 0.6, alto)]
    m.tubo([(x, y, 0) for x, y in eixo], [raio * k for k in (1.75, 1.5, 1.05, 0.9, 0.72, 0.3)], "mat_cor_casca", 7, tampas=False, tom=0.9)

    def no_eixo(y):
        for (x0, y0), (x1, y1) in zip(eixo, eixo[1:]):
            if y <= y1:
                return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        return eixo[-1][0]

    def tufo_grimpa(c, t):
        """uma roseta em cupula, que se ve de baixo, e dois leques cruzados, que se veem de lado"""
        c, k, f = Vector(c), 5, r.random() * 6
        tom, cor = r.uniform(.8, 1.0), (.92, 1.0, .92)
        q = t * 1.18
        v, uvs, ns = [c + CIMA * t * .42], [(.5, .5)], [CIMA]
        for i in range(k):
            a = f + 6.283 * i / k
            d = Vector((math.cos(a), 0, math.sin(a)))
            v.append(c + d * q * r.uniform(.92, 1.1) + CIMA * t * r.uniform(-.06, .16))
            uvs.append((.5 + .5 * math.cos(6.283 * i / k), .5 + .5 * math.sin(6.283 * i / k)))
            ns.append(d + CIMA * .5)
        cp.folha(v, [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)], "roseta", uvs, ns, [tom * .95] + [tom * .8] * k, cor)
        for i in range(2):
            a = f + .6 + i * math.pi / 2
            cartao(cp, "grimpa", c - CIMA * t * .20, t * 2.5, t * 1.12, (math.cos(a), math.sin(a)), 0, 1, 0, tom, .62, cor, i == 1)

    for y, q, alc, sobe, t in coroas:
        fase = r.random() * 6
        for i in range(q):
            a = fase + 6.283 * (i + r.uniform(-.2, .2)) / q
            d = Vector((math.cos(a), 0, math.sin(a)))
            al, yy, su = alc * r.uniform(0.82, 1.12), y + r.uniform(-0.2, 0.2), sobe * r.uniform(0.85, 1.15)
            b = Vector((no_eixo(yy), yy, 0))
            p1, p2 = b + d * al * 0.55 + CIMA * su * 0.12, b + d * al + CIMA * su
            e = raio * 0.27
            m.tubo([b, p1, p2], [e, e * 0.72, e * 0.45], "mat_cor_casca", 3, tampas=False, tom=0.75)
            tufo_grimpa(p2 + CIMA * t * 0.1, t * r.uniform(0.9, 1.15))
            if al > 2.0:
                lado = Vector((-d.z, 0, d.x)) * (1 if i % 2 else -1)
                tufo_grimpa(p1 + lado * 0.6 + d * 0.3 + CIMA * 0.45, t * 0.75)
    tufo_grimpa(Vector((no_eixo(alto), alto + 0.1, 0)), coroas[-1][4] * 1.05)
    return m, cp


def fazer_araucarias():
    for nome, alto, coroas, raio, sem, tor, rc in (
            ("araucaria_1", 15.0, [(11.3, 6, 3.6, 2.3, 1.0), (12.5, 6, 3.3, 1.8, 1.0), (13.6, 5, 2.4, 1.5, 0.95), (14.5, 4, 1.35, 0.95, 0.9)], 0.30, 3, 0.18, .42),
            ("araucaria_2", 11.6, [(6.6, 4, 2.0, 0.7, 0.6), (8.3, 5, 2.7, 1.3, 0.8), (9.6, 6, 2.6, 1.4, 0.85), (10.8, 5, 1.6, 1.05, 0.85)], 0.21, 8, -0.25, .3)):
        limpar()
        m, cp = araucaria(nome, alto, coroas, raio, sem, tor)
        oclusao([m], alcance=2.2, forca=0.5, raios=20, outras=[cp])
        # miolo da copa mais escuro que a borda
        for f, l in zip(cp.f, cp.c):
            for i, vi in enumerate(f):
                p = cp.v[vi]
                k = .62 + .38 * suave(.4, 3.0, math.hypot(p.x, p.z) + max(0, p.y - alto * .9) * 1.2)
                l[i] = [x * k for x in l[i]]
        m.objeto(), cp.objeto()
        colisao_malha("col_tronco", [(rc * math.cos(i * math.pi / 3), y, rc * math.sin(i * math.pi / 3)) for y in (-0.4, 3) for i in range(6)],
                      [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)] + [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)], convexa=True)
        salvar(nome + ".glb", (m, cp))


def vaso_hortensia():
    """vaso de barro como o anterior; folhas e flores num objeto so, no atlas"""
    limpar()
    v, m = Malha("vaso_hortensia"), Folhas("vaso_hortensia_folhas", semente=105)
    r = m.rnd
    v.torno((0, 0, 0), [(0.0, 0.27), (0.165, 0.27), (0.175, 0.31), (0.205, 0.315), (0.205, 0.27), (0.18, 0.262), (0.13, 0.02), (0.135, 0.0)], "mat_ceramica", 12, liso=40)
    flores = [(0, 0.80, 0, .125), (.21, .68, .06, .115), (-.18, .71, .12, .12), (.05, .66, .23, .115), (-.12, .68, -.19, .115), (.15, .72, -.16, .11), (-.29, .56, -.03, .1), (.27, .54, .2, .095)]
    for i in range(20):                                # folhas dobradas na nervura
        a, ni = i * 2.4 + r.uniform(-.3, .3), i / 20
        y, l = 0.34 + 0.32 * ni, r.uniform(0.21, 0.29) * (1.08 - 0.3 * ni)
        d, w = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        b, cai = d * (.05 + .05 * (1 - ni)) + CIMA * y, .06 + .12 * (1 - ni)
        e = l * .36
        ponta = d * l - CIMA * cai
        vs = [b - w * e + CIMA * .035, b, b + w * e + CIMA * .035, b + ponta - w * e + CIMA * .035, b + ponta, b + ponta + w * e + CIMA * .035]
        t = r.uniform(.75, 1.05)
        m.folha(vs, [(0, 3, 4, 1), (1, 4, 5, 2)], "folha", [(0, 0), (.5, 0), (1, 0), (0, 1), (.5, 1), (1, 1)],
                [CIMA + d * .4 - w * .3, CIMA + d * .4, CIMA + d * .4 + w * .3] * 2, [t * .5] * 3 + [t] * 3)
    k = 8
    for n, (x, y, z, q) in enumerate(flores):          # buques: cupulas com a textura de florzinhas
        c = Vector((x, y, z))
        cor = [u * r.uniform(.94, 1) for u in ((.52, .64, 1.0), (.80, .62, .95), (.46, .60, 1.0))[n % 3]]
        vs, uvs, ns, ts = [c + CIMA * q * .85], [(.5, .5)], [CIMA], [1.0]
        for rr, h, ru, t in ((.80, .52, .27, .97), (.98, -.18, .485, .70)):
            for i in range(k):
                a = 6.283 * (i + (.5 if h < 0 else 0)) / k
                j = r.uniform(.95, 1.07)
                d = Vector((math.cos(a) * rr, h, math.sin(a) * rr)) * j
                vs.append(c + d * q)
                uvs.append((.5 + math.cos(a) * ru, .5 + math.sin(a) * ru))
                ns.append(d)
                ts.append(t)
        fs = [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)]
        for i in range(k):
            a, b, e, g = 1 + i, 1 + (i + 1) % k, 1 + k + i, 1 + k + (i + k - 1) % k
            fs += [(a, b, e), (a, e, g)]
        m.folha(vs, fs, "flor", uvs, ns, ts, cor)
    oclusao([v, m], alcance=.35, forca=.55, raios=24)
    v.objeto(), m.objeto()
    colisao("col_vaso", (-0.2, 0.2), (0, 0.6), (-0.2, 0.2))
    salvar("vaso_hortensia.glb", (v, m))


if __name__ == "__main__":
    quais = sys.argv[1:] or ["araucaria", "vaso"]
    if "araucaria" in quais:
        fazer_araucarias()
    if "vaso" in quais:
        vaso_hortensia()
