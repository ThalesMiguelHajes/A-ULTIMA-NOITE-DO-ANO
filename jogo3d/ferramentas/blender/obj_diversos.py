"""Cartão da pousada, tomada com cabo de celular, bateria e o cachorro Tico."""
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obj_texturas  # noqa: E402
from obj_comum import Peca, circulo, exportar, material, mover, nova_cena, rot  # noqa: E402
from obj_eletricos import curva  # noqa: E402

PRE, LAT, MET = 'mat_preto', 'mat_latao', 'mat_metal_escuro'


def cartao_pousada():
    """Pilha de cartões em pé num suporte de madeira. 0,10 x 0,07 x 0,03."""
    nova_cena()
    tmp = os.path.join(tempfile.gettempdir(), 'cartao_pousada.png')
    obj_texturas.cartao(tmp)
    face = material('mat_cor_cartao', rugosidade=.8, imagem=tmp)
    p = Peca('cartao_pousada')
    p.caixa((0, .005, 0), (.100, .010, .030), 'mat_madeira_clara', .002)
    p.caixa((0, .0125, .0115), (.100, .009, .005), 'mat_madeira_clara', .0015)
    p.caixa((0, .021, -.0125), (.100, .026, .005), 'mat_madeira_clara', .0015)
    m = mover(0, .0095, .0035) @ rot(x=-12)
    p.caixa((0, .029, -.003), (.094, .055, .006), 'mat_papel', matriz=m)
    p.caixa((.0015, .0300, -.0066), (.094, .055, .0008), 'mat_papel', matriz=m @ rot(z=1.2))
    p.quadro((0, .029, .0003), .094, .055, face, m)
    p.objeto()
    exportar('cartao_pousada.glb')


def tomada():
    """Tomada brasileira de três pinos; `cabo` traz o carregador, e o cabo cai com a ponta solta."""
    nova_cena()
    p = Peca('tomada')
    p.caixa((0, 0, .004), (.078, .118, .008), 'mat_ceramica', .003, seg=2)
    p.caixa((0, 0, .009), (.046, .070, .004), 'mat_ceramica', .0015)
    # encaixe hexagonal rebaixado e os três furos (visíveis quando o cabo é escondido)
    hexa = [(-.0205, 0), (-.0125, .0095), (.0125, .0095), (.0205, 0), (.0125, -.0095), (-.0125, -.0095)]
    p.forma([list(reversed(hexa))], .0006, 'mat_plastico_bege', mover(0, 0, .0109))
    for x, y in ((-.0095, 0), (.0095, 0), (0, -.0032)):
        p.forma([circulo(.0025, 8, x, y)], .0003, PRE, mover(0, 0, .0116))
    for y in (-.046, .046):
        p.torno([(0, 0), (.0035, 0), (.003, .0012), (0, .0015)], 'mat_metal_escuro', 8, mover(0, y, .008) @ rot(90))
    p.objeto()
    c = Peca('cabo')
    c.caixa((0, .002, .0245), (.034, .046, .025), PRE, .005, seg=2)
    c.caixa((0, -.0215, .026), (.010, .004, .006), MET)
    fio = curva([(0, -.022, .026), (0, -.055, .027), (.012, -.120, .022), (.022, -.190, .016), (.050, -.262, .012), (.095, -.290, .014),
                 (.128, -.262, .016), (.126, -.215, .018), (.104, -.190, .020)], 5)
    c.tubo(fio, .0019, PRE, 6)
    c.tubo([(0, -.022, .026), (0, -.040, .0265)], [.0034, .0024], PRE, 6)
    m = mover(.104, -.190, .020) @ rot(z=48)
    c.caixa((0, .010, 0), (.0115, .022, .0065), PRE, .0018, m)
    c.caixa((0, .0245, 0), (.0082, .008, .0028), 'mat_metal_escuro', .0009, m)
    c.objeto()
    exportar('tomada.glb')


