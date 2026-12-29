"""O que cabe no bolso e só se vê de perto, no inventário: isqueiro, taça, caneca, rádio de cinto, cartão, guardanapo e foto velha."""
import io
import json
import math
import os
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
import obj_texturas  # noqa: E402
from obj_comum import RAIZ, Peca, circulo, exportar, material, mover, nova_cena, rot  # noqa: E402

LAT, MET = 'mat_latao', 'mat_metal_escuro'
TMP = tempfile.gettempdir()


def isqueiro():
    """Isqueiro de latão aberto: corpo, tampa tombada na dobradiça, chaminé, rodinha e pavio. As costas (z-) são lisas."""
    nova_cena()
    aco = material('mat_cor_aco', '#b9bcc0', .35)
    p = Peca('isqueiro')
    p.caixa((0, .018, 0), (.038, .036, .013), LAT, .0024, seg=3)
    p.caixa((0, .0366, 0), (.0350, .0016, .0108), aco, .0005)
    p.caixa((-.0035, .0430, 0), (.0200, .0120, .0096), aco, .0016, seg=2)          # chaminé, com os furos
    for s in (1, -1):
        for x in (-.0095, -.0035, .0025):
            for y in (.0408, .0452):
                p.torno([(0, 0), (.0012, 0), (.0011, .0002), (0, .0002)], 'mat_preto', 12, mover(x, y, s * .0048) @ rot(90 * s), fechar=False)
    p.tubo([(-.0045, .0480, 0), (-.0045, .0505, 0), (-.0038, .0520, 0)], .0013, material('mat_cor_pavio', '#3a3430', .95), 8)
    p.torno([(0, -.0030), (.0042, -.0030), (.0042, .0030), (0, .0030)], MET, 16, mover(.0098, .0455, 0) @ rot(90))
    for k in range(16):                          # dentes da rodinha
        p.caixa((0, .0043, 0), (.0007, .0007, .0060), MET, matriz=mover(.0098, .0455, 0) @ rot(z=22.5 * k + 11))
    t = mover(.0190, .0372, 0) @ rot(z=-112) @ mover(-.0190, -.0372, 0)             # a tampa cai para o lado
    p.caixa((0, .0473, 0), (.038, .0196, .013), LAT, .0024, seg=3, matriz=t)
    p.caixa((0, .0374, 0), (.0330, .0004, .0100), 'mat_preto', matriz=t)
    for y, h in ((.0322, .0050), (.0372, .0040), (.0420, .0040)):
        p.torno([(0, 0), (.0015, 0), (.0015, h), (0, h)], LAT, 12, mover(.0196, y - h / 2, 0))
    p.objeto()
    exportar('isqueiro.glb')


def taca_avulsa():
    """A taça da caixa, com bojo, haste e pé lisos. Origem no centro do pé. 0,08 x 0,175. O material é trocado no jogo."""
    nova_cena()
    vidro = material('mat_cor_taca', '#dfeef2', .05)
    p = Peca('taca_avulsa')
    fora = [(0, .0012), (.0330, .0), (.0338, .0010), (.0300, .0024), (.0120, .0050), (.0060, .0100), (.0046, .0200), (.0044, .0600),
            (.0052, .0720), (.0080, .0790), (.0200, .0860), (.0310, .0980), (.0370, .1130), (.0390, .1290), (.0375, .1480), (.0335, .1650), (.0312, .1750)]
    dentro = [(.0303, .1750), (.0326, .1650), (.0366, .1480), (.0381, .1290), (.0360, .1130), (.0300, .0990), (.0190, .0880), (.0080, .0830), (0, .0822)]
    p.torno(fora + dentro, vidro, 48)
    p.objeto()
    exportar('taca_avulsa.glb')


def caneca_branca():
    """A caneca da Helena, de louça branca, com fundo e pé. Origem no centro do fundo. 0,041 de raio, 0,088 de altura."""
    nova_cena()
    louca = material('mat_cor_louca', '#ece7dc', .22)
    p = Peca('caneca_branca')
    p.torno([(0, .0018), (.0300, .0018), (.0308, 0), (.0335, 0), (.0350, .0016), (.0385, .0048), (.0405, .0100), (.0410, .0180), (.0410, .0850),
             (.0402, .0876), (.0388, .0880), (.0376, .0868), (.0372, .0840), (.0372, .0140), (.0350, .0085), (.0300, .0065), (0, .0060)], louca, 48)
    alca = []
    for i in range(17):
        a = math.radians(-88 + 176 * i / 16)
        alca.append((.0385 + .0300 * math.cos(a) ** .8, .0470 + .0270 * math.sin(a), 0))
    p.tubo(alca, .0046, louca, 12)
    p.objeto()
    exportar('caneca_branca.glb')


