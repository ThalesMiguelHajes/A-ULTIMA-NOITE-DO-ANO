"""sala_estar.glb, salao.glb e escritorio.glb: as cascas do trecho 2, nas coordenadas do mundo (MUNDO.md).

Uso: python arq_comodos.py [sala_estar] [salao] [escritorio] [cozinha] [sala_jogos] [servico] [maquinas]
Tudo que tem o mesmo material vira um objeto so (um desenho). Paredes divididas com a recepcao ficam 5 mm
para dentro das faces de `paredes_fora`, para nenhuma face coincidir.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403

ACO_ = "mat_cor_aco"
ESC, CLA, PEDRA, FER = "mat_madeira_escura", "mat_madeira_clara", "mat_cor_pedra", "mat_metal_escuro"
H, ALISAR = 2.9, 0.082
JUNTO = 0.005      # folga para as paredes que ja existem na recepcao


class Vao:
    """tipo: 'feito' (a recepcao ja tem forra e encosto), 'porta' (vao novo completo) ou 'janela'."""

    def __init__(self, parede, m0, m1, b0, b1, tipo, folhas=0):
        self.parede, self.m0, self.m1, self.b0, self.b1, self.tipo, self.folhas = parede, m0, m1, b0, b1, tipo, folhas


class Comodo:
    def __init__(self, nome, x0, x1, z0, z1, vaos, vigas, esp, semente, sem_parede=()):
        """esp: espessura de cada parede (n, s, o, l). sem_parede: [(parede, m0, m1, b0, b1)] coberto pela lareira."""
        self.nome, self.x0, self.x1, self.z0, self.z1, self.vigas_x, self.esp = nome, x0, x1, z0, z1, vigas, esp
        self.q = {"n": (Quadro((x0, 0, z0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), x1 - x0),
                  "s": (Quadro((x1, 0, z1), (-1, 0, 0), (0, 1, 0), (0, 0, -1)), x1 - x0),
                  "o": (Quadro((x0, 0, z1), (0, 0, -1), (0, 1, 0), (1, 0, 0)), z1 - z0),
                  "l": (Quadro((x1, 0, z0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), z1 - z0)}
        self.v = {p: [] for p in "nsol"}
        for v in vaos:
            self.v[v.parede].append((*self.loc(v.parede, v.m0, v.m1), v.b0, v.b1, v))
        self.tapa = {p: [] for p in "nsol"}
        for p, m0, m1, b0, b1 in sem_parede:
            self.tapa[p].append((*self.loc(p, m0, m1), b0, b1))
        self.piso, self.parede, self.forro = Malha("piso", semente=semente), Malha("parede", semente=semente + 1), Malha("forro", semente=semente + 2)
        self.lambri, self.vigas = Malha("lambri", semente=semente + 3), Malha("vigas", semente=semente + 4)
        self.vidro = Malha("janela_vidro")
        self.extras = []
        self.y_parede, self.mat_forro = 0.93, "mat_teto"

    def loc(self, p, m0, m1):
        """medida do mundo (X ou Z) -> medida ao longo da parede"""
        f = {"n": lambda m: m - self.x0, "s": lambda m: self.x1 - m, "o": lambda m: self.z1 - m, "l": lambda m: m - self.z0}[p]
        return tuple(sorted((f(m0), f(m1))))

    def livres(self, p, folga, tambem_janela=False):
        larg = self.q[p][1]
        x, r = 0.0, []
        for a0, a1 in sorted([(v[0] - folga, v[1] + folga) for v in self.v[p] if tambem_janela or v[4].tipo != "janela"] +
                             [(t[0], t[1]) for t in self.tapa[p] if t[2] < 0.5]):
            if a0 > x + 0.01:
                r.append((x, a0))
            x = max(x, a1)
        return r + ([(x, larg)] if larg > x + 0.01 else [])

    def montar(self):
        self._piso()
        self._forro()
        self._vigas()
        for p in "nsol":
            q, larg = self.q[p]
            fu = [v[:4] for v in self.v[p]] + self.tapa[p]
            self.parede.placa(q, 0, larg, self.y_parede, H, 0, "mat_parede", passo=0.72, furos=fu, cortes_b=(1.25, 2.6),
                              cortes_a=[0.25, larg - 0.25] + [x for v in self.v[p] for x in (v[0] - 0.3, v[1] + 0.3)])
            self._lambri(p)
            for v in self.v[p]:
                self._batente(p, v)
                if v[4].tipo == "janela":
                    self._janela(p, v)

    def _piso(self):
        m, w0 = self.piso, 0.16
        L, C = self.x1 - self.x0, self.z1 - self.z0
        k = round(L / w0)
        w = L / k
        q = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
        for i in range(k):
            x = self.x0 + i * w
            juntas, p = [self.z0], self.z0 + 0.5 + m.rnd.random() * 1.6
            while p < self.z1 - 0.4:
                juntas.append(p)
                p += 1.6 + m.rnd.random() * 1.4
            juntas.append(self.z1)
            for a, b in zip(juntas, juntas[1:]):
                m.placa(q, x, x + w, -b, -a, 0, "mat_piso", passo=1.3, tom=m.tom(0.2), cortes_b=(-self.z1 + 0.35, -self.z0 - 0.35))
        m.placa(q, self.x0, self.x1, -self.z1, -self.z0, -0.004, "mat_piso", passo=3, tom=0.8)

    def _forro(self):
        m = self.forro
        q = Quadro((0, H, 0), (0, 0, -1), (1, 0, 0), (0, -1, 0))
        k = round((self.z1 - self.z0) / 0.2)
        w = (self.z1 - self.z0) / k
        for i in range(k):
            a = -self.z1 + i * w
            m.ext(q, "b", [(-0.007, a), (0, a + 0.008), (0, a + w - 0.008), (-0.007, a + w)], self.x0, self.x1, self.mat_forro,
                  segs=max(2, round((self.x1 - self.x0) / 1.7)), fechado=False, tom=m.tom(0.1), desl=m.rnd.random() * 2)

    def _vigas(self):
        m = self.vigas
        lv, av, c = 0.08, 0.18, 0.022
        for x in self.vigas_x:
            m.ext(GLOBAL, "c", [(x - lv, H), (x - lv, H - av + c), (x - lv + c, H - av), (x + lv - c, H - av), (x + lv, H - av + c), (x + lv, H)],
                  self.z0, self.z1, ESC, segs=6, fechado=False, tom=m.tom(0.12), desl=m.rnd.random())
            for p in "ns":
                a = self.loc(p, x, x)[0]
                if any(t[0] - 0.05 < a < t[1] + 0.05 for t in self.tapa[p] if t[3] > 2):
                    continue
                topo, desce, sai, e = H - av, 0.38, 0.42, 0.052
                arco = [(topo - desce + (desce - 0.055) * (1 - math.cos(math.pi / 2 * i / 4)), 0.055 + (sai - 0.055) * math.sin(math.pi / 2 * i / 4)) for i in range(5)]
                m.ext(self.q[p][0], "a", [(topo, 0), (topo - desce, 0)] + arco + [(topo, sai)], a - e, a + e, ESC, tampas="-+", tom=m.tom(0.1), liso=40)
        for p in "nsol":
            q, larg = self.q[p]
            x = 0
            for t in sorted(t for t in self.tapa[p] if t[3] > 2):
                self._rodateto(q, x, t[0] - 0.03)
                x = t[1] + 0.03
            self._rodateto(q, x, larg)
        e = 0.085
        for x, sx in ((self.x0, -1), (self.x1, 1)):
            for z, sz in ((self.z0, -1), (self.z1, 1)):
                xs, zs = sorted((x, x - sx * e)), sorted((z, z - sz * e))
                ch = [0.016 if (abs(cx - x) > 0.01 and abs(cz - z) > 0.01) else 0 for cz, cx in ((zs[0], xs[0]), (zs[1], xs[0]), (zs[1], xs[1]), (zs[0], xs[1]))]
                m.ext(GLOBAL, "b", ret(*zs, *xs, ch), 0, H - 0.02, ESC, segs=3, tom=m.tom(0.1))

    def _rodateto(self, q, a0, a1):
        self.vigas.ext(q, "a", [(H, 0.055), (H - 0.03, 0.055), (H - 0.085, 0.02), (H - 0.085, 0)], a0, a1, ESC, segs=max(1, round((a1 - a0) / 1.5)),
                       fechado=False, tom=self.vigas.tom(0.08), liso=30)

    def _lambri(self, p):
        q, larg = self.q[p]
        m, e = self.lambri, self.vigas
        jan = [v for v in self.v[p] if v[4].tipo == "janela"]
        for a0, a1 in self.livres(p, ALISAR):
            e.ext(q, "a", [(0.15, 0), (0.15, 0.016), (0.135, 0.028), (0, 0.028)], a0, a1, ESC, segs=max(1, round((a1 - a0) / 1.4)), fechado=False,
                  tom=e.tom(0.05), desl=e.rnd.random())
            cortes, x = [], a0
            for v in sorted(v for v in jan if a0 < v[0] < a1):
                cortes += [(x, v[0] - ALISAR, 0.94, False), (v[0] - ALISAR, v[1] + ALISAR, v[2] - 0.035, True)]
                x = v[1] + ALISAR
            cortes.append((x, a1, 0.94, False))
            for c0, c1, topo, sob in cortes:
                if c1 - c0 < 0.02:
                    continue
                k = max(1, round((c1 - c0) / 0.135))
                w = (c1 - c0) / k
                for i in range(k):
                    a, b = c0 + i * w, c0 + (i + 1) * w
                    f = 0.017 + m.rnd.random() * 0.0025
                    m.ext(q, "b", [(0.008, a), (f, a + 0.009), (f, b - 0.009), (0.008, b)], 0.14, topo - 0.06, CLA, fechado=False,
                          tom=m.tom(0.18), desl=m.rnd.random() * 2)
                n = max(1, round((c1 - c0) / 1.4))
                e.ext(q, "a", [(topo, 0.024), (topo - 0.062, 0.024), (topo - 0.07, 0.016)], c0, c1, ESC, segs=n, fechado=False, tom=e.tom(0.06), desl=e.rnd.random())
                if not sob:
                    e.ext(q, "a", [(1.0, 0), (1.0, 0.042), (0.99, 0.052), (0.968, 0.052), (0.94, 0.03), (0.94, 0)], c0, c1, ESC, segs=n, tampas="-+",
                          tom=e.tom(0.05), desl=e.rnd.random())

    def _batente(self, p, v):
        a0, a1, b0, b1, d = v
        q, m = self.q[p][0], self.vigas
        porta = d.tipo != "janela"
        esp = JUNTO if d.tipo == "feito" else self.esp[p]
        t, fr = m.tom(0.1), 0.032
        m.moldura(q, a0, a1, b0, b1, [(0, 0.004), (0, -esp)], ESC, lados="esd" if porta else "besd", tom=t)
        for lado in (0, 1):
            i0, i1 = (a0 - 0.086, a0) if lado == 0 else (a1, a1 + 0.086)
            m.ext(q, "b", ret(0, fr, i0, i1, (0, 0.009, 0.009, 0)), 0.17 if porta else b0, b1, ESC, segs=2, tom=m.tom(0.08), desl=m.rnd.random())
            if porta:
                m.caixa(q, (i0 - 0.007, i1 - 0.001) if lado == 0 else (i0 + 0.001, i1 + 0.007), (0, 0.172), (-0.02, fr + 0.008), ESC, 0.006, eixo="b", tom=m.tom(0.08))
        m.caixa(q, (a0 - 0.11, a1 + 0.11), (b1 + 0.001, b1 + 0.105), (-0.02, fr + 0.006), ESC, 0.007, segs=2, tom=m.tom(0.08))
        m.caixa(q, (a0 - 0.13, a1 + 0.13), (b1 + 0.105, b1 + 0.13), (0, fr + 0.024), ESC, 0.007, segs=2, tom=m.tom(0.08))
        if d.tipo == "porta":
            m.moldura(q, a0, a1, b0 - 0.02, b1, [(0, -0.0425), (0.010, -0.0425), (0.010, -0.060), (0, -0.060)], ESC, "esd", tom=t)
            m.ext(q, "a", [(0, -esp), (0.006, -esp + 0.012), (0.006, -0.012), (0, 0.004)], a0, a1, ESC, fechado=False, tom=m.tom(0.1))
        elif d.tipo == "feito":   # tira de piso que liga as duas soleiras
            m.placa(Quadro(q.p(0, 0.0015, 0), q.a, -q.c, q.b), a0, a1, -0.012, 0.012, 0, ESC, veio=q.a)
        else:
            m.caixa(q, (a0 - 0.12, a1 + 0.12), (b0 - 0.036, b0), (0, 0.10), ESC, 0.008, segs=3, tom=m.tom(0.05))
            m.placa(Quadro(q.p(0, b0 + 0.0005, 0), q.a, -q.c, q.b), a0, a1, -0.03, esp, 0, ESC, passo=1, veio=q.a, tom=t)

    def _janela(self, p, v):
        """Mesma divisao da janela de fora (casa_fora): quadro de 5 cm, montantes de 6 cm e duas travessas."""
        a0, a1, b0, b1, d = v
        q, m = self.q[p][0], self.vigas
        e = self.esp[p]
        f, t = -e + 0.092, -e + 0.045           # frente e fundo das folhas; o vidro de fora fica em -esp + 0,03
        m.moldura(q, a0, a1, b0, b1, [(0, f), (0.043, f), (0.05, f - 0.007), (0.05, t)], ESC, tom=0.95)
        w = (a1 - a0 - 0.1) / d.folhas
        for i in range(1, d.folhas):
            x = a0 + 0.05 + i * w
            m.ext(q, "b", [(t, x - 0.03), (f - 0.006, x - 0.03), (f, x - 0.024), (f, x - 0.0015), (f - 0.005, x), (f, x + 0.0015), (f, x + 0.024), (f - 0.006, x + 0.03), (t, x + 0.03)],
                  b0 + 0.05, b1 - 0.05, ESC, fechado=False, tom=m.tom(0.1), liso=30)
        for k in (1, 2):
            y = b0 + 0.05 + (b1 - b0 - 0.1) * k / 3
            for i in range(d.folhas):
                m.ext(q, "a", [(y + 0.012, t), (y + 0.012, f - 0.010), (y + 0.007, f - 0.005), (y - 0.007, f - 0.005), (y - 0.012, f - 0.010), (y - 0.012, t)],
                      a0 + 0.05 + i * w + 0.03 * (i > 0), a0 + 0.05 + (i + 1) * w - 0.03 * (i < d.folhas - 1), ESC, fechado=False, tom=0.9, liso=30)
        self.vidro.placa(q, a0 + 0.04, a1 - 0.04, b0 + 0.04, b1 - 0.04, t + 0.012, "mat_vidro")

    def colisoes(self):
        colisao("col_piso", (self.x0, self.x1), (-0.2, 0), (self.z0, self.z1))
        for p in "nsol":
            q, larg = self.q[p]
            e = min(self.esp[p], 0.15)

            def caixa(n, a0, a1, b0, b1):
                u, w = q.p(a0, b0, -e), q.p(a1, b1, 0)
                colisao(n, *(tuple(sorted((u[i], w[i]))) for i in range(3)))
            portas = sorted(v[:4] for v in self.v[p] if v[4].tipo != "janela")
            x, i = 0.0, 1
            for v in portas + [None]:
                caixa(f"col_parede_{p}{i}", x, v[0] if v else larg, 0, max(H, getattr(self, "ALTURA", H)))
                if v:
                    caixa(f"col_verga_{p}{i}", v[0], v[1], v[3], H)
                    x = v[1]
                i += 1

    def gastar(self):
        pass

    def salvar(self):
        partes = [self.piso, self.parede, self.lambri, self.forro, self.vigas] + self.extras
        oclusao(partes, alcance=0.55, forca=0.5, raios=24)
        self.gastar()
        total, desenhos = 0, 0
        for m in partes + [self.vidro]:
            if m.f:
                m.objeto()
                total += m.triangulos()
                desenhos += len(set(m.m))
                print(f"   {m.nome:14s}{m.triangulos():6d}  {sorted(set(m.m))}")
        self.colisoes()
        print(f"== {self.nome}: {total} triangulos, {desenhos} desenhos")


class Cozinha(Comodo):
    """Ladrilho no chao, azulejo ate 1,5 m com faixa verde, forro pintado de claro."""
    ALT = 1.50

    def __init__(self, *a):
        super().__init__(*a)
        self.y_parede, self.mat_forro = self.ALT + 0.03, "mat_parede"

    def _piso(self):
        q = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
        self.piso.placa(q, self.x0, self.x1, -self.z1, -self.z0, 0, "mat_ext_ladrilho", passo=0.75,
                        cortes_a=(self.x0 + 0.3, self.x1 - 0.3), cortes_b=(-self.z1 + 0.3, -self.z0 - 0.3))

    def _lambri(self, p):
        q, larg = self.q[p]
        m, A = self.lambri, "mat_ext_azulejo"
        verde = cor("#4f7a66")
        for a0, a1 in self.livres(p, ALISAR):
            n = max(1, round((a1 - a0) / 1.4))
            m.placa(q, a0, a1, 0.10, self.ALT - 0.15, 0.010, A, passo=0.75, cortes_a=(a0 + 0.25, a1 - 0.25), cortes_b=(0.35,))
            m.placa(q, a0, a1, self.ALT - 0.15, self.ALT, 0.010, A, passo=1.4, tom=verde)
            m.ext(q, "a", [(self.ALT + 0.032, 0), (self.ALT + 0.030, 0.014), (self.ALT, 0.018), (self.ALT, 0.010)], a0, a1, A, segs=n, tampas="-+", tom=verde)
            m.ext(q, "a", [(0.10, 0.010), (0.097, 0.020), (0, 0.022)], a0, a1, A, segs=n, fechado=False, tom=cor("#5d6a64"))


# ------------------------------------------------------------------ lareira

LX = -8.2                                    # eixo da chamine de fora
CORPO, FZ, ALTO = 1.52, -3.42, 1.30          # meia largura, face da frente e altura do corpo de pedra
PEITO, PZ = 0.98, -3.64                      # chamine por dentro: meia largura e face
BOCA, BASE, TETO_B = 0.62, 0.05, 0.86        # meia largura e alturas da boca


def pedras(m, q, a0, a1, b0, b1, furo=None, alt=0.215, tom=1.0, larg=(0.22, 0.58), rel=0.03):
    """Pedra aparelhada: fiadas onduladas, juntas tortas, face recuada e argamassa escura atras."""
    n = max(1, round((b1 - b0) / alt))
    ys = [b0 + (b1 - b0) * i / n + (m.rnd.uniform(-0.035, 0.035) if 0 < i < n else 0) for i in range(n + 1)]
    if furo:       # alinha as fiadas com a boca
        ys = sorted({min(ys, key=lambda y: abs(y - furo[3])): furo[3]}.get(y, y) for y in ys)
    f1, f2 = m.rnd.uniform(0, 6), m.rnd.uniform(0, 6)

    def onda(x, k):          # a mesma linha para a fiada de cima e a de baixo
        if ys[k] in (b0, b1) or (furo and abs(ys[k] - furo[3]) < 1e-6):
            return ys[k]
        return ys[k] + 0.016 * math.sin(4.1 * x + f1 + 2.3 * k) + 0.009 * math.sin(9.7 * x + f2 + k)
    for k in range(n):
        y0, y1 = ys[k], ys[k + 1]
        trechos = [(a0, a1)]
        if furo and y0 < furo[3] - 0.01 and y1 > furo[2] + 0.01:
            trechos = [(a0, furo[0]), (furo[1], a1)]
        for t0, t1 in trechos:
            m.placa(q, t0, t1, y0, y1, 0.002, PEDRA, tom=(0.36, 0.33, 0.29))
            x, xs = t0, [t0]
            while t1 - x > larg[1] * 1.3:
                x += m.rnd.uniform(*larg)
                xs.append(x)
            if len(xs) > 1 and t1 - xs[-1] < larg[0] * 0.8:
                xs.pop()
            xs.append(t1)
            inc = [0.0] + [m.rnd.uniform(-0.035, 0.035) for _ in xs[2:]] + [0.0]
            for i in range(len(xs) - 1):
                p = [(xs[i] - inc[i], onda(xs[i], k)), (xs[i + 1] - inc[i + 1], onda(xs[i + 1], k)), (xs[i + 1] + inc[i + 1], onda(xs[i + 1], k + 1)), (xs[i] + inc[i], onda(xs[i], k + 1))]
                c = m.rnd.uniform(0.35, 1.0) * rel
                sg = ((1, 1), (-1, 1), (-1, -1), (1, -1))
                r = lambda z: z + m.rnd.uniform(0, 0.014)
                fora = [q.p(a + s * 0.005, b + t * 0.005, 0.002) for (a, b), (s, t) in zip(p, sg)]
                dentro = [q.p(a + s * r(0.020), b + t * r(0.018), c * m.rnd.uniform(0.8, 1.0)) for (a, b), (s, t) in zip(p, sg)]
                g = m.rnd.uniform(0.60, 1.0) * tom
                w = m.rnd.choice((0.0, 0.0, 0.06, 0.12))     # umas mais ocres, outras mais cinza
                m.peca(fora + dentro, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], PEDRA, q.a, (g * (1.0 + w * 0.3), g * (0.98 - w * 0.1), g * (0.96 - w * 0.9)), 50)


def lareira(c):
    m, b = Malha("lareira", semente=71), Malha("brasa", (LX, BASE, -3.68), semente=72)
    e = c.vigas
    fundo = c.z0
    f = Quadro((LX, 0, FZ))
    # corpo: frente com a boca, fiada de pedras em pe por cima dela, lados
    lin = 0.25
    pedras(m, f, -CORPO, CORPO, 0, ALTO, (-BOCA - 0.10, BOCA + 0.10, 0, TETO_B + lin))
    for s in (-1, 1):   # ombreiras da boca
        a = sorted((s * BOCA, s * (BOCA + 0.10)))
        pedras(m, f, *a, 0, TETO_B, alt=0.29, larg=(0.2, 0.3), rel=0.035, tom=1.04)
    k = 9
    for i in range(k):
        a0 = -BOCA - 0.10 + (2 * BOCA + 0.2) * i / k
        pedras(m, f, a0, a0 + (2 * BOCA + 0.2) / k, TETO_B, TETO_B + lin + (0.0), alt=1, larg=(0.3, 0.6), rel=0.032, tom=1.0)
    prof = FZ - fundo
    pedras(m, Quadro((LX + CORPO, 0, FZ), (0, 0, -1), (0, 1, 0), (1, 0, 0)), 0, prof, 0, ALTO)
    pedras(m, Quadro((LX - CORPO, 0, fundo), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), 0, prof, 0, ALTO)
    # chamine ate o forro
    prof2 = PZ - fundo
    pedras(m, Quadro((LX, 0, PZ)), -PEITO, PEITO, ALTO + 0.10, H, tom=0.96)
    pedras(m, Quadro((LX + PEITO, 0, PZ), (0, 0, -1), (0, 1, 0), (1, 0, 0)), 0, prof2, ALTO + 0.10, H, tom=0.96)
    pedras(m, Quadro((LX - PEITO, 0, fundo), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), 0, prof2, ALTO + 0.10, H, tom=0.96)
    # boca: fundo mais estreito, tudo escuro de fuligem
    fz, w1, w2, y0, y1, y2 = fundo + 0.05, BOCA, BOCA - 0.16, BASE, TETO_B, TETO_B - 0.10
    p = {n: (LX + x, y, z) for n, x, y, z in (("a", -w1, y0, FZ), ("b", w1, y0, FZ), ("c", w1, y1, FZ), ("d", -w1, y1, FZ),
                                               ("e", -w2, y0, fz), ("f", w2, y0, fz), ("g", w2, y2, fz), ("h", -w2, y2, fz))}
    for nomes, t in (("efgh", 0.20), ("aehd", 0.32), ("bcgf", 0.32), ("dhgc", 0.15), ("abfe", 0.42)):
        m.peca([p[n] for n in nomes], [(0, 1, 2, 3)], PEDRA, (0, 1, 0), t)
    # base baixa de lajes na frente
    q = Quadro((LX, BASE, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    n, zf = 5, FZ + 0.50
    for i in range(n):
        x0, x1 = -1.25 + 2.5 * i / n, -1.25 + 2.5 * (i + 1) / n
        t = m.rnd.uniform(0.8, 1.05)
        m.placa(q, x0 + 0.004, x1 - 0.004, -zf + 0.012, -FZ + 0.03, 0, PEDRA, passo=0.6, tom=t)
    m.ext(GLOBAL, "a", [(BASE - 0.001, FZ), (BASE - 0.001, zf - 0.012), (BASE - 0.012, zf), (0, zf)], LX - 1.25, LX + 1.25, PEDRA, segs=3, fechado=False, tom=0.8)
    for s in (-1, 1):
        x = LX + s * 1.25
        v = [(x, 0, FZ), (x, 0, zf), (x, BASE - 0.001, zf - 0.01), (x, BASE - 0.001, FZ)]
        m.peca(v, [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], PEDRA, (0, 1, 0), 0.7)
    # viga da lareira sobre misulas
    e.caixa(GLOBAL, (LX - CORPO - 0.09, LX + CORPO + 0.09), (ALTO, ALTO + 0.115), (fundo, FZ + 0.13), ESC, 0.014, segs=4, tom=1.0)
    for x in (-1.2, 1.2):
        e.ext(GLOBAL, "a", [(ALTO, FZ), (ALTO, FZ + 0.115), (ALTO - 0.05, FZ + 0.11), (ALTO - 0.16, FZ + 0.045), (ALTO - 0.17, FZ)][::-1], LX + x - 0.055, LX + x + 0.055, ESC, tampas="-+", tom=0.9)
    # grade de ferro (cesto) e lenha
    gz0, gz1 = -3.86, -3.52
    for x in [-0.36 + 0.09 * i for i in range(9)]:
        m.tubo([(LX + x, 0.155, gz0), (LX + x, 0.150, gz1), (LX + x, 0.27, gz1 + 0.025)], 0.009, FER, 4)
    for y, z in ((0.255, gz1 + 0.032), (0.165, gz1 + 0.012)):
        m.ext(GLOBAL, "a", ret(y - 0.010, y + 0.010, z - 0.006, z + 0.006), LX - 0.42, LX + 0.42, FER, tampas="-+")
    for s in (-1, 1):
        m.ext(GLOBAL, "b", ret(gz1 + 0.026, gz1 + 0.052, LX + s * 0.40 - 0.013, LX + s * 0.40 + 0.013), BASE, 0.40, FER, tampas="+")
        m.torno((LX + s * 0.40, 0.40, gz1 + 0.039), [(0, 0.05), (0.022, 0.036), (0.026, 0.02), (0.012, 0.0)], FER, 6)
        m.ext(GLOBAL, "b", ret(gz0 - 0.01, gz0 + 0.01, LX + s * 0.40 - 0.01, LX + s * 0.40 + 0.01), BASE, 0.16, FER)
    for (x0, y0_, z0), (x1, y1_, z1), r in (((-0.34, 0.215, -3.76), (0.33, 0.21, -3.79), 0.055), ((-0.31, 0.21, -3.61), (0.35, 0.215, -3.60), 0.05), ((-0.25, 0.30, -3.74), (0.24, 0.315, -3.63), 0.048)):
        m.tubo([(LX + x0, y0_, z0), (LX, (y0_ + y1_) / 2 + 0.006, (z0 + z1) / 2), (LX + x1, y1_, z1)], [r, r * 1.06, r * 0.95], ESC, 7, tom=0.42)
    # brasa: leito irregular embaixo da lenha e filetes entre as toras
    nx, nz = 7, 3
    vs = [(LX - 0.34 + 0.68 * i / nx, BASE + 0.012 + 0.075 * max(0, 1 - ((i / nx * 2 - 1) ** 2 * 0.8 + (j / nz * 2 - 1) ** 2 * 0.7)) + b.rnd.uniform(0, 0.02), -3.55 - 0.30 * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    for j in range(nz):
        for i in range(nx):
            k = j * (nx + 1) + i
            b.peca([vs[k], vs[k + 1], vs[k + nx + 2], vs[k + nx + 1]], [(0, 1, 2, 3)], "mat_cor_brasa", tom=b.rnd.uniform(0.25, 1.0))
    b.tubo([(LX - 0.27, 0.262, -3.69), (LX + 0.02, 0.270, -3.685), (LX + 0.29, 0.262, -3.69)], [0.012, 0.022, 0.012], "mat_cor_brasa", 5, tom=0.9)
    c.extras += [m]
    c.brasa = b


def sala():
    limpar()
    c = Comodo("sala_estar", -12.3, -4.15 - JUNTO, -4, 3,
               [Vao("l", -0.3, 1.1, 0, 2.2, "feito"), Vao("n", -6.3, -5.4, 0, 2.1, "porta"),
                Vao("s", -11.45, -9.45, 0.9, 2.15, "janela", 3), Vao("s", -7.55, -5.55, 0.9, 2.15, "janela", 3), Vao("o", -1.9, 1.3, 0.75, 2.2, "janela", 5)],
               (-11.6, LX - 1.35, LX + 1.35, -4.75), {"n": 0.15, "s": 0.15, "o": 0.2, "l": 0.15}, 101,
               [("n", LX - CORPO + 0.03, LX + CORPO - 0.03, 0, ALTO), ("n", LX - PEITO + 0.03, LX + PEITO - 0.03, ALTO, H + 1)])
    c.montar()
    lareira(c)
    c.salvar()
    c.brasa.objeto()
    print("   brasa", c.brasa.triangulos())
    vazio("fogo", (LX, 0.24, -3.68))
    colisao("col_lareira", (LX - CORPO, LX + CORPO), (0, H), (-4, FZ))
    exportar("sala_estar.glb")


def salao():
    limpar()
    c = Comodo("salao", 4.15 + JUNTO, 13.3, -4, 3,
               [Vao("o", 1.55, 2.45, 0, 2.1, "feito"), Vao("n", 5.2, 6.1, 0, 2.1, "porta"),
                Vao("s", 5.05, 7.45, 0.9, 2.15, "janela", 4), Vao("s", 9.75, 12.15, 0.9, 2.15, "janela", 4), Vao("l", -1.2, 1.2, 0.9, 2.15, "janela", 4)],
               (4.75, 6.7, 8.7, 10.7, 12.65), {"n": 0.15, "s": 0.15, "o": 0.15, "l": 0.2}, 121)
    c.montar()
    c.salvar()
    exportar("salao.glb")


def escritorio():
    limpar()
    c = Comodo("escritorio", -4, 0, -7, -3.15 - JUNTO, [Vao("s", -3.55, -2.65, 0, 2.1, "feito")], (-3.1, -1.0), dict.fromkeys("nsol", 0.15), 141)
    c.montar()
    c.salvar()
    exportar("escritorio.glb")


def onda3(x, y, z):
    """Ruido suave de senos, de -1 a 1, para manchas sem emenda."""
    return (math.sin(1.7 * x + 2.3 * z + 0.6) + math.sin(3.1 * z - 1.3 * x + 1.9 * y) + math.sin(4.3 * x + 0.8 * z - 2.2 * y + 2.0) + math.sin(6.1 * z + 5.2 * x + 1.1)) / 4


def tom_chao(x, z):
    return 0.86 + 0.13 * onda3(x * 1.3, 0, z * 1.1)


class Servico(Comodo):
    """Alvenaria de servico: cimento no chao, reboco umido, laje. Os batentes vem com as portas."""
    ALTURA, BARRA = 2.9, 1.22
    TINTA, CLARO = cor("#8fa196"), cor("#cfc9b8")

    def montar(self):
        q = Quadro((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))
        # o chao entra 16 cm nos vaos abertos para o norte e para o oeste, por baixo das portas
        self.piso.placa(q, self.x0, self.x1, -self.z1, -self.z0, 0, "mat_ext_cimento", passo=0.36)
        for p in "nsol":
            for a0, a1, b0, b1, v in self.v[p]:
                qw = self.q[p][0]
                self.piso.placa(Quadro(qw.o, qw.a, -qw.c, qw.b), a0, a1, 0, self.esp[p], 0, "mat_ext_cimento", passo=0.5)
            qw, larg = self.q[p]
            fu = [v[:4] for v in self.v[p]]
            jun = [x for v in self.v[p] for x in v[:2]]
            self.parede.placa(qw, 0, larg, 0, self.BARRA, 0, "mat_parede", passo=0.42, furos=fu, tom=self.TINTA, cortes_b=(0.14,))
            self.parede.placa(qw, 0, larg, self.BARRA, self.ALTURA, 0, "mat_parede", passo=0.46, furos=fu, tom=self.CLARO)
            for a0, a1 in self.livres(p, 0.0):
                self.parede.ext(qw, "a", [(0.09, 0), (0.085, 0.012), (0, 0.016)], a0, a1, "mat_parede", segs=max(1, round((a1 - a0) / 0.9)), fechado=False, tom=cor("#7c8078"), liso=30)
            for v in self.v[p]:              # espessura da parede no vao, caso a porta nao cubra
                self.parede.moldura(qw, v[0], v[1], 0, v[3], [(0, 0), (0, -self.esp[p])], "mat_parede", "esd", tom=self.CLARO)
            self._cascas(p)
        self._teto()

    def _cascas(self, p):
        """Placas em que a tinta soltou: manchas irregulares de reboco."""
        q, larg = self.q[p]
        m = self.parede
        for _ in range(round(larg * 1.1)):
            a, b, r = m.rnd.uniform(0.3, larg - 0.3), m.rnd.choice((m.rnd.uniform(0.25, 1.1), m.rnd.uniform(1.3, 2.5))), m.rnd.uniform(0.06, 0.20)
            if any(v[0] - r * 2 < a < v[1] + r * 2 for v in self.v[p]):
                continue
            n = 13
            vs = [q.p(a, b, 0.0016)]
            for k in range(n):
                t, d = math.tau * k / n, r * m.rnd.uniform(0.72, 1.15)
                vs.append(q.p(a + d * math.cos(t) * 1.25, b + d * math.sin(t), 0.0016))
            k = m.rnd.uniform(0.86, 1.0)
            c = cor("#a8a696") if b < self.BARRA else cor("#b9b3a2")
            m.peca(vs, [(0, k + 1, (k + 1) % n + 1) for k in range(n)], "mat_parede", (0, 1, 0), tuple(x * k for x in c))

    def _teto(self):
        self.forro.placa(Quadro((0, self.ALTURA, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), self.x0, self.x1, self.z0, self.z1, 0, "mat_parede", passo=0.7, tom=cor("#b5b0a2"))

    def gastar(self):
        def parede(v):
            o = onda3(v.x, v.y, v.z)
            u = max(0.0, min(1.0, 1 - v.y / (0.55 + 0.38 * o)))          # umidade que sobe do chao
            t = max(0.0, min(1.0, (v.y - 2.45 - 0.3 * o) / 0.45))         # e a que desce da laje
            k = 1 - 0.50 * u - 0.30 * t + 0.05 * o
            return (k * (1 - 0.05 * u), k, k * (1 - 0.10 * u - 0.06 * t))

        def chao(v):
            k = tom_chao(v.x, v.z) - self.mancha(v)
            return (k, k, k * 0.98)
        sujar(self.parede, parede)
        sujar(self.piso, chao)
        sujar(self.forro, lambda v: (0.92 + 0.10 * onda3(v.x, 1, v.z),) * 3)

    def mancha(self, v):
        return 0.0


class Maquinas(Servico):
    ALTURA = 3.62
    TINTA, CLARO = cor("#8b8c86"), cor("#b3aea2")
    Y0, Y1 = 3.12, 3.48                   # agua do telhado: norte e sul

    def alto(self, z):
        return self.Y0 + (self.Y1 - self.Y0) * (z - self.z0) / (self.z1 - self.z0)

    def _teto(self):
        """Telha de zinco trapezoidal por baixo, tercas em X e tesouras curtas."""
        m = self.forro
        n = round((self.x1 - self.x0) / 0.25)
        w = (self.x1 - self.x0) / n
        pf = []
        for i in range(n):
            x = self.x0 + i * w
            pf += [(x, 0.0), (x + w * 0.52, 0.0), (x + w * 0.64, 0.036), (x + w * 0.88, 0.036)]
        pf.append((self.x1, 0.0))
        cortes = [self.z0, self.z0 + 1.9, self.z0 + 1.92, self.z0 + 3.8, self.z0 + 3.82, self.z1]
        for k, (za, zb) in enumerate(zip(cortes, cortes[1:])):
            if zb - za < 0.05:
                continue
            for i in range(len(pf) - 1):      # cada chapa com um tom, e ferrugem em faixas
                if i % 16 == 0:
                    t = m.rnd.uniform(0.72, 0.96)
                    c = (t, t * m.rnd.uniform(0.93, 1.0), t * m.rnd.uniform(0.84, 0.98))
                (xa, ya), (xb, yb) = pf[i], pf[i + 1]
                d = 0.004 * k
                m.peca([(xa, self.alto(za) + ya + d, za), (xb, self.alto(za) + yb + d, za), (xb, self.alto(zb) + yb + d, zb), (xa, self.alto(zb) + ya + d, zb)],
                       [(0, 1, 2, 3)], "mat_cor_aco", (0, 0, 1), c, 20)
        for z in (-19.4, -18.05, -16.65, -15.25, -14.45):
            y = self.alto(z)
            self.vigas.ext(GLOBAL, "a", [(y - 0.003, z + 0.05), (y - 0.115, z + 0.05), (y - 0.115, z + 0.035), (y - 0.015, z + 0.035), (y - 0.015, z - 0.05), (y - 0.003, z - 0.05)],
                           self.x0, self.x1, ACO_, segs=5, tom=(0.40, 0.355, 0.33), liso=20)

    def mancha(self, v):
        """Oleo: em volta do gerador e pingos perto da bancada."""
        r = 0.0
        for x, z, a, k in ((10.3, -17.1, 1.25, 0.34), (11.9, -18.5, 0.6, 0.20), (8.3, -17.4, 0.55, 0.22), (12.2, -14.9, 0.5, 0.10)):
            d = math.hypot(v.x - x, v.z - z) / (a * (1 + 0.3 * onda3(v.x * 2, 3, v.z * 2)))
            r = max(r, k * max(0.0, 1.25 - d) if d < 1.25 else 0)
        return r


def servico():
    limpar()
    c = Servico("servico", 11.15 + JUNTO, 13.3, -14, -4.16, [Vao("o", -6.5, -5.6, 0, 2.1, "livre"), Vao("n", 11.75, 12.65, 0, 2.1, "livre")], (), dict.fromkeys("nsol", 0.15), 301)
    c.montar()
    # porta do deposito: folha e batente encostados na parede oeste, sempre fechada
    q, m = c.q["o"][0], c.vigas
    a0, a1 = c.loc("o", -12.4, -11.5)
    pint, bat = cor("#6d7a72"), cor("#5a645f")
    T = "mat_cor_tinta"
    m.moldura(q, a0 - 0.07, a1 + 0.07, -0.07, 2.17, [(0, 0), (0, 0.045), (0.006, 0.050), (0.064, 0.050), (0.070, 0.044), (0.070, 0.012)], T, "esd", tom=bat, liso=30)
    m.placa(q, a0, a1, 0.008, 2.1, 0.014, T, passo=0.6, tom=pint)
    for b0, b1 in ((0.18, 0.92), (1.08, 1.96)):
        m.moldura(q, a0 + 0.11, a1 - 0.11, b0, b1, [(0, 0.0145), (0.006, 0.020), (0.018, 0.020), (0.024, 0.0145)], T, tom=tuple(x * 0.92 for x in pint), liso=20)
    m.placa(q, a0 + 0.03, a1 - 0.03, 0.02, 0.16, 0.0155, ACO_, tom=0.6)
    m.caixa(q, (a1 - 0.095, a1 - 0.045), (0.95, 1.13), (0.014, 0.022), ACO_, 0.002, eixo="b", tom=0.6)
    m.tubo([q.p(a1 - 0.07, 1.06, 0.02), q.p(a1 - 0.07, 1.06, 0.062), q.p(a1 - 0.18, 1.06, 0.062)], 0.009, ACO_, 6, tom=0.75)
    m.caixa(q, (a1 - 0.13, a1 + 0.03), (1.30, 1.335), (0.014, 0.020), ACO_, 0.002, tom=0.5)     # ferrolho com cadeado
    m.caixa(q, (a1 - 0.045, a1 - 0.005), (1.245, 1.295), (0.022, 0.040), "mat_latao", 0.003, eixo="b")
    m.tubo([q.p(a1 - 0.038, 1.292, 0.031), q.p(a1 - 0.036, 1.318, 0.031), q.p(a1 - 0.014, 1.318, 0.031), q.p(a1 - 0.012, 1.292, 0.031)], 0.0032, ACO_, 5)
    # eletroduto aparente com caixa de luz
    m.tubo([(12.225, 2.885, -8.9), (12.225, 2.885, -13.985), (12.225, 2.30, -13.985)], 0.011, ACO_, 6, tom=0.62)
    m.caixa(GLOBAL, (12.185, 12.265), (2.20, 2.31), (-13.999, -13.955), ACO_, 0.004, eixo="b", tom=0.6)
    c.salvar()
    exportar("servico.glb")


def maquinas():
    limpar()
    c = Maquinas("maquinas", 7.3, 13.3, -19.8, -14.15 - JUNTO, [Vao("s", 11.75, 12.65, 0, 2.1, "livre")], (), dict.fromkeys("nsol", 0.15), 321)
    c.montar()
    c.salvar()
    exportar("maquinas.glb")


def cozinha():
    limpar()
    c = Cozinha("cozinha", 4.15, 11, -10, -4.15 - JUNTO, [Vao("s", 5.2, 6.1, 0, 2.1, "feito"), Vao("l", -6.5, -5.6, 0, 2.1, "porta")],
                (5.05, 7.0, 8.95, 10.6), dict.fromkeys("nsol", 0.15), 161)
    c.montar()
    c.salvar()
    exportar("cozinha.glb")


def sala_jogos():
    limpar()
    c = Comodo("sala_jogos", -12.3, -5, -10, -4.15 - JUNTO, [Vao("s", -6.3, -5.4, 0, 2.1, "feito")], (-11.6, -9.9, -7.9, -5.85), dict.fromkeys("nsol", 0.15), 181)
    c.montar()
    c.salvar()
    exportar("sala_jogos.glb")


if __name__ == "__main__":
    TODOS = {"sala_estar": sala, "salao": salao, "escritorio": escritorio, "cozinha": cozinha, "sala_jogos": sala_jogos, "servico": servico, "maquinas": maquinas}
    for n in sys.argv[1:] or TODOS:
        TODOS[n]()
