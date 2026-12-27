"""lustre.glb, banco.glb e quadro_moldura.glb."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403

FER, ESC, CLA = "mat_metal_escuro", "mat_madeira_escura", "mat_madeira_clara"


def lustre():
    """Origem no forro (Y = 0 e o teto); desce ate -0,72 (2,18 m do piso). Lampadas em objeto separado para piscar."""
    limpar()
    m, l = Malha("lustre", semente=41), Malha("lustre_lampadas")
    m.torno((0, 0, 0), [(0.075, 0), (0.078, -0.010), (0.060, -0.026), (0.022, -0.036), (0.012, -0.050), (0, -0.052)], FER, 12)
    # corrente: elos alternados
    y, n = -0.045, 5
    for i in range(n):
        pts = []
        for k in range(8):
            t = 2 * math.pi * k / 8
            h, v = 0.015 * math.cos(t), 0.034 * math.sin(t)
            pts.append((h, y - 0.030 - v, 0) if i % 2 == 0 else (0, y - 0.030 - v, h))
        m.tubo(pts, 0.0045, FER, 4, fechado=True)
        y -= 0.056
    # coluna central torneada
    b = -0.325
    m.torno((0, b, 0), [(0, 0.012), (0.010, 0.006), (0.010, -0.040), (0.024, -0.055), (0.030, -0.080), (0.016, -0.105), (0.014, -0.225), (0.034, -0.250),
                        (0.042, -0.285), (0.034, -0.320), (0.014, -0.345), (0.018, -0.365), (0.012, -0.385), (0, -0.392)], FER, 10)
    # aro de ferro chato
    ra, ya, seg = 0.300, -0.565, 24
    vs, fs = [], []
    sec = [(ra + 0.005, 0.017), (ra + 0.005, -0.017), (ra - 0.005, -0.017), (ra - 0.005, 0.017)]
    for i in range(seg):
        t = 2 * math.pi * i / seg
        vs += [(r * math.cos(t), ya + h, r * math.sin(t)) for r, h in sec]
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(4):
            k2 = (k + 1) % 4
            fs.append((i * 4 + k, j * 4 + k, j * 4 + k2, i * 4 + k2))
    m.peca(vs, fs, FER, liso=40)
    for i in range(6):
        t = math.pi / 3 * i + math.pi / 6
        c, s = math.cos(t), math.sin(t)
        P = lambda r, h: (r * c, h, r * s)
        # braco em S: sai do bojo, passa sob o aro e sobe para o copo
        braco = [(0.030, -0.600), (0.080, -0.640), (0.150, -0.655), (0.225, -0.632), (0.290, -0.590), (0.335, -0.570), (0.356, -0.545), (0.360, -0.515)]
        m.tubo([P(*p) for p in braco], [0.010, 0.009, 0.008, 0.008, 0.008, 0.008, 0.008, 0.008], FER, 5)
        # tirante de cima com voluta
        m.tubo([P(0.014, -0.425), P(0.070, -0.420), P(0.150, -0.460), P(0.230, -0.520), P(0.297, -0.553)], 0.0055, FER, 4)
        x, _, z = P(0.360, 0)
        m.torno((x, -0.515, z), [(0.012, 0.012), (0.034, 0.018), (0.040, 0.014), (0.026, 0.0), (0.010, -0.010), (0, -0.012)], FER, 8)
        m.torno((x, -0.505, z), [(0, 0.094), (0.013, 0.092), (0.013, 0.0)], "mat_ceramica", 8)
        l.torno((x, -0.411, z), [(0, 0.074), (0.007, 0.058), (0.016, 0.034), (0.017, 0.020), (0.010, 0.002), (0.009, -0.004)], "mat_lampada", 8)
    oclusao([m], alcance=0.12, forca=0.5)
    for p in (m, l):
        p.objeto()
        print("lustre.glb", p.nome, p.triangulos())
    exportar("lustre.glb")


def banco():
    """Banco de espaldar com ripas e almofada; 1,4 x 0,85 x 0,5, frente em +Z."""
    limpar()
    m = Malha("banco", semente=43)
    e = 0.03
    # pes de tras inclinados viram o espaldar
    lado = [(0, -0.205), (0, -0.155), (0.42, -0.130), (0.83, -0.205), (0.82, -0.248), (0.42, -0.185)]
    for s in (-1, 1):
        x = sorted((s * 0.665, s * 0.610))
        for a, b in ((lado[:3] + lado[5:], 0), (lado[2:], 1)):
            m.ext(GLOBAL, "a", a, *x, ESC, tampas="-+", tom=0.95, veio=(0, 1, 0))
        # pe da frente e braco
        m.caixa(GLOBAL, x, (0, 0.625), (0.185, 0.238), ESC, 0.006, eixo="b", segs=2, tom=m.tom(0.08))
        xb = sorted((s * 0.70, s * 0.612))
        m.caixa(GLOBAL, xb, (0.622, 0.650), (-0.185, 0.25), ESC, 0.007, eixo="c", segs=2, tom=1.0)
        # travessas laterais
        xt = sorted((s * 0.652, s * 0.624))
        m.ext(GLOBAL, "c", ret(*xt, 0.33, 0.405, 0.004), -0.14, 0.19, ESC, tom=m.tom(0.1))
        m.ext(GLOBAL, "c", ret(*xt, 0.12, 0.155, 0.004), -0.165, 0.19, ESC, tom=m.tom(0.1))
    m.ext(GLOBAL, "a", ret(0.33, 0.405, 0.200, 0.226, 0.004), -0.615, 0.615, ESC, segs=2, tom=0.95)
    m.ext(GLOBAL, "a", ret(0.33, 0.405, -0.165, -0.142, 0.004), -0.615, 0.615, ESC, segs=2, tom=0.9)
    # assento de quatro tabuas
    for i in range(4):
        z = -0.150 + i * 0.1
        lim = 0.606 if i in (0, 3) else 0.66
        m.caixa(GLOBAL, (-lim, lim), (0.405, 0.430), (z, z + 0.094), CLA, 0.005, segs=2, tom=m.tom(0.15), desl=m.rnd.random())
    # espaldar: segue a inclinacao dos pes
    def zc(y):
        return -0.158 + (y - 0.42) / 0.41 * (-0.068)
    seg = 8
    vs, fs = [], []
    for i in range(seg + 1):  # travessa de cima com arco suave
        x = -0.665 + 1.33 * i / seg
        t = 0.795 + 0.055 * math.sin(math.pi * i / seg) ** 0.8
        z0, z1 = zc(0.79) - 0.019, zc(0.79) + 0.019
        vs += [(x, 0.70, z0 + 0.012), (x, 0.70, z1 + 0.012), (x, t - 0.007, z1), (x, t, z1 - 0.008), (x, t, z0 + 0.008), (x, t - 0.007, z0)]
    for i in range(seg):
        for k in range(6):
            j = (k + 1) % 6
            fs.append((i * 6 + k, (i + 1) * 6 + k, (i + 1) * 6 + j, i * 6 + j))
    u = seg * 6
    fs += [(0, i + 1, i) for i in range(1, 5)][::-1] + [(u, u + i, u + i + 1) for i in range(1, 5)]
    fs = [f if len(f) == 3 else f for f in fs]
    m.peca(vs, fs, ESC, (1, 0, 0), 0.98, 50)
    m.ext(GLOBAL, "a", ret(0.50, 0.545, zc(0.52) - 0.014, zc(0.52) + 0.014, 0.004), -0.615, 0.615, ESC, segs=2, tom=0.93)
    for i in range(9):
        x = -0.52 + 0.13 * i
        y0, y1, w = 0.54, 0.71, 0.031
        a, b = zc(y0), zc(y1) + 0.002
        t = 0.007
        vs = [(x + sx * w, y, z + sz * t) for y, z in ((y0, a), (y1, b)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        m.peca(vs, [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], CLA, tom=m.tom(0.15), desl=m.rnd.random())
    # almofada fina e fofa
    almo = Malha("banco_almofada", semente=3)
    nx, nz, x1, z0, z1, y0, h = 10, 4, 0.585, -0.128, 0.222, 0.431, 0.046
    vs, fs = [], []
    for lado_, base in ((1, y0 + h / 2), (-1, y0 + h / 2)):
        for j in range(nz + 1):
            for i in range(nx + 1):
                u, v = 2 * i / nx - 1, 2 * j / nz - 1
                fofo = (max(0, 1 - u ** 8) * max(0, 1 - v ** 4)) ** 0.5
                px, pz = u * x1 * (1 - 0.012 * v * v), (z0 + z1) / 2 + v * (z1 - z0) / 2 * (1 - 0.03 * u * u)
                vs.append((px, base + lado_ * h / 2 * fofo if lado_ > 0 else base - h / 2 * min(1, fofo * 1.2), pz))
    w = nx + 1
    o2 = w * (nz + 1)
    for j in range(nz):
        for i in range(nx):
            k = j * w + i
            fs.append((k, k + w, k + w + 1, k + 1))
            if j in (0, nz - 1) or i in (0, nx - 1):
                fs.append((o2 + k, o2 + k + 1, o2 + k + w + 1, o2 + k + w))
    almo.peca(vs, fs, "mat_tecido", (0, 0, 1), 1.0, 80)
    oclusao([m, almo], chao=True, alcance=0.35, forca=0.6)
    for p in (m, almo):
        p.objeto()
        print("banco.glb", p.nome, p.triangulos())
    colisao("col_banco_assento", (-0.7, 0.7), (0, 0.48), (-0.25, 0.25))
    colisao("col_banco_encosto", (-0.7, 0.7), (0.48, 0.85), (-0.25, -0.12))
    exportar("banco.glb")


def quadro():
    """Moldura vazia 0,6 x 0,45. Janela interna 0,496 x 0,346; a figura vai em Z = 0,008."""
    limpar()
    m = Malha("quadro_moldura", semente=47)
    q = Quadro()
    m.moldura(q, -0.3, 0.3, -0.225, 0.225, [(0, 0), (0, 0.016), (0.004, 0.022), (0.012, 0.024), (0.022, 0.019), (0.034, 0.015), (0.042, 0.016)],
              ESC, liso=40)
    m.moldura(q, -0.258, 0.258, -0.183, 0.183, [(0, 0.016), (0.002, 0.019), (0.006, 0.019), (0.010, 0.014), (0.010, 0.004)], "mat_latao", liso=40)
    m.moldura(q, -0.248, 0.248, -0.173, 0.173, [(0, 0.004), (-0.052, 0)], ESC, liso=20, tom=0.7)
    oclusao([m], alcance=0.05, forca=0.4)
    m.objeto()
    print("quadro_moldura.glb", m.nome, m.triangulos())
    exportar("quadro_moldura.glb")


if __name__ == "__main__":
    lustre()
    banco()
    quadro()
