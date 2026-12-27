"""Personagens PROVISÓRIOS: esfera na cabeça, elipse no corpo (sem braços) e um traço de identidade.

cabeca: origem no pescoço (girar em Y para olhar). corpo: origem no chão. Frente para +Z.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_comum import SAIDA_PERSONAGENS, Peca, exportar, material, mover, nova_cena, rot  # noqa: E402

PRE = 'mat_preto'
PESCOCO = 1.37
RC = .142                             # raio da cabeça
CY = PESCOCO + .132                   # centro da cabeça


def na_cabeca(ang_x, ang_y, r=RC):
    """Matriz na superfície da cabeça: ang_x para o lado, ang_y para cima; +Z sai da pele."""
    return mover(0, CY, 0) @ rot(y=ang_x) @ rot(x=-ang_y) @ mover(0, 0, r)


def rosto(p):
    p.esfera((0, CY, 0), RC, material('mat_cor_pele', '#c99a78', .75), 24, 16)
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
    corpo(b)
    b.objeto()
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


def agente():
    def corpo(p):
        corpo_base(p, material('mat_cor_agente', '#8d929a', .85), rx=.215, rz=.165, seg=28, aneis=18)
    montar('agente.glb', None, corpo)


if __name__ == '__main__':
    for q in sys.argv[1:] or ['beatriz', 'livia', 'agente']:
        globals()[q]()
