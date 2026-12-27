"""Interior do carro dos agentes, visto do último banco. Frente do carro para -Z, origem no chão.

Olho do jogador: (0, 1.25, 1.55). Marcadores lugar_1 a lugar_6 no assento, já virados para a frente do carro.
A casca vem da mesma superfície de obj_carro_forma, então vidros, colunas, capô e retrovisores
coincidem com carro_fora.glb.
"""
import math
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402,F401  (antes do mathutils)
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import obj_carro_fora as E  # noqa: E402
import obj_carro_montagem as K  # noqa: E402
from obj_carro_fora import AZUL, METAL, PINT, PLAS  # noqa: E402
from obj_carro_montagem import tom  # noqa: E402
from obj_comum import (GODOT_PARA_BLENDER, SAIDA_OBJETOS, Peca, exportar, material, mover, nova_cena, posicionar,  # noqa: E402
                       rot, vazio)

TEC, VID, CHUVA, TELA, LAMP = 'mat_cor_carro_tecido', 'mat_vidro', 'mat_vidro_chuva', 'mat_tela', 'mat_lampada'
CHAO = .325
LUGARES = {1: (-.38, .40, -.42), 2: (.38, .40, -.42), 3: (-.50, .41, .52), 4: (.15, .41, .54), 5: (.555, .41, .52),
           6: (0, .50, 1.55)}
ESP = .034                                                    # espessura da forração
BEGE, CREME, GRAFITE, PRETO = tom('#cdc2ae'), tom('#ddd4c2'), tom('#7f7b7a'), tom('#2b2b2f')
BANCO, BANCO2, COSTURA, CARPETE = tom('#a6988a'), tom('#bfb2a1'), tom('#574e44'), tom('#6d665e')
CROMO = tom('#c9ccce')
# apelidos das Pecas -> (material final, cor)
TONS = {'mat_preto': (PLAS, PRETO), 'mat_metal_escuro': (PLAS, GRAFITE), 'mat_latao': (METAL, CROMO), 'mat_papel': (PLAS, BEGE),
        'mat_tecido': (TEC, BANCO), 'mat_planta': (TEC, BANCO2), 'mat_teto': (TEC, CREME), 'mat_terra': (TEC, CARPETE),
        'mat_piso': (PINT, AZUL), 'mat_lampada': (LAMP, (1, 1, 1, 1)), 'mat_tela': (TELA, (1, 1, 1, 1)), 'mat_vidro': (VID, (1, 1, 1, 1))}


