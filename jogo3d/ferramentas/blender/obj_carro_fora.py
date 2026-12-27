"""Carro dos agentes por fora: carro_fora.glb (perto) e carro_fora_longe.glb.

SUV genérico de 7 lugares, começo dos anos 2000, usado, sem marca. Frente para -Z, origem no chão.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402,F401  (antes do mathutils)
from mathutils import Matrix, Vector  # noqa: E402

import obj_carro_forma as F  # noqa: E402
import obj_carro_montagem as K  # noqa: E402
from obj_carro_montagem import tom  # noqa: E402
from obj_comum import Peca, colisao, exportar, material, mover, nova_cena, rot  # noqa: E402

PINT, PLAS, METAL, VID = 'mat_cor_carro', 'mat_cor_carro_plastico', 'mat_cor_carro_metal', 'mat_vidro_carro'
LANT, LAMP, CLARO = 'mat_cor_carro_lanterna', 'mat_lampada', 'mat_vidro'
AZUL, NEGRO, CINZA = tom('#3e7c80'), tom('#111112'), tom('#4b4c50')
BORRACHA, CROMO, ALUM = tom('#08080a'), tom('#c9ccce'), tom('#a9adb0')
BARRO = tom('#b8946a')[:3]


def materiais():
    from obj_comum import MATERIAIS
    # metálico baixo de propósito: o jogo não tem céu para refletir (fundo de cor lisa no modo
    # Compatibility), e metal sem reflexo vira preto. O brilho vem da rugosidade baixa.
    material(PINT, '#ffffff', .25, .18)
    material(PLAS, '#ffffff', .78, 0)
    material(METAL, '#ffffff', .26, .35)
    material(LANT, '#ffffff', .12, 0)
    MATERIAIS[VID] = ('#ffffff', .05, 0, .62, 0)
    material(VID)
    material('mat_piso', '#ffffff')
    material('mat_ferro', '#ffffff')


# ------------------------------------------------------------ desenhos, em metros
JANELAS = [                                       # (z, y); a frente do carro fica em z negativo
    ([(-.985, 1.088), (-.075, 1.094), (-.075, 1.590), (-.335, 1.578)], [.030, .035, .045, .10]),
    ([(.030, 1.094), (.985, 1.100), (.985, 1.594), (.030, 1.594)], [.035, .035, .045, .045]),
    ([(1.090, 1.101), (1.840, 1.112), (1.800, 1.555), (1.090, 1.592)], [.035, .09, .10, .045]),
]


def contorno_janela(j, s, folga=0.0):
    pts, raios = JANELAS[j]
    if folga:
        cz, cy = sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4
        pts = [(z + math.copysign(folga, z - cz), y + math.copysign(folga, y - cy)) for z, y in pts]
    return K.contorno_lado(K.arredondar(pts, raios), s)


def vista_parabrisa():
    d = Vector((0, -.56, .83))
    return K.Vista(Vector((0, 1.38, -.90)) - d * 1.0, d)


def contorno_parabrisa(folga=0.0):
    g = folga
    return K.anti_horario(K.arredondar([(-.735 - g, -.382 - g), (.735 + g, -.382 - g), (.590 + g, .345 + g), (-.590 - g, .345 + g)],
                                       [.05, .05, .09, .09]))


def vista_tras():
    d = Vector((0, -.18, -1))
    return K.Vista(Vector((0, 1.36, 2.18)) - d * 1.0, d)


def contorno_vidro_tras(folga=0.0):
    g = folga
    return K.anti_horario(K.arredondar([(-.660 - g, -.215 - g), (.660 + g, -.215 - g), (.575 + g, .225 + g), (-.575 - g, .225 + g)],
                                       [.07, .07, .08, .08]))


def vista_canto(s, z, incl=.62):
    """Vista em diagonal, para faróis e lanternas que abraçam a quina. z: -1 frente, +1 traseira."""
    d = Vector((-s * incl, 0, -z))
    return K.Vista(Vector((s * .70, 0, z * 2.15)) - d.normalized() * 1.0, d)


def contorno_farol(s):
    pts = [(-.235, .685), (.215, .705), (.225, .835), (.10, .872), (-.235, .845)]
    return K.anti_horario(K.arredondar([(x * s, y) for x, y in pts], [.035, .05, .05, .10, .035]))


def contorno_lanterna(s):
    pts = [(-.080, .712), (.125, .712), (.120, 1.045), (-.035, 1.045)]
    return K.anti_horario(K.arredondar([(x * -s, y) for x, y in pts], [.03, .03, .05, .05]))


V_FRENTE = K.Vista((0, 0, -4), (0, 0, 1))
V_TRAS = K.Vista((0, 0, 4), (0, 0, -1))
GRADE = K.anti_horario(K.arredondar([(-.395, .690), (.395, .690), (.425, .845), (-.425, .845)], [.04, .04, .03, .03]))
ENTRADA = K.anti_horario(K.arredondar([(-.40, .350), (.40, .350), (.44, .445), (-.44, .445)], [.03, .03, .03, .03]))
NEBLINA = {s: K.anti_horario(K.arredondar([(s * .60 - .085, .350), (s * .60 + .085, .350), (s * .60 + .085, .450), (s * .60 - .085, .450)],
                                          .04)) for s in (1, -1)}


def espelho_lateral(p, a, c, s):
    """Retrovisor de fora. a: ponto da porta; c: centro da concha. Usado também no interior."""
    p.loft([[tuple(a + Vector((-s * .01, y, z))) for y, z in ((-.030, -.055), (-.030, .035), (.030, .035), (.030, -.055))],
            [tuple(a + Vector((s * .045, y + .010, z + .01))) for y, z in ((-.018, -.035), (-.018, .025), (.022, .025), (.022, -.035))],
            [tuple(c + Vector((-s * .060, y - .030, z))) for y, z in ((-.020, -.030), (-.020, .025), (.022, .025), (.022, -.030))]], 'mat_preto', liso=False)
    secs = []
    for t in range(7):
        w = -math.cos(math.pi * t / 6)
        e = (1 - abs(w) ** 3.2) ** (1 / 3.2) if abs(w) < 1 else .22
        e = max(e, .30)
        secs.append([(c.x + s * w * .102, c.y + .072 * e * (abs(math.sin(g)) ** .75) * math.copysign(1, math.sin(g)) + .004 * w,
                      c.z + .010 + (-.062 * e * abs(math.cos(g)) ** .8 if math.cos(g) < 0 else .030 * e * abs(math.cos(g)) ** .35)) for g in
                     (2 * math.pi * k / 12 for k in range(12))])
    p.loft(secs, 'mat_piso', liso=True)
    esp = K.arredondar([(-.082, -.052), (.082, -.052), (.080, .054), (-.080, .054)], .026, 3, passo=1)
    p.forma([esp], .0015, 'mat_papel', mover(c.x, c.y, c.z + .0405))


def arco(s, ez, r=F.ARCO, n=30):
    v = K.lado(s)
    return K.anti_horario([((ez + r * math.cos(2 * math.pi * k / n)) * v.dir.z, F.RODA + .012 + r * math.sin(2 * math.pi * k / n)) for k in range(n)])


# ------------------------------------------------------------ peças
class Carro:
    def __init__(self, longe=False):
        self.longe = longe
        self.f = F.Forma()
        self.m = K.Montagem('carro_fora_longe' if longe else 'carro_fora')
        self.base = K.reduzir(self.f.malha(1 if longe else 2), 760 if longe else 2200)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(self.base)
        self.bvh = K.BVHTree.FromBMesh(bm)
        bm.free()

    def raio(self, o, d):
        return self.bvh.ray_cast(Vector(o), Vector(d).normalized())[0]

    def ponto_lado(self, z, y, s):
        return self.raio((3 * s, y, z), (-s, 0, 0))

    def frente_(self, x, y):
        return self.raio((x, y, -5), (0, 0, 1))

    def tras_(self, x, y):
        return self.raio((x, y, 5), (0, 0, -1))

    def cima_(self, x, z):
        return self.raio((x, 4, z), (0, -1, 0))

    def proj(self, vista, contorno):
        """Contorno projetado na lataria: pontos e normais."""
        return self.seguir(contorno, lambda uv: self.raio(vista.ponto(uv), vista.d), True)

    def seguir(self, pts, onde, fechado=False, tol=.0019, maximo=.4):
        """Leva uma linha 2D para a lataria, dividindo só onde a corda se afasta da superfície."""
        pts = [tuple(p) for p in pts] + ([tuple(pts[0])] if fechado else [])
        fim = []

        def dividir(a, pa, b, pb, n):
            if n == 0:
                return
            pior, onde_pior = 0, None
            for t in (.25, .5, .75):
                m = tuple(x + (y - x) * t for x, y in zip(a, b))
                pm = onde(m)
                if pm is None:
                    continue
                d = (pm - pa).cross((pb - pa).normalized()).length
                if d > pior:
                    pior, onde_pior = d, (m, pm)
            if onde_pior and (pior > tol or (pb - pa).length > maximo):
                m, pm = onde_pior
                dividir(a, pa, m, pm, n - 1)
                fim.append(pm)
                dividir(m, pm, b, pb, n - 1)
        q = [(p, onde(p)) for p in pts]
        q = [x for x in q if x[1] is not None]
        for (a, pa), (b, pb) in zip(q, q[1:]):
            fim.append(pa)
            dividir(a, pa, b, pb, 5)
        if not fechado:
            fim.append(q[-1][1])
        return fim, [self.f.normal(p) for p in fim]

    def lataria(self):
        f, m = self.f, self.m
        cortes, vidros = [], []
        for s in (1, -1):
            v = K.lado(s)
            for j in range(3):
                vidros.append((v, contorno_janela(j, s), K.prisma(v, contorno_janela(j, s), .6, 1.75)))
        v = vista_parabrisa()
        vidros.append((v, contorno_parabrisa(), K.prisma(v, contorno_parabrisa(), .5, 1.55)))
        v = vista_tras()
        vidros.append((v, contorno_vidro_tras(), K.prisma(v, contorno_vidro_tras(), .5, 1.5)))
        if not self.longe:
            cortes += [c for _, _, c in vidros]
            for s in (1, -1):
                cortes.append(K.prisma(vista_canto(s, -1), contorno_farol(s), .3, 1.6))
                cortes.append(K.prisma(V_FRENTE, NEBLINA[s], 1.2, 2.6))
            cortes += [K.prisma(V_FRENTE, GRADE, 1.2, 2.4), K.prisma(V_FRENTE, ENTRADA, 1.2, 2.4)]
        for s in (1, -1):
            if not self.longe:
                cortes.append(K.prisma(vista_canto(s, 1), contorno_lanterna(s), .3, 1.6))
            for ez in (F.EIXO_F, F.EIXO_T):
                cortes.append(K.prisma(K.lado(s), arco(s, ez), .5, 1.55))
        casca = K.furar(self.base, cortes)
        self.casca = casca
        # saias e para-choques de baixo em plástico; o resto é pintura
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(casca)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, .470, 0), plane_no=(0, 1, 0), dist=1e-5)
        bm.to_mesh(casca)
        bm.free()
        m.casca(casca, f, lambda c: PLAS if c.y < .470 else PINT, lambda c: CINZA if c.y < .470 else AZUL)
        # forro da cabine: sem ele se veria o mundo através da lataria do outro lado
        if not self.longe:
            forro = K.furar(K.reduzir(self.f.malha(1), 420), [c for _, _, c in vidros])
            bm = bmesh.new()
            bm.from_mesh(forro)
            for co, no in (((0, .45, 0), (0, -1, 0)), ((0, 0, -1.12), (0, 0, -1))):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
            bm.to_mesh(forro)
            bm.free()
            K.deslocar(forro, f, -.034)
            m.casca(forro, f, PLAS, lambda c: tom('#8d8577') if c.y > 1.08 else tom('#4a4a4e'), virar=True)
            if '--conta' in sys.argv:
                print('  forro', sum(len(p.vertices) - 2 for p in forro.polygons))
        for v, c, corte in vidros:
            pc = K.deslocar(K.pedaco(self.base, corte), f, .004 if self.longe else -.007)
            if self.longe:
                m.casca(pc, f, PINT, tom('#141c1f'))
            else:
                m.casca(pc, f, VID, tom('#0b1213'))
            self.borracha(v, c)

    def borracha(self, vista, contorno):
        p, n = self.proj(vista, contorno)
        if self.longe:
            return
        self.m.perfil(p, n, [(-.012, -.0065), (-.001, .0040), (.013, .0015)], PLAS, BORRACHA)

    # ---- linhas da lataria
    def linha_lado(self, pts, s, larg=.006, mat=PLAS, cor_=NEGRO, alt=.0022):
        P, N = self.seguir(pts, lambda q: self.ponto_lado(q[0], q[1], s))
        self.m.friso(P, N, larg, alt, mat, cor_)

    def frestas(self):
        f = self.f
        for s in (1, -1):
            r = F.ARCO + .030
            # porta da frente, da traseira e contorno sobre a caixa de roda
            self.linha_lado([(-.965, 1.075), (-.985, .95), (-.985, .60), (-.965, .45), (-.93, .365), (-.88, .335)], s)
            self.linha_lado([(-.022, 1.60), (-.022, 1.075), (-.018, .70), (-.018, .335)], s)
            ang = [math.radians(a) for a in (165, 150, 135, 120, 108)]
            self.linha_lado([(1.037, 1.60), (1.037, 1.075), (1.037, .93), (F.EIXO_T + r * math.cos(ang[4]) - .03, .82)]
                            + [(F.EIXO_T + r * math.cos(a) - .02, F.RODA + r * math.sin(a)) for a in ang[::-1]]
                            + [(F.EIXO_T - r - .02, .42), (F.EIXO_T - r - .01, .335)], s)
            self.linha_lado([(-.93, .335), (F.EIXO_T - r, .335)], s)
            # friso de proteção das portas
            for a, b in ((-.94, -.045), (.010, .905)):
                P, N = self.seguir([(a, .615), (b, .615)], lambda q: self.ponto_lado(q[0], q[1], s), tol=.002)
                sec = [(-.024, 0), (-.019, .010), (.019, .010), (.024, 0)]
                self.m.perfil(P, N, sec, PLAS, CINZA, fechado=False)
            # tampa do tanque
            if s > 0:
                c = K.contorno_lado(K.arredondar([(1.66, .80), (1.82, .80), (1.82, .935), (1.66, .935)], .03, 3), s)
                P, N = self.proj(K.lado(s), c)
                self.m.friso(P, N, .0045, .0022, PLAS, NEGRO, True)
        # capô: do canto do para-brisa até acima da grade
        for s in (1, -1):
            pts = [(.760, -1.150), (.758, -1.30), (.742, -1.60), (.715, -1.85), (.672, -2.02), (.60, -2.095)]
            P, N = self.seguir([(s * x, z) for x, z in pts], lambda q: self.cima_(*q))
            self.m.friso(P, N, .006, .0022, PLAS, NEGRO)
        yq = self.cima_(.60, -2.095).y
        P, N = self.seguir([(-.60, yq), (.60, yq)], lambda q: self.frente_(*q))
        self.m.friso(P, N, .006, .0022, PLAS, NEGRO)
        # tampa traseira
        for s in (1, -1):
            P, N = self.seguir([(s * x, y) for x, y in ((.634, 1.150), (.648, 1.00), (.650, .78), (.640, .705), (.60, .682))], lambda q: self.tras_(*q))
            self.m.friso(P, N, .007, .0022, PLAS, NEGRO)
        P, N = self.seguir([(-.60, .682), (.60, .682)], lambda q: self.tras_(*q))
        self.m.friso(P, N, .007, .0022, PLAS, NEGRO)
        # junção dos para-choques com a lateral
        for s in (1, -1):
            self.linha_lado([(-1.84, .640), (-1.96, .655), (-2.05, .690)], s)
            self.linha_lado([(1.80, .655), (2.05, .668), (2.13, .700)], s)

    def paralamas(self):
        """Para-lamas saltados: aba de plástico em volta do arco e caixa de roda funda."""
        n = 9 if self.longe else 18
        for s in (1, -1):
            for ez in (F.EIXO_F, F.EIXO_T):
                pts, ns = [], []
                for k in range(n + 1):
                    a = math.radians(-6 + 192 * k / n)
                    z, y = ez + F.ARCO * math.cos(a) * -s, F.RODA + .012 + F.ARCO * math.sin(a)
                    p = self.ponto_lado(z, max(y, .375), s)
                    p.y = y
                    pts.append(p)
                    ns.append(Vector((s, 0, 0)))
                pts, ns = pts[::-1], ns[::-1]       # anti-horário em torno do arco, visto de fora
                sec = [(.004, -.055), (.000, .018), (.012, .027), (.060, -.003)]
                if self.longe:
                    sec = [(.000, .020), (.055, -.003)]
                # o "furo" é o arco: para fora do arco = para fora da seção
                centro = Vector((0, F.RODA, ez))
                t = (pts[1] - pts[0])
                if t.cross(ns[0]).dot(pts[0] - Vector((pts[0].x, centro.y, centro.z))) < 0:
                    pts, ns = pts[::-1], ns[::-1]
                self.m.perfil(pts, ns, sec, PLAS, CINZA, fechado=False)
                # poço escuro
                q = [(ez + (F.ARCO + .012) * math.cos(math.radians(a)), F.RODA + .012 + (F.ARCO + .012) * math.sin(math.radians(a)))
                     for a in ([-3 + 186 * i / (4 if self.longe else 9) for i in range(5 if self.longe else 10)])]
                xe, xi = .88, .62
                for (z0, y0), (z1, y1) in zip(q, q[1:]):
                    c = Vector((0, F.RODA, ez))
                    pts4 = [(s * xe, y0, z0), (s * xe, y1, z1), (s * xi, y1, z1), (s * xi, y0, z0)]
                    ns4 = [(c - Vector((0, y, z))).normalized() for _, y, z in pts4]
                    if (Vector(pts4[1]) - Vector(pts4[0])).cross(Vector(pts4[2]) - Vector(pts4[0])).dot(ns4[0]) < 0:
                        pts4, ns4 = pts4[::-1], ns4[::-1]
                    self.m.face(pts4, ns4, PLAS, tom('#0a0a0a'))
                    t3 = [(s * xi, F.RODA, ez), (s * xi, y0, z0), (s * xi, y1, z1)]
                    if (Vector(t3[1]) - Vector(t3[0])).cross(Vector(t3[2]) - Vector(t3[0])).x * s < 0:
                        t3 = t3[::-1]
                    self.m.face(t3, [(s, 0, 0)] * 3, PLAS, tom('#060606'))

    # ---- rodas
    def roda(self, s, ez):
        R, larg = F.RODA, .215
        esp = 12 if self.longe else 28
        p = Peca('roda')
        m = mover(s * .905, R, ez) @ rot(z=-90 * s)         # +Y local = para fora do carro
        rr = .238                                            # raio do aro
        if self.longe:
            p.torno([(0, -larg), (R - .02, -larg), (R, -larg + .03), (R, -.03), (R - .02, 0), (rr, 0)], 'mat_preto', esp, m, avesso=True)
            p.torno([(rr, 0), (rr - .02, -.02), (.05, -.012), (0, -.008)], 'mat_latao', esp, m, avesso=True)
            self.m.peca(p, {'mat_preto': (PLAS, tom('#101011')), 'mat_latao': (METAL, tom('#6f7376'))})
            return
        # pneu: flanco abaulado, ombro e banda com sulcos
        p.torno([(rr, -larg), (R - .018, -larg - .006), (R, -larg + .040)], 'mat_preto', esp, m)
        ys = [-larg + .040, -.142, -.134, -.092, -.084, -.045]
        for k in range(5):
            p.torno([(R, ys[k]), (R, ys[k + 1])], 'mat_metal_escuro' if k % 2 else 'mat_preto', esp, m)
        p.torno([(R, -.045), (R - .014, -.016), (R - .050, .008), (rr + .010, .004), (rr + .002, -.006)], 'mat_preto', esp, m)
        # aro: borda, calha funda, disco de freio
        p.torno([(rr + .004, -.010), (rr + .002, .002), (rr - .012, .001), (rr - .024, -.110)], 'mat_latao', 22, m)
        p.torno([(rr - .024, -.110), (0, -.112)], 'mat_metal_escuro', 14, m, avesso=True)
        p.torno([(.165, -.098), (.07, -.092)], 'mat_ferro', 16, m)
        p.torno([(0, -.13), (rr, -.13)], 'mat_metal_escuro', 10, m, avesso=True)     # fundo, visto por baixo do carro
        # cinco raios largos, com espessura e canto quebrado
        for k in range(5):
            g = m @ rot(y=72 * k)

            def sec(z, l, y, h):
                l /= 2
                return [(-l, y - h, z), (-l * .92, y - .006, z), (-l * .55, y, z), (l * .55, y, z), (l * .92, y - .006, z), (l, y - h, z)]
            p.loft([sec(.035, .066, -.016, .035), sec(.105, .056, -.010, .036), sec(.2195, .088, -.012, .030)], 'mat_latao', g, tampas=False)
        p.torno([(.068, -.050), (.062, -.014), (.036, -.009), (.032, -.002), (0, 0)], 'mat_latao', 15, m)
        for k in range(5):
            p.torno([(.0075, 0), (0, .006)], 'mat_metal_escuro', 6, m @ rot(y=72 * k + 36) @ mover(0, -.0115, .050))
        self.m.peca(p, {'mat_preto': (PLAS, tom('#38383a')), 'mat_metal_escuro': (PLAS, tom('#121213')), 'mat_latao': (METAL, ALUM),
                        'mat_ferro': (METAL, tom('#6a6866'))})

    # ---- frente e traseira
    def fundo_recuado(self, vista, contorno, prof, mat, cor_, cor_parede=None, forma=True, encolhe=.94):
        """Paredes para dentro e fundo de um rebaixo."""
        p, n = self.proj(vista, contorno)
        cx = sum(p, Vector()) / len(p)
        q = []
        for a in p:
            b = cx + (a - cx) * encolhe + vista.d * prof
            q.append(b)
        k = len(p)
        for i in range(k):
            j = (i + 1) % k
            f = [p[i], q[i], q[j], p[j]]
            nn = (f[1] - f[0]).cross(f[3] - f[0]).normalized()
            if nn.dot(cx + vista.d * prof / 2 - (f[0] + f[2]) / 2) < 0:
                f, nn = f[::-1], -nn
            self.m.face(f, [nn] * 4, mat, cor_parede or cor_)
        c = sum(q, Vector()) / k
        for i in range(k):
            t = [c, q[i], q[(i + 1) % k]]
            if (t[1] - t[0]).cross(t[2] - t[0]).dot(vista.d) > 0:
                t = t[::-1]
            self.m.face(t, [-vista.d] * 3, mat, cor_)

    def frente(self):
        f, m = self.f, self.m
        bulbos = {}
        for s in (1, -1):
            v = vista_canto(s, -1)
            c = contorno_farol(s)
            nome = 'farol_d' if s > 0 else 'farol_e'
            lamp = K.Montagem(nome)
            if self.longe:
                p, n = self.proj(v, c)
                lente = K.deslocar(K.pedaco(self.base, K.prisma(v, c, .3, 1.6)), f, .003)
                m.casca(lente, f, METAL, tom('#6d7376'))
                miolo = K.anti_horario(K.arredondar([(x * s, y) for x, y in ((-.215, .715), (.055, .725), (.055, .825), (-.215, .820))], .05, 2))
                lamp.casca(K.deslocar(K.pedaco(self.base, K.prisma(v, miolo, .3, 1.6)), f, .008), f, LAMP, (1, 1, 1, 1))
                bulbos[nome] = (lamp, sum(p, Vector()) / len(p))
                continue
            self.fundo_recuado(v, c, .085, METAL, tom('#8f9599'), tom('#3c4043'), encolhe=.86)
            p, n = self.proj(v, c)
            m.perfil(p, n, [(-.010, -.008), (0, .0025), (.007, .0012)], PLAS, BORRACHA)
            # dois refletores redondos com projetor no meio; pisca âmbar na ponta de fora
            d = v.d
            for k, (u, y, r) in enumerate(((-.150, .768, .066), (-.005, .775, .062))):
                o = self.raio(v.ponto((u * s, y)), d) + d * .034
                q = (-d).to_track_quat('Y', 'Z').to_matrix().to_4x4()
                mt = Matrix.Translation(o) @ q
                pc = Peca('ref')
                pc.torno([(r + .007, -.020), (r + .006, .008), (r - .002, .005), (r * .80, -.020), (r * .40, -.038)], 'mat_latao', 14, mt)
                pc.torno([(.027, -.040), (.027, -.008), (.021, -.004)], 'mat_latao', 12, mt)
                m.peca(pc, {'mat_latao': (METAL, CROMO)})
                b = Peca('b')
                b.torno([(.0235, -.012), (.018, .004), (0, .011)], 'mat_lampada', 8, mt)
                lamp.peca(b, {'mat_lampada': (LAMP, (1, 1, 1, 1))})
                bulbos[nome] = (lamp, o)
            o = self.raio(v.ponto((.150 * s, .768)), d) + d * .030
            q = (-d).to_track_quat('Y', 'Z').to_matrix().to_4x4()
            pc = Peca('pisca')
            pc.torno([(.040, -.030), (.040, 0), (.024, .011), (0, .014)], 'mat_latao', 12, Matrix.Translation(o) @ q, escala=(1, 1.35))
            m.peca(pc, {'mat_latao': (LANT, tom('#d98324'))})
            lente = K.deslocar(K.pedaco(self.base, K.prisma(v, c, .3, 1.6)), f, -.002)
            m.casca(lente, f, CLARO, (1, 1, 1, 1))
        self.bulbos = bulbos
        # grade: fundo preto, travessas curvas e moldura
        if self.longe:
            p, n = self.proj(V_FRENTE, GRADE)
            m.casca(K.deslocar(K.pedaco(self.base, K.prisma(V_FRENTE, GRADE, 1.2, 2.4)), f, .003), f, PLAS, NEGRO)
        else:
            self.fundo_recuado(V_FRENTE, GRADE, .075, PLAS, tom('#050505'), NEGRO, encolhe=.985)
            p, n = self.proj(V_FRENTE, GRADE)
            m.perfil(p, n, [(-.006, -.020), (-.004, .008), (.012, .008), (.016, -.001)], METAL, CROMO)
            for y in (.728, .768, .808):
                larg = .385 + (y - .69) * .19
                pt = [self.frente_(-larg + 2 * larg * i / 10, y) for i in range(11)]
                pt = [q + Vector((0, 0, .022)) for q in pt]
                m.perfil(pt, [Vector((0, 0, -1))] * 11, [(-.0085, -.018), (-.004, .003), (.004, .003), (.0085, -.018)], PLAS, CINZA, fechado=False)
            self.fundo_recuado(V_FRENTE, ENTRADA, .06, PLAS, tom('#040404'), tom('#0c0c0c'), encolhe=.97)
            for y in (.380, .413):
                pt = [self.frente_(-.40 + .80 * i / 8, y) + Vector((0, 0, .020)) for i in range(9)]
                m.perfil(pt, [Vector((0, 0, -1))] * 9, [(-.005, -.014), (-.005, 0), (.005, 0), (.005, -.014)], PLAS, NEGRO, fechado=False)
            for s in (1, -1):         # faróis de neblina embutidos
                self.fundo_recuado(V_FRENTE, NEBLINA[s], .055, PLAS, tom('#0a0a0a'), tom('#101010'), encolhe=.9)
                o = Vector((s * .595, .400, self.frente_(s * .64, .400).z + .012))
                pc = Peca('nb')
                mt = Matrix.Translation(o) @ rot(x=-90)
                pc.torno([(.042, -.03), (.042, .006), (.035, .006), (.016, -.014), (0, -.018)], 'mat_latao', 14, mt)
                pc.torno([(.036, .005), (0, .012)], 'mat_vidro', 14, mt)
                m.peca(pc, {'mat_latao': (METAL, tom('#b5b9bb')), 'mat_vidro': (CLARO, (1, 1, 1, 1))})
        # placas sem texto
        for v, y, dz in ((V_FRENTE, .545, -1), (V_TRAS, .800, 1)):
            p0 = self.raio((0, y, dz * 5), (0, 0, -dz))
            n0 = f.normal(p0)
            q = K.encosto(p0 + n0 * .010, n0)
            pc = Peca('placa')
            pc.caixa((0, 0, -.004), (.415, .145, .014), 'mat_preto', .004, q)
            pc.quadro((0, 0, .0035), .385, .115, 'mat_papel', q)
            pc.quadro((0, .045, .0042), .385, .024, 'mat_tecido', q)
            m.peca(pc, {'mat_preto': (PLAS, NEGRO), 'mat_papel': (PLAS, tom('#b9bab4')), 'mat_tecido': (PLAS, tom('#5f666d'))})

    def traseira(self):
        f, m = self.f, self.m
        for s in (1, -1):
            v, c = vista_canto(s, 1), contorno_lanterna(s)
            p, n = self.proj(v, c)
            # gomos: freio, pisca, ré, lanterna
            faixas = [(.70, .762, '#9c1410'), (.766, .806, '#8f8d86'), (.810, .866, '#c86a1c'), (.870, 1.04, '#b01612')]
            for y0, y1, h in faixas:
                rec = K.prisma(v, [(-.3, y0), (.3, y0), (.3, y1), (-.3, y1)], .3, 1.6)
                pc = K.pedaco(self.base, K.prisma(v, c, .3, 1.6))
                pc2 = self.fatiar(pc, y0, y1)
                m.casca(K.deslocar(pc2, f, .004), f, LANT, tom(h))
            if self.longe:
                continue
            for y in (.764, .808, .868, .925, .975):
                us = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(c, c[1:] + c[:1]) if (a[1] - y) * (b[1] - y) < 0]
                pt, nn = self.seguir([(min(us), y), (max(us), y)], lambda q: self.raio(v.ponto(q), v.d))
                m.friso(pt, nn, .006, .0065, PLAS, NEGRO)
            m.perfil(p, n, [(-.008, .0068), (.003, .0068), (.007, .0005)], PLAS, BORRACHA)
        if self.longe:
            return
        # puxador e luz de placa, terceira luz de freio, limpador traseiro, escapamento, refletores
        o = self.tras_(0, .905)
        pc = Peca('tr')
        pc.caixa(tuple(o + Vector((0, 0, .010))), (.46, .040, .030), 'mat_preto', .010, seg=2)
        o = self.tras_(0, 1.62)
        o = o or Vector((0, 1.62, 2.09))
        pc.caixa(tuple(o + Vector((0, .004, .002))), (.24, .018, .018), 'mat_tecido', .005)
        for s in (1, -1):
            o = self.tras_(s * .62, .515)
            pc.caixa((0, 0, .001), (.11, .032, .010), 'mat_tecido', .003, K.encosto(o, f.normal(o)))
        vb = vista_tras()
        a = self.raio(vb.ponto((0, -.255)), vb.d)
        na = f.normal(a)
        pc.torno([(.020, 0), (.018, .018), (0, .022)], 'mat_preto', 10, Matrix.Translation(a) @ na.to_track_quat('Y', 'Z').to_matrix().to_4x4())
        pts = []
        for i in range(6):
            q = self.raio(vb.ponto((-.44 * i / 5, -.250 + .055 * min(1, i / 2))), vb.d)
            pts.append(q + f.normal(q) * (.018 if i < 2 else .010))
        pc.tubo(pts, [.007, .006, .006, .0055, .005, .004], 'mat_preto', 5)
        pc.tubo([(.52, .275, 1.95), (.52, .272, 2.24)], .027, 'mat_metal_escuro', 12, tampas=False)
        pc.tubo([(.52, .272, 2.24), (.52, .272, 2.12)], .023, 'mat_vidro', 12, tampas=False)
        m.peca(pc, {'mat_preto': (PLAS, tom('#111112')), 'mat_tecido': (LANT, tom('#b01612')), 'mat_metal_escuro': (METAL, tom('#7a746c')),
                    'mat_vidro': (PLAS, tom('#050505'))})

    @staticmethod
    def fatiar(me, y0, y1):
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        for y, s in ((y0, -1), (y1, 1)):
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, y, 0), plane_no=(0, s, 0), clear_outer=True, dist=1e-5)
        r = me.copy()
        bm.to_mesh(r)
        bm.free()
        return r

    # ---- acessórios
    def acessorios(self):
        f = self.f
        p = Peca('ac')
        for s in (1, -1):
            # retrovisor: haste, concha arredondada e espelho recuado
            a = self.ponto_lado(-.900, 1.070, s)
            c = Vector((s * 1.000, 1.150, -.875))
            if self.longe:
                p.caixa(tuple(c), (.19, .13, .10), 'mat_piso', .03)
            else:
                espelho_lateral(p, a, c, s)
                # maçanetas: concha escura e alça da cor do carro
            for z in (-.155, .905):
                b = self.ponto_lado(z, .905, s)
                if self.longe:
                    continue
                p.esfera((0, 0, 0), (.004, .024, .062), 'mat_preto', 8, 3, Matrix.Translation(b))
                h = [b + Vector((s * dx, .004, dz)) for dx, dz in ((.002, -.082), (.024, -.060), (.030, 0), (.026, .050), (.002, .074))]
                p.tubo([tuple(q) for q in h], [.010, .0125, .0135, .0125, .010], 'mat_piso', 6)
            # rack: trilho com pés sobre o teto e duas travessas
            zs = [-.22, -.10, .55, 1.20, 1.72, 1.84]
            tr = []
            for i, z in enumerate(zs):
                q = self.cima_(s * .555, z)
                tr.append((q.x, q.y + (.004 if i in (0, 5) else .040), z))
            p.tubo(tr, .0125, 'mat_tecido', 4 if self.longe else 6)
            if not self.longe:
                for z in (-.10, .80, 1.72):
                    q = self.cima_(s * .555, z)
                    p.caixa((q.x, q.y + .014, z), (.032, .044, .085), 'mat_preto')
        if not self.longe:
            for z in (.25, 1.35):
                secs = []
                for x in (-.555, -.30, 0, .30, .555):        # travessa arqueada como o teto
                    y = self.cima_(x, z).y + .042
                    secs.append([(x, y - .007, z - .022), (x, y - .007, z + .022), (x, y + .007, z + .014), (x, y + .007, z - .014)])
                p.loft(secs, 'mat_tecido', tampas=False)
            # limpadores da frente, na base do vidro
            v = vista_parabrisa()
            for x, comp in ((-.60, .56), (.02, .54)):
                a = self.raio(v.ponto((-x, -.385)), v.d) if False else None
                o = self.cima_(x, -1.185)
                pts = []
                for i in range(6):
                    q = self.raio(v.ponto((x + comp * i / 5, -.366 + .020 * min(1, i / 2))), v.d)
                    pts.append(tuple(q + f.normal(q) * (.024 if i == 0 else .016)))
                p.tubo(pts, [.009, .0065, .005, .005, .0045, .004], 'mat_preto', 5)
                p.torno([(.016, -.01), (.014, .010), (0, .014)], 'mat_preto', 8, Matrix.Translation(pts[0]))
            # antena e lavadores do para-brisa
            q = self.cima_(0, 1.80)
            p.esfera(tuple(q), (.028, .016, .055), 'mat_preto', 8, 3, y0=0)
            p.tubo([tuple(q + Vector((0, .008, .01))), tuple(q + Vector((0, .20, .16)))], [.0038, .0018], 'mat_preto', 5)
            for s in (1, -1):
                q = self.cima_(s * .30, -1.42)
                p.caixa((q.x, q.y + .004, q.z), (.030, .012, .018), 'mat_preto')
        self.m.peca(p, {'mat_preto': (PLAS, tom('#131314')), 'mat_piso': (PINT, AZUL), 'mat_papel': (METAL, tom('#c4cdd2')),
                        'mat_tecido': (METAL, tom('#4b4e50'))})

    def interior_simples(self):
        """O que se vê pelos vidros: bancos, volante, painel e assoalho."""
        p = Peca('int')
        ban, esc = 'mat_tecido', 'mat_preto'
        for x in (-.38, .38):
            p.caixa((x, .40, -.45), (.46, .15, .50), ban)
            m = mover(x, .42, -.185) @ rot(x=13)
            p.caixa((0, .27, .02), (.46, .54, .12), ban, .04, m)
            p.caixa((0, .625, .02), (.25, .14, .085), ban, .03, m)
        for z, x0, y in ((.52, 0, .40), (1.55, 0, .47)):
            larg = 1.30 if z < 1 else 1.18
            p.caixa((0, y, z), (larg, .15, .46), ban)
            m = mover(0, y + .02, z + .235) @ rot(x=13)
            p.caixa((0, .25, .02), (larg, .50, .12), ban, .04, m)
            for x in (-.40, .40):
                p.caixa((x, .575, .02), (.24, .12, .085), ban, .03, m)
        p.loft([[(x, y, z) for z, y in ((-1.16, 1.02), (-.90, 1.01), (-.82, .95), (-.86, .62), (-1.16, .62))] for x in (-.80, .80)], esc)
        mv = mover(-.38, .915, -.735) @ rot(x=-24)
        pts = [mv @ Vector((.183 * math.sin(a), .183 * math.cos(a), 0)) for a in (2 * math.pi * k / 12 for k in range(12))]
        p.tubo([tuple(q) for q in pts], (.013), esc, 4, fechado=True)
        p.caixa((0, 0, -.01), (.34, .06, .02), esc, matriz=mv)
        p.grade(lambda u, v: ((2 * u - 1) * .84, .36, 2.1 - v * 3.3), 1, 1, esc)
        self.m.peca(p, {ban: (PLAS, tom('#7b7164')), esc: (PLAS, tom('#2c2c30'))})

    def montar(self):
        if '--conta' in sys.argv:
            for q in ('lataria', 'paralamas', 'roda', 'frente', 'traseira', 'acessorios', 'frestas', 'interior_simples'):
                def medir(*a, _f=getattr(self, q), _q=q):
                    t = self.m.triangulos()
                    _f(*a)
                    print(_q, self.m.triangulos() - t)
                setattr(self, q, medir)
        self.lataria()
        self.paralamas()
        for s in (1, -1):
            for ez in (F.EIXO_F, F.EIXO_T):
                self.roda(s, ez)
        self.frente()
        self.traseira()
        self.acessorios()
        if not self.longe:
            self.frestas()
            self.interior_simples()
        return self


def barro(p, n, mat):
    """Barro de estrada: saias, atrás das rodas e tampa traseira. Vira cor de vértice."""
    if mat in (VID, LAMP, CLARO) or p.y > 1.0:
        return 0, BARRO
    b = max(0, 1 - (p.y - .30) / .22) * .95                    # barra de baixo
    if p.y < .72 and math.hypot(p.z - F.EIXO_F, p.y - F.RODA) < .36 or math.hypot(p.z - F.EIXO_T, p.y - F.RODA) < .36:
        if abs(p.x) > .6 and mat in (PLAS, METAL):
            b = .16 if mat == PLAS else .10                    # rodas só levemente sujas
    for ez in (F.EIXO_F, F.EIXO_T):                            # leque atrás de cada roda
        dz = p.z - ez
        if .28 < dz < 1.0 and abs(p.x) > .7:
            b = max(b, .95 * max(0, 1 - (dz - .30) / .62) * max(0, 1 - (p.y - .28) / (.52 - .25 * dz)))
    if p.z > 2.0:
        b = max(b, (.40 if mat == PINT else .60) * max(0, 1 - (p.y - .32) / .45))
    if p.z < -2.0:
        b = max(b, .35 * max(0, 1 - (p.y - .28) / .40))
    b *= .70 + .65 * K.ruido(p, 7.0)
    return max(0, min(.92, b)), BARRO


def gerar(longe):
    nova_cena()
    materiais()
    c = Carro(longe).montar()
    luzes = [x for x, _ in c.bulbos.values()]
    bvh = K.bvh_de(c.m)
    sombra = K.sombreador(bvh, .45, .62, 16 if longe else 26, chao=0)
    c.m.objeto(sombra, barro)
    for nome, (lm, o) in c.bulbos.items():
        lm.objeto(origem=o)
    colisao('corpo', (0, .66, 0), (1.86, .80, 4.66))
    colisao('cabine', (0, 1.38, .45), (1.62, .72, 3.3))
    print('triangulos', c.m.triangulos() + sum(x.triangulos() for x in luzes), 'materiais', c.m.mats)
    exportar('carro_fora_longe.glb' if longe else 'carro_fora.glb')


if __name__ == '__main__':
    for q in [a for a in sys.argv[1:] if a[0] != '-'] or ['perto', 'longe']:
        gerar(q == 'longe')
