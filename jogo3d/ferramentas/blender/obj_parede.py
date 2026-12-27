"""Objetos de parede: quadro de chaves e mapa turístico. Origem no centro da face de trás."""
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obj_texturas  # noqa: E402
from obj_comum import Peca, exportar, material, mover, nova_cena, rot  # noqa: E402
from mathutils import Vector  # noqa: E402

LAT, PRE, ESC, CLA = 'mat_latao', 'mat_preto', 'mat_madeira_escura', 'mat_madeira_clara'
FONTE = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'


def quadro_chaves():
    nova_cena()
    chaveiro = material('mat_cor_chaveiro', '#8c2f22', .6)
    p = Peca('quadro_chaves')
    p.caixa((0, 0, .008), (.75, .55, .016), CLA, sem=('z-',))
    for s in (-1, 1):
        p.caixa((0, s * .2775, .016), (.80, .045, .032), ESC, .005)
        p.caixa((s * .3775, 0, .016), (.045, .512, .032), ESC, .005)
    p.texto('CHALÉS', .026, ESC, mover(0, .222, .0168), fonte=FONTE, res=1)
    for i in range(6):
        x, y = (-.235, 0, .235)[i % 3], (.150, -.080)[i // 3]
        p.caixa((x, y, .0175), (.062, .044, .004), LAT, sem=('z-',))
        p.texto(str(i + 1), .028, PRE, mover(x, y, .0202), fonte=FONTE, res=2)
        gx, gy = x, y - .042          # ponta do gancho
        p.tubo([(gx, gy + .004, .016), (gx, gy, .030), (gx, gy, .040), (gx, gy + .006, .045), (gx, gy + .013, .045)],
               .0032, LAT, 5)
        if i == 5:
            continue                  # a chave do Chalé 06 não está aqui
        def anel(cx, cy, r, z, esp):
            return [(cx + r * math.sin(a), cy + r * math.cos(a), z) for a in (2 * math.pi * k / 9 for k in range(9))], esp
        pts, e = anel(gx, gy - .0075, .010, .037, .0013)
        p.tubo(pts, e, 'mat_metal_escuro', 3, fechado=True)
        # chave antiga: argola, haste e dentes, caindo para a direita
        m = mover(gx, gy - .0165, .0335) @ rot(z=15 + 4 * (i % 2))
        pts = [m @ Vector((.0145 * math.sin(a), -.012 + .013 * math.cos(a), 0)) for a in (2 * math.pi * k / 10 for k in range(10))]
        p.tubo(pts, .0030, 'mat_metal_escuro', 4, fechado=True)
        p.caixa((0, -.062, 0), (.0072, .078, .005), 'mat_metal_escuro', matriz=m)
        p.caixa((.0115, -.096, 0), (.017, .008, .0035), 'mat_metal_escuro', matriz=m)
        p.caixa((.0095, -.080, 0), (.013, .007, .0035), 'mat_metal_escuro', matriz=m)
        # chaveiro de couro, caindo para a esquerda
        m = mover(gx, gy - .0165, .0415) @ rot(z=-24 + 5 * (i % 3))
        p.forma([[(-.004, .002), (-.012, -.010), (-.012, -.058), (.012, -.058), (.012, -.010), (.004, .002)]], .004, chaveiro, m)
    p.objeto()
    exportar('quadro_chaves.glb')


def mapa_turistico():
    nova_cena()
    tmp = os.path.join(tempfile.gettempdir(), 'mapa_turistico.png')
    obj_texturas.mapa(tmp)
    mat = material('mat_cor_mapa', rugosidade=.9, imagem=tmp)
    L, A = .90, .65
    p = Peca('mapa_turistico')
    # folha com leve ondulação e os cantos de baixo descolando da parede
    nx, ny = 12, 6
    def z(u, v):
        solto = max(0, 1 - math.hypot((min(u, 1 - u)) / .16, v / .22))
        return .0025 + .0022 * math.sin(u * math.pi * 3) ** 2 * (1 - v) + .016 * solto ** 1.5
    v = [((u / nx - .5) * L, (w / ny - .5) * A, z(u / nx, w / ny)) for w in range(ny + 1) for u in range(nx + 1)]
    f = [(w * (nx + 1) + u, w * (nx + 1) + u + 1, (w + 1) * (nx + 1) + u + 1, (w + 1) * (nx + 1) + u) for w in range(ny) for u in range(nx)]
    p._juntar(v, f, mat, uvs=[[((k % (nx + 1)) / nx, (k // (nx + 1)) / ny) for k in q] for q in f], recalcular=False)
    for x, y in ((-.43, .305), (.43, .305), (0, .305), (-.40, -.24), (.40, -.24)):   # tachinhas
        p.torno([(.0085, 0), (.0085, .002), (.006, .005), (0, .0062)], LAT, 9, mover(x, y, .0035) @ rot(90))
    p.objeto()
    # etiqueta sobre o acesso à estação; canto de baixo levantado, convidando a puxar
    ex, ey = (850 / 1024 - .5) * L, (.5 - 274 / 740) * A
    e = Peca('etiqueta')
    lx, ly, n = .142, .148, 5
    def ez(u, w):
        return .0008 + .020 * max(0, (u - w) - .45) ** 2 * 3.2
    v = [((u / n - .5) * lx, (w / n - .5) * ly, ez(u / n, w / n)) for w in range(n + 1) for u in range(n + 1)]
    f = [(w * (n + 1) + u, w * (n + 1) + u + 1, (w + 1) * (n + 1) + u + 1, (w + 1) * (n + 1) + u) for w in range(n) for u in range(n)]
    cor = material('mat_cor_etiqueta', '#ead9a0', .8)
    uvs = lambda fs: [[((k % (n + 1)) / n, (k // (n + 1)) / n) for k in q] for q in fs]
    e._juntar(v, f, cor, uvs=uvs(f), recalcular=False)
    fv = [tuple(reversed(q)) for q in f]
    e._juntar([(x, y, z - .0005) for x, y, z in v], fv, cor, uvs=uvs(fv), recalcular=False)
    ob = e.objeto()
    ob.location = (ex, -.0055, ey)
    exportar('mapa_turistico.glb')


if __name__ == '__main__':
    for q in sys.argv[1:] or ['quadro_chaves', 'mapa_turistico']:
        globals()[q]()
