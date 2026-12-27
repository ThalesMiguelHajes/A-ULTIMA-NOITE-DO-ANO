"""araucaria_1.glb, araucaria_2.glb (repetir as dezenas) e mata_fundo.glb (fecha o horizonte na neblina)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import *  # noqa: E402,F403
from ext_relevo import altura, estrada_x  # noqa: E402

CASCA, GRIMPA, MATA = "mat_cor_casca", "mat_cor_grimpa", "mat_cor_mata"


def araucaria(nome, alto, coroas, raio, semente, tortura=0.15):
    """Dois objetos de um material so (tronco e copa), prontos para MultiMesh. Tronco reto e copa em taca. coroas: [(altura, quantos bracos, alcance, quanto sobe na ponta, tamanho do tufo)]"""
    m = Malha(nome + "_tronco", semente=semente)
    cp = Malha(nome + "_copa")
    r = m.rnd
    n = 7
    eixo = [(0, -0.4), (0, 0.0), (0.04, 0.9), (0.1 * tortura, alto * 0.35), (tortura, alto * 0.68), (tortura * 0.6, alto)]
    raios = [raio * 1.75, raio * 1.5, raio * 1.05, raio * 0.9, raio * 0.72, raio * 0.3]
    m.tubo([(x, y, 0) for x, y in eixo], raios, CASCA, n, tampas=False, tom=0.9)

    def no_eixo(y):
        for (x0, y0), (x1, y1) in zip(eixo, eixo[1:]):
            if y <= y1:
                return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        return eixo[-1][0]

    def tufo(c, t, fora):
        """tufo de grimpas: cupula franjada, clara em cima e escura embaixo"""
        k = 6
        f = r.random() * 6
        topo = [Vector((math.cos(f + 6.283 * i / k), 0.42, math.sin(f + 6.283 * i / k))) for i in range(k)]
        aba = [Vector((math.cos(f + 6.283 * (i + .5) / k), 0, math.sin(f + 6.283 * (i + .5) / k))) * r.uniform(0.85, 1.25) for i in range(k)]
        v = [c + Vector((0, 0.62 * t, 0))] + [c + Vector((p.x * .62, p.y, p.z * .62)) * t for p in topo] + \
            [c + p * t + Vector((0, r.uniform(-.12, .1) * t, 0)) for p in aba] + [c + Vector((0, -0.16 * t, 0))]
        fs = [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)]
        for i in range(k):
            a, b, d, e = 1 + i, 1 + (i + 1) % k, 7 + i, 7 + (i + k - 1) % k
            fs += [(a, b, d), (a, d, e)]
        tom = r.uniform(0.75, 1.0)
        cp.peca(v, fs, GRIMPA, (0, 1, 0), tom, 80)
        cp.peca(v, [(13, 7 + i, 7 + (i + 1) % k) for i in range(k)], GRIMPA, (0, 1, 0), tom * 0.42, 80)

    for y, q, alc, sobe, t in coroas:
        fase = r.random() * 6
        for i in range(q):
            a = fase + 6.283 * (i + r.uniform(-.2, .2)) / q
            d = Vector((math.cos(a), 0, math.sin(a)))
            al = alc * r.uniform(0.82, 1.12)
            yy = y + r.uniform(-0.2, 0.2)
            b = Vector((no_eixo(yy), yy, 0))
            su = sobe * r.uniform(0.85, 1.15)
            p1, p2 = b + d * al * 0.55 + Vector((0, su * 0.12, 0)), b + d * al + Vector((0, su, 0))
            e = raio * 0.27
            m.tubo([b, p1, p2], [e, e * 0.72, e * 0.45], CASCA, 3, tampas=False, tom=0.75)
            tufo(p2 + Vector((0, t * 0.1, 0)), t * r.uniform(0.88, 1.15), d)
            if al > 2.2 and i % 2 == 0:
                lado = Vector((-d.z, 0, d.x)) * (1 if i % 4 else -1)
                tufo(p1 + lado * 0.55 + d * 0.2 + Vector((0, 0.45, 0)), t * 0.7, d)
    y = alto
    tufo(Vector((no_eixo(y), y + 0.1, 0)), coroas[-1][4] * 1.05, Vector((0, 0, 0)))
    return m, cp


def fazer_araucarias():
    a = araucaria("araucaria_1", 15.0, [(11.3, 6, 3.6, 2.3, 1.0), (12.5, 6, 3.3, 1.8, 1.0), (13.6, 5, 2.4, 1.5, 0.95), (14.5, 4, 1.35, 0.95, 0.9)], 0.30, 3, 0.18)
    b = araucaria("araucaria_2", 11.6, [(6.6, 4, 2.0, 0.7, 0.6), (8.3, 5, 2.7, 1.3, 0.8), (9.6, 6, 2.6, 1.4, 0.85), (10.8, 5, 1.6, 1.05, 0.85)], 0.21, 8, -0.25)
    for m, r in ((a, 0.42), (b, 0.3)):
        limpar()
        oclusao(m, alcance=2.2, forca=0.5, raios=20)
        for o in m:
            o.objeto()
        nome = m[1].nome[:-5]
        colisao_malha("col_tronco", [(r * math.cos(i * math.pi / 3), y, r * math.sin(i * math.pi / 3)) for y in (-0.4, 3) for i in range(6)],
                      [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)] + [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)], convexa=True)
        exportar(nome + ".glb")
        resumo(nome + ".glb", m)


def mata():
    """Silhuetas planas viradas para dentro, em tres camadas; a neblina separa as camadas."""
    patio, beira = Malha("mata_patio", semente=91), Malha("mata_estrada")
    m = patio
    r = patio.rnd

    def recorte(x, z, olha, pts, faces, tom):
        d = Vector((olha[0], 0, olha[1])).normalized()
        a = Vector((0, 1, 0)).cross(d)
        y = altura(x, z) - 0.6
        v = [Vector((x, y, z)) + a * p[0] + Vector((0, p[1], 0)) for p in pts]
        m.peca(v, faces, MATA, tom=tom, normais_v=[d * 0.6 + Vector((0, 0.8, 0)) + a * p[0] * 0.08 for p in pts])

    def pinheiro(x, z, olha, h, tom):
        """copa em taca: bracos finos e tufos achatados nas pontas, os de cima mais fechados"""
        w = 0.012 * h
        recorte(x, z, olha, [(-w * 1.5, 0), (w * 1.5, 0), (w * .6, h * .95), (-w * .6, h * .95)], [(0, 1, 2, 3)], tom * 0.75)
        for f, l, s, t in ((.72, .23, .10, .058), (.80, .15, .085, .052), (.86, .20, .075, .056), (.93, .075, .05, .055), (.95, 0, .03, .06)):
            for d in ((-1, 1) if l else (1,)):
                e = h * l * r.uniform(.75, 1.15) * d
                y0, y1, q = h * f, h * (f + s) * r.uniform(.98, 1.02), h * t * r.uniform(.85, 1.2)
                if l > .1:
                    g = w * .3
                    recorte(x, z, olha, [(0, y0 - g), (e, y1 - g), (e, y1 + g), (0, y0 + g)], [(0, 1, 2, 3) if d > 0 else (3, 2, 1, 0)], tom * .75)
                p = [(e - q * 1.15, y1), (e - q * .55, y1 - q * .3), (e + q * .5, y1 - q * .26), (e + q * 1.2, y1 + q * .06), (e + q * .62, y1 + q * .5), (e - q * .5, y1 + q * .55)]
                recorte(x, z, olha, p, [(0, 1, 2, 3), (0, 3, 4, 5)], tom * r.uniform(.85, 1.05))

    def moita(x, z, olha, w, h, tom, k=11):
        """massa de folhagem: contorno arredondado e serrilhado, pontas que morrem no chao"""
        p, fs = [], r.random() * 6
        for i in range(k):
            t = i / (k - 1)
            env = math.sin(math.pi * t) ** 0.8
            j = (1.0 if i % 2 else 0.9) * r.uniform(.93, 1.06) * (1 + .16 * math.sin(8 * t + fs))
            p.append(((t - .5) * w + r.uniform(-.02, .02) * w, h * env * j + 0.6 * env))
        p = [(-w * .5, 0), (w * .5, 0)] + p[::-1]
        meio = len(p)
        p.append((0, h * .3))
        recorte(x, z, olha, p, [(meio, i, i + 1) for i in range(1, meio - 1)] + [(meio, 0, 1), (meio, meio - 1, 0)], tom)

    def touceira(x, z, h, tom, n=7, abre=0.42):
        """leque de folhas compridas, em volume: xaxim, samambaia, capim alto"""
        y, f = altura(x, z), r.random() * 6
        for i in range(n):
            a = f + 6.283 * (i + r.uniform(-.2, .2)) / n
            d, l = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            b = Vector((x, y - .08, z))
            c = b + d * h * abre + Vector((0, h * r.uniform(.6, .85), 0))
            e = l * h * .12
            v = [b, c + e, b + d * h * abre * r.uniform(2.0, 2.7) + Vector((0, h * r.uniform(.45, .85), 0)), c - e]
            t = tom * r.uniform(.7, 1.1)
            m.peca(v, [(0, 1, 2), (0, 2, 3)], "mat_planta", tom=t, normais_v=[(d.x * .3, 1, d.z * .3)] * 4)

    def arbusto(x, z, olha, w, h, tom):
        """massa escura atras e folhagem em volume na frente"""
        d = Vector((olha[0], 0, olha[1])).normalized()
        a = Vector((0, 1, 0)).cross(d)
        moita(x, z, olha, w * 1.1, h * .72, tom * .6, 9)
        for k in (-.3, .05, .38):
            q = Vector((x, 0, z)) + a * w * (k + r.uniform(-.08, .08)) + d * r.uniform(.3, 1.1)
            touceira(q.x, q.z, h * r.uniform(.5, .85), tom * r.uniform(.5, .8), 7, .34)

    def tinta(p, mat):      # o pe da mata some na sombra
        if mat != MATA:
            return (1, 1, 1)
        c = p.y - altura(p.x, p.z)
        t = 0.35 + 0.65 * suave(0.0, 3.0, c)
        return (t, t, t * 0.97)
    patio.tinta = beira.tinta = tinta

    # contorno do patio, em sentido horario visto de cima, sem a frente do portao nem a casa
    def contorno(e):
        return [(-6 - e * .3, 37 + e), (-17 - e, 36 + e), (-19 - e, 20), (-19 - e, 3), (-20 - e, -12)], \
               [(20 + e, -12), (20 + e, 3), (20 + e, 20), (18 + e, 36 + e), (6 + e * .3, 37 + e)]
    for e, passo, h, tom, altas in ((0.0, 4.0, 3.0, 0.9, False), (6.0, 4.4, 13, 0.85, True), (14, 6.5, 18, 1.0, True)):
        for li in contorno(e):
            for a, b in zip(li, li[1:]):
                n = max(1, round(math.dist(a, b) / passo))
                for i in range(n):
                    t = (i + r.uniform(.2, .8)) / n
                    x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    olha = (-x * 0.9, 18 - z)
                    (moita if altas else arbusto)(x, z, olha, passo * 1.6, h * (0.42 if altas else 1) * r.uniform(.75, 1.2), tom * r.uniform(.66, 1))
                    if altas:
                        pinheiro(x + r.uniform(-1, 1), z + r.uniform(-1, 1), olha, h * r.uniform(.8, 1.25), tom * r.uniform(.75, 1))
    # ao norte, por cima do telhado: so copas distantes
    for i in range(16):
        x = -34 + i * 4.6 + r.uniform(-1, 1)
        pinheiro(x, -20 - r.uniform(0, 6), (0, 1), r.uniform(15, 21), r.uniform(.8, 1))
    # dos dois lados da estrada e no fim dela
    m = beira
    for s in (-1, 1):
        for d, passo, h, tom, altas in ((9.8, 4.6, 3.0, 0.9, False), (16.0, 7.0, 15, 0.95, True)):
            z = 40.0
            while z < 116:
                x = estrada_x(z) + s * (d + r.uniform(-1, 1))
                olha = (-s, 0.55 * (1 if z < 70 else 0.2))
                (moita if altas else arbusto)(x, z, olha, passo * 1.6, h * (0.4 if altas else 1) * r.uniform(.7, 1.2), tom * r.uniform(.66, 1))
                if altas:
                    pinheiro(x, z + 1, olha, h * r.uniform(.8, 1.2), tom * r.uniform(.66, 1))
                z += passo
    # samambaias e capim alto na beira da estrada
    for s in (-1, 1):
        z = 40.0
        while z < 112:
            x = estrada_x(z) + s * r.uniform(3.9, 7.2)
            touceira(x, z, r.uniform(.45, .95), r.uniform(.75, 1.0))
            z += r.uniform(1.4, 3.6)
    for i in range(7):
        moita(-13 + i * 4.3, 115, (0, -1), 8, 6 * r.uniform(.8, 1.2), 0.8)
        pinheiro(-13 + i * 4.3, 117, (0, -1), 16 * r.uniform(.8, 1.2), 1)
    return patio, beira


if __name__ == "__main__":
    fazer_araucarias()
    limpar()
    ms = mata()
    for m in ms:
        m.objeto()
    exportar("mata_fundo.glb")
    resumo("mata_fundo.glb", ms)
