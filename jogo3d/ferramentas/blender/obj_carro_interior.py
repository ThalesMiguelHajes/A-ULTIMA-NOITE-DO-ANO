"""Interior do carro dos agentes, visto do último banco. Frente do carro para -Z, origem no chão.

Olho do jogador: (0, 1.25, 1.55). Marcadores lugar_1 a lugar_6 no assento, já virados para a frente do carro.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obj_carro_medidas as M  # noqa: E402
from obj_comum import Peca, exportar, material, mover, nova_cena, posicionar, rot, vazio  # noqa: E402
from mathutils import Vector  # noqa: E402

PRE, MET, VID = 'mat_preto', 'mat_metal_escuro', 'mat_vidro'
CHAO = .30
LUGARES = {1: (-.38, .40, -.42), 2: (.38, .40, -.42), 3: (-.50, .41, .52), 4: (.15, .41, .54), 5: (.555, .41, .52),
           6: (0, .50, 1.55)}
ESP = .045


def casca(p, forro, plast):
    # laterais com janelas: um desenho só, dobrado para a inclinação da cabine
    for s in (1, -1):
        dobra = lambda q: (s * (M.vidro_x(q.y) - .008 - q.z), q.y, q.x)
        p.forma([M.moldura_lateral()] + [M.cantos(j) for j in M.JANELAS], ESP, forro, funcao=dobra, inverter=s < 0)
        baixo = lambda q: (s * (.875 - q.z), q.y, q.x)
        p.forma([[(-1.24, CHAO), (2.20, CHAO), (2.24, 1.065), (-1.20, 1.065)]], .03, plast, funcao=baixo, inverter=s < 0)
        x = s * .845
        # forros de porta, apoio de braço, maçaneta, alto-falante
        for z0, z1 in ((-1.12, -.06), (.04, 1.03), (1.12, 2.10)):
            c, l = (z0 + z1) / 2, z1 - z0
            p.caixa((x - s * .006, .68, c), (.028, .70, l), plast, .012)
            p.caixa((x - s * .022, .885, c), (.026, .19, l - .10), forro, .012)
            p.caixa((x - s * .004, 1.064, c), (.055, .022, l), plast, .008)
            if z0 < 1:
                p.caixa((x - s * .050, .735, c + .06), (.075, .045, l * .56), plast, .015)
                p.caixa((x - s * .040, .89, c - l * .30), (.012, .026, .10), MET, .004)
                p.torno([(0, 0), (.075, 0), (.070, .010), (0, .006)], PRE, 10, mover(x - s * .018, .48, c - l * .28) @ rot(z=90 * s))
            else:
                p.caixa((x - s * .05, .60, c - .12), (.11, .05, .52), plast, .018)      # apoio do último banco
                p.torno([(0, 0), (.036, 0), (.036, .004), (0, .004)], PRE, 12, mover(x - s * .062, .624, c - .28))
                p.caixa((x - s * .07, .42, 1.40), (.16, .30, .62), plast, .05)           # caixa de roda
        # cinto de segurança nas colunas
        for z in (-.03, 1.055):
            fita = [(1.52, .055), (1.09, .055), (1.06, .062), (.60, .050)]     # (y, distância da lataria)
            v = [(s * ((M.vidro_x(y) if y > M.CINTURA else .885) - d), y, z + dz) for y, d in fita for dz in (-.022, .022)]
            fs = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(3)]
            p._juntar(v, fs if s < 0 else [tuple(reversed(q)) for q in fs], PRE, recalcular=False)
            p.caixa((s * .712, 1.52, z), (.030, .060, .055), plast, .010)
        # alças do teto
        for z in (-.22, .52, 1.52):
            pts = [(s * .672, 1.625, z - .09), (s * .640, 1.598, z - .07), (s * .634, 1.590, z), (s * .640, 1.598, z + .07),
                   (s * .672, 1.625, z + .09)]
            p.tubo(pts, .0095, plast, 6)
    # teto forrado, com costuras
    p.grade(lambda u, v: M.teto(u, v, .035), 8, 5, forro)
    for v in (.36, .70):
        p.grade(lambda u, w, v=v: tuple(a - b for a, b in zip(M.teto(u, v + w * .0022, .035), (0, .0015, 0))), 8, 1, 'mat_tecido')
    # travessa do para-brisa e do vidro de trás
    p.grade(lambda u, v: M.para_brisa(u, .955 + .06 * v, .02), 10, 1, forro, inverter=True)
    p.grade(lambda u, v: M.vidro_tras(u, .93 + .08 * v, .03), 8, 1, forro)
    # tampa traseira por dentro, chão e parede corta-fogo
    p.grade(lambda u, v: ((2 * u - 1) * .86, CHAO + v * (1.09 - CHAO), 2.17), 1, 1, plast, inverter=True)
    p.caixa((0, 1.08, 2.19), (1.70, .035, .08), plast, .01)
    p.grade(lambda u, v: ((2 * u - 1) * .87, CHAO, 2.2 - v * 3.45), 1, 1, 'mat_tecido')
    p.grade(lambda u, v: ((2 * u - 1) * .87, CHAO + v * .4, -1.21), 1, 1, plast)
    p.caixa((0, .34, .25), (.26, .09, 1.9), 'mat_tecido', .03)


def painel(p, plast, forro):
    perfil = [(-1.24, 1.045), (-1.08, 1.045), (-.90, 1.035), (-.835, 1.015), (-.815, .975), (-.820, .86), (-.86, .76), (-.90, .60),
              (-1.24, .60)]
    n = 9
    secs = []
    for i in range(n):
        x = -.85 + 1.70 * i / (n - 1)
        curvo = .035 * (x / .85) ** 2
        secs.append([(x, y, z - (curvo if z > -1 else 0)) for z, y in perfil])
    p.loft(secs, plast)
    # tampo entre o painel e a base do para-brisa
    p.grade(lambda u, v: tuple(a + (b - a) * v for a, b in zip(((2 * u - 1) * .85, 1.044, -1.20), M.para_brisa(u, .01))), 8, 1, plast)
    # friso claro no meio do painel, do lado do passageiro
    p.grade(lambda u, v: (.15 + .66 * u, .868 + .042 * v, -.8135 - .035 * ((.15 + .66 * u) / .85) ** 2), 6, 1, forro)
    p.caixa((.47, .775, -.850), (.44, .13, .03), plast, .012)      # porta-luvas
    p.caixa((.47, .820, -.832), (.07, .012, .008), MET)
    # nicho dos instrumentos
    p.caixa((-.38, 1.045, -.90), (.40, .05, .22), plast, .022)
    p.caixa((-.38, .965, -.842), (.36, .115, .03), PRE, .012)
    # coluna central: rádio, difusores, botões e câmbio
    p.caixa((-.055, .865, -.835), (.25, .30, .07), plast, .015)
    p.caixa((-.055, .925, -.803), (.205, .078, .012), PRE, .005)
    for s in (-1, 1):
        p.caixa((-.055 + s * .058, .990, -.800), (.095, .032, .012), PRE, .004)
        for k in range(2):
            p.caixa((-.055 + s * .058, .984 + k * .012, -.792), (.088, .0025, .004), MET)
        p.torno([(0, 0), (.013, 0), (.012, .012), (0, .012)], MET, 12, mover(-.055 + s * .086, .912, -.798) @ rot(90))
    for k in range(5):
        p.caixa((-.055 - .044 + k * .022, .896, -.796), (.016, .010, .006), MET, .002)
    for k in range(3):
        p.torno([(0, 0), (.021, 0), (.018, .016), (0, .016)], MET, 12, mover(-.055 - .07 + k * .07, .822, -.800) @ rot(90))
    for s in (-1, 1):                 # difusores das pontas
        p.caixa((s * .745, .965, -.842), (.11, .06, .02), PRE, .006)
    p.caixa((-.03, .46, -.52), (.22, .30, .62), plast, .03)
    p.tubo([(-.03, .60, -.62), (-.03, .70, -.64), (-.03, .745, -.635)], [.010, .010, .012], MET, 8)
    p.esfera((-.03, .765, -.632), (.024, .030, .024), PRE, 10, 6)
    # coluna de direção
    p.caixa((-.38, .885, -.84), (.10, .09, .16), plast, .02, rot(0))
    for s in (-1, 1):
        p.tubo([(-.38 + s * .04, .905, -.79), (-.38 + s * .15, .925, -.775)], [.007, .010], PRE, 6)


def banco(p, x, y, z, larg, topo, tecido, plast, apoio=.11, largura_apoio=.25):
    """Assento em y, encosto atrás (+Z) até a altura topo, com gomos e apoio de cabeça."""
    p.caixa((x, y - .07, z - .03), (larg, .15, .50), tecido, .045)
    p.caixa((x, y - .005, z - .05), (larg * .56, .035, .42), tecido, .016)
    alt = topo - y + .03
    m = mover(x, y - .03, z + .235) @ rot(x=13)
    p.caixa((0, alt / 2, .02), (larg, alt, .12), tecido, .045, m, seg=2)
    for s in (-1, 1):
        p.caixa((s * (larg / 2 - .045), alt * .47, -.022), (.085, alt * .82, .10), tecido, .035, m)
    p.caixa((0, alt / 2, .0805), (larg * .84, alt * .80, .012), plast, .005, m)              # costas do banco
    p.caixa((0, alt * .28, .088), (larg * .62, alt * .34, .010), tecido, .004, m)           # bolsa atrás
    if apoio:
        for s in (-1, 1):
            p.tubo([m @ Vector((s * .05, alt - .03, .02)),
                    m @ Vector((s * .05, alt + .06, .02))], .006, MET, 5, tampas=False)
        p.caixa((0, alt + .03 + apoio / 2, .018), (largura_apoio, apoio, .085), tecido, .035, m, seg=2)


def bancos(p, tecido, plast):
    for i in (1, 2):
        x, y, z = LUGARES[i]
        banco(p, x, y, z, .47, .93, tecido, plast, .135)
    for i, larg in ((3, .60), (4, .40), (5, .40)):
        x, y, z = LUGARES[i]
        z = .52
        x = {3: -.51, 4: .125, 5: .565}[i]
        banco(p, x, y, z, larg - .012, .90, tecido, plast, .10 if i != 4 else .075, .25 if i != 4 else .2)
    # último banco, onde está o jogador: encosto fica atrás da câmera
    x, y, z = LUGARES[6]
    p.caixa((0, y - .075, z - .04), (1.30, .16, .46), tecido, .045)
    for s in (-1, 1):
        p.caixa((s * .33, y - .003, z - .05), (.50, .03, .38), tecido, .014)
        m = mover(s * .325, y - .02, z + .22) @ rot(x=14)
        p.caixa((0, .30, .05), (.64, .62, .12), tecido, .045, m)
        p.caixa((0, .28, -.012), (.42, .46, .03), tecido, .014, m)
        p.caixa((0, .70, .05), (.25, .13, .085), tecido, .035, m)
    p.caixa((0, .39, z - .06), (1.24, .16, .40), plast, .01)


def soltos(plast):
    p = Peca('para_brisa')
    p.grade(lambda u, v: M.para_brisa(u, v), 8, 3, VID, uv_inteiro=True, inverter=True)
    p.objeto()
    p = Peca('vidros')
    for s in (1, -1):
        for j in M.JANELAS:
            v = [(s * (M.vidro_x(y) - .014), y, z) for z, y in M.cantos(j, .03)]
            p._juntar(v, [tuple(range(len(v)))], VID, recalcular=False)
    p.grade(M.vidro_tras, 6, 1, VID)
    p.objeto()
    # volante: o nó já vem inclinado; girar em rotation.z local
    p = Peca('volante')
    p.tubo([(.183 * math.sin(a), .183 * math.cos(a), 0) for a in (2 * math.pi * k / 20 for k in range(20))], .0145, PRE, 6, fechado=True)
    p.caixa((0, -.012, -.020), (.13, .11, .04), plast, .018)
    for x, y, l, g in ((-.115, -.004, .12, 0), (.115, -.004, .12, 0), (0, -.115, .13, 90)):
        p.caixa((0, 0, 0), (l, .036, .014), PRE, .005, mover(x, y, -.010) @ rot(z=g))
    posicionar(p.objeto(), -.38, .915, -.735, graus_x=-24)
    # luzes do rádio e dos instrumentos: UV inteiro, o jogo pode desenhar nelas
    p = Peca('radio_luz')
    p.quadro((0, 0, 0), .130, .034, 'mat_tela')
    posicionar(p.objeto(), -.055, .940, -.7962)
    p = Peca('painel_luz')
    p.quadro((0, 0, 0), .30, .085, 'mat_tela')
    posicionar(p.objeto(), -.38, .968, -.8262)
    p = Peca('luz_teto')
    p.caixa((0, -.010, 0), (.16, .018, .09), 'mat_lampada', .007)
    posicionar(p.objeto(), 0, 1.692, .15)
    # retrovisor e pinheirinho pendurado
    p = Peca('retrovisor')
    esp = material('mat_cor_espelho', '#8d9aa2', .08, .9)
    p.caixa((0, 0, -.012), (.245, .070, .028), PRE, .012)
    p.quadro((0, 0, .0024), .225, .054, esp)
    p.tubo([(0, .01, -.02), (0, .06, -.045), (0, .10, -.05)], .009, PRE, 6)
    posicionar(p.objeto(), 0, 1.575, -.60, graus_x=8)
    p = Peca('pendurico')
    p.tubo([(0, 0, 0), (0, -.050, 0)], .0014, PRE, 3)
    verde = material('mat_cor_pinheirinho', '#3f8a4d', .8)
    for y, l in ((-.066, .024), (-.088, .036), (-.112, .046)):      # araucária de papelão
        p.forma([[(-l, y + .016), (-l * .5, y), (0, y - .006), (l * .5, y), (l, y + .016), (0, y + .012)]], .003, verde, fundo=True)
    p.caixa((0, -.098, .0015), (.008, .098, .003), verde)
    posicionar(p.objeto(), 0, 1.540, -.600)
    # limpadores: nó inclinado como o vidro; rotation.z de 0 (deitado) a +95 (em pé), visto de dentro
    ang = math.degrees(math.atan2(M.PB_TOPO_Z - M.CAPO_Z, M.TETO - M.CINTURA))
    for nome, x, comp in (('limpador_e', -.62, .56), ('limpador_d', .02, .54)):
        p = Peca(nome)
        p.torno([(0, -.010), (.016, -.010), (.016, .010), (0, .012)], PRE, 10, rot(90))
        p.caixa((comp * .30, 0, -.006), (comp * .62, .013, .007), PRE, .002)
        p.caixa((comp * .62, .001, .002), (comp * .80, .007, .012), PRE)
        t = x / .9
        posicionar(p.objeto(), x, M.CINTURA + .035 * (1 - t * t) + .012, M.CAPO_Z - .10 * (1 - t * t) - .008, graus_x=ang)


def fora_da_janela(p, pint):
    """O pouco da lataria que se vê de dentro: capô e retrovisores."""
    p.grade(lambda u, v: ((2 * u - 1) * M.largura(-1.25 - v * .85, 1.0), M.y_cintura(-1.25 - v * .85) - .02 + .045 * (1 - (2 * u - 1) ** 2),
                          -1.25 - v * .85), 6, 3, pint)
    for s in (-1, 1):
        p.caixa((s * 1.00, 1.13, -.93), (.17, .12, .09), pint, .035)
        p.caixa((s * .91, 1.10, -.93), (.08, .035, .05), PRE)
        p.quadro((s * 1.00, 1.13, -.8845), .135, .088, 'mat_cor_espelho')


def main():
    nova_cena()
    forro = material('mat_cor_forro', '#9c968a', .95)
    plast = material('mat_cor_plastico_carro', '#37353a', .75)
    tecido = material('mat_cor_bancos', '#5a5148', .95)
    pint = material('mat_cor_carro', '#28424a', .35, .3)
    material('mat_cor_espelho', '#8d9aa2', .08, .9)
    p = Peca('carro_interior')
    casca(p, forro, plast)
    painel(p, plast, forro)
    bancos(p, tecido, plast)
    fora_da_janela(p, pint)
    p.objeto()
    soltos(plast)
    for i, (x, y, z) in LUGARES.items():
        vazio(f'lugar_{i}', x, y, z, 180)
    exportar('carro_interior.glb')


if __name__ == '__main__':
    main()
