"""A construcao interditada: tapume, andaime, predio de concreto sem parte do teto e o que ficou dentro. Tudo no lugar."""
import math

from tri_pecas import *  # noqa: F401,F403
import tri_pecas as TP
import tri_relevo as R

peca = TP.peca
CX0, CX1, CZ0, CZ1 = R.PREDIO
Y0 = R.OBRA[4]
ALT = 3.1
VAO = (-31.0, -29.8)                                       # a chapa solta do tapume
CHAPA = "mat_madeira_clara"


def saco(m, c, giro, tom, w=.34, l=.52, h=.13):
    g = math.radians(giro)
    a, b = Vector((math.cos(g), 0, -math.sin(g))), Vector((math.sin(g), 0, math.cos(g)))
    vs, k = [], 10
    for j, (e, f) in enumerate(((0, .86), (.35, 1), (.7, .98), (1, .74))):
        for i in range(k):
            t = 6.283 * i / k
            x = math.copysign(abs(math.cos(t)) ** .55, math.cos(t)) * w / 2 * f
            z = math.copysign(abs(math.sin(t)) ** .55, math.sin(t)) * l / 2 * f
            vs.append(Vector(c) + a * x + b * z + Vector((0, h * e + .012 * ruido(x * 9, z * 9, c[1] * 5), 0)))
    fs = [(j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k) for j in range(3) for i in range(k)]
    fs.append(tuple(reversed(range(3 * k, 4 * k))))
    m.peca(vs, fs, TP.CON, a, tom, 70)


def parede(m, q, l, h, furos=(), esp=.25, ini=0.0):
    """parede dos dois lados com os cantos dos vaos; q: face de fora, C para fora"""
    fs = [(a, b, c, d) for a, b, c, d in furos]
    m.placa(q, ini, l, 0, h, 0, TP.CON, passo=2.2, tom=.86, furos=fs)
    dentro = Quadro(q.p(0, 0, -esp), -q.a, q.b, -q.c)
    m.placa(dentro, -l, -ini, 0, h, 0, TP.CON, passo=2.2, tom=.70, furos=[(-b, -a, c, d) for a, b, c, d in fs])
    m.peca([q.p(ini, h, 0), q.p(l, h, 0), q.p(l, h, -esp), q.p(ini, h, -esp)], [(0, 1, 2, 3)], TP.CON, q.a, .8)
    for s in (ini, l):
        p = [q.p(s, 0, 0), q.p(s, 0, -esp), q.p(s, h, -esp), q.p(s, h, 0)]
        m.peca(p, [(0, 1, 2, 3) if s == l else (3, 2, 1, 0)], TP.CON, q.b, .75)
    for a, b, c, d in fs:
        m.moldura(q, a, b, c, d, [(0, 0), (0, -esp)], TP.CON, lados="esd" if c < .05 else "besd", tom=.62)


