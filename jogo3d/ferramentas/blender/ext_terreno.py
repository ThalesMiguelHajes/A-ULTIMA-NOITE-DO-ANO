"""terreno.glb: patio (cascalho, terra, grama, pocas), borda e estrada. Triangulacao unica, sem frestas entre materiais."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import *  # noqa: E402,F403
from ext_relevo import *  # noqa: E402,F403
from mathutils.geometry import delaunay_2d_cdt  # noqa: E402

CASC, TERRA, GRAMA, POCA, PEDRA = "mat_cascalho", "mat_terra", "mat_grama", "mat_poca", "mat_cor_pedra"
PX0, PX1, PZ1 = -18.0, 19.0, 38.0
OX0, OX1, OZ0, OZ1 = -34.0, 35.0, -12.0, 38.0
CASA = (-12.45, 13.45, 5.7)      # o que fica debaixo da casa e da varanda nao existe
FIM = 114.0


def onda(x, z, k, s):
    return k * (ruido(x * 0.45, z * 0.45, s) + 0.5 * ruido(x * 1.3, z * 1.3, s + 5))


def linha(a, b, passo):
    n = max(1, round(math.dist(a, b) / passo))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]


def torto(pts, k, s, passo=0.75):
    r = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        for x, z in linha(a, b, passo):
            r.append((x + onda(x, z, k, s), z + onda(x + 50, z, k, s + 2)))
    return r


CASCALHO = torto([(-10.2, 9), (-4.2, 8.8), (-3.5, 7.0), (-0.9, 7.0), (-0.2, 8.8), (12.2, 9), (13.3, 11), (13, 24.5), (11, 26.2),
                  (4, 26.3), (-3, 26.3), (-9.5, 26), (-11.2, 23.5), (-11.3, 10.6)], 0.45, 1)
CAMINHO = torto([(-3.0, 25), (3.4, 25), (2.5, 29), (2.35, 33), (2.35, 35), (2.9, 38.6), (-2.9, 38.6), (-2.35, 35), (-2.35, 33), (-2.6, 29)], 0.16, 4)
SERVICO = torto([(11.5, 9.5), (14.2, 6.2), (19.5, 4.6), (19.5, 7.8), (15.2, 9.6), (12.5, 13)], 0.25, 6)
CHALES = torto([(-9.5, 9.6), (-12.6, 7.6), (-19.5, 6.8), (-19.5, 9.2), (-13, 10.6), (-10.2, 12.6)], 0.25, 8)
LACOS = {"cascalho": CASCALHO, "caminho": CAMINHO, "servico": SERVICO, "chales": CHALES}
CURVAS_POCA = [contorno_poca(p, 32 if i == 0 else 22) for i, p in enumerate(POCAS[:7])]


def dentro(poli, x, z):
    d, j = False, len(poli) - 1
    for i in range(len(poli)):
        (xi, zi), (xj, zj) = poli[i], poli[j]
        if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi:
            d = not d
        j = i
    return d


def dist_linha(pts, x, z, fechado=True):
    m = 1e9
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + (pts[:1] if fechado else [])):
        dx, dz = bx - ax, bz - az
        t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz + 1e-9)))
        m = min(m, math.hypot(x - ax - dx * t, z - az - dz * t))
    return m


def paralela(pts, d):
    r = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        r.append((p[0] - math.sin(t) * d, p[1] + math.cos(t) * d))
    return r


RODAS = [paralela(CARRO, 0.74), paralela(CARRO, -0.74)]
RODAS2 = [paralela(CAMINHONETE, 0.76), paralela(CAMINHONETE, -0.76)]


def sulco(x, z):
    if z > 38:
        d = abs(abs(x - estrada_x(z)) - 0.74)
        return math.exp(-(d / 0.2) ** 2)
    if not (-8 < x < 3 and z > 13):
        return 0.0
    f = suave(15, 20, z) * 0.7 + 0.3
    return f * math.exp(-(min(dist_linha(r, x, z, False) for r in RODAS) / 0.19) ** 2)


def material_em(x, z):
    if any(dentro(c, x, z) for c in CURVAS_POCA):
        return POCA
    if dentro(CASCALHO, x, z):
        return CASC
    if any(dentro(c, x, z) for c in (CAMINHO, SERVICO, CHALES)):
        return TERRA
    return GRAMA


def cota(x, z):
    y = altura(x, z)
    f = 1.0
    for p in POCAS:
        f = min(f, suave(1.0, 1.5, dist_poca(p, x, z)))
    return y - 0.05 * sulco(x, z) * f


ALVO = Vector(linear((0.35, 0.29, 0.23)))     # lama: cor comum das divisas


def tinta(p, mat):
    if mat == POCA:
        return (1, 1, 1)
    x, z = p.x, p.z
    base = Vector(cor_linear(mat))
    if z > 38.01:
        d = abs(abs(x - estrada_x(z)) - 2.5)
    else:
        d = min(dist_linha(c, x, z) for c in LACOS.values())
    k = 0.85 * (1 - suave(0.0, 1.3 if mat == CASC else 0.8, d))
    k = max(k, 0.55 * sulco(x, z))
    if mat == CASC and z < 38:
        k = max(k, 0.4 * math.exp(-(min(dist_linha(r, x, z, False) for r in RODAS2) / 0.25) ** 2))
    for q in POCAS:
        dp = dist_poca(q, x, z)
        k = max(k, 0.62 * (1 - suave(1.0, 1.45, dp)))
    t = 0.82 + 0.30 * ruido(x * 0.28, z * 0.28, 4) + 0.30 * ruido(x * 0.8, z * 0.8, 7)
    r = [t * ((1 - k) + k * min(1.0, a / b)) for a, b in zip(ALVO, base)]
    if mat == GRAMA:       # manchas mais secas e mais verdes
        s = 0.5 + 0.5 * ruido(x * 0.19, z * 0.19, 12)
        r = [r[0] * (0.82 + 0.18 * s), r[1], r[2] * (0.85 + 0.15 * s)]
    return tuple(r)


def triangular(pontos, lacos, abertas=()):
    vs, es, chaves = [], [], {}
    def add(p):
        k = (round(p[0], 3), round(p[1], 3))
        if k not in chaves:
            chaves[k] = len(vs)
            vs.append(Vector(k))
        return chaves[k]
    for l in lacos:
        ids = [add(p) for p in l]
        es += [(a, b) for a, b in zip(ids, ids[1:] + ids[:1]) if a != b]
    for l in abertas:
        ids = [add(p) for p in l]
        es += [(a, b) for a, b in zip(ids, ids[1:]) if a != b]
    for p in pontos:
        add(p)
    r = delaunay_2d_cdt(vs, es, [], 0, 1e-4)
    return [(v.x, v.y) for v in r[0]], [tuple(f) for f in r[2]]


def folga(p, listas, d):
    return all(dist_linha(l, *p, fechado=f) > d for l, f in listas)


def normal(x, z):
    e = 0.12
    return Vector((cota(x - e, z) - cota(x + e, z), 2 * e, cota(x, z - e) - cota(x, z + e))).normalized()


def malha_chao(nome, pts, tris, filtro, qual):
    m = Malha(nome)
    usados = {}
    for t in tris:
        c = tuple(sum(pts[i][k] for i in t) / 3 for k in (0, 1))
        if filtro(*c):
            usados.setdefault(qual(*c), []).append(t)
    for mat, ts in usados.items():
        ids = sorted({i for t in ts for i in t})
        novo = {i: k for k, i in enumerate(ids)}
        v = [Vector((pts[i][0], cota(*pts[i]), pts[i][1])) for i in ids]
        n = [normal(*pts[i]) if mat != POCA else Vector((0, 1, 0)) for i in ids]
        fs = []
        for a, b, c in ts:
            (ax, az), (bx, bz), (cx, cz) = pts[a], pts[b], pts[c]
            ar = (bx - ax) * (cz - az) - (bz - az) * (cx - ax)
            fs.append(tuple(novo[i] for i in ((a, c, b) if ar > 0 else (a, b, c))))
        m.peca(v, fs, mat, (0, 0, 1), normais_v=n)
    m.tinta = tinta
    return m


def patio():
    rnd = random.Random(5)
    na_casa = lambda x, z: CASA[0] < x < CASA[1] and z < CASA[2]
    ext = linha((OX0, OZ0), (CASA[0], OZ0), 4.5) + linha((CASA[0], OZ0), (CASA[0], CASA[2]), 2.4) + linha((CASA[0], CASA[2]), (CASA[1], CASA[2]), 1.6) + \
        linha((CASA[1], CASA[2]), (CASA[1], OZ0), 2.4) + linha((CASA[1], OZ0), (OX1, OZ0), 4.5) + linha((OX1, OZ0), (OX1, OZ1), 5) + \
        [(x, OZ1) for x in COLUNAS[::-1]] + linha((OX0, OZ1), (OX0, OZ0), 5)
    sulcos = []
    for r in RODAS:
        corta = [p for p in r if p[1] < 37.6]
        sulcos += [paralela(corta, d) for d in (-0.22, 0, 0.22)]
    lacos = [ext] + list(LACOS.values()) + CURVAS_POCA
    lacos[2] = [(x, min(z, 37.4)) for x, z in lacos[2]]
    LACOS["caminho"][:] = lacos[2]
    margens = [contorno_poca(p, 14, 1.45) for p in POCAS[:7]]
    listas = [(l, True) for l in lacos] + [(s, False) for s in sulcos]
    pontos = [p for m in margens for p in m if folga(p, listas, 0.3)]
    feitos = list(pontos)
    x = OX0
    for passo, cond in ((1.55, lambda x, z: PX0 <= x <= PX1 and z >= 5.5), (3.6, lambda x, z: not (PX0 <= x <= PX1 and z >= 5.5))):
        for i in range(int((OX1 - OX0) / passo) + 1):
            for j in range(int((OZ1 - OZ0) / passo) + 1):
                p = (OX0 + (i + 0.5 * (j % 2)) * passo + rnd.uniform(-.25, .25) * passo * 0.6, OZ0 + j * passo + rnd.uniform(-.25, .25) * passo * 0.6)
                if not (OX0 + 1 < p[0] < OX1 - 1 and OZ0 + 1 < p[1] < OZ1 - 0.9) or not cond(*p) or na_casa(p[0], p[1] - 0.5):
                    continue
                if folga(p, listas, 0.5 * min(passo, 1.5)):
                    pontos.append(p)
    pts, tris = triangular(pontos, lacos, sulcos)
    miolo = lambda x, z: PX0 <= x <= PX1 and z >= 5
    a = malha_chao("terreno_patio", pts, tris, lambda x, z: not na_casa(x, z) and miolo(x, z), material_em)
    b = malha_chao("terreno_borda", pts, tris, lambda x, z: not na_casa(x, z) and not miolo(x, z), material_em)
    return a, b


COLUNAS = [-34, -26, -19, -13.5, -9.5, -6.3, -4.4, -3.3, -2.5, -1.6, -0.98, -0.74, -0.5, 0.0, 0.5, 0.74, 0.98, 1.6, 2.5, 3.3, 4.4, 6.3, 9.5, 14, 20, 27, 35]


def estrada():
    """De Z 38 a 114: mesmas colunas do limite do patio, para nao abrir fresta."""
    zs = [38.0]
    while zs[-1] < FIM - 1:
        zs.append(zs[-1] + (2.4 if zs[-1] < 62 else 3.4))
    pts, tris = [], []
    n = len(COLUNAS)
    for z in zs:
        ex = estrada_x(z)
        for x in COLUNAS:
            pts.append((x + ex * (1 - suave(3.3, 14, abs(x))), z))
    for j in range(len(zs) - 1):
        for i in range(n - 1):
            a = j * n + i
            tris += [(a, a + 1, a + n + 1), (a, a + n + 1, a + n)] if (i + j) % 2 else [(a, a + 1, a + n), (a + 1, a + n + 1, a + n)]
    def qual(x, z):
        if any(dist_poca(p, x, z) < 1 for p in POCAS[7:]) and False:
            return POCA
        return TERRA if abs(x - estrada_x(z)) < 2.5 else GRAMA
    m = malha_chao("terreno_estrada", pts, tris, lambda x, z: True, qual)
    for p in POCAS[7:]:     # laminas de agua por cima do sulco
        c = contorno_poca(p, 20)
        y = max(cota(x, z) for x, z in c) + 0.03
        v = [Vector((p[0], y, p[1]))] + [Vector((x, y, z)) for x, z in c]
        m.peca(v, [(0, 1 + (i + 1) % 20, 1 + i) for i in range(20)], POCA, (0, 0, 1))
    return m


def detalhes():
    """Capim nas divisas, pedras soltas e lajes do caminho: quebram a linha reta do chao."""
    g, p = Malha("terreno_capim", semente=61), Malha("terreno_pedras", semente=63)
    r = g.rnd
    def tufo(x, z, h, n=7):
        y = altura(x, z)
        for i in range(n):
            a = 2 * math.pi * (i + r.random() * 0.7) / n
            d, l = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            hh, w = h * r.uniform(0.6, 1.25), 0.011 + h * 0.035
            b = Vector((x, y - 0.03, z)) + d * 0.03
            m1 = b + d * hh * 0.15 + Vector((0, hh * 0.55, 0))
            v = [b, m1 + l * w, b + d * hh * r.uniform(0.35, 0.7) + Vector((0, hh, 0)), m1 - l * w]
            t = r.uniform(0.65, 1.0)
            g.peca(v, [(0, 1, 2), (0, 2, 3)], "mat_planta", tom=t, normais_v=[(d.x * 0.3, 1, d.z * 0.3)] * 4)
    evita = lambda x, z: (-3.9 < x < -0.5 and z < 9.4) or (abs(x) < 2.0 and z > 26) or material_em(x, z) == POCA
    bordas = [q for l in (CASCALHO, CAMINHO) for q in l] + [(x / 2, 6.35 + r.random() * 0.4) for x in range(-24, 27)]
    r.shuffle(bordas)
    k = 0
    for x, z in bordas:
        x, z = x + r.uniform(-.3, .3), z + r.uniform(-.3, .3)
        if evita(x, z) or k >= 112:
            continue
        tufo(x, z, r.uniform(0.18, 0.42))
        k += 1
    def pedra(x, z, a, b, h, lados=6):
        y = altura(x, z)
        f = r.random() * 6
        aneis = []
        for hh, e in ((-0.06, 1.0), (h * 0.55, 0.95), (h, 0.6)):
            aneis += [Vector((x + math.cos(f + 6.283 * i / lados) * a * e * (1 + 0.2 * math.sin(i * 2.4 + f)), y + hh,
                              z + math.sin(f + 6.283 * i / lados) * b * e * (1 + 0.2 * math.cos(i * 1.7 + f)))) for i in range(lados)]
        fs = [(j * lados + i, (j + 1) * lados + i, (j + 1) * lados + (i + 1) % lados, j * lados + (i + 1) % lados) for j in range(2) for i in range(lados)]
        fs.append(tuple(range(2 * lados, 3 * lados))[::-1])
        p.peca(aneis, fs, PEDRA, tom=r.uniform(0.6, 1.0), liso=35)
    # lajes da escada ao cascalho e as do caminho dos chales, sumindo na agua
    for x, z, a, b in ((-2.75, 7.75, .42, .3), (-1.75, 7.8, .45, .32), (-2.35, 8.45, .5, .3), (-1.4, 8.55, .36, .28), (-2.95, 9.1, .38, .28), (-2.0, 9.2, .46, .3)):
        pedra(x, z, a, b, 0.022, 7)
    for i in range(7):
        x = -10.9 - i * 0.95
        pedra(x, 9.3 - i * 0.2 + r.uniform(-.2, .2), 0.4, 0.31, 0.035 - 0.004 * i, 7)
    for x, z, s in ((-3.3, 33.0, .35), (3.2, 32.6, .28), (3.6, 34.9, .4), (-3.7, 35.2, .3), (13.6, 9.6, .3), (-11.8, 13, .22), (13.4, 20, .25), (-4.3, 8.4, .2), (0.2, 8.2, .22), (5.2, 27.2, .3)):
        pedra(x, z, s, s * 0.8, s * 0.7)
    return g, p


def colisao_chao():
    nx, nz = 20, 17
    xs = [PX0 + (PX1 - PX0) * i / nx for i in range(nx + 1)]
    zs = [6 + (PZ1 - 6) * i / nz for i in range(nz + 1)]
    v = [(x, altura(x, z), z) for z in zs for x in xs]
    f = []
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            f += [(a, a + nx + 1, a + nx + 2), (a, a + nx + 2, a + 1)]
    colisao_malha("col_terreno", v, f)


if __name__ == "__main__":
    limpar()
    import ext_varanda, ext_casa
    a, b = patio()
    c = estrada()
    g, p = detalhes()
    casa = [ext_varanda.zinco(), ext_varanda.assoalho(), ext_casa.fachada(), ext_casa.telhado(), ext_casa.laterais()]
    oclusao([a, b, p, g], alcance=3.0, forca=0.45, raios=24, outras=casa)
    for m in (a, b, c, g, p):
        m.objeto()
    colisao_chao()
    guia = vazio("guia_estrada", (0, 0, 0))
    for i in range(9):
        z = 34 + i * 9.5
        vazio(f"estrada_{i}", (estrada_x(z), estrada_y(z), z), guia)
    exportar("terreno.glb")
    resumo("terreno.glb", (a, b, c, g, p))