def bateria():
    """Bateria de celular, deitada. 5 x 0,7 x 7 cm; contatos para trás (-Z)."""
    nova_cena()
    p = Peca('bateria')
    p.caixa((0, .0035, 0), (.050, .007, .070), PRE, .0018, seg=2)
    cinza = material('mat_cor_etiqueta_bateria', '#c9ccc8', .5)
    amar = material('mat_cor_aviso', '#e0a92c', .5)
    deitar = mover(0, .00715, 0) @ rot(-90)
    p.quadro((0, -.004, 0), .044, .052, cinza, deitar)
    raio = [(.004, .014), (-.008, -.003), (-.001, -.003), (-.004, -.017), (.008, .002), (.001, .002)]
    p.forma([raio], .0002, amar, deitar @ mover(-.010, -.001, .0001))
    p.texto('3,7 V', .0065, PRE, deitar @ mover(.0085, .006, .0002), res=1)
    p.texto('+  -', .0065, PRE, deitar @ mover(.0085, -.006, .0002), res=1)
    p.quadro((0, -.023, .0002), .038, .0022, PRE, deitar)
    for x in (-.009, -.003, .003, .009):
        p.caixa((x, .0036, -.0350), (.0038, .0036, .0006), LAT)
    p.objeto()
    exportar('bateria.glb')


def cachorro():
    """Tico, vira-lata caramelo de coleira de couro. Frente para +Z. cabeca gira no pescoço; cauda, na base."""
    nova_cena()
    car = material('mat_cor_caramelo', '#b9793f', .95)
    claro = material('mat_cor_caramelo_claro', '#e0bf92', .95)
    couro = material('mat_cor_couro', '#5a3a22', .7)
    p = Peca('corpo')
    p.esfera((0, .365, -.015), (.105, .118, .235), car, 18, 12)
    p.esfera((0, .385, .130), (.098, .118, .115), car, 14, 9)          # peito
    p.esfera((0, .335, .165), (.066, .090, .092), claro, 12, 8)
    p.tubo([(0, .400, .150), (0, .465, .215), (0, .520, .250)], [.082, .070, .062], car, 12)
    for s in (-1, 1):
        p.esfera((s * .070, .315, -.155), (.050, .095, .075), car, 10, 7)       # coxa
        p.tubo([(s * .075, .280, -.165), (s * .078, .160, -.215), (s * .078, .035, -.195)], [.040, .024, .021], car, 8)
        p.tubo([(s * .062, .310, .135), (s * .064, .170, .140), (s * .064, .035, .145)], [.038, .025, .022], car, 8)
        for z in (-.185, .158):
            p.esfera((s * .072, 0, z), (.030, .040, .043), claro, 10, 4, y0=0)
    a = mover(0, .478, .224) @ rot(x=40)
    p.torno([(.0705, -.012), (.0755, -.010), (.0745, .012), (.0690, .014)], couro, 14, a)
    p.torno([(0, -.002), (.016, -.002), (.016, .002), (0, .002)], LAT, 10, mover(0, .435, .300) @ rot(x=78))
    p.objeto()
    n = (0, .520, .245)
    c = Peca('cabeca')
    c.esfera((0, .590, .275), (.088, .084, .092), car, 18, 12)
    c.esfera((0, .562, .358), (.046, .040, .072), claro, 12, 8)                 # focinho
    c.esfera((0, .585, .420), (.018, .014, .013), PRE, 8, 6)
    c.esfera((0, .535, .345), (.034, .016, .058), claro, 10, 6)
    for s in (-1, 1):
        c.esfera((s * .036, .612, .349), (.0105, .0135, .008), PRE, 8, 6)
        # orelha caída, dobrada para a frente
        v = [(s * .040, .662, .262), (s * .078, .636, .240), (s * .064, .655, .290), (s * .112, .640, .262), (s * .098, .585, .300),
             (s * .118, .592, .262)]
        f = [(0, 1, 3, 2), (2, 3, 5, 4)]
        for fs, d in ((f, 0), ([tuple(reversed(q)) for q in f], -.006)):
            vv = [(x + s * d, y + d * .4, z) for x, y, z in v]
            c._juntar(vv, fs if s > 0 else [tuple(reversed(q)) for q in fs], material('mat_cor_caramelo_escuro', '#7d4c26', .95), recalcular=False)
    c.objeto(origem=n)
    r = Peca('cauda')
    r.tubo([(0, .420, -.225), (0, .470, -.275), (0, .545, -.300), (0, .605, -.275), (0, .630, -.235)], [.026, .026, .024, .018, .006], car, 9)
    r.objeto(origem=(0, .420, -.225))
    exportar('cachorro.glb')


if __name__ == '__main__':
    for q in sys.argv[1:] or ['cartao_pousada', 'tomada', 'bateria', 'cachorro']:
        globals()[q]()