@peca
def obra():
    r"""predio, patio e o que ha dentro"""
    casca, dentro, patio = Malha("obra_casca", semente=81), Malha("obra_dentro", semente=82), Malha("obra_patio", semente=83)
    lampada = Malha("obra_lampada", (-30.2, Y0 + 2.15, -56.0), semente=84)
    col = []
    sul = Quadro((CX0, Y0, CZ1), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    norte = Quadro((CX1, Y0, CZ0), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    leste = Quadro((CX1, Y0, CZ1), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    oeste = Quadro((CX0, Y0, CZ0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    larg, fundo = CX1 - CX0, CZ1 - CZ0
    parede(casca, sul, larg, ALT, [(1.7, 3.3, 1.75, 2.6), (4.8, 5.85, 0, 2.15), (8.6, 10.2, 1.1, 2.3)])
    parede(casca, norte, larg, ALT, [(1.6, 3.0, 1.1, 2.3)])
    parede(casca, leste, fundo, 1.7)
    parede(casca, oeste, fundo, ALT, [(2.9, 4.3, 0, 2.3)])
    # os pedacos da parede leste que sobraram em pe
    for a, b, h in ((0, 1.1, 2.7), (1.1, 1.9, 2.1), (5.2, 6.5, 2.4)):
        casca.caixa(leste, (a, b), (1.68, h), (-.25, 0), TP.CON, .02, tom=.8)
    casca.placa(Quadro((CX0, Y0, CZ1), (1, 0, 0), (0, 0, -1), (0, 1, 0)), .0, larg, .0, fundo, 0.0, TP.CON, passo=2.4, tom=.62)
    # laje: inteira ate x = -25, e o pano que caiu
    lx = -25.0
    casca.caixa(Quadro((0, Y0 + ALT, 0)), (CX0 - .35, lx), (0, .18), (CZ0 - .35, CZ1 + .35), TP.CON, .0, tom=.72)
    a, b = Vector((lx + .05, Y0 + ALT - .05, 0)), Vector((-21.9, Y0 + .05, 0))
    d = (b - a).normalized()
    n = Vector((-d.y, d.x, 0))
    if n.y < 0:
        n = -n
    ql = Quadro((a.x, a.y, CZ0 + 1.0), (0, 0, 1), d, Vector((0, 0, 1)).cross(d))
    for z0, z1, c0, c1 in ((0, 1.5, 0, 4.3), (1.5, 2.9, .1, 3.7), (2.9, 4.4, 0, 4.25)):
        casca.caixa(ql, (z0, z1), (c0, c1), (-.09, .09), TP.CON, .02, eixo="b", tom=.7)
    r = casca.rnd
    for i in range(16):                                    # vergalhao na borda quebrada
        z = CZ0 + .3 + i * .39
        casca.tubo([(lx - .05, Y0 + ALT + .09, z), (lx + .35, Y0 + ALT + .07, z + r.uniform(-.05, .05)), (lx + r.uniform(.6, 1.0), Y0 + ALT - r.uniform(.0, .55), z + r.uniform(-.2, .2))], .010, TP.FERRO, 3, tampas=False, tom=(.62, .40, .28))
    for i in range(18):
        pedra(casca, (r.uniform(-24.2, -21.6), Y0 + .05, r.uniform(CZ0 + .5, CZ1 - .5)), r.uniform(.12, .36), i + 3, .6, 6, TP.CON, .72)
    for x in (-29.1, -25.1):                               # pilares
        casca.caixa(Quadro((x, Y0, -57.6)), (-.16, .16), (0, ALT), (-.16, .16), TP.CON, .015, eixo="b", tom=.75)
        col.append(((x - .17, x + .17), (Y0, Y0 + ALT), (-57.77, -57.43)))
    for h in (.5, .65, .8):                                # cano pela parede do fundo
        casca.tubo([(-32.7, Y0 + h * 1.6 + 1.0, CZ0 + .31), (-25.3, Y0 + h * 1.6 + 1.0, CZ0 + .31)], .022, TP.FERRO, 5, tampas=False, tom=.7)
    # ------------------------------------------------ o que ficou dentro
    fn = Quadro((0, Y0, CZ0 + .25))
    mx, mz = -28.4, CZ0 + .75
    qm = Quadro((mx, Y0, mz))
    dentro.caixa(qm, (-.85, .85), (.72, .76), (-.36, .36), TP.CLA, .006, tom=.55)
    for sx in (-1, 1):
        for sz in (-1, 1):
            dentro.caixa(qm, (sx * .78 - .03, sx * .78 + .03), (0, .72), (sz * .30 - .03, sz * .30 + .03), TP.ESC, .004, eixo="b", tom=.6)
    deita = lambda x, z, g, h=.762: Quadro((mx + x, Y0 + h, mz + z), (math.cos(g), 0, math.sin(g)), (math.sin(g), 0, -math.cos(g)), (0, 1, 0))
    papel(dentro, deita(-.50, .02, .25), "ficha", 0, 0, .001, .20, .27, .85)
    papel(dentro, deita(-.28, -.10, -.4), "ficha", 0, 0, .003, .20, .27, .7)
    papel(dentro, deita(.32, .06, -.12), "diario", 0, 0, .022, .42, .31)
    dentro.caixa(deita(.32, .06, -.12), (-.21, .21), (-.155, .155), (0, .021), "mat_papel", .002, tom=.7)
    dentro.torno((mx - .72, Y0 + .76, mz - .2), [(0, .10), (.038, .10), (.036, 0), (0, 0)], "mat_ceramica", 9, tom=.8)
    papel(dentro, fn, "foto", -27.0, 1.62, .03, .48, .36)
    dentro.moldura(fn, -27.27, -26.73, 1.41, 1.83, [(0, 0), (0, .045), (.03, .045), (.03, .02)], TP.ESC, tom=.7)
    papel(dentro, fn, "calendario", -29.9, 1.66, .012, .26, .26)
    fo = Quadro((CX0 + .25, Y0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    papel(dentro, fo, "pendulo", 59.6, 1.72, .02, .62, .31)
    # armario de aco, uma porta aberta: capacetes, lanterna sem pilha, macacoes
    ax = Quadro((CX0 + .26, Y0, -55.45), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    verde = (.30, .35, .32)
    for p in (((-.55, -.53), (0, 1.85), (0, .45)), ((.53, .55), (0, 1.85), (0, .45)), ((-.55, .55), (1.83, 1.85), (0, .45)), ((-.55, .55), (0, .06), (0, .45)), ((-.55, .55), (0, 1.85), (0, .02)), ((-.53, .53), (1.42, 1.44), (.02, .43)), ((-.01, .01), (.06, 1.42), (.02, .43)), ((-.55, 0), (.05, 1.84), (.45, .47))):
        dentro.caixa(ax, *p, TP.PINT, .002, tom=verde)
    porta = Quadro(ax.p(.55, 0, .46), (.94, 0, -.34) if False else ax.c * .94 + ax.a * .342, ax.b, (ax.c * .94 + ax.a * .342).cross(ax.b))
    dentro.caixa(porta, (0, .54), (.05, 1.84), (-.01, .01), TP.PINT, .002, tom=verde)
    for i, c in enumerate(((.62, .52, .12), (.62, .52, .12), (.55, .55, .52))):
        dentro.torno(ax.p(.12 + i * .16, 1.44, .22 + .03 * i), [(0, .15), (.06, .14), (.105, .08), (.115, .02), (.14, .0)], TP.PINT, 9, tom=c)
    for i in range(2):                                     # macacoes pendurados
        o = ax.p(.16 + i * .20, 0, .22)
        dentro.caixa(Quadro(o, ax.a, ax.b, ax.c), (-.07, .07), (.35, 1.34), (-.15, .15), "mat_tecido", .04, eixo="b", tom=(.30, .33, .42))
        papel(dentro, Quadro(o, ax.a, ax.b, ax.c), "calendario", 0, 1.10, .153, .06, .04)
    dentro.tubo([ax.p(.0, 1.37, .22), ax.p(.53, 1.37, .22)], .010, TP.FERRO, 5)
    dentro.tubo([ax.p(-.30, 1.87, .12), ax.p(-.30, 1.87, .33)], [.028, .04], TP.FERRO, 8, tom=.9)
    # a chapa no piso, soterrada em cimento que virou pedra
    hx, hz = -31.75, -59.85
    qh = Quadro((hx, Y0, hz))
    dentro.caixa(qh, (-.62, .62), (0, .022), (-.62, .62), TP.FERRO, .004, tom=.9)
    dentro.moldura(Quadro((hx, Y0 + .022, hz), (1, 0, 0), (0, 0, -1), (0, 1, 0)), -.62, .62, -.62, .62, [(0, 0), (0, .02), (.05, .02), (.05, 0)], TP.FERRO, tom=.7)
    rr = dentro.rnd
    for c in range(4):
        for i in range(3 if c < 3 else 2):
            for j in range(2):
                x, z = (hx - .36 + i * .36, hz - .27 + j * .54) if c % 2 == 0 else (hx - .34 + i * .37, hz - .25 + j * .52)
                saco(dentro, (x + rr.uniform(-.03, .03), Y0 + .022 + c * .118, z + rr.uniform(-.03, .03)), rr.uniform(-7, 7) + 90 * 0, rr.uniform(.62, .82))
    for i in range(7):
        dentro.tubo([(hx - .75 + i * .045, Y0 + .55 + .012 * (i % 3), hz + .80), (hx - .1 + i * .05, Y0 + .56, hz), (hx + .55 + i * .04, Y0 + .53, hz - .72)], .011, TP.FERRO, 4, tampas=False, tom=(.62, .40, .28))
    # mesinha de ferramentas virada e balde
    dentro.torno((-30.4, Y0, -58.9), [(.15, .30), (.115, 0), (0, 0)], TP.ZINCO, 10, tom=.6)
    dentro.torno((-30.4, Y0, -58.9), [(0, .24), (.14, .24)], TP.CON, 10, tom=.7)
    # a lampada de obra pendurada perto da janela alta
    dentro.tubo([(-30.2, Y0 + ALT, -56.0), (-30.18, Y0 + 2.6, -56.0), (-30.2, Y0 + 2.27, -56.0)], .007, TP.FERRO, 3, tampas=False)
    dentro.torno((-30.2, Y0 + 2.20, -56.0), [(0, .09), (.03, .08), (.034, .02), (0, .02)], "mat_preto", 8)
    lampada.torno((-30.2, Y0 + 2.12, -56.0), [(0, .10), (.022, .095), (.045, .045), (.032, .008), (0, 0)], TP.OSSO, 8)
    # ------------------------------------------------ patio e tapume
    def tapume(a, b, vao=None):
        a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
        n = max(1, round(math.dist(a, b) / 1.2))
        d = (b - a).normalized()
        c = Vector((-d.z, 0, d.x)) * -1
        w = math.dist(a, b) / n
        for i in range(n):
            o = a + d * (w * i)
            h = min(y(o.x, o.z), y(o.x + d.x * w, o.z + d.z * w)) - .06
            q = Quadro((o.x, h, o.z), d, (0, 1, 0), d.cross(Vector((0, 1, 0))))
            patio.caixa(q, (.006, w - .006), (0, 2.2 + patio.rnd.uniform(-.04, .05)), (-.009, .009), CHAPA, .0, eixo="b", tom=patio.rnd.uniform(.42, .60))
            if i % 2 == 0:
                patio.caixa(q, (-.035, .035), (-.2, 2.35), (-.09, -.01) if q.c.z > 0 or abs(q.c.x) > .5 else (.01, .09), TP.ESC, .0, eixo="b", tom=.55)
    zt = R.TAPUME
    x0, x1, z0, z1 = R.OBRA[:4]
    tapume((x0 + .1, zt), (VAO[0], zt))
    tapume((VAO[1], zt), (x1 - .1, zt))
    tapume((x1 - .1, zt), (x1 - .1, z0 + .1))
    tapume((x1 - .1, z0 + .1), (x0 + .1, z0 + .1))
    tapume((x0 + .1, z0 + .1), (x0 + .1, -57.4))
    tapume((x0 + .1, -54.4), (x0 + .1, zt))
    papel(patio, Quadro((-27.2, Y0, zt + .012)), "obra", 0, 1.45, .012, .96, .64)
    e = .06
    col += [((x0, VAO[0]), (Y0 - 1, Y0 + 3.5), (zt - e, zt + e)), ((VAO[1], x1), (Y0 - 1, Y0 + 3.5), (zt - e, zt + e)),
            ((x0, x0 + .16), (Y0 - 1, Y0 + 3.5), (z0, -57.4)), ((x0, x0 + .16), (Y0 - 1, Y0 + 3.5), (-54.4, zt))]
    # areia, tijolo, betoneira, cavalete
    pedra(patio, (-34.4, Y0 - .1, -52.6), 1.0, 3, .55, 10, "mat_cor_capacho", .75)
    col.append(((-35.1, -33.7), (Y0, Y0 + .5), (-53.3, -51.9)))
    for c in range(5):
        for i in range(6):
            for j in range(3):
                if c == 4 and (i > 2 or j > 1):
                    continue
                patio.caixa(Quadro((-24.6 + i * .21, Y0 + c * .10, -52.7 + j * .13)), (0, .20), (0, .095), (0, .12), "mat_cor_telha", .0, tampas="-+", tom=patio.rnd.uniform(.6, .95))
    col.append(((-24.65, -23.3), (Y0, Y0 + .5), (-52.75, -52.25)))
    bx, bz = -21.2, -52.9
    ei = Vector((-.55, .78, .30)).normalized()
    patio.torno((bx, Y0 + .62, bz), [(.20, .62), (.235, .62), (.40, .22), (.40, -.05), (.22, -.32), (0, -.32)], TP.PINT, 12, ei, tom=(.55, .30, .12))
    patio.torno((bx, Y0 + .62, bz), [(0, .40), (.20, .62)], "mat_preto", 12, ei)
    for sx in (-.38, .38):
        viga(patio, (bx + sx, Y0, bz - .35), (bx + sx * .6, Y0 + .75, bz), .05, .05, TP.FERRO, .8)
        viga(patio, (bx + sx, Y0, bz + .35), (bx + sx * .6, Y0 + .75, bz), .05, .05, TP.FERRO, .8)
    viga(patio, (bx - .38, Y0 + .1, bz + .32), (bx + .38, Y0 + .1, bz + .32), .05, .05, TP.FERRO, .8)
    col.append(((bx - .45, bx + .45), (Y0, Y0 + 1.2), (bz - .4, bz + .4)))
    for i in range(6):
        patio.tubo([(-30.2 + i * .06, Y0 + .03 + .02 * (i % 2), -53.75 + i * .05), (-26.9 + i * .05, Y0 + .03, -53.9 + i * .05)], .012, TP.FERRO, 4, tampas=False, tom=(.62, .40, .28))
    # andaime do lado de fora, encostado no tapume
    ex0, ex1, ez0, ez1, pl = -21.7, -19.1, zt + .12, zt + 1.02, 1.55
    for x in (ex0, ex1):
        for z in (ez0, ez1):
            patio.tubo([(x, Y0 - .1, z), (x, Y0 + 3.3, z)], .026, TP.ZINCO, 7, tom=.62)
        for h in (.35, .75, 1.15, pl - .06, 2.0, 2.5, 3.2):
            patio.tubo([(x, Y0 + h, ez0), (x, Y0 + h, ez1)], .018, TP.ZINCO, 5, tampas=False, tom=.6)
    for z in (ez0, ez1):
        viga(patio, (ex0, Y0 + .1, z), (ex1, Y0 + pl - .1, z), .03, .008, TP.ZINCO, .6)
        viga(patio, (ex1, Y0 + pl, z), (ex0, Y0 + 3.1, z), .03, .008, TP.ZINCO, .6)
        patio.tubo([(ex0, Y0 + pl - .06, z), (ex1, Y0 + pl - .06, z)], .02, TP.ZINCO, 5, tampas=False, tom=.6)
    for i in range(3):
        patio.caixa(Quadro((0, Y0 + pl, 0)), (ex0 - .15 + .1 * i, ex1 + (.22 if i != 2 else -.55)), (-.04, 0), (ez0 + .04 + i * .285, ez0 + .30 + i * .285), CHAPA, .005, tom=.52 + .07 * i)
    col += [((ex0 - .05, ex1 + .05), (Y0, Y0 + pl), (zt, ez1 + .05)), ((ex0 - .05, ex1 + .05), (Y0 + pl, Y0 + 3.3), (zt - .05, zt + .1))]
    # colisoes do predio
    def cx(a, b, h=ALT, z=None):
        col.append((a, (Y0, Y0 + h), b))
    s0, s1 = (CZ1 - .25, CZ1), (CZ0, CZ0 + .25)
    cx((CX0, CX0 + 4.8), s0)
    cx((CX0 + 5.85, CX1), s0)
    cx((CX0, CX1), s1)
    cx((CX1 - .25, CX1), (CZ0, CZ1))
    cx((CX0, CX0 + .25), (CZ0, CZ0 + 2.9))
    cx((CX0, CX0 + .25), (CZ0 + 4.3, CZ1))
    col.append(((CX0, CX1), (Y0 - .3, Y0), (CZ0, CZ1)))
    col.append(((lx + .15, CX1), (Y0, Y0 + 2.5), (CZ0, CZ1)))                 # o lado que desabou nao se atravessa
    col.append(((CX0, lx), (Y0 + ALT, Y0 + ALT + .2), (CZ0, CZ1)))
    cx((mx - .87, mx + .87), (CZ0 + .2, mz + .38), .77)
    cx((CX0 + .2, CX0 + .74), (-56.05, -54.85), 1.86)
    cx((hx - .72, hx + .72), (hz - .72, hz + .85), 1.3)
    fechar("obra", [casca, dentro, patio, lampada], col, alcance=.5, forca=.6)


@peca
def folha_tapume():
    """a chapa solta: 1,2 m, origem no canto de baixo do lado do prego que ainda segura"""
    m = Malha("folha", semente=85)
    m.caixa(GLOBAL, (.0, 1.2), (.0, 2.2), (-.009, .009), CHAPA, .002, eixo="b", tom=.62)
    m.caixa(GLOBAL, (.0, 1.2), (.35, .42), (-.035, -.009), TP.ESC, .003, tom=.6)
    m.caixa(GLOBAL, (.0, 1.2), (1.75, 1.82), (-.035, -.009), TP.ESC, .003, tom=.6)
    for h in (.38, 1.78):
        m.torno((1.13, h, .009), [(0, .012), (.012, .008), (.012, 0)], TP.FERRO, 6, (0, 0, 1))
    fechar("folha_tapume", [m])


@peca
def pe_de_cabra():
    m = Malha("pe_de_cabra", semente=86)
    m.tubo([(0, .012, .36), (0, .012, -.26), (0, .03, -.32), (0, .07, -.35), (0, .10, -.33)], [.011, .012, .012, .011, .008], TP.PINT, 6, tom=(.42, .10, .07))
    fechar("pe_de_cabra", [m], oc=False)
