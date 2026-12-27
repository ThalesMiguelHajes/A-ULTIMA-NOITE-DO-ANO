"""Personagens PROVISÓRIOS: esfera na cabeça, elipse no corpo (sem braços) e um traço de identidade.

cabeca: origem no pescoço (girar em Y para olhar). corpo: origem no chão. Frente para +Z.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_comum import SAIDA_PERSONAGENS, Peca, exportar, material, mover, nova_cena, rot  # noqa: E402
from mathutils import Vector  # noqa: E402

PRE = 'mat_preto'
PESCOCO = 1.37
RC = .142                             # raio da cabeça
CY = PESCOCO + .132                   # centro da cabeça


def altura(pescoco=1.37):
    """Muda a altura do pescoço para o próximo personagem (a cabeça acompanha)."""
    global PESCOCO, CY
    PESCOCO, CY = pescoco, pescoco + .132


def na_cabeca(ang_x, ang_y, r=RC):
    """Matriz na superfície da cabeça: ang_x para o lado, ang_y para cima; +Z sai da pele."""
    return mover(0, CY, 0) @ rot(y=ang_x) @ rot(x=-ang_y) @ mover(0, 0, r)


def rosto(p):
    p.esfera((0, CY, 0), RC, material('mat_cor_pele', '#c99a78', .75), 22, 14)
    for s in (-1, 1):                 # dois olhos simples
        p.esfera((0, 0, 0), (.0125, .0185, .006), PRE, 10, 6, na_cabeca(s * 21, 4))


def corpo_base(p, mat, rx=.215, rz=.165, seg=24, aneis=12):
    """Elipse apoiada no chão, com a ponta de baixo cortada para assentar."""
    corte = -.93
    alt = 1 - corte
    esc = (PESCOCO + .02) / alt
    p.esfera((0, -corte * esc, 0), (rx, esc, rz), mat, seg, aneis, y0=corte)
    p.torno([(.062, PESCOCO - .06), (.056, PESCOCO + .03)], 'mat_cor_pele', 14)   # pescoço


def cabelo(p, mat, extra=0.012, frente=38, lado=8, nuca=-32):
    """Calota de cabelo: desce mais na nuca do que na testa."""
    seg, an = 24, 7
    v, f = [(0, RC + extra, 0)], []
    for i in range(1, an + 1):
        for k in range(seg):
            a = 2 * math.pi * k / seg          # 0 = frente
            c = math.cos(a)
            lim = lado + (frente - lado) * max(0, c) ** .7 + (nuca - lado) * max(0, -c) ** .8
            t = math.radians(90 + (lim - 90) * i / an)
            r = RC + extra * (1 if i < an else .15)
            v.append((r * math.cos(t) * math.sin(a), r * math.sin(t), r * math.cos(t) * math.cos(a)))
    for k in range(seg):
        j = (k + 1) % seg
        f.append((0, 1 + k, 1 + j))
        for i in range(an - 1):
            b, d = 1 + i * seg, 1 + (i + 1) * seg
            f.append((b + k, d + k, d + j, b + j))
    p._juntar(v, f, mat, mover(0, CY, 0), liso=True, recalcular=False)


def montar(arquivo, cabeca, corpo):
    nova_cena()
    c = Peca('cabeca')
    rosto(c)
    if cabeca:
        cabeca(c)
    c.objeto(origem=(0, PESCOCO, 0))
    b = Peca('corpo')
    material('mat_cor_pele', '#c99a78', .75)
    material('mat_cor_antena', '#b9bcc0', .3, .8)
    material('mat_cor_lente', '#5c7078', .1, .3)
    corpo(b)
    b.objeto()
    if arquivo:
        exportar(arquivo, SAIDA_PERSONAGENS)


def beatriz():
    def cabeca(p):
        olheira = material('mat_cor_olheira', '#75485a', .85)
        for s in (-1, 1):             # olheiras fundas: meia-lua sob cada olho
            m = na_cabeca(s * 21, -4.5, RC + .0012)
            ext = [(.024 * math.cos(a), -.017 * math.sin(a) + .003) for a in (math.pi * k / 8 for k in range(9))]
            ins = [(.020 * math.cos(a), -.004 * math.sin(a) + .005) for a in (math.pi * k / 8 for k in range(8, -1, -1))]
            v = [(x, y, math.sqrt(max(0, RC ** 2 - x * x - y * y)) - RC) for x, y in ext + ins]
            f = [(k + 1, k, 17 - k, 16 - k) for k in range(8)]
            p._juntar(v, f, olheira, m, liso=True, recalcular=False)
        cabelo(p, material('mat_cor_cabelo', '#2e2019', .8))

    def corpo(p):
        corpo_base(p, 'mat_tecido', rx=.19, rz=.15)
        ameixa = material('mat_cor_sueter', '#6a3553', .95)
        # suéter largo: cai solto, franze na barra canelada e tem gola alta
        p.torno([(.150, .500), (.205, .492), (.212, .520), (.212, .556), (.252, .600), (.272, .690), (.268, .840), (.246, 1.000),
                 (.208, 1.150), (.158, 1.265), (.108, 1.330), (.088, 1.345), (.092, 1.375), (.082, 1.392), (.066, 1.386), (.060, 1.340)],
                ameixa, 28, escala=(1, .80))
    montar('beatriz.glb', cabeca, corpo)


def livia():
    def cabeca(p):
        cab = material('mat_cor_cabelo', '#4a2d1b', .8)
        cabelo(p, cab)
        # coque alto atrás, atravessado pela caneta (à mostra dos dois lados, também de frente)
        p.esfera((0, CY + .138, -.070), (.056, .050, .050), cab, 14, 9)
        m = mover(0, CY + .165, -.060) @ rot(z=-64)
        azul = material('mat_cor_caneta', '#2456a8', .4)
        p.torno([(0, -.098), (.0016, -.096), (.0056, -.078)], 'mat_ceramica', 8, m)
        p.torno([(.0056, -.078), (.0062, -.070), (.0062, .096), (0, .100)], azul, 8, m)

    def corpo(p):
        corpo_base(p, 'mat_tecido', rx=.212, rz=.166)
        most = material('mat_cor_casaco', '#c8921f', .85)
        # casaco aberto na frente até a coxa, com gola e botões
        perfil = [(.236, .470), (.240, .485), (.236, .700), (.232, .900), (.218, 1.060), (.186, 1.190), (.140, 1.285), (.098, 1.335)]
        seg, abre = 20, 17
        def anel(r, y, e=0.0, ab=abre):
            r0 = []
            for k in range(seg + 1):
                a = math.radians(ab + (360 - 2 * ab) * k / seg)
                r0.append(((r - e) * math.sin(a), y, (r - e) * .80 * math.cos(a)))
            return r0
        v, f, n = [], [], seg + 1
        for r, y in perfil:
            v += anel(r, y, ab=abre + (1.335 - y) * 6)
        for r, y in reversed(perfil):
            v += anel(r, y, .012, ab=abre + (1.335 - y) * 6)
        q = 2 * len(perfil)
        for i in range(q):
            j = (i + 1) % q
            for k in range(seg):
                f.append((i * n + k, i * n + k + 1, j * n + k + 1, j * n + k))
        for k in (0, seg):
            for i in range(len(perfil) - 1):
                quad = (i * n + k, (i + 1) * n + k, (q - 2 - i) * n + k, (q - 1 - i) * n + k)
                f.append(quad)
        p._juntar(v, f, most)
        # gola virada
        gola = []
        for r, y in ((.088, 1.325), (.086, 1.372), (.098, 1.378), (.140, 1.318), (.134, 1.308)):
            gola.append(anel(r, y, ab=26))
        vg = [c for g in gola for c in g]
        p._juntar(vg, [(i * n + k, i * n + k + 1, (i + 1) % 5 * n + k + 1, (i + 1) % 5 * n + k) for i in range(5) for k in range(seg)]
                  + [tuple(i * n + k for i in range(5)) for k in (0, seg)], most)
    montar('livia.glb', cabeca, corpo)


def manto(p, perfil, mat, seg=28, fundo=.80):
    """Roupa solta em volta do corpo: perfil [(raio, y)] de baixo para cima, com avesso na barra."""
    r, y = perfil[0]
    p.torno([(r * .80, y + .03), (r - .008, y - .004)] + perfil, mat, seg, escala=(1, fundo))


def boina(p, mat):
    m = mover(0, CY + .098, -.010) @ rot(x=-9, z=7)
    p.torno([(0, 0), (.118, -.004), (.124, .016), (.158, .030), (.160, .048), (.120, .070), (.050, .080), (0, .080)], mat, 18, m)
    p.torno([(0, .078), (.008, .080), (.006, .094), (0, .096)], mat, 6, m)


def osvaldo():
    """braco: origem no ombro direito dele (X negativo), caído. Acenar: rotation.z entre -140 e -165 graus."""
    ombro = (-.145, 1.165, .02)

    def cabeca(p):
        cabelo(p, material('mat_cor_cabelo_grisalho', '#a8a49c', .9), frente=36, nuca=-26)
        boina(p, material('mat_cor_boina', '#33302e', .95))

    def corpo(p):
        corpo_base(p, 'mat_tecido', rx=.20, rz=.155)
        base = material('mat_cor_poncho', '#7a3b26', .95)
        clara = material('mat_cor_poncho_faixa', '#cdb58a', .95)
        # poncho em cone, com duas faixas tecidas e gola
        pts = [(.345, .600), (.338, .660), (.330, .720), (.318, .800), (.309, .850), (.270, 1.020), (.215, 1.165), (.150, 1.285),
               (.090, 1.352), (.082, 1.385), (.066, 1.388), (.060, 1.340)]
        for i, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 4), (4, len(pts) - 1))):
            trecho = pts[a:b + 1]
            mat = clara if i in (1, 3) else base
            manto(p, trecho, mat, 26, .74) if i == 0 else p.torno(trecho, mat, 26, escala=(1, .74))
        for k in range(26):           # franja
            a = 2 * math.pi * (k + .5) / 26
            c, z = .343 * math.sin(a), .343 * .74 * math.cos(a)
            d = (math.cos(a) * .018, -math.sin(a) * .018 * .74)
            v = [(c - d[0], .602, z - d[1]), (c + d[0], .602, z + d[1]), (c, .560, z)]
            p._juntar(v, [(0, 2, 1), (0, 1, 2)][1:], clara, recalcular=False)

    montar(None, cabeca, corpo)
    b = Peca('braco')
    x, y, z = ombro
    manga = material('mat_cor_camisa', '#4f5a4a', .95)
    b.torno([(0, -.44), (.036, -.44), (.044, -.40), (.050, -.20), (.054, -.04), (.040, .025), (0, .045)], manga, 12, mover(x, y, z))
    b.esfera((x, y - .485, z), (.040, .058, .032), 'mat_cor_pele', 12, 8)
    b.esfera((x + .034, y - .470, z + .012), (.014, .030, .014), 'mat_cor_pele', 7, 5)
    b.objeto(origem=ombro)
    exportar('osvaldo.glb', SAIDA_PERSONAGENS)


def mauro():
    def cabeca(p):
        cabelo(p, material('mat_cor_cabelo', '#3b3632', .85), frente=42, lado=14, nuca=-24)

    def corpo(p):
        corpo_base(p, 'mat_tecido', rx=.215, rz=.170)
        jeans = material('mat_cor_jeans', '#4d6a8c', .9)
        costura = material('mat_cor_costura', '#b98a4a', .9)
        # jaqueta curta, com barra, gola e pala
        manto(p, [(.226, .700), (.236, .705), (.238, .760), (.262, .800), (.268, .920), (.252, 1.060), (.206, 1.190), (.150, 1.290),
                  (.100, 1.345)], jeans, 26, .80)
        p.torno([(.092, 1.335), (.090, 1.375), (.102, 1.382), (.138, 1.330), (.128, 1.312)], jeans, 18, escala=(1, .85), fechar=True)
        p.torno([(.2395, .762), (.2405, .768)], costura, 26, escala=(1, .80))
        def frente(x, y):             # ponto na superfície da frente da jaqueta
            t = [(.705, .236), (.76, .238), (.80, .262), (.92, .268), (1.06, .252), (1.19, .206), (1.29, .150), (1.345, .100)]
            r = next((a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(t, t[1:]) if a[0] <= y <= b[0]), .1)
            return (x, y, .80 * math.sqrt(max(0, r * r - x * x)) + .003)
        ys = [.71, .76, .80, .92, 1.06, 1.19, 1.28]
        for x0 in (-.012, .008):      # abertura com costura aparente
            v = [frente(x0 + d, y) for y in ys for d in (0, .004)]
            p._juntar(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)], costura, recalcular=False)
        for s in (-1, 1):             # bolsos do peito
            v = [frente(s * .120 + dx, y) for dx, y in ((-.048, 1.10), (.048, 1.10), (.048, 1.055), (0, 1.035), (-.048, 1.055))]
            v = [(x, y, z + .006) for x, y, z in v]
            p._juntar(v, [(4, 3, 2, 1, 0)], material('mat_cor_jeans_escuro', '#38506e', .9), recalcular=False)
        # mão direita segurando o rádio na frente do corpo
        mx, my, mz = -.150, .985, .262
        p.tubo([(-.245, 1.080, .02), (-.268, .960, .10), (-.205, .950, .205), (mx - .02, my - .005, mz - .02)], [.050, .052, .046, .040], jeans, 9)
        p.esfera((mx, my, mz), (.042, .046, .038), 'mat_cor_pele', 12, 8)
        m = mover(mx + .012, my + .055, mz + .022) @ rot(x=-16, y=-10, z=8)
        p.caixa((0, 0, 0), (.082, .150, .036), PRE, .008, m)
        p.caixa((0, .034, .0185), (.060, .030, .003), 'mat_tela', matriz=m)
        for k in range(4):
            p.caixa((0, -.008 - k * .012, .0185), (.056, .005, .003), 'mat_metal_escuro', matriz=m)
        p.torno([(0, 0), (.011, 0), (.010, .016), (0, .016)], 'mat_latao', 9, m @ mover(-.022, .075, 0))
        p.tubo([m @ Vector((.028, .07, 0)), m @ Vector((.028, .20, 0)), m @ Vector((.028, .335, 0))], [.0045, .0035, .002],
               'mat_cor_antena', 5)
        p.esfera(tuple(m @ Vector((.028, .338, 0))), .005, 'mat_cor_antena', 6, 4)
    montar('mauro.glb', cabeca, corpo)


def helena():
    def cabeca(p):
        cab = material('mat_cor_cabelo', '#5b3823', .8)
        cabelo(p, cab, frente=34)
        # rabo de cavalo baixo
        p.esfera((0, CY + .030, -.150), (.036, .034, .030), cab, 10, 6)
        p.torno([(0, -.190), (.020, -.170), (.046, -.090), (.042, -.030), (.022, .010), (0, .016)], cab, 12,
                mover(0, CY + .028, -.172) @ rot(x=-10), escala=(1, .8))
        # cicatriz na sobrancelha direita dela
        p.caixa((0, 0, .0005), (.005, .034, .002), material('mat_cor_cicatriz', '#9c5f4c', .8), matriz=na_cabeca(-21, 15) @ rot(z=-24))

    def corpo(p):
        corpo_base(p, 'mat_tecido', rx=.195, rz=.155)
        verde = material('mat_cor_jaqueta_helena', '#3f5b4c', .9)
        perfil = [(.206, .640), (.214, .645), (.226, .780), (.232, .920), (.220, 1.060), (.186, 1.185), (.136, 1.290), (.086, 1.350),
                  (.082, 1.385), (.066, 1.386), (.060, 1.340)]
        manto(p, perfil, verde, 26, .80)
        # alça a tiracolo: do ombro esquerdo dela até a câmera, na frente da barriga
        couro = material('mat_cor_couro', '#5a3a22', .7)
        def raio(y):
            return next((a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(perfil, perfil[1:]) if a[1] <= y <= b[1]), .1)
        n, v = 28, []
        for k in range(n):
            a = 2 * math.pi * k / n
            for d in (-.014, .014):
                y = 1.090 + .165 * math.cos(a - math.radians(68)) + d
                r = raio(y) + .006
                v.append((r * math.sin(a), y, r * .80 * math.cos(a)))
        p._juntar(v, [(2 * k, 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1, 2 * k + 1) for k in range(n)], couro, recalcular=False)
        # câmera instantânea
        claro = material('mat_cor_camera', '#ded6c4', .5)
        m = mover(-.075, .945, .232) @ rot(y=-18, x=4)
        p.loft([[(-.070, -.058, -.03), (.070, -.058, -.03), (.070, -.058, .048), (-.070, -.058, .048)],
                [(-.070, -.005, -.03), (.070, -.005, -.03), (.070, -.005, .040), (-.070, -.005, .040)],
                [(-.066, .058, -.03), (.066, .058, -.03), (.066, .058, .012), (-.066, .058, .012)]], claro, m)
        p.caixa((0, -.045, .049), (.112, .010, .004), PRE, matriz=m)                       # saída da foto
        p.torno([(0, 0), (.034, 0), (.034, .016), (.026, .018), (.022, .010), (0, .010)], PRE, 16, m @ mover(0, .004, .032) @ rot(90))
        p.torno([(0, .0105), (.013, .0105), (0, .014)], 'mat_cor_lente', 10, m @ mover(0, .004, .032) @ rot(90))
        p.caixa((-.042, .044, .018), (.034, .020, .012), 'mat_cor_lente', .003, m)          # flash
        p.caixa((.042, .044, .018), (.022, .018, .012), PRE, .003, m)
        p.torno([(0, 0), (.009, 0), (.009, .006), (0, .006)], material('mat_cor_botao', '#b03a28', .5), 8, m @ mover(.040, .058, -.006))
    montar('helena.glb', cabeca, corpo)


def gustavo():
    altura(1.47)                      # é alto: cerca de 1,78 m com o gorro

    def cabeca(p):
        gorro = material('mat_cor_gorro', '#8e3b2f', .95)
        m = mover(0, CY, 0) @ rot(x=-10)
        p.torno([(.146, .022), (.156, .024), (.160, .040), (.157, .070), (.146, .074)], gorro, 22, m)
        p.torno([(.146, .070), (.138, .105), (.112, .142), (.066, .166), (0, .176)], gorro, 22, m)
        p.esfera((0, .186, 0), .030, material('mat_cor_pompom', '#d8cbb0', .95), 10, 7, m)

    def corpo(p):
        corpo_base(p, 'mat_tecido', rx=.215, rz=.170)
        casaco = material('mat_cor_casaco_gustavo', '#41506b', .85)
        gomos = [(.262, .590, .06), (.300, .700, .065), (.318, .830, .068), (.314, .965, .068), (.286, 1.095, .066), (.236, 1.215, .062),
                 (.176, 1.320, .055)]
        pts = [(.200, .545), (.232, .530)]
        for r, y, h in gomos:         # casaco grosso demais: gomos acolchoados
            pts += [(r - .016, y - h * .80), (r, y), (r - .036, y + h * .95)]
        pts += [(.120, 1.392), (.112, 1.410), (.118, 1.452), (.108, 1.482), (.080, 1.480), (.060, 1.430)]
        p.torno(pts, casaco, 21, escala=(1, .84))
    montar('gustavo.glb', cabeca, corpo)


def cabelo_agente(p):
    """Material próprio, para o jogo tingir e diferenciar os cinco agentes vistos de costas."""
    cabelo(p, material('mat_cor_cabelo_agente', '#3a2a20', .85), frente=34)


def agente_sentado():
    """Para o carro: origem no assento, sob o quadril. Altura sobre o assento: 0,87 m."""
    altura(.60)

    def corpo(p):
        mat = material('mat_cor_agente', '#8d929a', .85)
        p.esfera((0, .30, 0), (.205, .335, .150), mat, 24, 14, rot(x=5), y0=-.90)
        p.esfera((0, .085, -.02), (.200, .100, .190), mat, 18, 8, y0=-.85)            # quadril
        for s in (-1, 1):                                                             # colo e pernas dobradas
            p.esfera((s * .095, .075, .24), (.088, .078, .265), mat, 12, 8)
            p.esfera((s * .100, -.110, .445), (.066, .235, .070), 'mat_tecido', 10, 8)
        p.torno([(.062, .54), (.056, .63)], 'mat_cor_pele', 14)
    montar('agente_sentado.glb', cabelo_agente, corpo)


def agente():
    def corpo(p):
        corpo_base(p, material('mat_cor_agente', '#8d929a', .85), rx=.215, rz=.165, seg=28, aneis=18)
    montar('agente.glb', cabelo_agente, corpo)


if __name__ == '__main__':
    for q in sys.argv[1:] or ['beatriz', 'livia', 'osvaldo', 'mauro', 'helena', 'gustavo', 'agente', 'agente_sentado']:
        altura()
        globals()[q]()