def materiais():
    from PIL import Image
    E.materiais()
    for n in ('mat_teto', 'mat_terra'):
        material(n, '#ffffff')
    # trama neutra: 1 repetição = 12 cm; a cor vem do vértice
    im = Image.new('L', (64, 64))
    rnd = random.Random(4)
    for x in range(64):
        for y in range(64):
            fio = (x // 4 + y // 4) % 2
            borda = min(x % 4 if fio else y % 4, 3 - (x % 4 if fio else y % 4))
            im.putpixel((x, y), int(205 + (14 if fio else -8) + borda * 16 + rnd.uniform(-9, 9)))
    arq = os.path.join(tempfile.gettempdir(), 'carro_trama.png')
    im.convert('RGB').save(arq)
    material(TEC, rugosidade=.95, imagem=arq)
    K.Montagem.escala_uv = {TEC: 8.0}
    m = material(CHUVA, '#e6eef2', .04)
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Alpha'].default_value = .42
    m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False


class Interior(E.Carro):
    def __init__(self):
        super().__init__()
        self.base = K.reduzir(self.f.malha(2), 1250)
        bm = bmesh.new()
        bm.from_mesh(self.base)
        self.bvh = BVHTree.FromBMesh(bm)
        bm.free()
        self.m = K.Montagem('carro_interior')

    def parede(self, z, y, s, d=0.0):
        """Ponto da forração lateral, d metros para dentro da cabine."""
        p = self.ponto_lado(z, y, s)
        return p - self.f.normal(p) * (ESP + d)

    def px(self, z, y):
        return abs(self.parede(z, y, 1).x)

    # ---------------------------------------------------------------- casca
    def casca(self):
        f, m = self.f, self.m
        self.janelas = []
        for s in (1, -1):
            for j in range(3):
                self.janelas.append((K.lado(s), E.contorno_janela(j, s), E.contorno_janela(j, s, .003), .6, 1.75))
        self.janelas.append((E.vista_parabrisa(), E.contorno_parabrisa(), E.contorno_parabrisa(.003), .5, 1.55))
        self.janelas.append((E.vista_tras(), E.contorno_vidro_tras(), E.contorno_vidro_tras(.003), .5, 1.5))
        casca = K.furar(self.base, [K.prisma(v, c, a, b) for v, _, c, a, b in self.janelas])
        bm = bmesh.new()
        bm.from_mesh(casca)
        for co, no, tira in (((0, 1.078, 0), (0, 1, 0), 0), ((0, 1.610, 0), (0, 1, 0), 0), ((0, 0, -1.17), (0, 0, -1), 1), ((0, CHAO, 0), (0, -1, 0), 1)):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=bool(tira), dist=1e-5)
        bm.to_mesh(casca)
        bm.free()
        K.deslocar(casca, f, -ESP)
        m.casca(casca, f, lambda c: TEC if c.y > 1.595 else PLAS, lambda c: CREME if c.y > 1.595 else BEGE if c.y > 1.070 else GRAFITE, virar=True)
        # molduras: borracha preta junto ao vidro e acabamento claro até a forração
        for v, c, _, _, _ in self.janelas:
            p, n = self.seguir(c, lambda uv, v=v: self.raio(v.ponto(uv), v.d), True, tol=.006)
            p, n = p[::-1], [-x for x in n[::-1]]
            m.perfil(p, n, [(-.013, .006), (-.005, .017), (.005, .019)], PLAS, PRETO)
            m.perfil(p, n, [(.004, .018), (.008, ESP + .008), (.030, ESP - .001)], PLAS, BEGE)
        # assoalho, parede corta-fogo e fundo
        m.grade(lambda u, v: ((2 * u - 1) * .88, CHAO + .01, 2.2 - v * 3.4), 2, 4, TEC, CARPETE)
        m.grade(lambda u, v: ((2 * u - 1) * .87, CHAO + v * .42, -1.12 - v * .06), 1, 1, TEC, CARPETE)

    def costura_teto(self):
        for z in (.30, 1.00, 1.70):
            P, N = self.seguir([(-.60, z), (.60, z)], lambda q: self.cima_(*q), tol=.003)
            P, N = [a - b * ESP for a, b in zip(P, N)], [-b for b in N]
            self.m.friso(P, N, .005, .0025, TEC, tom('#8f8676'))

    # ---------------------------------------------------------------- portas
    def portas(self):
        m = self.m
        p = Peca('portas')
        for s in (1, -1):
            for k, (z0, z1) in enumerate(((-.98, -.035), (.0, 1.02), (1.055, 2.02))):
                X = lambda z, y, d=0.0, s=s: self.parede(z, y, s, d)
                # peitoril e linha entre portas
                zs = [z0 + (z1 - z0) * i / 4 for i in range(5)]
                pts = [X(z, 1.072) for z in zs]
                ns = [Vector((-s, .35, 0)).normalized()] * 5
                m.perfil(pts, ns, [(-.016, -.002), (-.012, .010), (.012, .010), (.016, -.002)], PLAS, GRAFITE, fechado=False)
                if k < 2:
                    pts = [X(z1 + .018, y) for y in (.36, .55, .75, .95, 1.075)]
                    m.friso(pts, [Vector((-s, 0, 0))] * 5, .007, .002, PLAS, PRETO)
                # painel de tecido com costura em volta
                a, b, y0, y1 = z0 + .05, z1 - .05, .805, 1.020
                if k == 2:
                    b = 1.78
                m.grade(lambda u, v, a=a, b=b: X(a + (b - a) * u, y0 + (y1 - y0) * v, .006), 5, 2, TEC, BANCO2, inverter=s < 0)
                borda = K.arredondar([(a, y0), (b, y0), (b, y1), (a, y1)], .02, 2)
                pts = [X(z, y, .006) for z, y in borda]
                m.friso(pts, [Vector((-s, 0, 0))] * len(pts), .006, .002, PLAS, tom('#2c2a2c'), True)
                if k < 2:
                    l = z1 - z0
                    zc = z0 + l * .56
                    # apoio de braço: seção que nasce e morre na porta
                    secs = []
                    for t, e in ((-1, .15), (-.88, .8), (-.6, 1), (.6, 1), (.88, .8), (1, .15)):
                        z = zc + t * l * .33
                        q = X(z, .74)
                        secs.append([(q.x - s * d * e, y, z) for d, y in ((-.01, .690), (.050, .705), (.068, .735), (.060, .762), (.030, .772), (-.01, .772))])
                    p.loft(secs, 'mat_metal_escuro')
                    q = X(zc - l * .12, .78)
                    p.caixa((q.x - s * .036, .777, q.z), (.040, .010, .115), 'mat_preto', sem=('y-',))          # botões do vidro
                    for dz in (-.028, .028):
                        p.caixa((q.x - s * .036, .784, q.z + dz), (.020, .007, .026), 'mat_latao')
                    # puxador em arco
                    zz = zc + l * .17
                    pts = [tuple(X(zz + dz, y, d)) for dz, y, d in ((-.085, .800, .0), (-.075, .806, .040), (0, .812, .050), (.075, .806, .040), (.085, .800, .0))]
                    p.tubo(pts, [.011, .011, .012, .011, .011], 'mat_metal_escuro', 6)
                    # maçaneta cromada na concha
                    q = X(z0 + l * .17, .925, .008)
                    p.caixa(tuple(q), (.010, .060, .125), 'mat_preto')
                    p.caixa((q.x - s * .012, q.y, q.z + .012), (.012, .022, .080), 'mat_latao', .004)
                    # porta-objetos com boca escura
                    zb, w = z0 + l * .58, l * .56
                    q = X(zb, .47)
                    p.caixa((q.x - s * .030, .470, zb), (.080, .150, w), 'mat_metal_escuro', .018)
                    p.caixa((q.x - s * .030, .5455, zb), (.052, .003, w - .05), 'mat_preto')
                    # alto-falante
                    q = X(z0 + l * .16, .50, .002)
                    mt = mover(*q) @ rot(z=90 * s)
                    p.torno([(.082, 0), (.076, .013), (.066, .004)], 'mat_metal_escuro', 12, mt)
                    p.torno([(.066, .004), (0, .009)], 'mat_preto', 12, mt)
                else:
                    # último banco: porta-copos e caixa de roda forrada
                    q = X(1.46, .62)
                    p.caixa((s * .765, .655, 1.45), (.17, .060, .62), 'mat_metal_escuro', .018)
                    p.caixa((s * .765, .47, 1.42), (.20, .32, .74), 'mat_terra', .06)
                    for zc in ((1.24, 1.34) if s > 0 else (1.24,)):
                        p.torno([(.040, .001), (.036, .0025), (.034, .001)], 'mat_latao', 12, mover(s * .765, .685, zc))
                        p.torno([(.034, .001), (0, .001)], 'mat_preto', 12, mover(s * .765, .685, zc), avesso=True)
            # alças do teto
            for z in (-.24, .52, 1.42):
                pts = []
                for dz, d in ((-.095, .0), (-.080, .032), (0, .040), (.080, .032), (.095, .0)):
                    q = self.ponto_lado(z + dz, 1.612, s)
                    pts.append(tuple(q - self.f.normal(q) * (ESP + d) + Vector((0, -.004, 0))))
                p.tubo(pts, [.010, .009, .010, .009, .010], 'mat_papel', 6)
        m.peca(p, TONS)

    def teto(self):
        p = Peca('teto')
        y = self.cima_(.36, -.24).y - ESP
        for s in (1, -1):                                   # para-sóis
            q = mover(s * .36, y - .034, -.300) @ rot(x=-16, z=-3 * s)
            p.caixa((0, 0, 0), (.44, .018, .165), 'mat_teto', .008, q)
            p.tubo([q @ Vector((-s * .20, 0, -.075)), q @ Vector((s * .20, 0, -.075))], .007, 'mat_papel', 5)
        y = self.cima_(0, .15).y - ESP
        p.caixa((0, y - .006, .15), (.23, .020, .13), 'mat_papel', .008)
        for s in (1, -1):
            p.caixa((s * .098, y - .018, .15), (.018, .008, .030), 'mat_preto')
        self.y_luz = y - .018
        self.m.peca(p, TONS)

    # ---------------------------------------------------------------- painel
    def difusor(self, p, x, y, z, l, h, mt=None):
        """Saída de ar: caixa funda, moldura e aletas."""
        mt = (mt or Matrix.Identity(4)) @ mover(x, y, z)
        for a, b, c, d in ((0, h / 2 + .005, l + .020, .010), (0, -h / 2 - .005, l + .020, .010), (l / 2 + .005, 0, .010, h), (-l / 2 - .005, 0, .010, h)):
            p.caixa((a, b, .002), (c, d, .016), 'mat_metal_escuro', matriz=mt, sem=('z-',))
        p.quadro((0, 0, -.010), l, h, 'mat_preto', mt)
        n = 4
        for i in range(n):
            p.caixa((0, 0, 0), (l, .0035, .014), 'mat_metal_escuro', matriz=mt @ mover(0, -h / 2 + h * (i + .5) / n, .000) @ rot(x=22), sem=('x-', 'x+', 'z-'))
        p.caixa((0, 0, .006), (.010, h * .5, .008), 'mat_latao', matriz=mt, sem=('z-',))

    def painel(self):
        p = Peca('painel')
        vb = E.vista_parabrisa()
        secs, larg, n = [], .842, 12
        for i in range(n + 1):
            x = -larg + 2 * larg * i / n
            q = self.raio(vb.ponto((max(-.70, min(.70, x)), -.378)), vb.d)
            c = .040 * (x / larg) ** 2
            secs.append([(x, y, z - (c if z > -1 else 0)) for z, y in
                         ((q.z + .010, q.y - .022), (-1.05, 1.050), (-.93, 1.046), (-.865, 1.034), (-.828, 1.010), (-.814, .975), (-.818, .930),
                          (-.830, .840), (-.862, .760), (-.900, .620), (-1.10, .600))])
        p.loft(secs, 'mat_metal_escuro', tampas=False)
        # faixa clara e porta-luvas
        curva = lambda x: .040 * (x / larg) ** 2
        p.grade(lambda u, v: (.10 + .70 * u, .858 + .050 * v, -.8225 + .0075 * v - curva(.10 + .70 * u)), 6, 1, 'mat_papel')
        p.caixa((.45, .765, -.862), (.46, .125, .030), 'mat_metal_escuro', .010, rot(x=0))
        p.caixa((.45, .812, -.844), (.080, .014, .008), 'mat_latao')
        for x in (-.42, 0, .42):                                      # desembaçador
            p.caixa((x, 1.0515, -1.075), (.30, .003, .022), 'mat_preto')
        # nicho dos instrumentos: aba em arco
        arco = lambda a, r, z: (-.38 + (.205 + r) * math.cos(a), .962 + (.118 + r) * math.sin(a) ** .8, z)
        angs = [math.pi * i / 10 for i in range(11)]
        for (r0, z0), (r1, z1) in (((-.004, -.832), (0, -.775)), ((0, -.775), (.014, -.772)), ((.014, -.772), (.016, -.93))):
            v = [arco(a, r0, z0) for a in angs] + [arco(a, r1, z1) for a in angs]
            p._juntar(v, [(i, i + 1, 12 + i, 11 + i) for i in range(10)], 'mat_metal_escuro', liso=True, recalcular=False)
        fundo = [(-.38, .962, -.832)] + [arco(a, -.004, -.832) for a in angs]
        p._juntar(fundo, [(0, i, i + 1) for i in range(1, 11)], 'mat_preto', recalcular=False)
        p.caixa((-.38, .935, -.825), (.400, .060, .020), 'mat_metal_escuro', .004)
        for x, r in ((-.455, .048), (-.305, .048)):                   # aros dos relógios (ponteiros no nó painel_luz)
            mt = mover(x, 1.012, -.826) @ rot(x=90)
            p.torno([(r + .004, 0), (r + .003, .006), (r - .002, .005), (r - .003, 0)], 'mat_latao', 18, mt)
        # coluna central
        p.caixa((-.055, .860, -.838), (.255, .330, .070), 'mat_metal_escuro', .012)
        p.caixa((-.055, .925, -.803), (.205, .078, .012), 'mat_preto', .005)
        for s in (-1, 1):
            self.difusor(p, -.055 + s * .060, .992, -.800, .092, .040)
            p.torno([(.013, 0), (.012, .012), (0, .012)], 'mat_latao', 10, mover(-.055 + s * .086, .912, -.798) @ rot(90))
            self.difusor(p, s * .735, .968, -.852, .105, .058, None)
        for k in range(5):
            p.caixa((-.099 + k * .022, .896, -.796), (.016, .010, .006), 'mat_metal_escuro')
        for k in range(3):
            mt = mover(-.125 + k * .07, .822, -.803) @ rot(90)
            p.torno([(.026, 0), (.026, .004), (.020, .004), (.018, .018), (0, .018)], 'mat_preto', 14, mt)
            p.caixa((0, .0185, .008), (.003, .002, .014), 'mat_papel', matriz=mt)
        # console: câmbio com coifa, freio de mão, porta-copos e apoio
        p.caixa((-.03, .47, -.60), (.21, .27, .50), 'mat_metal_escuro', .025)
        p.caixa((-.03, .485, -.18), (.21, .30, .40), 'mat_metal_escuro', .025)
        p.caixa((-.03, .655, -.13), (.20, .065, .28), 'mat_tecido', .024, seg=2)
        p.torno([(.060, 0), (.040, .028), (.018, .070), (.012, .075)], 'mat_preto', 8, mover(-.03, .604, -.66))
        p.tubo([(-.03, .66, -.66), (-.03, .735, -.675)], .008, 'mat_latao', 6, tampas=False)
        p.esfera((-.03, .757, -.678), (.024, .030, .024), 'mat_preto', 10, 6)
        p.tubo([(.045, .61, -.36), (.045, .66, -.45), (.045, .69, -.50)], [.014, .014, .015], 'mat_preto', 7)
        for z in (-.50,):
            p.torno([(.042, .001), (.038, .004), (.035, .001)], 'mat_latao', 12, mover(-.065, .604, z))
            p.torno([(.035, .001), (0, .001)], 'mat_preto', 12, mover(-.065, .604, z), avesso=True)
        # coluna de direção e alavancas
        p.caixa((-.38, .890, -.80), (.095, .085, .17), 'mat_metal_escuro', .020)
        for s in (-1, 1):
            p.tubo([(-.38 + s * .04, .905, -.785), (-.38 + s * .16, .928, -.770)], [.006, .010], 'mat_preto', 6)
        for x, y in ((-.47, .50), (-.36, .50), (-.25, .47)):          # pedais
            p.caixa((x, y, -.99), (.060, .075, .014), 'mat_preto')
        self.m.peca(p, TONS)

    # ---------------------------------------------------------------- bancos
    @staticmethod
    def estofado(p, mat, l, h, e, mt, seg=14, macio=.10, quina=4.5, topo=1.0, simples=False):
        """Almofada: seções em superelipse no plano XZ, empilhadas em Y de 0 a h, com as pontas arredondadas."""
        secs = []
        r = min(macio, h * .48)
        perfil = ((0, r * .62), (r * .30, r * .20), (r, 0), (h * .55, 0), (h - r, 0), (h - r * .30, r * .20), (h, r * .62))
        for y, k in (perfil[2:3] + perfil[4:] if simples else perfil):
            t = y / h
            a, b = (l / 2) * (1 + (topo - 1) * t) - k, e / 2 - k * min(1, e / (2.2 * r))
            secs.append([(a * abs(math.cos(g)) ** (2 / quina) * math.copysign(1, math.cos(g)), y,
                          b * abs(math.sin(g)) ** (2 / quina) * math.copysign(1, math.sin(g))) for g in
                         (2 * math.pi * (i + .5) / seg for i in range(seg))])
        p.loft(secs, mat, mt, liso=True)

    def costura(self, pts, normal, larg=.005, alt=.0015, cor_=COSTURA, fechado=False):
        self.m.friso([Vector(q) for q in pts], [normal] * len(pts), larg, alt, TEC, cor_, fechado)

    def banco(self, x, y, z, l, topo, cabeca=(.25, .135), frente=True):
        p = Peca('banco')
        # assento
        ma = mover(x, y - .150, z - .035)
        p.caixa((0, .010, 0), (l - .05, .07, .46), 'mat_metal_escuro', matriz=ma, sem=('y+', 'y-'))
        self.estofado(p, 'mat_tecido', l, .150, .52, ma @ mover(0, .012, 0), 12, macio=.055, quina=6, simples=True)
        # encosto, com ombros mais estreitos
        alt = topo - y + .04
        mb = mover(x, y - .035, z + .245) @ rot(x=13)
        self.estofado(p, 'mat_tecido', l, alt, .125, mb, macio=.075, quina=5, topo=.90)
        n = (mb.to_3x3() @ Vector((0, 0, 1))).normalized()
        # costas: painel rígido, porta-revista de tecido e vivo em volta
        c = K.arredondar([(-l * .37, .06), (l * .37, .06), (l * .335, alt - .07), (-l * .335, alt - .07)], .05, 3)
        p.forma([c], .010, 'mat_metal_escuro', mb @ mover(0, 0, .058), .004)
        c = K.arredondar([(-l * .30, .10), (l * .30, .10), (l * .29, alt * .52), (-l * .29, alt * .52)], .025, 2)
        p.forma([c], .010, 'mat_tecido', mb @ mover(0, 0, .068))
        a, b = mb @ Vector((-l * .29, alt * .50, .0785)), mb @ Vector((l * .29, alt * .50, .0785))
        self.costura([a, b], n, .012)
        # gomos do lado da frente
        if frente:
            nf = -n
            for k in range(1, 5):
                h = alt * (.10 + .17 * k)
                self.costura([mb @ Vector((-l * .27, h, -.0625)), mb @ Vector((l * .27, h, -.0625))], nf)
            for s in (1, -1):
                self.costura([mb @ Vector((s * l * .28, .06, -.0625)), mb @ Vector((s * l * .28, alt * .86, -.0625))], nf)
                self.costura([(x + s * l * .28, y + .0125, z - .26), (x + s * l * .28, y + .0125, z + .16)], Vector((0, 1, 0)))
            for k in range(3):
                zz = z - .20 + k * .11
                self.costura([(x - l * .27, y + .0125, zz), (x + l * .27, y + .0125, zz)], Vector((0, 1, 0)))
        if cabeca:
            for s in (-1, 1):
                p.tubo([mb @ Vector((s * .05, alt - .02, 0)), mb @ Vector((s * .05, alt + .06, 0))], .006, 'mat_latao', 5, tampas=False)
            self.estofado(p, 'mat_tecido', cabeca[0], cabeca[1], .095, mb @ mover(0, alt + .032, -.004), 12, .045, 3.2, .92)
        self.m.peca(p, TONS)
        return mb, alt

    def bancos(self):
        for i in (1, 2):
            self.banco(*LUGARES[i], .48, .93, frente=False)
        self.enc = {}
        for i, x, l, cab in ((3, -.51, .585, (.24, .10)), (4, .125, .385, (.19, .075)), (5, .565, .385, (.24, .10))):
            self.enc[i] = self.banco(x, .41, .52, l, .90, cab, frente=False)
        # banco do jogador: o encosto fica atrás da câmera
        for s in (-1, 1):
            self.banco(s * .315, .50, 1.55, .625, 1.03, (.25, .12))

    # ---------------------------------------------------------------- cintos
    def fita(self, pts, normais, larg=.046):
        """Fita de dois lados."""
        self.m.perfil(pts, normais, [(-larg / 2, 0), (larg / 2, 0)], PLAS, tom('#3c3c41'), fechado=False)
        self.m.perfil(pts[::-1], [-n for n in normais[::-1]], [(-larg / 2, .0015), (larg / 2, .0015)], PLAS, tom('#3c3c41'), fechado=False)

    def corpo_sentado(self):
        """Superfície do agente_sentado, para os cintos passarem por cima dele e não por dentro."""
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(SAIDA_OBJETOS), 'personagens', 'agente_sentado.glb'))
        bpy.context.view_layer.update()
        v, f = [], []
        novos = set(bpy.data.objects) - antes
        mats = set(bpy.data.materials)
        volta = GODOT_PARA_BLENDER.inverted()
        for o in novos:
            if o.type != 'MESH':
                continue
            b = len(v)
            v += [Matrix.Rotation(math.pi, 4, 'Y') @ (volta @ (o.matrix_world @ q.co)) for q in o.data.vertices]
            f += [tuple(i + b for i in q.vertices) for q in o.data.polygons]
        for o in novos:
            bpy.data.objects.remove(o)
        return BVHTree.FromPolygons(v, f)

    def cintos(self):
        corpo = self.corpo_sentado()
        p = Peca('cinto')
        dados = {1: (-1, (-.02, 1.44)), 2: (1, (-.02, 1.44)), 3: (-1, (1.035, 1.44)), 5: (1, (1.035, 1.44)), 4: (1, None)}
        for i, (s, coluna) in dados.items():
            o = Vector(LUGARES[i])
            # tronco: do ombro (lado da coluna) ao quadril oposto
            frente = []
            for k in range(8):
                t = k / 7
                x, y = s * (.095 - .235 * t), .500 - .400 * t
                h = corpo.ray_cast(Vector((x, y, -1)), Vector((0, 0, 1)))[0]
                frente.append(Vector((x, y, (h.z if h else -.10) - .012)))
            for _ in range(6):                               # a fita estica por cima dos vãos
                for k in range(1, 7):
                    frente[k].z = min(frente[k].z, (frente[k - 1].z + frente[k + 1].z) / 2)
            alto = corpo.ray_cast(Vector((s * .105, .60, .0)), Vector((0, -1, 0)))[0]
            ombro = Vector((s * .105, (alto.y if alto else .52) + .012, .0))
            if coluna:
                q = self.parede(coluna[0], coluna[1], s, .020)
                p.caixa(tuple(q), (.030, .075, .055), 'mat_papel')
                p.torno([(.024, 0), (.022, .012), (0, .012)], 'mat_metal_escuro', 8, mover(*q) @ rot(z=90 * s) @ mover(0, .012, 0))
                ancora = q - Vector((s * .012, .02, 0))
                # trecho que desce pela coluna até o assoalho
                pt = [self.parede(coluna[0], y, s, .016) for y in (1.42, 1.25, 1.10)] + [self.parede(coluna[0], y, s, .022) for y in (1.06, .75, .42)]
                self.fita(pt, [Vector((-s, 0, 0))] * 6)
            else:
                ancora = Vector((.24, .955, .80))
            pts = [ancora, o + ombro + Vector((0, .002, .055)), o + ombro] + [o + q for q in frente]
            ns = [Vector((-s * .5, .5, .6)).normalized(), Vector((0, .9, .4)).normalized(), Vector((0, .85, -.5)).normalized()] + [Vector((0, .15, -1)).normalized()] * 8
            self.fita(pts, ns)
            # fecho no quadril
            fim = o + frente[-1]
            p.caixa(tuple(fim + Vector((-s * .012, -.018, .012))), (.034, .060, .022), 'mat_preto', .005, rot(0))
            p.caixa(tuple(fim + Vector((-s * .012, .008, -.001))), (.020, .012, .004), 'mat_latao')
        # cinto do jogador: do ombro direito ao quadril esquerdo, na parte de baixo da visão
        alto_ = self.parede(2.00, 1.30, 1, .020)
        pts = [alto_] + [Vector(q) for q in ( (.30, 1.08, 1.80), (.200, 1.000, 1.62), (.125, .895, 1.45), (.030, .780, 1.395), (-.080, .680, 1.375), (-.170, .600, 1.42))]
        ns = [Vector(q).normalized() for q in ((-.6, .7, .2), (0, .95, .2), (0, .8, -.6), (0, .45, -.9), (0, .45, -.9), (0, .5, -.85), (-.2, .5, -.8))]
        self.fita(pts, ns)
        p.caixa((0, 0, 0), (.045, .075, .028), 'mat_preto', .006, mover(-.185, .575, 1.43) @ rot(x=-20))
        p.caixa(tuple(alto_), (.030, .075, .055), 'mat_papel')
        self.m.peca(p, TONS)

    # ---------------------------------------------------------------- viagem
    def viagem(self):
        m = self.m
        # mochila no chão, entre os bancos, encostada na porta direita
        p = Peca('mochila')
        mt = mover(.50, CHAO + .015, 1.10) @ rot(y=-14, x=-9)
        self.estofado(p, 'mat_tecido', .30, .42, .17, mt, 14, .10, 3.2, .82)
        self.estofado(p, 'mat_planta', .22, .21, .07, mt @ mover(0, .04, .095), 12, .05, 3.6, .92)
        for s in (-1, 1):
            p.tubo([tuple(mt @ Vector(q)) for q in ((s * .07, .40, -.05), (s * .085, .33, -.115), (s * .085, .16, -.12), (s * .10, .05, -.07))], .011, 'mat_terra', 5)
        p.tubo([tuple(mt @ Vector(q)) for q in ((-.035, .405, 0), (-.030, .450, 0), (.030, .450, 0), (.035, .405, 0))], .008, 'mat_terra', 5)
        p.tubo([tuple(mt @ Vector((x, .30 + .03 * math.cos(x * 12), .079 - 3 * x * x))) for x in (-.075, -.04, 0, .04, .075)], .0035, 'mat_latao', 4)
        m.peca(p, {**TONS, 'mat_tecido': (TEC, tom('#a4513c')), 'mat_planta': (TEC, tom('#8c4433')), 'mat_terra': (TEC, tom('#4a3d38'))})
        # casaco jogado sobre o encosto da esquerda
        mb, alt = self.enc[3]
        def pano(u, v):
            c = v * .74 - .20                                 # comprimento ao longo do pano; 0 no topo
            x = (u - .5) * (.31 + .12 * min(1, max(0, c + .01) * 6)) + .015 * math.sin(v * 9)
            solto = min(1, max(.15, abs(c - .01) * 9))           # estica em cima do encosto, enruga onde cai
            dobra = solto * (.010 * math.sin(u * 17 + v * 3) + .007 * math.sin(u * 31 - v * 5))
            if c < -.05:
                y, z = alt + .012 + (c + .05), -.075
            elif c < .10:
                a = (c + .05) / .15 * math.pi
                y, z = alt + .012 + .028 * math.sin(a), -.075 * math.cos(a) + .006
            else:
                y, z = alt + .012 - (c - .10), .092 + .02 * min(1, (c - .10) * 5)
                y -= .05 * math.sin(u * 5 + .6) * max(0, c - .25)
            return mb @ Vector((x - .03, y + (dobra if -.05 <= c <= .10 else 0), z + (abs(dobra) * 1.3 + .004) * (1 if c > .02 else -1)))
        m.grade(pano, 11, 11, TEC, tom('#8b9a62'), inverter=True)
        m.friso([pano(.52, t) for t in (.42, .55, .7, .85, 1)], [(mb.to_3x3() @ Vector((0, 0, 1)))] * 5, .010, .009, TEC, tom('#5c683f'))
        # garrafa d'água no porta-copos do último banco
        p = Peca('garrafa')
        g = mover(.765, .687, 1.24)
        p.torno([(0, .002), (.030, .002), (.032, .012), (.032, .090), (.029, .100), (.032, .110), (.032, .150), (.014, .185), (.013, .200)], 'mat_vidro', 12, g)
        p.torno([(0, .004), (.0295, .006), (.0295, .118), (0, .118)], 'mat_planta', 10, g)
        p.torno([(.0325, .052), (.0325, .090)], 'mat_papel', 12, g)
        p.torno([(.0155, .188), (.0155, .206), (0, .207)], 'mat_preto', 10, g)
        m.peca(p, {**TONS, 'mat_planta': (VID, (1, 1, 1, 1)), 'mat_papel': (PLAS, tom('#5f8fb0')), 'mat_preto': (PLAS, tom('#3f78a8'))})
        # copo de papel no console e pacote de biscoito aberto, sem marca
        p = Peca('lanche')
        g = mover(-.065, .604, -.50)
        p.torno([(.027, 0), (.037, .100), (.039, .102)], 'mat_papel', 12, g)
        p.torno([(.040, .100), (.040, .108), (.030, .112), (0, .112)], 'mat_preto', 12, g)
        p.torno([(.0318, .034), (.0365, .078)], 'mat_terra', 12, g @ mover(0, 0, 0))
        m.peca(p, {**TONS, 'mat_papel': (PLAS, tom('#d8d0be')), 'mat_preto': (PLAS, tom('#4a3a30')), 'mat_terra': (PLAS, tom('#9a6b45'))})
        pac = mover(-.035, .697, -.10) @ rot(y=24)
        for lado in (1, -1):
            def f(u, v, lado=lado):
                a, b = 2 * u - 1, 2 * v - 1
                h = .022 * max(0, 1 - a ** 4) ** .5 * max(0, 1 - b ** 4) ** .5
                return pac @ Vector((a * .085, .022 + lado * h + .002 * math.sin(a * 14), b * .050))
            m.grade(f, 7, 4, PLAS, tom('#c98a2e'), inverter=lado > 0, tom_f=lambda u, v: tom('#b03a2a') if .28 < u < .72 else tom('#d39a3a'))
        # mapa dobrado sobre o painel e tapetes de borracha
        p = Peca('mapa')
        p.caixa((.42, 1.056, -.955), (.20, .007, .115), 'mat_papel', matriz=mover(0, 0, 0) @ rot(0))
        for x, z, l, c in ((-.42, -.80, .42, .46), (.44, -.80, .42, .46), (0, 1.10, 1.10, .26), (0, .05, 1.3, .24)):
            p.caixa((x, CHAO + .015, z), (l, .008, c), 'mat_preto', sem=('y-',))
        m.peca(p, {**TONS, 'mat_papel': (PLAS, tom('#cfc7a4'))})

    # ---------------------------------------------------------------- lado de fora visto pelos vidros
    def fora(self):
        capo = K.furar(self.base, [K.prisma(E.vista_parabrisa(), E.contorno_parabrisa(), .5, 1.55)])
        self.m.casca(capo, self.f, PINT, AZUL, filtro=lambda c, n: c.z < -1.02 and c.y > .80)
        p = Peca('fora')
        for s in (1, -1):
            E.espelho_lateral(p, self.ponto_lado(-.900, 1.070, s), Vector((s * 1.000, 1.150, -.875)), s)
        for s in (1, -1):
            P, N = self.seguir([(s * x, z) for x, z in ((.760, -1.150), (.758, -1.30), (.742, -1.60), (.715, -1.85), (.672, -2.02))], lambda q: self.cima_(*q))
            self.m.friso(P, N, .006, .0022, PLAS, PRETO)
        self.m.peca(p, {**TONS, 'mat_papel': (METAL, tom('#c4cdd2'))})

    # ---------------------------------------------------------------- nós separados
    def solto(self, nome, fazer, tons=None):
        g = K.Montagem(nome)
        p = Peca(nome)
        fazer(p)
        g.peca(p, tons or TONS)
        return g.objeto()

    def soltos(self):
        f = self.f
        g = K.Montagem('para_brisa')
        v = E.vista_parabrisa()
        g.casca(K.deslocar(K.pedaco(self.base, K.prisma(v, E.contorno_parabrisa(), .5, 1.55)), f, -.007), f, VID, (1, 1, 1, 1), virar=True)
        g.objeto()
        g2 = K.Montagem('vidros')
        for v, c, _, a, b in self.janelas:
            if v.d.z > .5:
                continue
            g2.casca(K.deslocar(K.pedaco(self.base, K.prisma(v, c, a, b)), f, -.007), f, VID, (1, 1, 1, 1), virar=True)
        g2.objeto()

        def volante(p):
            p.tubo([(.183 * math.sin(a), .183 * math.cos(a), 0) for a in (2 * math.pi * k / 24 for k in range(24))], .0150, 'mat_preto', 8, fechado=True)
            p.caixa((0, -.012, -.018), (.135, .115, .044), 'mat_metal_escuro', .020, seg=2)
            for x, y, l, gr in ((-.115, .004, .125, -6), (.115, .004, .125, 6), (0, -.115, .13, 90)):
                p.caixa((0, 0, 0), (l, .038, .016), 'mat_metal_escuro', .006, mover(x, y, -.010) @ rot(z=gr))
        posicionar(self.solto('volante', volante), -.38, .915, -.735, graus_x=-24)
        posicionar(self.solto('radio_luz', lambda p: p.quadro((0, 0, 0), .130, .034, 'mat_tela')), -.055, .940, -.7962)

        def relogios(p):
            """Mostradores acesos: tracinhos e ponteiros, sem número."""
            for x in (-.075, .075):
                for k in range(9):
                    a = math.radians(-120 + 30 * k)
                    p.quadro((0, .040, 0), .0030 if k % 2 else .0045, .009, 'mat_tela', mover(x, 0, 0) @ rot(z=-math.degrees(a)))
                p.quadro((0, .016, .001), .003, .040, 'mat_tela', mover(x, 0, 0) @ rot(z=62 if x < 0 else 95))
            p.quadro((0, -.020, 0), .036, .012, 'mat_tela')
        posicionar(self.solto('painel_luz', relogios), -.38, 1.012, -.8285)
        posicionar(self.solto('luz_teto', lambda p: p.caixa((0, -.004, 0), (.15, .010, .085), 'mat_lampada', .004)), 0, self.y_luz, .15)

        def retro(p):
            p.caixa((0, 0, -.014), (.250, .072, .030), 'mat_preto', .013, seg=2)
            p.quadro((0, 0, .0018), .225, .050, 'mat_latao')
            p.tubo([(0, .01, -.02), (0, .055, -.050), (0, .085, -.062)], [.008, .009, .016], 'mat_preto', 6)
        topo = self.raio(E.vista_parabrisa().ponto((0, .315)), E.vista_parabrisa().d)
        yr, zr = topo.y - .125, topo.z + .085
        posicionar(self.solto('retrovisor', retro, {**TONS, 'mat_latao': (METAL, tom('#aeb8bd'))}), 0, yr, zr, graus_x=8)

        def pinheirinho(p):
            p.tubo([(0, 0, 0), (0, -.050, 0)], .0014, 'mat_preto', 3)
            for y, l in ((-.066, .024), (-.088, .036), (-.112, .046)):
                p.forma([[(-l, y + .016), (-l * .5, y), (0, y - .006), (l * .5, y), (l, y + .016), (0, y + .012)]], .003, 'mat_planta', fundo=True)
            p.caixa((0, -.098, .0015), (.008, .098, .003), 'mat_planta')
        posicionar(self.solto('pendurico', pinheirinho, {**TONS, 'mat_planta': (PLAS, tom('#4f9a5c'))}), 0, yr - .034, zr)
        self.limpadores()
        self.chuva()

    def limpadores(self):
        """Nó no plano do vidro: rotation.z 0 = deitado, positivo sobe (visto de dentro)."""
        v = E.vista_parabrisa()
        self.varre = []
        for nome, x, comp in (('limpador_e', -.62, .56), ('limpador_d', .02, .54)):
            # a vista olha para dentro do carro (+Z), então u cresce para -X
            q = lambda px, a: self.raio(v.ponto((px * v.dir.x, a)), v.d)
            eixo = q(x, -.415) or self.cima_(x, -1.18)
            a, b = q(x + comp * .95, -.372), q(x + comp * .28, -.415 + comp * .92)
            n = (a - eixo).cross(b - eixo).normalized()
            n = n if n.z > 0 else -n                           # aponta para dentro da cabine... e para baixo
            ex = (a - eixo).normalized()
            m3 = Matrix((ex, n.cross(ex), n)).transposed()
            fora_ = -n * .016
            def braco(p, comp=comp):
                p.torno([(.017, -.012), (.016, .012), (0, .014)], 'mat_preto', 10, rot(90))
                p.caixa((comp * .30, 0, -.004), (comp * .62, .014, .008), 'mat_preto', .002)
                p.caixa((comp * .60, .001, .003), (comp * .80, .008, .012), 'mat_preto')
            ob = self.solto(nome, braco)
            o = eixo + fora_
            ob.location = GODOT_PARA_BLENDER @ o
            ob.rotation_mode = 'QUATERNION'
            ob.rotation_quaternion = (GODOT_PARA_BLENDER.to_3x3() @ m3 @ GODOT_PARA_BLENDER.to_3x3().inverted()).to_quaternion()
            self.varre.append((Matrix.Translation(o) @ m3.to_4x4(), comp))

    def varrido(self, p):
        for mt, comp in self.varre:
            q = mt.inverted() @ p
            r, a = math.hypot(q.x, q.y), math.degrees(math.atan2(q.y, q.x))
            if comp * .18 < r < comp * 1.01 and -3 < a < 78:
                return True
        return False

    def gota(self, g, p, n, r, alonga, fase):
        """Gota em leque de 5 ou 6 lados, com normais de lente. UV: x = sorteio da gota (0 a 1), y = altura no vidro."""
        desce = (Vector((0, -1, 0)) - n * -n.y).normalized()
        lado = n.cross(desce).normalized()
        k = 6 if r > .0045 else 5
        borda = []
        for i in range(k):
            a = 2 * math.pi * i / k
            c, s = math.cos(a), math.sin(a)
            borda.append((p + desce * (c * r * (alonga if c < 0 else 1)) + lado * (s * r * (.8 if c < -.4 and alonga > 1.5 else 1)), (n * .55 + desce * c + lado * s).normalized()))
        uv = (fase, (p.y - 1.05) / .65)
        for i in range(k):
            (a, na), (b, nb) = borda[i], borda[(i + 1) % k]
            q, ns = [p + n * r * .35, a, b], [n, na, nb]
            if (a - p).cross(b - p).dot(n) < 0:
                q, ns = [q[0], b, a], [n, nb, na]
            g.face(q, ns, CHUVA, (1, 1, 1, 1), [uv] * 3)

    def chuva(self):
        rnd = random.Random(19)
        v = E.vista_parabrisa()
        nomes = {False: K.Montagem('chuva_vidro'), True: K.Montagem('chuva_varrida')}
        conta = {False: 0, True: 0}
        limite = {False: 105, True: 105}
        pontos = []
        for _ in range(6000):
            uv = (rnd.uniform(-.70, .70), rnd.uniform(-.35, .335))
            if abs(uv[0]) > .715 - .205 * (uv[1] + .35):
                continue
            p = self.raio(v.ponto(uv), v.d)
            if p is None or any((p - q).length < d for q, d in pontos[-140:]):
                continue
            dentro = self.varrido(p)
            if conta[dentro] >= limite[dentro]:
                continue
            grande = rnd.random() < .22
            r = rnd.uniform(.0055, .0085) if grande else rnd.uniform(.0026, .0048)
            n = -self.f.normal(p)
            self.gota(nomes[dentro], p - n * .001, n, r, rnd.uniform(1.8, 5.5) if grande and not dentro else rnd.uniform(1, 1.4), rnd.random())
            conta[dentro] += 1
            pontos.append((p, r * 4))
        for g in nomes.values():
            g.objeto()
        # vidros do lado do jogador
        g = K.Montagem('chuva_lateral')
        for v, c, _, _, _ in self.janelas:
            if abs(v.d.x) < .5:
                continue
            us, ys = [q[0] for q in c], [q[1] for q in c]
            zc = v.ponto((sum(us) / len(us), 1.3)).z
            if zc < 0:
                continue
            for _ in range(30 if zc > 1 else 18):
                p = self.raio(v.ponto((rnd.uniform(min(us) + .06, max(us) - .06), rnd.uniform(min(ys) + .03, max(ys) - .05))), v.d)
                n = -self.f.normal(p)
                self.gota(g, p - n * .001, n, rnd.uniform(.0022, .0050), rnd.choice((1, 1.3, 3, 6)), rnd.random())
        g.objeto()


def main():
    nova_cena()
    materiais()
    c = Interior()
    for q in ('casca', 'costura_teto', 'portas', 'teto', 'painel', 'bancos', 'cintos', 'viagem', 'fora'):
        t = c.m.triangulos()
        getattr(c, q)()
        print(q, c.m.triangulos() - t)
    base = K.sombreador(K.bvh_de(c.m), .32, .62, 26)
    c.m.objeto(lambda p, n: base(p, n) / (.76 + .38 * n.y) * (.88 + .16 * n.y))
    t = c.m.triangulos()
    c.soltos()
    for i, (x, y, z) in LUGARES.items():
        vazio(f'lugar_{i}', x, y, z, 180)
    print('materiais', c.m.mats)
    exportar('carro_interior.glb')


if __name__ == '__main__':
    main()
