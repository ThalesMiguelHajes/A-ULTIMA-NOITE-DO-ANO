"""Veículos vistos de fora: o carro dos agentes (carro_fora) e a caminhonete velha de Osvaldo.

Origem no chão, no centro. A FRENTE DOS VEÍCULOS OLHA PARA -Z (como o interior do carro).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obj_carro_medidas as M  # noqa: E402
from obj_comum import Peca, colisao, exportar, material, mover, nova_cena, posicionar, rot  # noqa: E402

PRE, MET, LAM = 'mat_preto', 'mat_metal_escuro', 'mat_lampada'


def roda(p, x, y, z, raio, larg, aro, calota='raios'):
    """x positivo ou negativo diz para que lado a roda olha."""
    s = 1 if x > 0 else -1
    m = mover(x, y, z) @ rot(z=-90 * s)      # +Y local aponta para fora
    ra = raio * .64
    p.torno([(ra - .02, -larg), (raio - .025, -larg), (raio, -larg + .03), (raio, -.03), (raio - .02, -.004), (ra + .01, .004), (ra, -.008)],
            PRE, 18, m)
    if calota == 'raios':
        p.torno([(ra, -.008), (ra - .012, -.012), (ra - .022, -.050), (0, -.050)], PRE, 18, m)
        for k in range(5):
            p.caixa((0, -.022, ra * .52), (.055, .026, ra * .94), aro, matriz=m @ rot(y=72 * k), sem=('y-',))
        p.torno([(.050, -.03), (.046, -.004), (0, -.002)], aro, 10, m)
    else:                                    # aro de aço com calota lisa
        p.torno([(ra, -.008), (ra - .015, -.010), (ra - .035, -.045), (ra * .62, -.040), (ra * .52, -.012), (ra * .30, .004), (0, .010)],
                aro, 18, m)


def poco(p, x0, x1, y, z, r, y0=None):
    """Forro preto da caixa de roda (visto de fora, por dentro do arco)."""
    n = 10
    v = []
    a0 = math.asin((y0 - y) / r) if y0 else 0
    for x in (x0, x1):
        for i in range(n + 1):
            a = a0 + (math.pi - 2 * a0) * i / n
            v.append((x, y + r * math.sin(a), z - r * math.cos(a)))
    s = 1 if x1 > x0 else -1                 # x1 é o lado de fora
    f = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
    f = f if s < 0 else [tuple(reversed(q)) for q in f]
    p._juntar(v, f, PRE, recalcular=False)
    fundo = tuple(range(n + 1))
    p._juntar(v[:n + 1], [fundo if s > 0 else tuple(reversed(fundo))], PRE, recalcular=False)


def lateral_com_arcos(z0, z1, y0, y1, eixos, r, yr, passo=.35):
    """Contorno (z, y) da faixa de baixo, com os dois arcos de roda recortados."""
    pts = [(z0, y0)]
    for ez in eixos:
        a0 = math.asin((y0 - yr) / r)
        for i in range(13):
            a = math.pi - a0 - (math.pi - 2 * a0) * i / 12
            pts.append((ez + r * math.cos(a), yr + r * math.sin(a)))
    pts.append((z1, y0))
    n = round((z1 - z0) / passo)
    pts += [(z1 + (z0 - z1) * i / n, y1) for i in range(n + 1)]
    return pts


def faixa(p, s, zs, y0, y1, mat, larg, desloca=.0025):
    """Tira colada na lateral (vincos de porta, frisos)."""
    v = [(s * (larg(z, y) + desloca), y, z) for z in zs for y in (y0(z) if callable(y0) else y0, y1(z) if callable(y1) else y1)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(zs) - 1)]
    p._juntar(v, f if s > 0 else [tuple(reversed(q)) for q in f], mat, recalcular=False)


def carro_fora():
    nova_cena()
    pint = material('mat_cor_carro', '#28424a', .35, .3)
    vid = material('mat_cor_vidro_escuro', '#10171b', .08)
    plast = material('mat_cor_plastico_carro', '#37353a', .75)
    lant = material('mat_cor_lanterna', '#8e1712', .25)
    aro = material('mat_cor_aro', '#8f9498', .35, .8)
    p = Peca('carro_fora')
    L = M.largura
    n = 10
    zf = lambda t, y: M.FRENTE + (M.LADO_F - M.FRENTE) * abs(t) ** 3.2 + (.05 * max(0, (y - .6) / .36)) * (1 - abs(t) ** 3.2)
    zt = lambda t, y: M.TRAS + (M.LADO_T - M.TRAS) * abs(t) ** 3.5 - (.05 * max(0, (y - .62) / .44)) * (1 - abs(t) ** 3.5)
    for s in (1, -1):
        dobra = lambda q: (s * (L(q.x, q.y) + q.z), q.y, q.x)
        p.forma([lateral_com_arcos(M.LADO_F, M.LADO_T, .30, .82, (M.EIXO_F, M.EIXO_T), M.R_ARCO, M.Y_RODA)], 0, pint, funcao=dobra, inverter=s > 0)
        zs = [M.LADO_F + (M.LADO_T - M.LADO_F) * i / 14 for i in range(15)]
        zs = sorted(set(zs + [M.CAPO_Z]))
        faixa(p, s, zs, .82, M.y_cintura, pint, L, 0)
        # cabine com janelas escuras embutidas
        cab = lambda q: (s * (M.vidro_x(q.y) + q.z - .02), q.y, q.x)
        p.forma([M.moldura_lateral()] + [M.cantos(j) for j in M.JANELAS], .02, pint, funcao=cab, inverter=s > 0)
        v = [(s * (M.vidro_x(y) - .016), y, z) for z, y in ((-1.05, 1.07), (2.06, 1.07), (1.92, 1.61), (-.36, 1.61))]
        p._juntar(v, [(0, 3, 2, 1) if s > 0 else (0, 1, 2, 3)], vid, recalcular=False)
        # soleira das janelas: fecha o degrau entre a lataria e a cabine
        zb = [M.CAPO_Z + (M.LADO_T - M.CAPO_Z) * i / 8 for i in range(9)]
        v = [(s * x, M.CINTURA, z) for z in zb for x in (L(z, M.CINTURA), M.vidro_x(M.CINTURA) - .03)]
        ff = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(8)]
        p._juntar(v, ff if s < 0 else [tuple(reversed(q)) for q in ff], pint, recalcular=False)
        # pontas dos para-choques abraçando a lateral
        for zz, alto in (([M.LADO_F - .026, M.LADO_F + .08, M.LADO_F + .22], .541), ([M.LADO_T - .22, M.LADO_T - .08, M.LADO_T + .026], .561)):
            faixa(p, s, zz, .28, alto, plast, L, .005)
        # vincos das portas, friso, soleira, arcos plásticos
        for z in (-1.13, -.03, 1.055):
            if z < 1:
                faixa(p, s, [z - .004, z + .004], .36, .82, PRE, L)
            faixa(p, s, [z - .004, z + .004], .82, 1.058, PRE, L)
        faixa(p, s, [-.97 + i * .32 for i in range(7)], .30, .43, plast, L, .012)
        for z in (-.17, .92):
            p.caixa((s * (L(z, .93) + .012), .935, z), (.024, .024, .17), pint, .006)
        for ez in (M.EIXO_F, M.EIXO_T):
            poco(p, s * .55, s * .915, M.Y_RODA, ez, M.R_ARCO + .006, .30)
            r0, r1 = M.R_ARCO - .004, M.R_ARCO + .055
            vv, k = [], 12
            for i in range(k + 1):
                a = math.radians(-8) + math.radians(196) * i / k
                for r in (r0, r1):
                    z, y = ez - r * math.cos(a), M.Y_RODA + r * math.sin(a)
                    vv.append((s * (L(z, y) + (.022 if r == r0 else .010)), y, z))
            ff = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)]
            p._juntar(vv, ff if s < 0 else [tuple(reversed(q)) for q in ff], plast, liso=True, recalcular=False)
            roda(p, s * .925, M.Y_RODA, ez, M.Y_RODA, .22, aro)
        # retrovisores
        p.caixa((s * 1.00, 1.13, -.93), (.17, .12, .09), pint, .035)
        p.caixa((s * .91, 1.10, -.93), (.08, .035, .05), PRE)
        # rack
        p.tubo([(s * .60, 1.700, -.30), (s * .60, 1.738, -.22), (s * .60, 1.744, .8), (s * .60, 1.738, 1.78), (s * .60, 1.695, 1.88)], .011, plast, 6)
        # lanterna traseira subindo pela coluna
        t0 = .70
        p.grade(lambda u, v: (lambda t, y: (s * t * L(M.LADO_T, y), y, zt(t, y) + .008))(t0 + .29 * u, .80 + .25 * v), 3, 1, lant, inverter=s < 0)
        faixa(p, s, [M.LADO_T - .16, M.LADO_T - .08, M.LADO_T], .82, 1.045, lant, L, .006)
    # frente, traseira
    p.grade(lambda u, v: (lambda t, y: (t * L(M.LADO_F, y), y + (.045 * (1 - t * t) * v), zf(t, y)))(2 * u - 1, .30 + .66 * v), n, 5, pint, inverter=True)
    p.grade(lambda u, v: (lambda t, y: (t * L(M.LADO_T, y), y, zt(t, y)))(2 * u - 1, .30 + .76 * v), n, 4, pint)
    def beiral(u, v):                     # junta a tampa traseira ao vidro de trás
        t = 2 * u - 1
        a, b = (t * L(M.LADO_T, M.CINTURA), M.CINTURA, zt(t, M.CINTURA)), M.vidro_tras(u, 0)
        return tuple(i + (j - i) * v for i, j in zip(a, b))
    p.grade(beiral, n, 1, pint)
    # capô: sobe até a base do para-brisa
    def capo(u, v):
        t = 2 * u - 1
        z = zf(t, .96) + v * (M.CAPO_Z - zf(t, .96))
        y = M.y_cintura(max(z, M.LADO_F))
        return (t * L(max(z, M.LADO_F), y), y + (.045 - .01 * v) * (1 - t * t), z)
    p.grade(capo, n, 5, pint, inverter=True)
    for s in (-1, 1):                     # vincos do capô
        p.grade(lambda u, v: (lambda q: (q[0] + s * .006 * u, q[1] + .0025, q[2]))(capo(.5 + s * .34, .04 + .92 * v)), 1, 5, PRE, inverter=s > 0)
    p.grade(lambda u, v: (lambda q: (q[0], q[1] + .004, q[2] - .10 * (1 - v)))(M.para_brisa(u, 0)), n, 1, PRE, inverter=True)
    p.grade(M.para_brisa, n, 3, vid, inverter=True)
    p.grade(lambda u, v: M.vidro_tras(u, .10 + .80 * v), n, 2, vid)
    p.grade(lambda u, v: M.vidro_tras(u, .12 * v), n, 1, pint)
    p.grade(lambda u, v: M.vidro_tras(u, .90 + .10 * v), n, 1, pint)
    p.grade(lambda u, v: M.teto(u, v), n, 4, pint, inverter=True)
    # para-choques, grade, placa, faróis de neblina
    p.grade(lambda u, v: (lambda t, y: (t * (L(M.LADO_F, y) + .004), y, zf(t, y) - .025))(2 * u - 1, .28 + .26 * v), n, 2, plast, inverter=True)
    p.grade(lambda u, v: (lambda t, y: (t * (L(M.LADO_F, .54) + .004), .54 + .001 * v, zf(t, .54) - .025 + .03 * v))(2 * u - 1, v), n, 1, plast, inverter=True)
    p.grade(lambda u, v: (lambda t, y: (t * (L(M.LADO_T, y) + .004), y, zt(t, y) + .025))(2 * u - 1, .28 + .28 * v), n, 2, plast)
    p.grade(lambda u, v: (lambda t: (t * (L(M.LADO_T, .56) + .004), .56, zt(t, .56) + .025 - .03 * v))(2 * u - 1), n, 1, plast)
    p.grade(lambda u, v: (lambda t, y: (t * L(M.LADO_F, y), y, zf(t, y) - .006))(1.04 * u - .52, .70 + .16 * v), 6, 1, PRE, inverter=True)
    for y in (.735, .78, .825):
        p.grade(lambda u, v, y=y: (lambda t: (t * L(M.LADO_F, y), y + .014 * v, zf(t, y) - .012))(1.0 * u - .5), 6, 1, aro, inverter=True)
    for z, y, g in ((M.FRENTE - .030, .42, 180), (zt(0, .74) + .008, .72, 0)):
        p.caixa((0, 0, 0), (.40, .13, .008), 'mat_ceramica', .002, mover(0, y, z) @ rot(y=g))
    for s in (-1, 1):
        t = .70
        p.torno([(.050, 0), (.046, .008), (0, .010)], 'mat_ceramica', 12, mover(s * t * .8, .40, zf(t, .40) - .022) @ rot(x=-90))
    p.grade(lambda u, v: ((2 * u - 1) * .86, .29, -2.1 + 4.3 * v), 1, 1, PRE)
    p.objeto()
    # faróis: envolvem o canto da frente; origem no centro, para o jogo prender a luz
    for nome, s in (('farol_e', -1), ('farol_d', 1)):
        f = Peca(nome)
        f.grade(lambda u, v: (lambda t, y: (s * t * L(M.LADO_F, y), y, zf(t, y) - .008))(.58 + .41 * u, .72 + .035 * u + (.15 - .02 * u) * v), 4, 1, LAM, inverter=s > 0)
        t = .78
        f.objeto(origem=(s * t * .82, .80, zf(t, .8) - .01))
    colisao('corpo', (0, .66, 0), (1.86, .80, 4.68))
    colisao('cabine', (0, 1.38, .45), (1.62, .72, 3.3))
    exportar('carro_fora.glb')


# ------------------------------------------------------------------ caminhonete
def caminhonete():
    """Picape velha, quadrada, anos 80, de duas portas, caçamba coberta por lona. Sem marca."""
    nova_cena()
    verm = material('mat_cor_caminhonete', '#8c2a20', .6)
    creme = material('mat_cor_faixa', '#d9cdae', .6)
    vid = material('mat_cor_vidro_escuro', '#10171b', .08)
    lant = material('mat_cor_lanterna', '#8e1712', .25)
    lona = material('mat_cor_lona', '#5b5a44', .95)
    ferr = material('mat_cor_ferrugem', '#5d3018', .95)
    crom = material('mat_cor_cromado', '#a5a39c', .35, .8)
    p = Peca('caminhonete')
    Z0, Z1, W = -2.32, 2.30, .90
    EF, ET, YR, RA = -1.50, 1.38, .36, .43
    BAIXO, VINCO, CINT, TOPO = .40, .84, 1.06, 1.70
    CAB0, CAB1 = -.86, .62               # cabine, na cintura
    larg = lambda z, y: W - (.030 if y < .6 else 0) - (.012 if y > .9 else 0)
    for s in (1, -1):
        dobra = lambda q: (s * larg(q.x, q.y), q.y, q.x)
        p.forma([lateral_com_arcos(Z0 + .04, Z1, BAIXO, VINCO, (EF, ET), RA, YR, .5)], 0, verm, funcao=dobra, inverter=s > 0)
        faixa(p, s, [Z0 + .04, CAB0, CAB1, .68, Z1], VINCO, CINT, verm, larg, 0)
        faixa(p, s, [Z0 + .05, CAB0, CAB1, Z1 - .01], VINCO - .055, VINCO + .055, creme, lambda z, y: W + .001, .002)   # faixa clara
        for y in (VINCO - .058, VINCO + .058):
            p.caixa((s * (W + .003), y, 0), (.010, .010, Z1 - Z0 - .08), crom, sem=('x-',) if s > 0 else ('x+',))
        # cabine: moldura com janela da porta e quebra-vento
        def cab(q):
            return (s * (.868 - (q.y - CINT) / (TOPO - CINT) * .13 + q.z - .02), q.y, q.x)
        mold = [(CAB0, CINT), (CAB1, CINT), (CAB1 - .10, TOPO), (CAB0 + .42, TOPO)]
        jan = [(-.64, 1.09), (.34, 1.09), (.30, 1.61), (-.29, 1.61)]
        p.forma([mold, M.cantos(jan, .035)], .02, verm, funcao=cab, inverter=s > 0)
        v = [cab(type('q', (), dict(x=z, y=y, z=.003))) for z, y in ((-.70, 1.07), (.38, 1.07), (.34, 1.64), (-.30, 1.64))]
        p._juntar(v, [(0, 3, 2, 1) if s > 0 else (0, 1, 2, 3)], vid, recalcular=False)
        a, b = (cab(type('q', (), dict(x=z, y=y, z=.012))) for z, y in ((-.40, 1.085), (-.17, 1.61)))
        p.tubo([a, b], .010, PRE, 4, tampas=False)
        v = [(s * x, CINT - .001, z) for z in (CAB0 - .02, CAB1 + .06) for x in (larg(0, CINT), .80)]
        p._juntar(v, [(0, 1, 3, 2) if s > 0 else (0, 2, 3, 1)], verm, recalcular=False)
        # vincos, maçaneta, retrovisor, ferrugem
        for z in (-.80, .46):
            faixa(p, s, [z - .004, z + .004], .47, CINT, PRE, lambda z, y: W, .0045)
        faixa(p, s, [.655, .675], BAIXO, CINT, PRE, lambda z, y: W, .0045)               # vão entre cabine e caçamba
        p.caixa((s * (W + .012), .985, .33), (.026, .024, .13), crom, .006)
        p.tubo([(s * .86, 1.10, -.66), (s * 1.00, 1.17, -.70), (s * 1.02, 1.17, -.70)], .008, crom, 5)
        p.caixa((s * 1.05, 1.21, -.70), (.12, .17, .035), PRE, .012)
        for z, y, l, h in ((ET + .47, .52, .16, .12), (EF + .50, .47, .13, .10), (.20, .425, .34, .05), (ET - .46, .46, .10, .13)):
            pts = [(z + l * .5 * math.cos(k * .785) * (.75 + .25 * ((k * 5) % 3) / 2), y + h * .5 * math.sin(k * .785) * (.7 + .3 * ((k * 7) % 4) / 3)) for k in range(8)]
            q = [(s * (larg(zz, yy) + .003), yy, zz) for zz, yy in pts]
            p._juntar(q, [tuple(range(8)) if s < 0 else tuple(reversed(range(8)))], ferr, recalcular=False)
        for ez in (EF, ET):
            poco(p, s * .52, s * (W - .02), YR, ez, RA + .004, BAIXO)
            roda(p, s * .885, YR, ez, YR, .20, creme, 'calota')
        # lateral de dentro e borda da caçamba
        p.caixa((s * (W - .035), CINT + .012, 1.485), (.075, .030, 1.63), verm, .008)
        # lanterna traseira em pé
        p.caixa((s * (W - .075), .80, Z1 + .004), (.10, .26, .03), lant, .006)
    # frente quadrada: capô, grade cromada, para-choque
    p.caixa((0, .75, Z0 + .06), (2 * W - .02, .62, .10), verm, .02)
    p.loft([[(-W + .012, CINT - .004, Z0 + .04), (W - .012, CINT - .004, Z0 + .04), (W - .03, CINT + .03, Z0 + .10), (-W + .03, CINT + .03, Z0 + .10)],
            [(-W + .012, CINT - .004, CAB0 + .02), (W - .012, CINT - .004, CAB0 + .02), (W - .03, CINT + .055, CAB0 + .02), (-W + .03, CINT + .055, CAB0 + .02)]], verm)
    p.caixa((0, CINT + .046, -1.55), (.62, .035, 1.15), verm, .015)                  # ressalto do capô
    p.caixa((0, .86, Z0 + .008), (1.62, .28, .02), PRE)
    for k in range(5):
        p.caixa((0, .755 + k * .052, Z0 - .004), (1.02, .012, .014), crom, sem=('z+',))
    for y in (.715, 1.005):
        p.caixa((0, y, Z0 - .004), (1.66, .018, .022), crom, .004)
    p.caixa((0, .53, Z0 - .035), (1.86, .13, .07), crom, .022)
    p.caixa((0, .53, Z1 + .045), (1.80, .11, .06), crom, .020)
    for s in (-1, 1):
        p.torno([(.108, 0), (.116, .012), (.098, .020), (.094, .010)], crom, 16, mover(s * .67, .86, Z0 - .002) @ rot(x=-90))
        p.caixa((s * .67, .615, Z0 + .006), (.20, .045, .02), material('mat_cor_pisca', '#c06a1c', .3), .005)
        p.caixa((s * .55, .47, Z0 - .02), (.06, .10, .04), PRE)
    # cabine: para-brisa, vidro de trás, teto
    xb, xt = .860, .735
    def pb(u, v):
        t = 2 * u - 1
        return (t * (xb + (xt - xb) * v), CINT + .02 + (TOPO - CINT - .02 + .035 * (1 - t ** 4)) * v, CAB0 + .42 * v - .05 * (1 - t * t))
    p.grade(pb, 8, 1, verm, inverter=True)
    p.grade(lambda u, v: (lambda q: (q[0], q[1] + .003, q[2] - .006))(pb(.055 + .89 * u, .08 + .82 * v)), 8, 1, vid, inverter=True)
    p.grade(lambda u, v: ((2 * u - 1) * (xb + (xt - xb) * v), CINT + (TOPO - CINT + .035 * (1 - (2 * u - 1) ** 4)) * v, CAB1 - .10 * v), 8, 1, verm)
    p.grade(lambda u, v: ((2 * u - 1) * (.70 - .08 * v), 1.17 + .40 * v, CAB1 - .10 * (.17 + .63 * v) + .006), 1, 1, vid)
    p.grade(lambda u, v: (lambda t: (t * xt, TOPO + .035 * (1 - t ** 4), CAB0 + .42 + v * (CAB1 - .10 - CAB0 - .42) + (-.05 if v == 0 else 0) * (1 - t * t)))(2 * u - 1),
            8, 2, verm, inverter=True)
    for x in (-.30, .36):                 # limpadores
        p.tubo([(x, CINT + .035, CAB0 - .045), (x + .26, CINT + .075, CAB0 - .025)], .005, PRE, 4)
    # tampa traseira, com vinco, puxador e placa
    p.caixa((0, .80, Z1 - .02), (2 * W - .02, .52, .04), verm, .008)
    p.caixa((0, .84, Z1 + .004), (1.44, .24, .012), verm, .006)
    p.caixa((0, .985, Z1 + .006), (.16, .035, .014), PRE, .004)
    p.caixa((0, .655, Z1 + .010), (.36, .12, .010), creme, .002)
    p.caixa((0, .655, Z0 - .004), (.36, .12, .008), creme, .002)
    # lona amarrada sobre a caçamba, com volumes por baixo
    def lonaf(u, v):
        t, z = 2 * u - 1, .69 + 1.60 * v
        alto = .13 * (1 - abs(t) ** 3) * (1 - abs(2 * v - 1) ** 4)
        volume = .07 * math.exp(-((t + .35) / .35) ** 2 - ((v - .35) / .22) ** 2) + .05 * math.exp(-((t - .4) / .3) ** 2 - ((v - .68) / .2) ** 2)
        borda = -.055 if abs(t) > .99 else 0
        ruga = .010 * math.sin(v * 25 + t * 3) * (1 - abs(t))
        return (t * (W + .016), CINT + .034 + alto + volume + ruga + borda, z + (.03 if v > .99 else 0))
    p.grade(lonaf, 12, 12, lona, inverter=True)
    p.caixa((0, CINT + .012, Z1 + .022), (2 * W, .05, .012), lona)
    for v in (.22, .5, .78):              # cordas
        p.tubo([(lambda q: (q[0], q[1] + .006, q[2]))(lonaf(i / 12, v)) for i in range(13)], .007, creme, 4, tampas=False)
        for s in (-1, 1):
            p.tubo([(s * (W + .018), CINT - .02, .69 + 1.6 * v), (s * (W + .010), .93, .69 + 1.6 * v)], .006, creme, 4)
    p.grade(lambda u, v: ((2 * u - 1) * .80, BAIXO + .02, Z0 + .1 + (Z1 - Z0 - .15) * v), 1, 1, PRE)
    p.objeto()
    for nome, s in (('farol_e', -1), ('farol_d', 1)):
        f = Peca(nome)
        f.torno([(.096, .006), (.080, .018), (.045, .026), (0, .028)], LAM, 16, rot(x=-90))
        posicionar(f.objeto(), s * .67, .86, Z0 - .002)
    colisao('corpo', (0, .73, 0), (1.84, .70, 4.72))
    colisao('cabine', (0, 1.40, -.08), (1.66, .66, 1.2))
    exportar('caminhonete.glb')


if __name__ == '__main__':
    for q in sys.argv[1:] or ['carro_fora', 'caminhonete']:
        globals()[q]()
