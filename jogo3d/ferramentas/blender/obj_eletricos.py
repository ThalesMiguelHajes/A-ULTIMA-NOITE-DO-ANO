"""Objetos elétricos do balcão: computador, telefone e luminária. Origem no centro da base."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_comum import Peca, circulo, exportar, material, mover, nova_cena, rot  # noqa: E402

BEGE, PRE, LAT, MET = 'mat_plastico_bege', 'mat_preto', 'mat_latao', 'mat_metal_escuro'


def ret(l, a, z, y=0.0, x=0.0, c=None):
    """Seção retangular de cantos cortados, de frente para +Z."""
    c = min(l, a) * .06 if c is None else c
    l, a = l / 2, a / 2
    return [(x + px, y + py, z) for px, py in ((-l + c, -a), (l - c, -a), (l, -a + c), (l, a - c),
                                               (l - c, a), (-l + c, a), (-l, a - c), (-l, -a + c))]


def curva(pontos, n):
    """Catmull-Rom simples passando pelos pontos."""
    r = []
    p = [pontos[0]] + list(pontos) + [pontos[-1]]
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            r.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                 + (3 * b - a - 3 * c + d) * t ** 3)
                           for a, b, c, d in zip(p[i - 1], p[i], p[i + 1], p[i + 2])))
    return r + [tuple(pontos[-1])]


def computador():
    nova_cena()
    p = Peca('computador')
    zg = -0.085                       # centro do gabinete
    fz = zg + 0.18                    # face da frente do gabinete
    # gabinete deitado, com pés
    p.caixa((0, 0.062, zg - .008), (0.40, 0.104, 0.344), BEGE, .004)
    p.caixa((0, 0.062, fz - .008), (0.404, 0.108, 0.018), BEGE, .005)
    for x in (-.17, .17):
        for z in (-.13, .13):
            p.caixa((x, .006, zg + z), (.03, .012, .03), PRE)
    # leitor de CD, disquete, botões e respiro
    p.caixa((.115, .088, fz + .001), (.148, .040, .004), BEGE, .0015)
    p.caixa((.115, .080, fz + .0033), (.120, .0016, .001), PRE)
    p.caixa((.170, .075, fz + .004), (.014, .005, .004), BEGE)
    p.caixa((.120, .045, fz + .001), (.102, .026, .004), BEGE, .0015)
    p.caixa((.120, .049, fz + .0033), (.090, .003, .001), PRE)
    p.caixa((.155, .040, fz + .004), (.014, .006, .004), BEGE)
    p.torno([(0, 0), (.012, 0), (.012, .004), (.009, .006), (0, .006)], BEGE, 12, mover(-.168, .082, fz) @ rot(90))
    p.caixa((-.168, .050, fz + .002), (.012, .006, .004), BEGE)
    for i in range(7):
        p.caixa((-.07, .034 + i * .009, fz + .0012), (.105, .0035, .001), PRE)
    # monitor: base giratória, moldura, tubo atrás
    y0 = 0.116
    p.torno([(0, 0), (.105, 0), (.105, .008), (.070, .022), (.070, .034), (0, .034)], BEGE, 20, mover(0, y0, zg))
    cy = y0 + .034 + .152
    zf = zg + .175                    # frente da moldura
    m = rot(-3)                       # monitor levemente inclinado para trás
    base = mover(0, cy, 0) @ m
    L, A, TL, TA = .365, .305, .272, .204     # moldura e tela 4:3
    ty = .018                         # a tela fica um pouco acima do centro
    # moldura: borda de fora, borda da tela e rebaixo até o vidro
    aneis = [ret(L, A, zf - .045), ret(L, A, zf - .006), ret(L - .012, A - .012, zf),
             ret(TL + .022, TA + .022, zf, ty, c=.008), ret(TL - .002, TA - .002, zf - .014, ty, c=.002)]
    p.loft(aneis, BEGE, base, tampas=False)
    # corpo do monitor afunilando para trás
    p.loft([ret(L - .008, A - .008, zf - .045), ret(L - .02, A - .02, zf - .13), ret(.25, .215, zf - .27),
            ret(.20, .17, zf - .345)], BEGE, base)
    p.loft([ret(L, A, zf - .045), ret(L - .009, A - .009, zf - .0451)], BEGE, base, tampas=False)
    for i in range(8):                # respiros no alto do tubo
        p.caixa((-.077 + i * .022, .1475, zf - .088), (.010, .002, .055), PRE, matriz=base @ rot(0))
    for i in range(4):                # botões sob a tela
        p.caixa((.045 + i * .022, -.127, zf + .001), (.014, .007, .006), BEGE, .001, base)
    p.caixa((.145, -.127, zf + .001), (.020, .011, .008), BEGE, .002, base)
    p.caixa((-.125, -.127, zf + .0006), (.05, .010, .0015), PRE, matriz=base)
    # teclado
    kz, kl = .195, .43
    kx = -.045
    def lado(x):
        return [(x, .003, kz - .075), (x, .003, kz + .075), (x, .013, kz + .078), (x, .031, kz - .072), (x, .026, kz - .078)]
    p.loft([lado(kx - kl / 2), lado(kx + kl / 2)], BEGE)
    inc = math.atan2(.018, .150)
    mt = mover(kx, .0222, kz + .003) @ rot(math.degrees(inc))
    p.caixa((-.057, .0002, .012), (.286, .001, .094), PRE, matriz=mt)
    p.caixa((.155, .0002, .012), (.076, .001, .094), PRE, matriz=mt)
    def tecla(x, z, l, a=.0155):
        b, t = l / 2, l / 2 - .002
        c, u = a / 2, a / 2 - .002
        v = [(x - b, 0, z + c), (x + b, 0, z + c), (x + b, 0, z - c), (x - b, 0, z - c),
             (x - t, .008, z + u), (x + t, .008, z + u), (x + t, .008, z - u - .001), (x - t, .008, z - u - .001)]
        p._juntar(v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], BEGE, mt, recalcular=False)
    fileiras = [[1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.8] + [1] * 11 + [2.2], [2.3] + [1] * 10 + [2.7],
                [1.5, 1.2, 1.3, 6.2, 1.3, 1.2, 2.3]]
    passo = .280 / 15
    for f, larg in enumerate(fileiras):
        x = -.057 - .140
        for l in larg:
            tecla(x + l * passo / 2, -.0245 + f * .0182, l * passo - .0028)
            x += l * passo
    for f in range(5):
        for c in range(4):
            tecla(.155 - .0275 + c * .0183, -.0245 + f * .0182, .0157)
    for c in range(12):
        tecla(-.057 - .131 + c * .0218 + (c // 4) * .004, -.052, .017, .011)
    # mouse e fios
    mx, mz = .232, .215
    p.esfera((mx, .004, mz), (.031, .031, .053), BEGE, 12, 5, y0=0)
    p.caixa((mx, .0305, mz - .024), (.0014, .006, .018), PRE, matriz=mover(0, 0, 0))
    fz2 = zg + .10
    p.tubo(curva([(mx, .012, mz - .050), (mx + .008, .003, mz - .085), (mx + .006, .003, mz - .16), (.225, .003, fz2 - .08),
                  (.215, .02, zg - .14), (.19, .035, zg - .185)], 4), .0022, BEGE, 5)
    p.tubo(curva([(kx, .018, kz - .076), (kx + .01, .004, kz - .092), (kx + .05, .003, kz - .098), (.17, .003, fz + .012),
                  (.212, .003, fz - .01), (.212, .003, zg), (.205, .02, zg - .15), (.17, .035, zg - .185)], 3), .0022, BEGE, 5)
    p.objeto()
    # tela plana, UV inteiro: o jogo desenha aqui
    t = Peca('tela')
    t.quadro((0, 0, 0), TL, TA, 'mat_tela', m)
    o = base @ mover(0, ty, zf - .0135)
    ob = t.objeto()
    c = o.translation
    ob.location = (c.x, -c.z, c.y)
    exportar('computador.glb')


def telefone():
    nova_cena()
    p = Peca('telefone')
    # corpo: perfil em rampa, mais estreito em cima
    def sec(y, l, zt, zf, c=.012):
        l /= 2
        return [(-l + c, y, zf), (l - c, y, zf), (l, y, zf - c), (l, y, zt + c), (l - c, y, zt), (-l + c, y, zt),
                (-l, y, zt + c), (-l, y, zf - c)]
    p.loft([sec(.004, .200, -.105, .115), sec(.018, .206, -.108, .118), sec(.036, .196, -.105, .108),
            sec(.088, .150, -.088, .006, .016), sec(.098, .140, -.080, -.004, .016)], BEGE)
    for x in (-.075, .075):
        for z in (-.08, .09):
            p.torno([(0, 0), (.010, 0), (.010, .006), (0, .006)], PRE, 8, mover(x, 0, z))
    # berço do monofone
    for s in (-1, 1):
        p.loft([[(s * .040, .094, -.083), (s * .070, .094, -.083), (s * .070, .094, -.012), (s * .040, .094, -.012)],
                [(s * .046, .112, -.082), (s * .070, .118, -.082), (s * .070, .118, -.066), (s * .046, .112, -.066)]], BEGE)
        p.loft([[(s * .040, .094, -.030), (s * .070, .094, -.030), (s * .070, .094, -.008), (s * .040, .094, -.008)],
                [(s * .046, .112, -.029), (s * .070, .118, -.029), (s * .070, .118, -.014), (s * .046, .112, -.014)]], BEGE)
        p.torno([(0, 0), (.006, 0), (.005, .008), (0, .009)], PRE, 8, mover(s * .054, .098, -.048))
    # disco: placa com números e roda furada, sobre a rampa
    ang = math.degrees(math.atan2(.088 - .036, .108 - .006))
    d = mover(0, .0625, .0565) @ rot(-90 + ang)
    p.torno([(0, -.004), (.060, -.004), (.060, .004), (.055, .006), (0, .006)], 'mat_papel', 32, d @ rot(90))
    furos = [circulo(.0092, 10, .040 * math.cos(a), .040 * math.sin(a))
             for a in (math.radians(62 + 30 * i) for i in range(10))]
    p.forma([circulo(.0545, 32)] + furos, .003, MET, d @ mover(0, 0, .0085), chanfro=0)
    for i in range(10):
        a = math.radians(62 + 30 * i)
        p.texto(str((i + 1) % 10), .0105, PRE, d @ mover(.040 * math.cos(a), .040 * math.sin(a), .0066), res=2)
    p.torno([(0, 0), (.020, 0), (.020, .003), (.017, .0045), (0, .0045)], 'mat_papel', 20, d @ mover(0, 0, .0105) @ rot(90))
    # batente de metal
    p.caixa((.050, 0, .013), (.018, .004, .003), 'mat_latao', matriz=d @ rot(z=-28))
    # fio enrolado: sai da lateral, passa pela mesa e sobe até o monofone
    cam = curva([(-.100, .016, .02), (-.120, .012, .03), (-.150, .010, .015), (-.158, .010, -.025), (-.140, .030, -.055),
                 (-.122, .070, -.052), (-.112, .098, -.048)], 34)
    n = len(cam)
    voltas = 30
    pts = []
    from mathutils import Vector
    for i, c in enumerate(cam):
        v = Vector(c)
        t = (Vector(cam[min(i + 1, n - 1)]) - Vector(cam[max(i - 1, 0)])).normalized()
        u = t.cross(Vector((0, 1, 0.01))).normalized()
        w = t.cross(u)
        r = .0062 * min(1, i / 8, (n - 1 - i) / 8)
        f = 2 * math.pi * voltas * i / (n - 1)
        pts.append(v + (u * math.cos(f) + w * math.sin(f)) * r)
    p.tubo(pts, .0019, BEGE, 3, tampas=False)
    p.objeto()
    # monofone: punho arqueado com bocal e fone virados para baixo; origem no apoio do berço
    h = Peca('monofone')
    arco = curva([(-.088, .132, -.048), (-.055, .146, -.048), (0, .151, -.048), (.055, .146, -.048), (.088, .132, -.048)], 3)
    h.tubo(arco, [.013, .0125, .012, .0115, .011, .011, .011, .011, .011, .0115, .012, .0125, .013], BEGE, 8)
    for s in (-1, 1):
        h.torno([(0, 0), (.024, 0), (.029, .004), (.029, .016), (.022, .030), (.012, .036), (0, .036)], BEGE, 16,
                mover(s * .092, .102, -.048) @ rot(z=s * 8))
        h.torno([(0, 0), (.017, 0), (.017, .003), (0, .003)], PRE, 12, mover(s * .092, .1005, -.048) @ rot(z=s * 8))
    ob = h.objeto(origem=(0, .110, -.048))
    exportar('telefone.glb')


def luminaria():
    nova_cena()
    verde = material('mat_cor_cupula', '#1f4a38', .35, .1)
    p = Peca('luminaria')
    p.torno([(0, 0), (.082, 0), (.082, .010), (.074, .018), (.030, .024), (.016, .034), (.011, .050), (0, .050)], LAT, 28,
            mover(0, 0, -.03))
    haste = curva([(0, .045, -.03), (0, .16, -.034), (0, .29, -.040), (0, .365, -.022), (0, .388, .012), (0, .372, .034)], 4)
    p.tubo(haste, .0065, LAT, 8)
    p.torno([(.007, 0), (.011, .006), (.007, .012)], LAT, 10, mover(0, .15, -.034))
    # cúpula esmaltada, inclinada para a frente; por dentro é clara para refletir a lâmpada
    c = mover(0, .378, .030) @ rot(-24)
    fora = [(.094, -.098), (.092, -.078), (.078, -.042), (.050, -.014), (.022, -.002), (.016, .012), (0, .012)]
    p.torno(fora, verde, 28, c)
    dentro = [(r - .003 if r > .02 else 0, y - .003) for r, y in fora[:5]]
    dentro[0] = (.091, -.098)
    p.torno([(0, -.012)] + [(r, y) for r, y in reversed(dentro[:-1])], 'mat_ceramica', 28, c, avesso=True)
    p.torno([(.091, -.098), (.0965, -.100), (.0965, -.095), (.094, -.094)], LAT, 28, c)
    p.torno([(0, -.034), (.013, -.034), (.013, -.008), (0, -.008)], LAT, 12, c)
    # interruptor na base e fio
    p.torno([(0, 0), (.006, 0), (.006, .007), (0, .009)], PRE, 8, mover(0, .018, .022))
    p.tubo(curva([(0, .008, -.108), (.01, .003, -.135), (.05, .003, -.155), (.10, .003, -.16)], 4), .0028, PRE, 5)
    p.objeto()
    b = Peca('lampada')
    b.torno([(0, -.052), (.012, -.049), (.021, -.040), (.024, -.028), (.021, -.015), (.013, -.002), (.012, .008), (0, .008)],
            'mat_lampada', 14, rot(-24))
    ob = b.objeto()
    o = (c @ mover(0, -.040, 0)).translation
    ob.location = (o.x, -o.z, o.y)
    exportar('luminaria.glb')


if __name__ == '__main__':
    quais = sys.argv[1:] or ['computador', 'telefone', 'luminaria']
    for q in quais:
        globals()[q]()
