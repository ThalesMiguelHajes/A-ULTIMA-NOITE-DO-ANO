"""Deposito: casca, prateleiras, tralha, portas e os objetos que se pegam ali.

Uso: python arq_deposito.py [deposito] [porta_deposito] [porta_fundos] [chave_deposito] [bateria_celular] [lampiao] [caixa_tacas]
`deposito.glb` esta nas coordenadas do mundo (X 4,15 a 11; Z -14 a -10,15). O que se mexe e no separado.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arq_comodos as K  # noqa: E402
import arq_moveis3 as M3  # noqa: E402
import arq_texturas as TX  # noqa: E402
from arq_moveis3 import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

X0, X1, Z0, Z1 = 4.15, 11.0, -14.0, -10.15
PORTA, FUNDOS = (-12.4, -11.5), (9.0, 9.9)      # vaos: Z na parede leste, X na parede norte
DEP = "mat_ext_deposito"
MATERIAIS[DEP] = ((1.0, 1.0, 1.0), 0.88, 0.0, "deposito.jpg")
MAO_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../scripts/celular/fontes/PatrickHand-Regular.ttf")
NEGRITO = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# regiao da folha: nome -> (x, y, largura, altura), em pixels de 1024 x 1024
R = {"papelao": (0, 0, 384, 384), "tabua": (384, 0, 256, 256), "faixa": (0, 384, 1024, 144)}
ROTULOS = ["RÉVEILLON|98 / 99", "RÉVEILLON|03 / 04", "RÉVEILLON|11 / 12", "RÉVEILLON|17 / 18", "RÉVEILLON|deste ano", "PERDIDOS", "LÂMPADAS|rosca errada",
           "TAÇAS|24 un. FRÁGIL", "PLANTA|não dobrar", "LENÇÓIS|velhos", "CONFETE", "CORDAS", "VELAS", "1987"]
for _i, _t in enumerate(ROTULOS):
    R[_t.split("|")[-1] if _t.startswith("RÉV") else _t.split("|")[0]] = (4 + (_i % 4) * 256, 536 + (_i // 4) * 112, 244, 104)
R["p2"] = (640, 0, 256, 192)
R["cruz"] = (896, 0, 128, 128)
R["jornal"] = (640, 192, 384, 192)


def folha():
    r = random.Random(77)
    im = Image.new("RGB", (1024, 1024), (150, 116, 78))
    d = ImageDraw.Draw(im)
    # papelao: ondas finas, manchas de umidade
    p = Image.new("RGB", (384, 384), (168, 130, 88))
    q = ImageDraw.Draw(p)
    for x in range(0, 384, 4):
        k = r.randint(-5, 5)
        q.line((x, 0, x, 383), fill=(160 + k, 123 + k, 82 + k), width=2)
    n = TX.nuvem(384, 5, 5).convert("L")
    p = Image.composite(p, Image.new("RGB", p.size, (112, 84, 56)), n.point(lambda v: 120 + v * 135 // 255))
    im.paste(p, (0, 0))
    # tabua de caixote
    t = Image.new("RGB", (256, 256), (140, 108, 72))
    q = ImageDraw.Draw(t)
    for y in range(256):
        k = int(9 * math.sin(y * 0.23) + 5 * math.sin(y * 0.71)) + r.randint(-6, 6)
        q.line((0, y, 255, y), fill=(140 + k, 108 + k, 72 + k))
    for y in (63, 64, 127, 128, 191, 192):
        q.line((0, y, 255, y), fill=(58, 42, 28))
    im.paste(t, (384, 0))
    # carimbo P-2 na mesma tabua
    c = t.resize((256, 192))
    q = ImageDraw.Draw(c)
    q.rectangle((44, 34, 212, 150), outline=(52, 44, 40), width=5)
    q.text((128, 92), "P-2", font=TX.letra(NEGRITO, 78), fill=(50, 42, 38), anchor="mm")
    for _ in range(420):          # carimbo falhado
        x, y = r.randint(40, 216), r.randint(30, 154)
        q.line((x, y, x + r.randint(1, 7), y), fill=(132, 101, 67))
    for x in (100, 101, 155, 156):
        q.line((x, 40, x, 145), fill=(136, 105, 70), width=2)
    im.paste(c, (640, 0))
    # cruz
    d.rectangle((896, 0, 1023, 127), fill=(214, 206, 188))
    d.rectangle((944, 18, 976, 110), fill=(168, 42, 34))
    d.rectangle((914, 48, 1006, 80), fill=(168, 42, 34))
    # jornal que embrulha
    d.rectangle((640, 192, 1023, 383), fill=(176, 168, 146))
    for col in range(5):
        for y in range(202, 378, 6):
            if r.random() < 0.9:
                d.line((648 + col * 75, y, 648 + col * 75 + r.randint(40, 66), y), fill=(118, 112, 98), width=2)
    d.rectangle((723, 214, 790, 262), fill=(104, 100, 90))
    # faixa de pano
    d.rectangle((0, 384, 1023, 527), fill=(196, 182, 146))
    for x in range(0, 1024, 3):
        k = r.randint(-7, 4)
        d.line((x, 384, x, 527), fill=(196 + k, 182 + k, 146 + k))
    f = TX.letra(MAO_, 128)
    x = 40
    for ch in "FELIZ ANO NOVO":
        d.text((x + r.randint(-2, 2), 380 + r.randint(-6, 6)), ch, font=f, fill=(150, 40, 36))
        x += d.textlength(ch, font=f) + 12
    for _ in range(9):
        a, b = r.randint(0, 1000), r.randint(384, 520)
        d.ellipse((a, b, a + r.randint(10, 50), b + r.randint(6, 26)), outline=(170, 150, 108), width=2)
    # etiquetas
    for t in ROTULOS:
        ls = t.split("|")
        nome = ls[-1] if t.startswith("RÉV") else ls[0]
        x, y, w, h = R[nome]
        k = r.randint(-12, 8)
        velha = nome != "deste ano"
        d.rectangle((x, y, x + w, y + h), fill=(212 + k, 200 + k, 168 + k) if velha else (236, 232, 218))
        cor_ = (40, 38, 52) if r.random() < 0.6 else (122, 34, 30)
        if len(ls) == 1:
            d.text((x + w / 2, y + h / 2), t, font=TX.letra(MAO_, 58 if len(t) < 9 else 48), fill=cor_, anchor="mm")
        else:
            d.text((x + w / 2, y + 30), ls[0], font=TX.letra(MAO_, 44), fill=cor_, anchor="mm")
            d.text((x + w / 2, y + 76), ls[1], font=TX.letra(MAO_, 38), fill=cor_, anchor="mm")
        d.rectangle((x, y, x + w, y + h), outline=(150, 136, 104), width=2)
    return im.filter(ImageFilter.GaussianBlur(0.5))


_arquivo = TX.arquivo


def arquivo(nome):
    if nome != "deposito.jpg":
        return _arquivo(nome)
    os.makedirs(TX.PASTA, exist_ok=True)
    c = os.path.join(TX.PASTA, nome)
    folha().save(c, quality=86)
    return c


TX.arquivo = arquivo


# ==================================================================== pecas soltas

def gira(q, a, b, c, g=0.0):
    """Quadro com origem em (a, b, c) de q, virado g radianos em volta do eixo B."""
    co, si = math.cos(g), math.sin(g)
    return Quadro(q.p(a, b, c), q.a * co - q.c * si, q.b, q.a * si + q.c * co)


def bloco(m, q, a, b, c, mat, tom=1.0, sem=""):
    """Caixa lisa em q; faces omitidas: a- a+ b- b+ c- c+."""
    p = [q.p(x, y, z) for x in a for y in b for z in c]
    f = {"a-": (0, 1, 3, 2), "a+": (4, 6, 7, 5), "b-": (0, 4, 5, 1), "b+": (2, 3, 7, 6), "c-": (0, 2, 6, 4), "c+": (1, 5, 7, 3)}
    m.peca(p, [i for k, i in f.items() if k not in sem.split()], mat, q.b, tom)


def tela(m, q, a0, a1, b0, b1, c, nome, tom=1.0, corte=(0, 0, 1, 1)):
    """Retangulo com um pedaco da folha de imagens."""
    x, y, w, h = R[nome]
    u0, u1 = (x + 1 + (w - 2) * corte[0]) / 1024, (x + 1 + (w - 2) * corte[2]) / 1024
    v0, v1 = 1 - (y + 1 + (h - 2) * corte[3]) / 1024, 1 - (y + 1 + (h - 2) * corte[1]) / 1024
    m.peca([q.p(a0, b0, c), q.p(a1, b0, c), q.p(a1, b1, c), q.p(a0, b1, c)], [(0, 1, 2, 3)], DEP, q.b, tom, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def seis(m, q, L, A, P, nome, tom, topo=True, r=None):
    """Caixa L x A x P (centro da base em q) com a folha nas faces."""
    r = r or m.rnd
    l, p = L / 2, P / 2
    def pedaco(w, h):
        w, h = min(1, w / 0.8), min(1, h / 0.8)
        a, b = r.uniform(0, 1 - w), r.uniform(0, 1 - h)
        return (a, b, a + w, b + h)
    for f, (w, h) in ((Quadro(q.o, q.a, q.b, q.c), (L, A)), (Quadro(q.o, -q.a, q.b, -q.c), (L, A)), (Quadro(q.o, -q.c, q.b, q.a), (P, A)), (Quadro(q.o, q.c, q.b, -q.a), (P, A))):
        tela(m, f, -w / 2, w / 2, 0, h, p if w == L and f.c.dot(q.a) ** 2 < 0.5 else l, nome, tuple(x * r.uniform(0.92, 1.0) for x in ((tom,) * 3 if not isinstance(tom, tuple) else tom)), pedaco(w, h))
    if topo:
        tela(m, Quadro(q.o, q.a, -q.c, q.b), -l, l, -p, p, A, nome, tom, pedaco(L, P))


def papelao(m, q, L, A, P, tom=1.0, rotulo=None, aberta=False, fita=True, amassa=0.0):
    """Caixa de papelao: fechada com fita, ou aberta com abas."""
    seis(m, q, L, A, P, "papelao", tom, not aberta)
    if rotulo:
        e = min(L * 0.40, 0.15)
        tela(m, gira(q, m.rnd.uniform(-0.02, 0.02), 0, 0), -e, e, A * 0.5 - e * 0.43, A * 0.5 + e * 0.43, P / 2 + 0.0015, rotulo)
    if aberta:
        # por dentro, escuro; as abas caem para fora
        fundo = 0.45 if not isinstance(tom, tuple) else 0.45
        for f, w, c in ((Quadro(q.o, -q.a, q.b, -q.c), L, P / 2), (Quadro(q.o, q.a, q.b, q.c), L, P / 2), (Quadro(q.o, -q.c, q.b, q.a), P, L / 2), (Quadro(q.o, q.c, q.b, -q.a), P, L / 2)):
            tela(m, f, -w / 2, w / 2, 0.02, A, -c + 0.004, "papelao", fundo, (0, 0, 0.6, 0.4))
        tela(m, Quadro(q.o, q.a, -q.c, q.b), -L / 2, L / 2, -P / 2, P / 2, A * 0.25, "papelao", 0.35, (0, 0, 0.5, 0.5))
        for f, w, c, ab in ((q, L, P / 2, 2.2), (Quadro(q.o, -q.a, q.b, -q.c), L, P / 2, 2.5), (Quadro(q.o, -q.c, q.b, q.a), P, L / 2, 1.9), (Quadro(q.o, q.c, q.b, -q.a), P, L / 2, 2.35)):
            h = P * 0.42
            dy, dc = math.cos(ab) * h, math.sin(ab) * h
            pts = [f.p(-w / 2, A, c), f.p(w / 2, A, c), f.p(w / 2 - 0.01, A + dy, c + dc), f.p(-w / 2 + 0.01, A + dy, c + dc)]
            uv = [(0.02, 0.98), (0.2, 0.98), (0.2, 0.9), (0.02, 0.9)]
            m.peca(pts, [(0, 1, 2, 3), (3, 2, 1, 0)], DEP, uv=uv, tom=0.95)
    elif fita:
        t = Quadro(q.o, q.a, -q.c, q.b)
        m.placa(t, -L / 2 - 0.001, L / 2 + 0.001, -0.025, 0.025, A + 0.0012, TIN, tom=cor("#b99a5e"))
        m.placa(q, -0.0, 0.0001, 0, 0.0001, 0, TIN) if False else None
        for f in (Quadro(q.o, -q.c, q.b, q.a), Quadro(q.o, q.c, q.b, -q.a)):
            m.placa(f, -0.025, 0.025, A - 0.06, A + 0.001, L / 2 + 0.0012, TIN, tom=cor("#b99a5e"))


def estante(m, q, L, P, H, ys, tom, trave=True, ferrugem=True):
    """Prateleira de aco: cantoneiras furadas, chapas dobradas, um X atras. q: chao, canto de tras; A ao longo, C para a frente."""
    e, t = 0.036, 0.003
    for a, sa in ((0, 1), (L, -1)):
        for c, sc in ((0, 1), (P, -1)):
            aa, cc = sorted((a, a + sa * e)), sorted((c, c + sc * t))
            bloco(m, q, aa, (0, H), cc, TIN, esc(tom, 0.95), "b-")
            aa, cc = sorted((a, a + sa * t)), sorted((c, c + sc * e))
            bloco(m, q, aa, (0, H), cc, TIN, esc(tom, 0.86), "b-")
            if sc < 0:                              # furos da frente
                for k in range(int(H / 0.17)):
                    m.placa(q, a + sa * 0.018 - 0.005, a + sa * 0.018 + 0.005, 0.10 + k * 0.17, 0.125 + k * 0.17, P + 0.0006, TIN, tom=esc(tom, 0.25))
    for y in ys:
        k = m.tom(0.12)
        bloco(m, q, (0.004, L - 0.004), (y - 0.032, y), (0.004, P - 0.004), TIN, esc(tom, 1.04 * k))
        if ferrugem:
            for _ in range(3):
                borrao(m, q, m.rnd.uniform(0.1, L - 0.1), y - 0.016, m.rnd.uniform(0.02, 0.09), 0.012, P - 0.0032, TIN, esc(FERRUGEM, m.rnd.uniform(0.7, 1.1)), 8, 0.3)
    if trave:
        for (a0, b0), (a1, b1) in (((0.02, ys[0]), (L - 0.02, ys[-1])), ((L - 0.02, ys[0]), (0.02, ys[-1]))):
            m.tubo([q.p(a0, b0, 0.006), q.p(a1, b1, 0.006)], 0.007, TIN, 4, tampas=False, tom=esc(tom, 0.7))


def dobrado(m, q, L, A, P, c, listra=None):
    """Pano dobrado: a frente mostra as dobras arredondadas."""
    n = max(1, round(A / 0.045))
    h = A / n
    for i in range(n):
        d = m.rnd.uniform(-0.008, 0.008)
        k = m.rnd.uniform(0.86, 1.0)
        s = P / 2 + d
        perfil = [(i * h, -P / 2), (i * h, s - h * 0.2), (i * h + h * 0.2, s), (i * h + h * 0.8, s), (i * h + h, s - h * 0.2), (i * h + h, -P / 2)]
        m.ext(q, "a", perfil, -L / 2 + m.rnd.uniform(0, 0.01), L / 2 - m.rnd.uniform(0, 0.01), TIN, tampas="-+", tom=esc(c if not listra or i % 2 else listra, k), liso=70)


def lata(m, q, r, h, c, faixa=None, alca=False):
    m.torno(q.o, [(0, h - 0.006), (r * 0.86, h - 0.006), (r * 0.9, h), (r, h), (r, h - 0.008), (r * 0.985, h - 0.012), (r * 0.985, 0.01), (r, 0.006), (r, 0)], TIN, 12, tom=c, liso=30)
    if faixa:
        m.torno(q.o, [(r * 0.99, h * 0.74), (r * 0.99, h * 0.24)], TIN, 12, tom=faixa)
    if alca:
        m.tubo([q.p(-r, h * 0.85, 0), q.p(-r * 0.8, h * 0.45, r * 0.62), q.p(0, h * 0.34, r * 1.03), q.p(r * 0.8, h * 0.45, r * 0.62), q.p(r, h * 0.85, 0)], 0.003, TIN, 4, tom=cor("#8a8a86"))


def lanterna(m, q, c, acesa=False):
    """Lanterna de mao deitada, a lente para +C."""
    e = q.c
    m.torno(q.p(0, 0.033, 0), [(0, 0.115), (0.024, 0.115), (0.033, 0.112), (0.033, 0.080), (0.020, 0.052), (0.018, -0.08), (0.016, -0.088), (0, -0.088)], TIN, 10, e, tom=c, liso=40)
    m.torno(q.p(0, 0.033, 0), [(0, 0.1165), (0.026, 0.1165)], "mat_lampada" if acesa else TIN, 10, e, tom=1.0 if acesa else cor("#9aa3a4"))
    bloco(m, q, (-0.006, 0.006), (0.050, 0.056), (-0.02, 0.012), TIN, cor("#a33a2c"))


def cadeiras(m, x, z, g, semente):
    """Par: uma em pe e outra de ponta-cabeca em cima do assento."""
    c = M.FEITOS["cadeira"][0]() if "cadeira" in M.FEITOS else CADEIRA()
    c = c[0] if isinstance(c, tuple) else c
    r = random.Random(semente)
    k = r.uniform(0.62, 0.85)
    for vira in (False, True):
        co, si = math.cos(g + r.uniform(-0.05, 0.05)), math.sin(g)
        vs = []
        for v in c.v:
            a, y, b = v
            if vira:
                y, b = 0.925 - y, -b - 0.02
                a = a * 1.0
            vs.append((x + a * co + b * si, y, z - a * si + b * co))
        base = len(m.v)
        m.v += [Vector(v) for v in vs]
        R_ = lambda n: Vector((n.x * co + n.z * si, n.y, -n.x * si + n.z * co))
        for f, n, uv, mt, t in zip(c.f, c.n, c.uv, c.m, c.t):
            n2 = [R_(Vector((w.x, -w.y, -w.z)) if vira else w) for w in n]
            m.f.append(tuple(base + i for i in f))
            m.n.append(n2)
            m.uv.append(uv)
            m.m.append(mt)
            m.t.append((t if not isinstance(t, tuple) else sum(t) / 3) * k)


# ==================================================================== a casca

class Deposito(K.Servico):
    ALTURA, BARRA = 2.9, 1.05
    TINTA, CLARO = cor("#6f776d"), cor("#a39e8c")

    def mancha(self, v):
        r = 0.0
        for x, z, a, k in ((5.0, -10.6, 0.9, 0.30), (9.4, -13.2, 0.8, 0.10), (4.7, -13.6, 0.6, 0.24), (7.4, -11.0, 0.5, 0.18)):
            d = math.hypot(v.x - x, v.z - z) / (a * (1 + 0.3 * K.onda3(v.x * 2, 5, v.z * 2)))
            r = max(r, k * max(0.0, 1.25 - d) if d < 1.25 else 0)
        # o caminho de quem entra e sai fica mais claro; o resto tem poeira
        return r + 0.10 * min(1.0, abs(v.z + 11.95) / 1.2) * (1 if v.x > 7.5 else 0.6)

    def gastar(self):
        super().gastar()

        def escorre(v):
            """Infiltracao que desce do canto sudoeste e da janela."""
            k = 1.0
            for x, z, l in ((4.6, Z1, 0.7), (X0, -10.8, 0.6), (6.05, Z0, 0.75), (10.6, Z1, 0.4)):
                d = math.hypot(v.x - x, v.z - z)
                if d < l and v.y > 0.4:
                    k = min(k, 1 - 0.42 * (1 - d / l) * min(1, (v.y - 0.2) / 1.6) * (0.7 + 0.3 * K.onda3(v.x * 3, v.y, v.z * 3)))
            return (k, k * 0.985, k * 0.94)
        m = self.parede                      # segunda mao de sujeira, por cima da umidade
        for k, fc in enumerate(m.f):
            for i, p in enumerate(fc):
                m.ao[k][i] = tuple(x * y for x, y in zip(m.ao[k][i], escorre(m.v[p])))


def casca():
    c = Deposito("deposito", X0, X1, Z0, Z1, [K.Vao("l", *PORTA, 0, 2.1, "livre"), K.Vao("n", *FUNDOS, 0, 2.1, "livre")], (), dict.fromkeys("nsol", 0.15), 511)
    c.montar()
    v = c.vigas
    # janelinha no alto da parede norte, fechada com tabuas pregadas
    q = c.q["n"][0]
    a0, a1, b0, b1 = 1.45, 2.45, 2.16, 2.62
    v.moldura(q, a0 - 0.05, a1 + 0.05, b0 - 0.05, b1 + 0.05, [(0, 0), (0, 0.028), (0.05, 0.028), (0.05, 0.002)], TIN, tom=cor("#5a5347"), liso=20)
    v.placa(q, a0, a1, b0, b1, 0.003, TIN, tom=cor("#0b0d10"))
    for k, (y, g, cc) in enumerate(((2.215, 0.02, "#6e5a43"), (2.345, -0.035, "#7b664b"), (2.50, 0.028, "#665340"))):
        t = Quadro(q.p((a0 + a1) / 2, y, 0.030), (math.cos(g), math.sin(g), 0), (-math.sin(g), math.cos(g), 0), (0, 0, 1))
        v.caixa(t, (-0.60 + 0.03 * k, 0.61), (-0.052, 0.052), (0, 0.018), TIN, 0.003, segs=2, tom=cor(cc))
        for a in (-0.545, 0.54):
            for b in (-0.022, 0.02):
                v.torno(t.p(a, b, 0.018), [(0, 0.002), (0.006, 0.0)], TIN, 5, t.c, tom=cor("#2c2a28"))
    # eletroduto, interruptor ao lado da porta e a tomada que nao existe
    v.tubo([(10.985, 1.35, -11.32), (10.985, 2.885, -11.32), (8.35, 2.885, -11.32), (8.35, 2.885, -11.95)], 0.011, TIN, 6, tom=cor("#8a8a80"))
    v.caixa(c.q["l"][0], (2.635, 2.725), (1.19, 1.33), (0, 0.03), TIN, 0.006, eixo="b", tom=cor("#b9b29a"))
    v.caixa(c.q["l"][0], (2.665, 2.695), (1.235, 1.285), (0.03, 0.038), TIN, 0.003, eixo="b", tom=cor("#d8d2bd"))
    # chao: o risco dos pes da estante dos fundos, de tanto arrastar
    for z, l in ((-13.52, 0.022), (-13.885, 0.018)):
        for k in range(3):
            dz = 0.018 * (k - 1)
            x0, x1 = 7.62 + 0.13 * k, 10.12 - 0.2 * k
            pts = [(x0 + (x1 - x0) * i / 10, z + dz + 0.010 * math.sin(i * 1.3 + k)) for i in range(11)]
            vs = [(x, 0.0016 + 0.0004 * k, zz + s * l * (0.35 if k != 1 else 0.6) * (1 if 0 < i < 10 else 0.2)) for i, (x, zz) in enumerate(pts) for s in (1, -1)]
            v.peca(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(10)], TIN, (1, 0, 0), cor("#9d9a90") if k == 1 else cor("#77746c"))
    return c


# ==================================================================== as coisas

CORES_FESTA = ["#a8342c", "#c79a2c", "#3b6b52", "#2f5476", "#8b4a78"]


def enfeite(m, pts, n, tam=0.075):
    """Cordao de bandeirinhas desbotadas."""
    m.tubo(pts, 0.002, TIN, 3, tampas=False, tom=cor("#8d8672"))
    seg = [(Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:])]
    tot = sum(seg)
    for k in range(n):
        d, i = tot * (k + 0.5) / n, 0
        while d > seg[i]:
            d -= seg[i]
            i += 1
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        u = (b - a).normalized()
        p = a + u * d
        w = Vector((0, -1, 0)) + Vector((m.rnd.uniform(-.25, .25), 0, m.rnd.uniform(-.25, .25)))
        c = esc(cor(CORES_FESTA[k % 5]), m.rnd.uniform(0.6, 0.85))
        v = [p - u * tam * 0.5, p + u * tam * 0.5, p + w * tam * 1.25]
        m.peca(v, [(0, 1, 2), (2, 1, 0)], TIN, tom=c)


def estante_festa():
    """Parede sul: um reveillon por caixa."""
    m = Malha("estante_festa", semente=521)
    q = Quadro((7.20, 0, Z1), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    ys = (0.14, 0.76, 1.38, 2.0)
    for k in (0, 1):
        estante(m, gira(q, 1.16 * k, 0, 0.02), 1.14, 0.46, 2.16, ys, cor("#6b777c"))
    P = lambda a, y, c=0.26, g=0.0: gira(q, a, ys[y], c, g)
    papelao(m, P(0.30, 2), 0.44, 0.34, 0.38, 0.86, "98 / 99")
    papelao(m, P(0.82, 2, g=0.06), 0.46, 0.30, 0.36, 0.92, "03 / 04")
    papelao(m, P(1.46, 2, g=-0.05), 0.42, 0.36, 0.38, 0.90, "11 / 12")
    papelao(m, P(1.97, 2), 0.46, 0.31, 0.38, 1.0, "17 / 18")
    papelao(m, P(0.34, 1, 0.27, 0.05), 0.50, 0.32, 0.38, 1.06, "deste ano")
    papelao(m, P(0.88, 1), 0.38, 0.38, 0.36, 0.95, "CONFETE", True)
    for k in range(26):             # confete transbordando
        a, c = 0.88 + m.rnd.gauss(0, 0.13), 0.30 + m.rnd.uniform(-0.05, 0.16)
        borrao(m, Quadro(q.p(a, ys[1] + 0.002 + k * 0.0002, c), q.a, -q.c, q.b), 0, 0, 0.009, 0.009, 0, TIN, esc(cor(CORES_FESTA[k % 5]), 0.95), 5, 0.1)
    papelao(m, P(1.50, 1, 0.25), 0.52, 0.26, 0.36, 0.84, None)
    papelao(m, gira(q, 1.52, ys[1] + 0.26, 0.25, 0.1), 0.40, 0.20, 0.32, 0.93, "VELAS")
    # embaixo, o papelao molhado cedeu
    papelao(m, P(1.98, 0, 0.25, 0.1), 0.48, 0.34, 0.36, (0.60, 0.55, 0.50))
    trapo(m, *sorted((q.p(1.70, 0, 0).x, q.p(2.28, 0, 0).x)), 0.146, *sorted((q.p(0, 0, 0.10).z, q.p(0, 0, 0.50).z)), 0.09, TIN, cor("#4d3f2f"))
    papelao(m, P(0.32, 0), 0.50, 0.40, 0.38, 0.88)
    papelao(m, P(0.86, 0, 0.25, -0.08), 0.44, 0.33, 0.36, 0.80, "CORDAS")
    papelao(m, P(1.44, 0), 0.40, 0.42, 0.38, 0.92)
    # em cima: chapeuzinhos de cone, faixa enrolada e um globo de lampada
    for a, c, cc, d in ((0.18, 0.22, "#a8342c", 0), (0.36, 0.30, "#2f5476", 0), (0.30, 0.14, "#c79a2c", 0)):
        m.torno(q.p(a, ys[3], c), [(0, 0.20), (0.012, 0.185), (0.075, 0.004), (0.082, 0.0)], TIN, 10, tom=esc(cor(cc), 0.8))
    m.tubo([q.p(0.62, ys[3] + 0.055, 0.22), q.p(1.08, ys[3] + 0.055, 0.25)], 0.055, TIN, 10, tom=cor("#b7a985"))
    m.tubo([q.p(1.30, ys[3] + 0.07, 0.24), q.p(2.24, ys[3] + 0.07, 0.24)], 0.07, TIN, 10, tom=cor("#8d8060"))
    enfeite(m, [q.p(-0.02, 2.13, 0.47), q.p(0.45, 1.86, 0.52), q.p(1.14, 2.12, 0.49), q.p(1.7, 1.90, 0.52), q.p(2.30, 2.13, 0.47)], 19)
    return m, [((4.86, 7.22), (0, 2.16), (Z1 - 0.5, Z1))]


def estante_roupa():
    """Parede oeste: cama, luz e socorro."""
    m = Malha("estante_roupa", semente=523)
    q = Quadro((X0 + 0.02, 0, -11.02), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    ys = (0.14, 0.74, 1.30, 1.84)
    L = 2.10
    for k in (0, 1):
        estante(m, gira(q, 1.06 * k, 0, 0), 1.04, 0.45, 2.05, ys, cor("#76766a"))
    branco, amar = cor("#c9c0a4"), cor("#b3a57c")
    for y, l in ((3, ((0.24, 0.20), (0.76, 0.14), (1.32, 0.18), (1.84, 0.10))), (2, ((1.34, 0.30), (1.86, 0.24)))):
        for a, h in l:
            dobrado(m, gira(q, a, ys[y], 0.23, m.rnd.uniform(-0.04, 0.04)), 0.44, h, 0.36, branco if (a * 10) % 3 > 1 else amar)
    papelao(m, gira(q, 1.60, ys[2] + 0.30, 0.2), 0.01, 0.01, 0.01, 1.0) if False else None
    for a, h, c, l in ((0.30, 0.34, "#7a3b34", "#c2b48e"), (0.82, 0.26, "#3f5a4b", None), (1.86, 0.36, "#54628a", "#a9a48e")):
        dobrado(m, gira(q, a, ys[0], 0.23, m.rnd.uniform(-0.05, 0.05)), 0.46, h, 0.38, cor(c), cor(l) if l else None)
    papelao(m, gira(q, 1.34, ys[0], 0.24, 0.07), 0.42, 0.36, 0.36, 0.9, "LENÇÓIS")
    # lanternas em fila; a do meio tem o seu proprio no
    for k, c in enumerate(("#2b2d30", "#b8952a", None, "#2b2d30", "#7a2f28")):
        if c:
            lanterna(m, gira(q, 0.14 + 0.155 * k, ys[2], 0.30, m.rnd.uniform(-0.12, 0.12)), cor(c))
    # caixa de pilhas, velas em pe e a maleta de socorro
    bloco(m, gira(q, 0.90, ys[2], 0.26, 0.1), (-0.06, 0.06), (0, 0.10), (-0.09, 0.09), TIN, cor("#a07f2c"))
    bloco(m, gira(q, 0.90, ys[2], 0.26, 0.1), (-0.061, 0.061), (0.03, 0.07), (-0.0905, 0.0905), TIN, cor("#2a2a2c"))
    s = gira(q, 0.36, ys[1], 0.24, 0.05)
    m.caixa(s, (-0.20, 0.20), (0, 0.24), (-0.11, 0.11), TIN, 0.02, tom=cor("#cfc8b2"))
    tela(m, s, -0.075, 0.075, 0.05, 0.20, 0.1112, "cruz")
    m.tubo([s.p(-0.05, 0.24, 0), s.p(-0.05, 0.27, 0), s.p(0.05, 0.27, 0), s.p(0.05, 0.24, 0)], 0.007, TIN, 5, tom=cor("#7d7768"))
    for a in (0.70, 0.75, 0.80, 0.86, 0.72, 0.83):
        c, h = 0.18 + m.rnd.uniform(0, 0.14), m.rnd.uniform(0.09, 0.22)
        m.torno(q.p(a, ys[1], c), [(0, h + 0.012), (0.002, h + 0.01), (0.002, h), (0.011, h - 0.002), (0.0125, 0)], TIN, 7, tom=cor("#cdbf9a"))
    # perdidos: a caixa aberta
    p = gira(q, 1.55, ys[1], 0.25, -0.06)
    papelao(m, p, 0.56, 0.24, 0.38, 1.0, "PERDIDOS", True)
    return m, [((X0, X0 + 0.48), (0, 2.05), (-13.14, -11.02))]


def perdidos():
    """O que os hospedes esqueceram, saindo da caixa."""
    m = Malha("perdidos", semente=525)
    q = gira(Quadro((X0 + 0.02, 0, -11.02), (0, 0, -1), (0, 1, 0), (1, 0, 0)), 1.55, 0.74, 0.25, -0.06)
    trapo(m, *sorted((q.o.x - 0.15, q.o.x + 0.17)), q.o.y + 0.13, *sorted((q.o.z - 0.25, q.o.z + 0.02)), 0.13, TIN, cor("#4f6d7a"))     # cachecol
    # urso sem um olho
    u = q.p(0.15, 0.17, 0.02)
    pelo = cor("#8a6440")
    for d, r in (((0, 0.05, 0), 0.062), ((0, 0.135, 0.01), 0.050), ((-0.036, 0.178, 0.0), 0.018), ((0.036, 0.178, 0.0), 0.018), ((0, 0.125, 0.052), 0.020)):
        k = Vector((q.a * d[0] + q.b * d[1] + q.c * d[2])) + u
        m.torno(k, [(r * math.sin(math.pi * i / 5), r * math.cos(math.pi * i / 5)) for i in range(6)], TIN, 8, tom=pelo if r != 0.020 else esc(pelo, 1.25))
    m.torno(u + q.a * 0.018 + q.b * 0.148 + q.c * 0.057, [(0, 0.003), (0.006, 0)], TIN, 6, q.c, tom=PRETO)
    # guarda-chuva e um pe de sapato
    m.tubo([q.p(-0.23, 0.10, -0.08), q.p(-0.27, 0.40, 0.05)], [0.022, 0.012], TIN, 7, tom=cor("#27313f"))
    m.tubo([q.p(-0.27, 0.40, 0.05), q.p(-0.28, 0.46, 0.075), q.p(-0.30, 0.48, 0.085), q.p(-0.32, 0.455, 0.08)], 0.007, TIN, 5, tom=cor("#6b4326"))
    # saco plastico com etiqueta de data
    s = gira(q, -0.05, 0.20, 0.10, 0.2)
    fofo_q(m, s, (-0.09, 0.09), (0, 0.10), (-0.05, 0.06), cor("#a9b2ac"))
    m.placa(s, -0.035, 0.035, 0.03, 0.075, 0.0665, TIN, tom=cor("#ded6bc"))
    return m


def fofo_q(m, q, a, b, c, tom):
    n = 9
    ce, r = ((a[0] + a[1]) / 2, (c[0] + c[1]) / 2), ((a[1] - a[0]) / 2, (c[1] - c[0]) / 2)
    vs = []
    for y, k in ((b[0], 0.75), (b[0] + (b[1] - b[0]) * 0.35, 1.0), (b[0] + (b[1] - b[0]) * 0.75, 0.8), (b[1], 0.2)):
        for i in range(n):
            t = math.tau * i / n
            d = k * m.rnd.uniform(0.9, 1.08)
            vs.append(q.p(ce[0] + r[0] * d * math.cos(t), y, ce[1] - r[1] * d * math.sin(t)))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]
    m.peca(vs, fs + [tuple(range(3 * n, 4 * n))], TIN, tom=tom, liso=70)


def estante_meio():
    """No meio da sala, aberta dos dois lados: ferragem, tinta, lampadas."""
    m = Malha("estante_meio", semente=527)
    q = Quadro((5.92, 0, -12.36), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    ys = (0.14, 0.72, 1.28, 1.80)
    estante(m, q, 1.60, 0.50, 1.98, ys, cor("#5d6a60"), trave=False)
    # lampadas de rosca errada (virada para o sul) e latas de tinta
    papelao(m, gira(q, 0.36, ys[2], 0.27, 0.04), 0.52, 0.22, 0.36, 0.95, "LÂMPADAS", True)
    for k in range(9):
        a, c = 0.18 + 0.045 * k, 0.17 + 0.05 * (k % 4)
        m.torno(q.p(a, ys[2] + 0.13 + 0.02 * (k % 3), c), [(0, 0.115), (0.02, 0.108), (0.031, 0.085), (0.029, 0.06), (0.015, 0.03), (0.014, 0)], TIN, 7, (0.2 * math.sin(k), 1, 0.2 * math.cos(k * 2)), tom=cor("#c9c4b0") if k % 4 else cor("#4a4640"))
    for a, c, r, h, cc, f in ((0.86, 0.16, 0.085, 0.19, "#8d8d88", "#a8432e"), (1.06, 0.30, 0.085, 0.19, "#8d8d88", "#3a5a6e"), (1.28, 0.18, 0.085, 0.19, "#87857c", "#c9bfa0"), (1.45, 0.34, 0.055, 0.12, "#8d8d88", "#4c6b45")):
        lata(m, gira(q, a, ys[2], c, m.rnd.uniform(0, 6)), r, h, cor(cc), cor(f), True)
    for a, c, r, h, cc, f in ((0.20, 0.25, 0.14, 0.34, "#7f7f7a", "#c9bfa0"), (0.55, 0.22, 0.14, 0.34, "#77766e", "#8a3b2c")):
        lata(m, gira(q, a, ys[0], c, m.rnd.uniform(0, 6)), r, h, cor(cc), cor(f), True)
    # rolos de corda e mangueira
    for a, y, c, r, t, cc in ((1.20, ys[0], 0.25, 0.15, 0.018, "#a08a5c"), (1.20, ys[0] + 0.036, 0.25, 0.14, 0.018, "#96814f"), (1.20, ys[0] + 0.072, 0.25, 0.145, 0.018, "#a08a5c")):
        m.tubo([q.p(a + r * math.cos(math.tau * i / 12), y + 0.018, c + r * math.sin(math.tau * i / 12)) for i in range(12)], t, TIN, 5, fechado=True, tom=cor(cc))
    # caixa de ferramentas aberta, rolos de fita, luvas
    t = gira(q, 0.42, ys[1], 0.25, -0.08)
    m.caixa(t, (-0.24, 0.24), (0, 0.15), (-0.12, 0.12), TIN, 0.006, tom=cor("#7c2f26"))
    m.tubo([t.p(-0.20, 0.15, 0), t.p(-0.20, 0.24, 0), t.p(0.20, 0.24, 0), t.p(0.20, 0.15, 0)], 0.008, TIN, 5, tom=cor("#5c5b56"))
    for k, a in enumerate((0.86, 0.90)):
        m.torno(q.p(a, ys[1] + 0.045 * k, 0.24), [(0.034, 0.045), (0.052, 0.045), (0.052, 0.0), (0.034, 0.0), (0.034, 0.045)], TIN, 12, tom=cor(("#7d7d78", "#a08a4c")[k]))
    trapo(m, q.p(1.0, 0, 0).x, q.p(1.32, 0, 0).x, ys[1] + 0.002, q.p(0, 0, 0.12).z, q.p(0, 0, 0.40).z, 0.05, TIN, cor("#b8a274"))
    papelao(m, gira(q, 1.40, ys[1], 0.25, 0.1), 0.28, 0.24, 0.34, 0.85)
    # em cima, uma mala e um cesto
    s = gira(q, 0.42, ys[3], 0.26, 0.12)
    m.caixa(s, (-0.32, 0.32), (0, 0.19), (-0.21, 0.21), TIN, 0.02, tom=cor("#5b3a24"))
    for a in (-0.2, 0.2):
        bloco(m, s, (a - 0.014, a + 0.014), (0.002, 0.193), (-0.213, 0.213), TIN, cor("#392317"))
    return m, [((5.92, 7.52), (0, 1.98), (-12.36, -11.86))]


def bancada():
    """Parede norte: bancada velha com morsa e o quadro das ferramentas, com o contorno das que sumiram."""
    m = Malha("bancada", semente=529)
    q = Quadro((5.05, 0, Z0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    L, w = 1.85, cor("#5e4a35")
    for k in range(3):
        m.caixa(q, (0, L), (0.82, 0.865), (0.02 + 0.155 * k, 0.17 + 0.155 * k), TIN, 0.004, segs=3, tom=esc(w, m.rnd.uniform(0.85, 1.1)))
    for a in (0.05, L - 0.12):
        for c in (0.04, 0.38):
            bloco(m, q, (a, a + 0.07), (0, 0.82), (c, c + 0.07), TIN, esc(w, 0.7))
        bloco(m, q, (a + 0.01, a + 0.06), (0.18, 0.24), (0.11, 0.38), TIN, esc(w, 0.65))
    bloco(m, q, (0.12, L - 0.12), (0.18, 0.205), (0.05, 0.44), TIN, esc(w, 0.6))
    # morsa
    v = q.p(L - 0.34, 0.865, 0.34)
    g = Quadro(v)
    fe = cor("#3e4a4c")
    m.caixa(g, (-0.05, 0.05), (0, 0.07), (-0.07, 0.07), TIN, 0.008, tom=fe)
    m.caixa(g, (-0.07, 0.07), (0.07, 0.13), (-0.03, 0.0), TIN, 0.005, tom=fe)
    m.caixa(g, (-0.07, 0.07), (0.06, 0.13), (0.03, 0.07), TIN, 0.005, tom=fe)
    m.tubo([g.p(0, 0.05, 0.05), g.p(0, 0.05, 0.17)], 0.011, TIN, 6, tom=cor("#8a8a86"))
    m.tubo([g.p(-0.08, 0.05, 0.16), g.p(0.08, 0.05, 0.16)], 0.005, TIN, 5, tom=cor("#8a8a86"))
    # quadro de chapa perfurada (sem os furos um a um) com contornos
    b = Quadro((5.10, 1.12, Z0 + 0.004))
    m.caixa(b, (0, 1.25), (0, 0.88), (0, 0.014), TIN, 0.003, segs=3, tom=cor("#6f6750"))
    for i in range(1, 12):
        for j in range(1, 8):
            m.placa(b, i * 0.104 - 0.004, i * 0.104 + 0.004, j * 0.11 - 0.004, j * 0.11 + 0.004, 0.0146, TIN, tom=cor("#2c2a22"))
    def martelo(x, y, c, tom_cabo, tom_cab):
        bloco(m, b, (x - 0.012, x + 0.012), (y - 0.26, y), (0.015, 0.015 + c), TIN, tom_cabo, "c-")
        bloco(m, b, (x - 0.055, x + 0.045), (y - 0.01, y + 0.03), (0.015, 0.015 + c * 1.3), TIN, tom_cab, "c-")
    sombra = cor("#2c281f")
    martelo(0.14, 0.70, 0.022, cor("#8a6237"), cor("#6b6d6c"))
    martelo(0.32, 0.70, 0.0012, sombra, sombra)                       # so o contorno
    # serrote
    s = lambda pts, c, t: m.peca([b.p(x, y, c) for x, y in pts], [tuple(range(len(pts)))], TIN, tom=t)
    s([(0.50, 0.62), (0.94, 0.55), (0.94, 0.60), (0.50, 0.75)], 0.018, cor("#8f918d"))
    m.caixa(b, (0.44, 0.53), (0.60, 0.77), (0.015, 0.037), TIN, 0.006, tom=cor("#6a4527"))
    # chaves de boca: tres no lugar, duas so no contorno
    for k in range(5):
        x, h, some = 0.50 + 0.085 * k, 0.16 + 0.02 * k, k in (1, 4)
        c, t = (0.016, sombra) if some else (0.024, cor("#86888a"))
        m.placa(b, x - 0.008, x + 0.008, 0.20, 0.20 + h, c, TIN, tom=t)
        for y in (0.19, 0.20 + h):
            m.torno(b.p(x, y + 0.004, 0.015), [(0, c - 0.0145), (0.020, c - 0.0145), (0.020, 0)], TIN, 7, b.c, tom=t)
    # alicate no contorno, e uma lanterna de cabeca pendurada
    s([(0.12, 0.12), (0.16, 0.12), (0.19, 0.30), (0.17, 0.38), (0.13, 0.38), (0.11, 0.30)], 0.0162, sombra)
    # potes de parafuso em cima da bancada
    for k in range(5):
        lata(m, gira(q, 0.16 + 0.12 * k, 0.865, 0.11 + 0.02 * (k % 2), k), 0.042, 0.10 + 0.01 * (k % 3), cor(("#8d6b2c", "#7b7b76", "#4c6b6e", "#8a3b2c", "#7b7b76")[k]))
    # debaixo da bancada: galao e jornal amarrado
    for k in range(5):
        seis(m, gira(q, 0.62, 0.205 + 0.055 * k, 0.25, m.rnd.uniform(-0.1, 0.1)), 0.42, 0.053, 0.30, "jornal", 0.72 + 0.05 * (k % 3))
    lata(m, gira(q, 1.35, 0.205, 0.25), 0.13, 0.32, cor("#6d6f58"), None, True)
    return m, [((5.05, 6.90), (0, 0.87), (Z0, Z0 + 0.50))]


def caixote():
    """Canto noroeste: caixote de madeira com o carimbo P-2, tampa solta."""
    m = Malha("caixote", semente=531)
    q = gira(Quadro((4.60, 0, -13.62)), 0, 0, 0, 0.05)
    L, A, P = 0.72, 0.50, 0.50
    seis(m, q, L, A, P, "tabua", 0.88, False)
    tela(m, q, -0.21, 0.21, 0.10, 0.42, P / 2 + 0.0125, "p2")
    for a in (-L / 2 + 0.03, L / 2 - 0.03):         # sarrafos
        for s in (1, -1):
            f = q if s > 0 else Quadro(q.o, -q.a, q.b, -q.c)
            m.caixa(f, (a - 0.03, a + 0.03), (0, A), (P / 2, P / 2 + 0.018), TIN, 0.003, eixo="b", tom=cor("#7d5f3e"))
    # por dentro: palha, valvulas e papeis inchados de agua
    for f, w, c in ((Quadro(q.o, -q.a, q.b, -q.c), L, P / 2), (Quadro(q.o, q.a, q.b, q.c), L, P / 2), (Quadro(q.o, -q.c, q.b, q.a), P, L / 2), (Quadro(q.o, q.c, q.b, -q.a), P, L / 2)):
        tela(m, f, -w / 2, w / 2, 0.2, A, -c + 0.012, "tabua", 0.45)
    trapo(m, q.o.x - 0.35, q.o.x + 0.35, 0.30, q.o.z - 0.24, q.o.z + 0.24, 0.07, TIN, cor("#8b7440"))
    for k in range(4):
        seis(m, gira(q, 0.14, 0.355 + 0.012 * k, 0.02, 0.2 + 0.12 * k), 0.24, 0.011, 0.30, "jornal", 0.85)
    for a, c, g in ((-0.20, 0.08, 0.6), (-0.10, -0.08, 2.0), (-0.25, -0.10, 1.2)):       # valvulas de radio
        e = Vector((math.cos(g), 0.25, math.sin(g)))
        m.torno(q.p(a, 0.375, c), [(0, 0.075), (0.012, 0.07), (0.017, 0.055), (0.017, 0.0)], TIN, 8, e, tom=cor("#aebbb8"))
        m.torno(q.p(a, 0.375, c), [(0.019, 0.0), (0.019, -0.025), (0, -0.027)], TIN, 8, e, tom=cor("#2b2623"))
    # tampa encostada
    t = Quadro((4.98, 0.0, -13.94), (1, 0, 0), Vector((0, math.cos(0.2), -math.sin(0.0) + 0)).normalized(), (0, 0, 1)) if False else gira(Quadro((4.62, 0, -13.955)), 0, 0, 0)
    tela(m, t, -0.36, 0.36, 0.52, 1.02, 0.012, "tabua", 0.8)
    bloco(m, t, (-0.36, 0.36), (0.52, 1.02), (0, 0.0115), TIN, cor("#6b5135"), "c+")
    return m, [((4.22, 4.99), (0, 0.52), (-13.90, -13.35))]


def canto_festa():
    """Sudeste e sul: cadeiras, faixa enrolada, arvore no plastico e os numeros grandes do letreiro."""
    m = Malha("canto_festa", semente=533)
    # numeros de madeira com lampadas: 1 9 9 9 encostados; o primeiro 9 esta caido
    def digito(q, d, h, c):
        l = h * 0.52
        e = h * 0.15
        bar = {"1": [("v", 0.5, 0, 1)], "9": [("h", 0, 0, 1), ("h", 0.5, 0, 1), ("h", 1, 0, 1), ("v", 0, 0.5, 1), ("v", 1, 0, 1)]}[d]
        for t, p, u, w in bar:
            if t == "v":
                a = (l - e) * p
                m.caixa(q, (a, a + e), (u * h, w * h), (0, 0.05), TIN, 0.004, eixo="b", segs=2, tom=c)
                pts = [(a + e / 2, u * h + e / 2 + (w - u) * (h - e) * k / 4) for k in range(5)]
            else:
                b = (h - e) * p
                m.caixa(q, (0, l), (b, b + e), (0.0008, 0.0492), TIN, 0.004, tom=c)
                pts = [(e / 2 + (l - e) * k / 3, b + e / 2) for k in range(1, 3)]
            for a, b in pts:
                falta = m.rnd.random() < 0.3
                m.torno(q.p(a, b, 0.05), [(0, 0.004), (0.014, 0.003)] if falta else [(0, 0.030), (0.012, 0.024), (0.014, 0.010), (0.010, 0)], TIN, 6, q.c, tom=cor("#241f1b") if falta else cor("#d2c49a"))
    base = Quadro((8.72, 0, Z1 - 0.22), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    inc = 0.20
    enc = lambda a, g: Quadro(base.p(a, 0, 0), base.a, Vector(base.b) * math.cos(g) - Vector(base.c) * math.sin(g), Vector(base.c) * math.cos(g) + Vector(base.b) * math.sin(g))
    digito(enc(0.02, inc), "1", 0.92, cor("#b4a88a"))
    digito(enc(0.52, inc * 1.02), "9", 0.92, cor("#a89b7c"))
    digito(enc(1.02, inc * 0.98), "9", 0.92, cor("#b4a88a"))
    # arvore de natal desmontada, embrulhada em plastico, de pe no canto
    x, z = 7.46, Z1 - 0.20
    m.torno((x, 0, z), [(0, 2.10), (0.03, 2.05), (0.10, 1.85), (0.135, 1.3), (0.15, 0.7), (0.14, 0.12), (0.05, 0.0)], TIN, 9, tom=cor("#3d4a3e"))
    for y, r in ((0.5, 0.152), (1.0, 0.147), (1.55, 0.125)):
        m.torno((x, y, z), [(r, 0.02), (r * 1.03, 0.01), (r, 0)], TIN, 9, tom=cor("#a39768"))
    # cadeiras
    for k, (cx, cz, g) in enumerate(((9.12, -10.48, math.pi), (9.62, -10.46, math.pi + 0.06), (10.12, -10.49, math.pi - 0.05), (9.40, -11.02, 0.1))):
        if k < 3:
            cadeiras(m, cx, cz, g, 40 + k)
    # balde de tubos ao lado da porta
    lata(m, Quadro((10.72, 0, -10.62)), 0.15, 0.36, cor("#59676b"))
    m.torno((10.72, 0, -10.62), [(0.135, 0.361), (0, 0.10)], TIN, 12, tom=cor("#1c1f20"))
    for dx, dz, ix, iz, h, c in ((-0.05, 0.03, -0.10, 0.10, 0.95, "#8c7350"), (0.05, -0.02, 0.10, 0.05, 1.10, "#7b6546"), (0.0, 0.06, 0.03, 0.16, 0.86, "#a08d68")):
        p0, p1 = Vector((10.72 + dx, 0.08, -10.62 + dz)), Vector((10.72 + dx + ix, h, -10.62 + dz + iz))
        m.tubo([p0, p1], 0.032, TIN, 9, tom=cor(c))
        if h > 1:                                 # a etiqueta, virada para a sala
            u = (p1 - p0).normalized()
            n = Vector((-0.8, 0, -0.6))
            n = (n - u * n.dot(u)).normalized()
            e = Quadro(p0.lerp(p1, 0.80), u.cross(n) * 1.0, u, n)
            tela(m, e, -0.028, 0.028, -0.10, 0.10, 0.0335, "PLANTA", corte=(0, 0, 1, 1)) if False else tela(m, Quadro(e.o, -e.b, e.a, e.c), -0.075, 0.075, -0.030, 0.030, 0.034, "PLANTA")
    # vassoura e rodo no canto nordeste
    for x, z, c, l in ((10.93, -13.72, "#7a5a36", 0.14), (10.92, -13.45, "#5b6f78", 0.17)):
        m.tubo([(x - 0.10, 0.10, z), (x, 1.42, z)], 0.011, TIN, 6, tom=cor(c))
        simples(m, (x - 0.15, x - 0.07), (0.0, 0.10), (z - l, z + l), TIN, cor("#8d7a4a") if l < 0.15 else cor("#2e3032"))
    # extintor na parede leste
    e = (10.90, 0.62, -12.98)
    m.torno(e, [(0, 0.46), (0.022, 0.455), (0.022, 0.42), (0.060, 0.395), (0.075, 0.35), (0.075, 0.02), (0.06, 0), (0, 0)], TIN, 12, tom=cor("#8f2a22"))
    m.tubo([(10.90, 1.06, -12.98), (10.84, 1.09, -12.98), (10.80, 0.95, -12.96), (10.815, 0.75, -12.95)], 0.010, TIN, 5, tom=PRETO)
    simples(m, (10.93, 10.998), (0.85, 0.90), (-13.05, -12.91), TIN, cor("#555048"))
    return m, [((8.80, 10.40), (0, 1.4), (-10.80, Z1)), ((7.16, 8.76), (0, 1.0), (-10.52, Z1)), ((10.56, 10.88), (0, 0.9), (-10.80, -10.45))]


def faixa():
    """Faixa de pano pendurada no alto, atravessada, com uma ponta solta."""
    m = Malha("faixa", semente=535)
    n = 14
    p0, p1 = Vector((7.75, 2.66, -13.0)), Vector((10.2, 2.52, -10.9))
    x, y, w, h = R["faixa"]
    vs, uv = [], []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t) - Vector((0, 0.34 * 4 * t * (1 - t) * 0.6, 0))
        for k in (1, 0):
            o = 0.03 * math.sin(i * 1.4 + k)
            vs.append(p + Vector((o, -0.34 * (1 - k) - 0.03 * math.sin(i * 0.9) * (1 - k), o)))
            uv.append(((x + 2 + (w - 4) * t) / 1024, 1 - (y + 2 + (h - 4) * (1 - k)) / 1024))
    # le-se de quem entra pela porta (leste): espelha o U
    uv = [(((2 * x + w) / 1024) - u, v) for u, v in uv]
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
    m.peca(vs, fs + [f[::-1] for f in fs], DEP, uv=uv, liso=80, tom=0.85)
    for p in (p0, p1):
        m.tubo([p, (p.x, 2.9, p.z)], 0.002, TIN, 3, tampas=False, tom=cor("#8d8672"))
    return m


# ==================================================================== o que se mexe

FX, FZ = 8.85, -13.905       # canto de tras, a oeste, da estante dos fundos


def estante_fundos():
    """A estante que tapa a porta dos fundos. Anda para oeste, arrastada."""
    m = Malha("estante_fundos", (FX, 0, FZ), 537)
    q = Quadro((FX, 0, FZ), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    ys = (0.12, 0.70, 1.28, 1.86)
    estante(m, q, 1.30, 0.42, 2.02, ys, cor("#6a6458"))
    papelao(m, gira(q, 0.30, ys[1], 0.22, 0.05), 0.46, 0.30, 0.34, 0.9, "TAÇAS")
    for k in range(4):
        lata(m, gira(q, 0.72 + 0.14 * k, ys[1], 0.18 + 0.05 * (k % 2), k), 0.055, 0.13, cor(("#7b7b76", "#8a3b2c", "#7b7b76", "#4c6b6e")[k]), None)
    dobrado(m, gira(q, 0.32, ys[2], 0.21), 0.46, 0.16, 0.34, cor("#8d8468"))
    papelao(m, gira(q, 0.92, ys[2], 0.22, -0.06), 0.44, 0.24, 0.32, 0.82)
    for k in range(3):
        m.tubo([q.p(0.10, ys[3] + 0.05 + 0.02 * (k % 2), 0.10 + 0.09 * k), q.p(1.22, ys[3] + 0.05, 0.12 + 0.09 * k)], 0.045, TIN, 8, tom=cor(("#7d6d4c", "#5b6f78", "#8d7a5a")[k]))
    return m


def lata18(nome, x):
    """Lata quadrada de 18 litros, na prateleira de baixo."""
    o = (x, 0.12, FZ + 0.21)
    m = Malha(nome, o, 541)
    q = Quadro(o)
    c = cor("#8a8c86")
    m.caixa(q, (-0.118, 0.118), (0, 0.345), (-0.118, 0.118), TIN, 0.012, eixo="b", tom=c)
    for f in (q, Quadro(o, (-1, 0, 0), (0, 1, 0), (0, 0, -1)), Quadro(o, (0, 0, -1), (0, 1, 0), (1, 0, 0)), Quadro(o, (0, 0, 1), (0, 1, 0), (-1, 0, 0))):
        m.placa(f, -0.095, 0.095, 0.07, 0.27, 0.1187, TIN, tom=cor("#b9ae8a"))
        m.placa(f, -0.095, 0.095, 0.17, 0.235, 0.1192, TIN, tom=cor("#5c3a2c") if nome[-1] == "1" else cor("#2f4a58"))
    m.torno(q.p(0, 0.345, 0), [(0, 0.012), (0.045, 0.012), (0.05, 0.0)], TIN, 10, tom=cor("#6d6f68"))
    m.tubo([q.p(-0.08, 0.345, 0), q.p(-0.05, 0.39, 0), q.p(0.05, 0.39, 0), q.p(0.08, 0.345, 0)], 0.005, TIN, 5, tom=cor("#5c5d58"))
    for _ in range(5):          # tinta escorrida
        borrao(m, q, m.rnd.uniform(-0.08, 0.08), m.rnd.uniform(0.26, 0.33), 0.012, 0.035, 0.1196, TIN, cor("#cfc6a8"), 8, 0.3)
    return m


def calco():
    o = (FX - 0.02, 0, FZ + 0.40)
    m = Malha("calco", o, 543)
    q = Quadro(o)
    # cunha: grossa a oeste, enfiada por baixo do pe
    vs = [q.p(*p) for p in ((-0.14, 0, -0.045), (-0.14, 0, 0.045), (0.05, 0, 0.045), (0.05, 0, -0.045), (-0.14, 0.055, -0.045), (-0.14, 0.055, 0.045), (0.05, 0.004, 0.045), (0.05, 0.004, -0.045))]
    m.peca(vs, [(4, 5, 6, 7), (0, 1, 5, 4)[::1], (1, 2, 6, 5), (3, 0, 4, 7)], TIN, (1, 0, 0), cor("#a8824e"), 10)
    return m


def lanterna_acesa():
    q = gira(Quadro((X0 + 0.02, 0, -11.02), (0, 0, -1), (0, 1, 0), (1, 0, 0)), 0.45, 1.30, 0.30, 0.05)
    m = Malha("lanterna_acesa", tuple(q.o), 545)
    lanterna(m, q, cor("#5b6a3c"), True)
    return m


def globo():
    """Globo espelhado sem metade dos espelhos, em cima da estante do meio."""
    o = (7.12, 1.80 + 0.165, -12.10)
    m = Malha("globo", o, 547)
    r = 0.16
    for i in range(9):
        a0, a1 = math.pi * i / 9, math.pi * (i + 1) / 9
        n = max(5, round(18 * math.sin((a0 + a1) / 2)))
        for k in range(n):
            t0, t1 = math.tau * k / n, math.tau * (k + 1) / n
            falta = m.rnd.random() < 0.22
            rr = r * (0.965 if falta else 1.0)
            c = cor("#3a332a") if falta else esc(cor("#c3ccd0"), m.rnd.uniform(0.45, 1.0))
            P = lambda a, t: (o[0] + rr * math.sin(a) * math.cos(t), o[1] + rr * math.cos(a), o[2] + rr * math.sin(a) * math.sin(t))
            vs = [P(a1, t0), P(a0, t0), P(a0, t1), P(a1, t1)]
            m.peca(vs, [(0, 1, 2, 3)], BRI, tom=c, liso=1)
    m.torno((o[0], o[1] + r, o[2]), [(0, 0.03), (0.02, 0.028), (0.02, -0.005)], BRI, 8, tom=cor("#5a5a58"))
    return m


def lampada():
    m = Malha("soquete", semente=549)
    l = Malha("lampada", (8.35, 2.44, -11.95), 549)
    x, y, z = 8.35, 2.9, -11.95
    m.torno((x, y, z), [(0.045, 0), (0.042, -0.018), (0, -0.026)], TIN, 10, tom=cor("#a39d8a"))
    m.tubo([(x, y - 0.02, z), (x + 0.012, y - 0.2, z + 0.004), (x, y - 0.38, z)], 0.0035, TIN, 5, tampas=False, tom=PRETO)
    m.torno((x, y, z), [(0.007, -0.37), (0.019, -0.38), (0.021, -0.43), (0.017, -0.437), (0, -0.437)], TIN, 9, tom=PRETO)
    l.torno((x, y, z), [(0.0135, -0.432), (0.0145, -0.455), (0.030, -0.490), (0.031, -0.510), (0.020, -0.533), (0, -0.540)], BRI, 10, tom=cor("#6b6354"))
    return m, l


def deposito():
    limpar()
    c = casca()
    fixos, cols = [], []
    for f in (estante_festa, estante_roupa, estante_meio, bancada, caixote, canto_festa):
        m, k = f()
        fixos.append((f.__name__, m))
        cols += k
    p, fa = perdidos(), faixa()
    soq, lam = lampada()
    movem = [estante_fundos(), lata18("lata_1", FX + 0.36), lata18("lata_2", FX + 0.92), calco(), lanterna_acesa(), globo(), lam]
    # tudo que e fixo vira tres malhas (sul e canto, oeste e norte, meio): poucos desenhos
    grupos = {"coisas_sul": ("estante_festa", "canto_festa"), "coisas_oeste": ("estante_roupa", "caixote", "bancada"), "coisas_meio": ("estante_meio",)}
    juntas = []
    for nome, quais in grupos.items():
        j = Malha(nome)
        extra = [m for n, m in fixos if n in quais] + ([fa, soq] if nome == "coisas_meio" else []) + ([p] if nome == "coisas_oeste" else [])
        for m in extra:
            base = len(j.v)
            j.v += m.v
            j.f += [tuple(base + i for i in f) for f in m.f]
            for a in ("n", "uv", "m", "t"):
                getattr(j, a).extend(getattr(m, a))
        juntas.append(j)
    for m in juntas + movem:                         # couro, brilho e aco viram tinta: um material so
        for k, v in enumerate(m.m):
            if v in ("mat_madeira_clara", "mat_madeira_escura") and m.nome.startswith("coisas"):
                a = MATERIAIS[v][0]
                t = m.t[k] if isinstance(m.t[k], tuple) else (m.t[k],) * 3
                m.m[k], m.t[k] = TIN, tuple(x * y for x, y in zip(t, cor("#8a6a48")))
    base = [c.parede, c.piso, c.forro, c.vigas]
    oclusao(base + juntas, alcance=0.45, forca=0.62, raios=20)
    for m in movem:
        oclusao([m], alcance=0.25, forca=0.5, raios=16)
    c.gastar()
    for m in base + juntas + movem:
        m.objeto()
    c.colisoes()
    for i, k in enumerate(cols):
        colisao(f"col_dep{i}", *k)
    exportar("deposito.glb")
    t = {m.nome: (m.triangulos(), sorted(set(m.m))) for m in base + juntas + movem}
    for k, v in t.items():
        print(f"{k:18s}{v[0]:6d}", v[1])
    print("total", sum(v[0] for v in t.values()))


# ==================================================================== portas

def folha_deposito(m):
    """A mesma porta pintada de verde que se via do corredor, agora de verdade: almofadas, chapa embaixo, ferrolho."""
    c = cor("#6d7a72")
    f, L, h = FOLGA, 0.9, 2.1
    m.caixa(G, (f, L - f), (PISO, h - f), (-E, 0), TIN, 0.004, eixo="b", segs=4, tom=c)
    costas = Quadro((L, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    for q, frente in ((G, True), (costas, False)):
        k = 0.92 if frente else 0.80
        for b0, b1 in ((0.34, 0.92), (1.08, 1.96)):
            m.moldura(q, 0.11, 0.79, b0, b1, [(0, 0.0005), (0.006, 0.006), (0.018, 0.006), (0.024, 0.0005)], TIN, tom=esc(c, k), liso=20)
        m.placa(q, 0.03, 0.87, 0.02, 0.22, 0.0012, ACO, passo=0.5, tom=0.6)
        x = 0.83 if frente else L - 0.83
        s = -1 if frente else 1
        m.caixa(q, (x - 0.025, x + 0.025), (0.95, 1.13), (0, 0.008), ACO, 0.002, eixo="b", tom=0.6)
        m.tubo([q.p(x, 1.06, 0.006), q.p(x, 1.06, 0.050), q.p(x + s * 0.11, 1.06, 0.050)], 0.009, ACO, 6, tom=0.75)
        m.torno(q.p(x, 0.985, 0.008), [(0, 0.001), (0.007, 0.001)], ACO, 7, q.c, tom=0.12)
        for _ in range(7):
            borrao(m, q, m.rnd.uniform(0.05, 0.85), 0.24 + 0.9 * m.rnd.random() ** 2, m.rnd.uniform(0.01, 0.03), m.rnd.uniform(0.01, 0.05), 0.0010, TIN, esc(cor("#4f4a3e"), m.rnd.uniform(0.7, 1.2)), 8, 0.4)
    # placa pequena do lado do corredor
    m.caixa(G, (0.33, 0.57), (1.56, 1.64), (0, 0.004), TIN, 0.001, tom=cor("#c9c0a2"))
    for k in range(8):
        m.placa(G, 0.355 + 0.025 * k, 0.370 + 0.025 * k, 1.585, 1.615, 0.0046, TIN, tom=cor("#3a3830"))
    for y in (0.24, 1.08, 1.88):
        m.torno((0.002, y, 0.005), [(0, 0.056), (0.0075, 0.047), (0.0075, -0.047), (0, -0.056)], ACO, 7, tom=0.4)


def folha_fundos(m):
    """Tabuas verticais com travessas em Z do lado do deposito e chapa enferrujada do lado das maquinas."""
    f, L, h = FOLGA, 0.9, 2.1
    m.caixa(G, (f, L - f), (PISO, h - f), (-E, -0.008), TIN, 0.003, eixo="b", segs=3, tom=cor("#3f3529"))
    n = 6
    w = (L - 2 * f - 0.004) / n
    for k in range(n):
        a = f + 0.002 + k * w
        m.caixa(G, (a + 0.0015, a + w - 0.0015), (PISO + 0.004, h - f - 0.004), (-0.010, 0), TIN, 0.003, eixo="b", segs=4, tom=esc(cor("#6e5a42"), m.rnd.uniform(0.75, 1.05)))
    for y in (0.30, 1.72):
        m.caixa(G, (0.05, 0.85), (y, y + 0.11), (0, 0.022), TIN, 0.004, segs=2, tom=esc(cor("#5f4c37"), m.rnd.uniform(0.85, 1.05)))
    a, b = Vector((0.12, 0.42, 0)), Vector((0.78, 1.71, 0))
    d = (b - a).normalized()
    m.caixa(Quadro(a, d, (-d.y, d.x, 0), (0, 0, 1)), (0, (b - a).length), (-0.05, 0.05), (0, 0.020), TIN, 0.004, segs=2, tom=cor("#584632"))
    q = Quadro((L, 0, -E), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
    c = cor("#77705a")
    m.placa(q, 0.012, L - 0.012, 0.016, h - 0.012, 0.0012, TIN, passo=0.5, tom=c)
    for y in (0.08, 1.04, 2.0):
        for k in range(8):
            m.torno(q.p(0.05 + 0.114 * k, y, 0.001), [(0, 0.005), (0.007, 0.003), (0.010, 0)], TIN, 6, q.c, tom=esc(c, 0.7))
    for _ in range(16):
        borrao(m, q, m.rnd.uniform(0.07, 0.83), 0.08 + 1.8 * m.rnd.random() ** 1.6, m.rnd.uniform(0.02, 0.09), m.rnd.uniform(0.03, 0.13), 0.0018, TIN, esc(FERRUGEM, m.rnd.uniform(0.6, 1.05)), 10, 0.4)
    m.tubo([q.p(0.09, 0.95, 0), q.p(0.09, 0.95, 0.045), q.p(0.09, 1.12, 0.045), q.p(0.09, 1.12, 0)], 0.009, TIN, 6, tom=cor("#4a4641"))
    for y in (0.24, 1.08, 1.86):
        m.torno((0.002, y, -E - 0.004), [(0, 0.062), (0.009, 0.052), (0.009, -0.052), (0, -0.062)], TIN, 7, tom=cor("#3a3632"))


def tranca_fundos():
    """Barra de ferro da porta dos fundos. Gira no pino da esquerda. Origem no pino."""
    limpar()
    m, s = Malha("tranca", semente=561), Malha("suporte", semente=562)
    fe = cor("#4b4742")
    m.caixa(G, (-0.05, 1.02), (-0.022, 0.022), (0.012, 0.026), TIN, 0.003, segs=4, tom=fe)
    for x in (0.25, 0.6, 0.9):
        borrao(m, G, x, 0, 0.05, 0.016, 0.0265, TIN, esc(FERRUGEM, 0.9), 9, 0.3)
    m.tubo([(0.86, 0.0, 0.026), (0.86, 0.0, 0.05), (0.96, 0.0, 0.05), (0.96, 0.0, 0.026)], 0.007, TIN, 5, tom=esc(fe, 1.2))
    s.torno((0, 0, 0), [(0, 0.036), (0.014, 0.034), (0.014, 0.0)], TIN, 8, (0, 0, 1), tom=esc(fe, 1.3))
    s.caixa(G, (-0.035, 0.035), (-0.05, 0.05), (0, 0.010), TIN, 0.002, tom=fe)
    s.caixa(G, (0.945, 1.005), (-0.06, 0.03), (0, 0.010), TIN, 0.002, tom=fe)           # gancho onde ela descansa
    s.ext(G, "a", [(-0.045, 0.010), (-0.045, 0.045), (0.006, 0.045), (0.006, 0.037), (-0.030, 0.037), (-0.030, 0.010)], 0.955, 0.985, TIN, tampas="-+", tom=fe)
    oclusao([m, s], alcance=0.05, forca=0.4)
    m.objeto()
    s.objeto()
    exportar("tranca_fundos.glb")


# ==================================================================== objetos de pegar

@movel("chave_deposito", False, 0.02, 0.3)
def chave():
    """Chave comum com etiqueta de papelao vermelho no barbante. Origem na argola, pendurada para baixo."""
    m = Malha("chave_deposito", semente=571)
    q = GLOBAL
    a = cor("#b08f4e")
    n = 10
    for r0, r1 in ((0.006, 0.0125),):
        vs = [(rr * math.cos(math.tau * k / n), -0.0125 + rr * math.sin(math.tau * k / n), z) for z in (0.0012, -0.0012) for rr in (r0, r1) for k in range(n)]
        fs = []
        for k in range(n):
            j = (k + 1) % n
            fs += [(k, n + k, n + j, k + 0 if False else j), (2 * n + j, 3 * n + j, 3 * n + k, 2 * n + k), (n + k, 3 * n + k, 3 * n + j, n + j), (j, 2 * n + j, 2 * n + k, k)]
        m.peca(vs, fs, BRI, tom=a, liso=30)
    simples(m, (-0.0035, 0.0035), (-0.058, -0.0245), (-0.0011, 0.0011), BRI, a)
    for y0, y1, x in ((-0.0575, -0.053, 0.0095), (-0.0505, -0.0465, 0.0075), (-0.0435, -0.040, 0.009)):
        simples(m, (0.0035, x), (y0, y1), (-0.001, 0.001), BRI, a)
    m.tubo([(0, -0.012, 0.002), (-0.012, -0.004, 0.004), (-0.022, -0.016, 0.004)], 0.0009, BRI, 4, tom=cor("#d0c6a8"))
    m.caixa(Quadro((-0.036, -0.036, 0.004), (math.cos(0.4), math.sin(0.4), 0), (-math.sin(0.4), math.cos(0.4), 0)), (-0.015, 0.015), (-0.022, 0.022), (-0.0008, 0.0008), BRI, 0.0004, tom=cor("#b23324"))
    return m


@movel("bateria_celular", False, 0.02, 0.3)
def bateria():
    """Bateria de celular nova, na caixinha aberta. Deitada; origem embaixo, no centro."""
    m = Malha("bateria_celular", semente=573)
    m.caixa(GLOBAL, (-0.030, 0.030), (0, 0.007), (-0.040, 0.040), BRI, 0.0018, tom=cor("#23272b"))
    m.placa(CHAO, -0.024, 0.024, -0.026, 0.026, 0.0073, BRI, tom=cor("#d8dcda"))
    m.placa(CHAO, -0.024, 0.024, 0.010, 0.026, 0.0075, BRI, tom=cor("#3f8f5c"))
    for x in (-0.012, 0.0, 0.012):
        m.placa(CHAO, x - 0.003, x + 0.003, 0.031, 0.0385, 0.0074, BRI, tom=cor("#c9a54a"))
    return m


@movel("perdidos_gaveta", False, 0.05, 0.4)
def perdidos_gaveta():
    """O resto da gaveta da recepcao: guarda-chuva dobravel, oculos, chaveiro. Origem no fundo da gaveta, na frente; entra em +Z."""
    m = Malha("perdidos_gaveta", semente=581)
    m.tubo([(-0.30, 0.026, 0.23), (-0.08, 0.026, 0.26)], [0.026, 0.021], BRI, 9, tom=cor("#2f3d55"))
    m.tubo([(-0.08, 0.026, 0.26), (-0.03, 0.026, 0.267)], [0.012, 0.014], BRI, 8, tom=cor("#8a5a34"))
    m.torno((-0.19, 0.026, 0.245), [(0.0255, 0.008), (0.0255, -0.008)], BRI, 9, (0.99, 0, 0.135), tom=cor("#1c2433"))
    for x in (0.0, 0.055):                       # oculos
        m.tubo([(x + 0.021 * math.cos(math.tau * k / 10), 0.006 + 0.013 * (1 + math.sin(math.tau * k / 10)), 0.250 - 0.006 * math.sin(math.tau * k / 10)) for k in range(10)], 0.0016, BRI, 4, fechado=True, tom=cor("#5b3a22"))
        s = -1 if x == 0 else 1
        m.tubo([(x + s * 0.021, 0.020, 0.250), (x + s * 0.022, 0.006, 0.30)], 0.0014, BRI, 4, tom=cor("#5b3a22"))
    m.tubo([(0.021, 0.022, 0.249), (0.034, 0.022, 0.249)], 0.0015, BRI, 4, tom=cor("#5b3a22"))
    m.tubo([(0.24 + 0.014 * math.cos(math.tau * k / 9), 0.002, 0.23 + 0.014 * math.sin(math.tau * k / 9)) for k in range(9)], 0.0012, BRI, 4, fechado=True, tom=cor("#b9bcbc"))
    m.caixa(Quadro((0.262, 0, 0.265), (0.8, 0, -0.6), (0, 1, 0), (0.6, 0, 0.8)), (-0.014, 0.014), (0, 0.005), (-0.024, 0.024), BRI, 0.001, tom=cor("#c24f2e"))
    return m


@movel("lampiao", True, 0.10, 0.4)
def lampiao():
    """Lampiao de querosene do Osvaldo, emprestado para sempre. `chama` acende."""
    m = Malha("lampiao", semente=575)
    c = cor("#5c6a5a")
    m.torno((0, 0, 0), [(0, 0.075), (0.035, 0.072), (0.075, 0.055), (0.088, 0.035), (0.088, 0.008), (0.080, 0)], BRI, 14, tom=c)
    m.torno((0, 0, 0), [(0.028, 0.105), (0.036, 0.095), (0.036, 0.072)], BRI, 12, tom=cor("#a08a4c"))
    m.torno((0, 0, 0), [(0, 0.355), (0.020, 0.352), (0.034, 0.330), (0.055, 0.305), (0.050, 0.292), (0.030, 0.290)], BRI, 12, tom=c)
    for s in (-1, 1):
        m.tubo([(s * 0.078, 0.05, 0), (s * 0.092, 0.12, 0), (s * 0.092, 0.27, 0), (s * 0.048, 0.31, 0)], 0.006, BRI, 5, tom=c)
    m.tubo([(-0.086, 0.27, 0), (-0.08, 0.36, 0.02), (0, 0.42, 0.03), (0.08, 0.36, 0.02), (0.086, 0.27, 0)], 0.003, BRI, 5, tom=cor("#8a8a86"))
    v = Malha("vidro", semente=576)
    v.torno((0, 0, 0), [(0.028, 0.292), (0.040, 0.26), (0.058, 0.19), (0.050, 0.13), (0.030, 0.104)], "mat_vidro", 12)
    f = Malha("chama", (0, 0.112, 0), 577)
    f.torno((0, 0.112, 0), [(0, 0.075), (0.006, 0.055), (0.012, 0.028), (0.009, 0.008), (0, 0)], "mat_cor_brasa", 7)
    return [m, v, f]


@movel("caixa_tacas_dep", True, 0.10, 0.3)
def caixa_tacas():
    """A caixa de tacas, para repetir: poucos triangulos."""
    m = Malha("caixa_tacas_dep", semente=579)
    papelao(m, GLOBAL, 0.46, 0.30, 0.34, 0.95, "TAÇAS")
    return m


from arq_portas import E, FOLGA, PISO  # noqa: E402  (medidas da folha)

import arq_moveis as _A  # noqa: E402
CADEIRA = _A.cadeira
_J = {BRI: TIN, FER: ACO}
TODOS = {"deposito": deposito, "tranca_fundos": tranca_fundos,
         "porta_deposito": porta("porta_deposito", folha_deposito, 0.155, True, cor("#5a645f"), _J),
         "porta_fundos": porta("porta_fundos", folha_fundos, 0.155, True, cor("#4c463a"), {ACO: TIN, BRI: TIN, FER: TIN}),
         **{n: (lambda n=n: fazer(n)) for n in ("chave_deposito", "bateria_celular", "lampiao", "caixa_tacas_dep", "perdidos_gaveta")}}

if __name__ == "__main__":
    for n in sys.argv[1:] or TODOS:
        TODOS[n]()
