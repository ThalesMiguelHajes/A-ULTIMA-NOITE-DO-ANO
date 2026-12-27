"""Relógio de pêndulo da recepção. Origem: centro da face de trás (vai na parede).

Medida 0,42 x 1,25 x 0,2. Partes móveis: ponteiro_hora, ponteiro_minuto, pendulo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_comum import Peca, circulo, exportar, mover, nova_cena, rot  # noqa: E402

ESC, LAT, PRE = 'mat_madeira_escura', 'mat_latao', 'mat_preto'
EIXO_Y = 0.20           # altura do centro do mostrador
R = 0.132               # raio do mostrador
Z_MOSTRADOR = 0.157
PIVO = (0, 0.15, 0.075)  # ponto de fixação do pêndulo


def caixa():
    p = Peca('relogio')
    # corpo oco: fundo, laterais, topo e base
    p.caixa((0, -0.02, 0.006), (0.33, 0.88, 0.012), ESC)
    for s in (-1, 1):
        p.caixa((s * 0.1625, -0.02, 0.067), (0.015, 0.88, 0.134), ESC)
    # moldura da porta: montantes, travessas e a chapa do mostrador
    for s in (-1, 1):
        p.caixa((s * 0.1475, -0.02, 0.142), (0.045, 0.88, 0.022), ESC, 0.004)
    p.caixa((0, -0.435, 0.142), (0.252, 0.05, 0.022), ESC, 0.004)
    p.caixa((0, 0.22, 0.138), (0.252, 0.40, 0.022), ESC, 0.003)
    # filete de latão em volta da janela do pêndulo
    for s in (-1, 1):
        p.caixa((s * 0.1225, -0.195, 0.1505), (0.004, 0.43, 0.005), LAT)
    for y in (-0.408, 0.018):
        p.caixa((0, y, 0.1505), (0.249, 0.004, 0.005), LAT)
    # colunas torneadas nos cantos
    perfil = [(.013, -.43), (.013, -.40), (.008, -.392), (.0115, -.37), (.009, -.20), (.009, .16),
              (.0115, .33), (.008, .352), (.013, .36), (.013, .39)]
    for s in (-1, 1):
        p.torno(perfil, ESC, 8, mover(s * 0.176, 0, 0.152))
    # cornija (topo) e base em degraus
    p.caixa((0, 0.405, 0.088), (0.375, 0.03, 0.176), ESC, 0.005)
    p.caixa((0, 0.431, 0.1), (0.42, 0.026, 0.2), ESC, 0.007)
    p.caixa((0, -0.452, 0.088), (0.375, 0.03, 0.176), ESC, 0.005)
    p.caixa((0, -0.478, 0.1), (0.42, 0.026, 0.2), ESC, 0.007)
    # frontão curvo
    pts = [(-0.185, 0.442), (0.185, 0.442), (0.185, 0.458)]
    for i in range(0, 13):
        x = 0.165 - 0.33 * i / 12
        pts.append((x, 0.468 + 0.105 * (0.5 + 0.5 * math.cos(math.pi * x / 0.165)) ** 0.8))
    pts.append((-0.185, 0.458))
    p.forma([pts], 0.028, ESC, mover(0, 0, 0.13), chanfro=0.004)
    p.forma([[(x * .96, y) for x, y in pts]], 0.13, ESC, mover(0, 0, 0))
    # araucária entalhada, símbolo da pousada
    m = mover(0, 0.452, 0.158)
    p.caixa((0, 0.03, 0.001), (0.006, 0.056, 0.004), LAT, matriz=m)
    for y, l, h in ((0.052, 0.046, 0.022), (0.064, 0.034, 0.018), (0.075, 0.02, 0.013)):
        copa = [(-l, y + h * .55), (-l * .6, y + .002), (0, y - .004), (l * .6, y + .002), (l, y + h * .55),
                (l * .55, y + .010), (0, y + .006), (-l * .55, y + .010)]
        p.forma([copa], 0.004, LAT, m)
    # pináculos
    pin = [(.016, 0), (.016, .008), (.007, .016), (.0165, .032), (.013, .045), (.004, .054), (0, .066)]
    p.torno([(0, 0)] + [(r * .75, y * .8) for r, y in pin], ESC, 10, mover(0, 0.572, 0.1))
    for s in (-1, 1):
        p.torno([(0, 0)] + pin, ESC, 10, mover(s * 0.182, 0.443, 0.165))
    # remate de baixo
    def sec(y, l, z):
        return [(-l, y, 0), (l, y, 0), (l, y, z), (-l, y, z)]
    p.loft([sec(-.49, .175, .165), sec(-.515, .165, .155), sec(-.555, .095, .11), sec(-.585, .045, .07)], ESC)
    p.torno([(0, 0), (.012, .006), (.018, .02), (.012, .034), (.02, .042), (0, .042)], ESC, 10,
            mover(0, -0.625, 0.04))
    # mostrador
    p.torno([(0, 0), (R + .004, 0), (R + .004, .008), (0, .008)], 'mat_ceramica', 40,
            mover(0, EIXO_Y, Z_MOSTRADOR - .008) @ rot(90))
    # aro de latão
    p.torno([(R - .004, 0), (R + .014, 0), (R + .014, .008), (R + .006, .0165), (R - .001, .014), (R - .004, .009)],
            LAT, 40, mover(0, EIXO_Y, 0.149) @ rot(90), fechar=True)
    marcas(p)
    # puxador da porta
    p.torno([(0, 0), (.004, 0), (.004, .006), (.008, .010), (.006, .016), (0, .018)], LAT, 8,
            mover(0.1475, -0.18, 0.153) @ rot(90))
    # suporte do pêndulo, dentro da caixa
    p.caixa((0, PIVO[1] + .012, 0.045), (0.05, 0.03, 0.07), 'mat_metal_escuro')
    return p.objeto()


def marcas(p):
    """Minutos, horas e algarismos romanos, tudo em retângulos finos."""
    z = Z_MOSTRADOR + .001
    for i in range(60):
        hora = i % 5 == 0
        a, b = (0.111, 0.127) if hora else (0.121, 0.127)
        larg = 0.0048 if hora else 0.0013
        p.quadro((0, (a + b) / 2, z), larg, b - a, PRE, mover(0, EIXO_Y) @ rot(z=-6 * i))
    romanos = 'XII I II III IIII V VI VII VIII IX X XI'.split()
    larguras = {'I': .0066, 'V': .0135, 'X': .0140}
    alt = 0.027
    for h, nome in enumerate(romanos):
        m = mover(0, EIXO_Y) @ rot(z=-30 * h) @ mover(0, 0.0915, z)
        x = -sum(larguras[c] for c in nome) / 2
        for c in nome:
            w = larguras[c]
            cx = x + w / 2
            if c == 'I':
                tracos = [(0, 0, .0036, 0)]
            elif c == 'V':
                tracos = [(-.0026, 0, .0038, 11), (.0028, 0, .0018, -11)]
            else:
                tracos = [(0, 0, .0038, 20), (0, 0, .0018, -20)]
            for dx, dy, esp, ang in tracos:
                letra = m @ mover(cx + dx, dy)
                p.quadro((0, 0, 0), esp, alt, PRE, letra @ rot(z=ang))
                for s in (-1, 1):   # serifas
                    sx = -s * alt / 2 * math.tan(math.radians(ang))
                    p.quadro((sx, s * alt / 2, 0), esp + .0022, .0014, PRE, letra)
            x += w


def ponteiros():
    z = Z_MOSTRADOR + .003
    h = Peca('ponteiro_hora')
    h.forma([[(-.0040, -.018), (.0040, -.018), (.0032, .040), (.0115, .050), (.0030, .064), (0, .078),
              (-.0030, .064), (-.0115, .050), (-.0032, .040)]], .0016, PRE)
    h.forma([circulo(.0085, 14)], .0018, PRE)
    h.objeto_em = (0, EIXO_Y, z)
    m = Peca('ponteiro_minuto')
    m.forma([[(-.0032, -.026), (.0032, -.026), (.0025, .078), (.0070, .087), (.0014, .100), (0, .118),
              (-.0014, .100), (-.0070, .087), (-.0025, .078)]], .0016, PRE)
    m.torno([(0, 0), (.0065, 0), (.0065, .0025), (.003, .0045), (0, .0045)], LAT, 12, rot(90))
    m.objeto_em = (0, EIXO_Y, z + .003)
    for q in (h, m):
        ob = q.objeto()
        x, y, zz = q.objeto_em
        ob.location = (x, -zz, y)


def pendulo():
    p = Peca('pendulo')
    comp = 0.425    # do pivô ao centro do disco
    p.caixa((0, -comp / 2, 0), (.007, comp, .003), LAT)
    p.caixa((0, -.012, 0), (.018, .024, .006), LAT, .001)
    # disco com borda, achatado
    p.torno([(0, -.007), (.035, -.007), (.047, -.003), (.050, 0), (.047, .003), (.040, .006), (.037, .0045), (0, .008)],
            LAT, 28, mover(0, -comp, 0) @ rot(90))
    p.torno([(0, -.004), (.005, -.004), (.005, .004), (0, .004)], LAT, 8, mover(0, -comp - .060, 0))
    p.caixa((0, -comp - .055, 0), (.003, .02, .003), LAT)
    ob = p.objeto()
    ob.location = (PIVO[0], -PIVO[2], PIVO[1])


def vidro():
    p = Peca('vidro')
    p.quadro((0, -0.195, 0.146), .25, .43, 'mat_vidro')
    p.objeto()


if __name__ == '__main__':
    nova_cena()
    caixa()
    ponteiros()
    pendulo()
    vidro()
    exportar('relogio.glb')