def radio_cinto():
    """O segundo rádio do Mauro, de cinto: corpo, antena curta, botão de falar e presilha nas costas. 0,06 x 0,20 x 0,04."""
    nova_cena()
    corpo = material('mat_cor_radio', '#565c52', .6)
    borracha = material('mat_cor_borracha', '#17181a', .85)
    p = Peca('radio_cinto')
    p.caixa((0, .062, 0), (.058, .124, .032), corpo, .0050, seg=3)
    p.caixa((0, .024, .0006), (.0585, .0015, .0330), borracha)                      # a emenda da bateria
    p.caixa((0, .101, .0158), (.040, .022, .0016), borracha, .0006)
    p.caixa((0, .101, .0164), (.034, .016, .0012), material('mat_cor_visor', '#8fa06a', .4))
    for i in range(7):
        p.caixa((0, .042 + i * .0062, .0160), (.036, .0022, .0014), borracha)
    p.caixa((-.0298, .078, .001), (.0032, .034, .014), material('mat_cor_falar', '#b5532a', .6), .0012, seg=2)
    p.tubo([(-.018, .122, 0), (-.018, .134, 0)], .0062, borracha, 14)
    p.tubo([(-.018, .134, 0), (-.018, .150, 0), (-.018, .200, 0)], [.0048, .0042, .0034], borracha, 14)
    p.torno([(0, 0), (.0068, 0), (.0062, .0110), (.0054, .0120), (0, .0120)], borracha, 18, mover(.016, .1235, 0))
    p.caixa((.016, .1358, .0030), (.0012, .0006, .0050), 'mat_ceramica')
    p.caixa((0, .108, -.0180), (.022, .016, .0050), MET, .0010)                     # a presilha
    p.caixa((0, .094, -.0220), (.018, .044, .0016), MET, .0006)
    p.objeto()
    exportar('radio_cinto.glb')


def cartao_avulso():
    """Um cartão só, em pé, com a frente impressa e o verso em branco. 0,094 x 0,055."""
    nova_cena()
    tmp = os.path.join(TMP, 'cartao_avulso.png')
    obj_texturas.cartao(tmp)
    p = Peca('cartao_avulso')
    p.caixa((0, 0, 0), (.094, .055, .0009), 'mat_papel')
    p.quadro((0, 0, .0006), .094, .055, material('mat_cor_cartao', rugosidade=.8, imagem=tmp))
    p.objeto()
    exportar('cartao_avulso.glb')


def guardanapo():
    """Guardanapo de papel dobrado em quatro, meio amassado, com três gotas secas na frente. 0,11 x 0,11."""
    nova_cena()
    papel = material('mat_cor_guardanapo', '#efe9dc', .95)
    gota = material('mat_cor_sangue', '#6e1d18', .7)
    p = Peca('guardanapo')

    def onda(x, y, k):
        return .0016 * math.sin(x * 70 + k) * math.cos(y * 55 + k * 1.7) + .0022 * math.sin((x + y) * 34 + k)

    def folha(z, larg, k, avesso=False):
        p.grade(lambda u, v: ((u - .5) * larg, (v - .5) * larg, z + onda((u - .5) * larg, (v - .5) * larg, k)), 14, 14, papel, inverter=avesso)

    for z, larg, k in ((.0040, .108, 0.0), (.0018, .111, .25), (-.0004, .110, .5)):
        folha(z, larg, k)
    folha(-.0016, .110, .5, True)
    for eixo in (0, 1):                          # as dobras, à esquerda e em cima, juntam as folhas
        def dobra(u, v, e=eixo):
            t, a = (v - .5) * .108, math.pi * u
            h, z = -.054 - .0022 * math.sin(a), .0012 + .0028 * math.cos(a)
            x, y = (h, t) if e == 0 else (t, -h)
            return (x, y, z + onda(x, y, .1))
        p.grade(dobra, 6, 14, papel)
        p.grade(dobra, 6, 14, papel, inverter=True)
    for x, y, r in ((.012, .008, .0062), (.024, -.010, .0040), (.004, -.018, .0026)):
        v = [(x, y, .0046 + onda(x, y, 0))]
        for i, (a, b) in enumerate(circulo(r, 14)):
            k = 1 + .18 * math.sin(3 * i)
            v.append((x + a * k, y + b * k, .0046 + onda(x + a * k, y + b * k, 0)))
        p._juntar(v, [(0, 1 + (i + 1) % 14, 1 + i) for i in range(14)], gota, recalcular=False)
    p.objeto()
    exportar('guardanapo.glb')


def foto_vale():
    """Cópia antiga da foto do porta-retratos do salão: papel com margem, cantos gastos e verso liso. 0,13 x 0,10."""
    nova_cena()
    b = open(os.path.join(RAIZ, 'modelos', 'arquitetura', 'retrato_vale.glb'), 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    g = json.loads(b[20:20 + n])
    v = g['bufferViews'][g['images'][0]['bufferView']]
    o = 28 + n + v.get('byteOffset', 0)
    im = Image.open(io.BytesIO(b[o:o + v['byteLength']])).convert('RGB')
    larg, alt = im.size
    tmp = os.path.join(TMP, 'foto_vale.png')
    im.crop((4, alt // 2 + 4, larg // 2 - 4, alt - 4)).resize((512, 384)).save(tmp)
    p = Peca('foto_vale')
    papel = material('mat_cor_papel_velho', '#dccfae', .9)
    x, y, c = .066, .051, .004
    borda = [(-x + c, -y), (x - .002, -y), (x, -y + .002), (x, y - c * 1.6), (x - c * 1.6, y), (-x + .002, y), (-x, y - .002), (-x, -y + c)]
    p.forma([borda], .0007, papel, mover(0, 0, -.00035), fundo=True)
    p.quadro((0, 0, .0005), .119, .089, material('mat_cor_foto_vale', rugosidade=.6, imagem=tmp))
    p.objeto()
    exportar('foto_vale.glb')


if __name__ == '__main__':
    for f in (isqueiro, taca_avulsa, caneca_branca, radio_cinto, cartao_avulso, guardanapo, foto_vale):
        f()
