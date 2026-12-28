"""Escreve modelos/arquitetura/montagem_trecho2.json.

Por comodo, no mesmo formato de modelos/exterior/montagem.json: modelo -> lista de [x, y, z, giro Y, escala, tombo].
A chave do modelo e o caminho usado por Pecas.por ("arquitetura/sofa", "externos/poltrona", "objetos/tomada").
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.normpath(os.path.join(AQUI, "..", "..", "modelos", "arquitetura", "montagem_trecho2.json"))
A, E, O = "arquitetura/", "externos/", "objetos/"
J = 0.005


def p(x, y, z, giro=0, escala=1.0, tombo=0):
    return [round(x, 3), round(y, 3), round(z, 3), giro, escala, tombo]


MX, MZ = 8.7, -0.6            # centro da mesa principal
CAD = (-1.32, -0.44, 0.44, 1.32)
SX, SZ = -8.2, 0.45           # sofa
SALA = {
    A + "porta_simples": [p(-6.3, 0, -4)],
    A + "tapete_grande": [p(SX, 0, -1.45)],
    A + "sofa": [p(SX, 0, SZ, 180)],
    E + "poltrona": [p(-6.25, 0, -1.6, -72), p(-10.15, 0, -1.6, 72)],
    A + "mesa_centro": [p(SX, 0.015, -1.3)],
    A + "revistas": [p(SX - 0.05, 0.44, -1.3)],
    A + "caneca_chocolate": [p(-7.80, 0.44, -1.12, 40), p(-8.62, 0.44, -1.50, 200), p(SX - 0.97, 0.642, 0.28, 110)],
    A + "chave_pequena": [p(SX + 0.2865, 0.463, 0.32, 80)],
    E + "mesa_canto": [p(-6.78, 0, 0.42), p(-10.45, 0, -0.55)],
    A + "abajur": [p(-6.78, 0.55, 0.42), p(-10.45, 0.55, -0.55)],
    A + "estante": [p(-11.02, 0, -3.835)],
    A + "pilha_lenha": [p(-9.90, 0, -3.13, 4)],
    A + "rack": [p(-4.375, 0, -2.2, -90), p(-8.5, 0, 2.775, 180)],
    A + "tv_tubo": [p(-4.44, 0.56, -2.2, -90)],
    A + "radio_antigo": [p(-8.55, 0.56, 2.76, 174)],
    A + "caixa_presentes": [p(-9.95, 0, 2.55, 170)],
    A + "fotos_construcao": [p(-4.155, 1.60, 2.10, -90)],
    E + "quadro_paisagem": [p(SX, 1.95, -3.605, 0, 1.25)],
    E + "vaso_folhagem": [p(-11.72, 0, 2.38)],
    O + "tomada": [p(-4.155, 0.35, -1.05, -90)],
}
SALAO = {
    A + "porta_simples": [p(5.2, 0, -4)],
    A + "mesa_salao": [p(MX, 0, MZ)],
    A + "mesa_posta": [p(MX, 0.7605, MZ)],
    A + "comida": [p(MX, 0.761, MZ)],
    A + "cadeira": [p(MX + x, 0, MZ - 0.68, 0) for x in CAD] + [p(MX + x, 0, MZ + 0.68, 180) for x in CAD[:3]] + [p(MX + 1.40, 0, MZ + 1.02, 200)]
    + [p(12.4, 0, -0.66, 0), p(12.4, 0, 0.66, 180), p(10.27, 0, 2.05, 90), p(11.63, 0, 2.05, -90)],
    A + "mesa_pequena": [p(12.4, 0, 0), p(10.95, 0, 2.05)],
    A + "lustre": [p(7.7, 2.9, MZ), p(9.7, 2.9, MZ)],
    A + "aparador": [p(MX, 0, -3.775)],
    A + "garrafas_vinho": [p(8.18, 0.90, -3.74)],
    A + "castical": [p(8.74, 0.90, -3.77)],
    A + "retrato_vale": [p(9.28, 0.90, -3.74, -8)],
    A + "relogio_romano": [p(MX, 1.80, -4)],
    A + "quadro_avisos": [p(6.98, 1.58, -4)],
    E + "quadro_paisagem": [p(4.155, 1.62, -1.2, 90, 1.25)],
    E + "vaso_samambaia": [p(12.75, 0, -3.42)],
    E + "vaso_folhagem": [p(4.80, 0, -3.25)],
    O + "tomada": [p(8.6, 0.35, 3, 180)],
}
ESCRITORIO = {
    A + "escrivaninha": [p(-1.45, 0, -5.10, 90)],
    A + "cadeira_escritorio": [p(-0.72, 0, -5.05, -98)],
    O + "computador": [p(-1.50, 0.762, -5.50, 97)],
    O + "luminaria": [p(-1.60, 0.762, -4.45, 90)],
    A + "papeis_escritorio": [p(-1.31, 0.762, -4.86, 90)],
    A + "retrato_meninas": [p(-1.62, 0.762, -4.78, 68)],
    A + "arquivo_metal": [p(-3.62, 0, -6.69)],
    A + "monitor_seguranca": [p(-3.60, 1.32, -6.66, 40)],
    A + "estante": [p(-2.15, 0, -6.835)],
    E + "quadro_paisagem": [p(-4, 1.62, -5.05, 90, 1.25)],
    E + "caixa_papelao": [p(-0.38, 0, -6.55, 8)],
    E + "cabideiro": [p(-0.42, 0, -3.62)],
}

CX, CZ = 7.7, -7.1            # mesa de preparo
COZINHA = {
    A + "geladeira": [p(4.86, 0, -9.615)],
    A + "bancada_pia": [p(6.62, 0, -9.65)],
    A + "prateleira_temperos": [p(6.62, 1.60, -10)],
    A + "fogao": [p(8.38, 0, -9.625)],
    A + "panelas_fogao": [p(8.38, 0.891, -9.625)],
    A + "coifa": [p(8.38, 0, -9.985)],
    A + "bancada_gaveta": [p(9.94, 0, -9.65)],
    A + "radio_branco": [p(10.42, 0.90, -9.70, -14)],
    A + "mesa_preparo": [p(CX, 0, CZ)],
    A + "preparo": [p(CX, 0.9005, CZ)],
    A + "panelas_penduradas": [p(CX, 2.9, CZ)],
    A + "quadro_funcionarios": [p(4.167, 1.64, -7.3, 90)],
    A + "estante_mantimentos": [p(9.90, 0, -4.40, 180)],
    A + "limpeza_canto": [p(10.80, 0, -7.35, -90)],
    A + "luminaria_fluorescente": [p(6.02, 2.9, -7.4, 90), p(9.78, 2.9, -7.4, 90)],
    O + "tomada": [p(9.75, 1.18, -9.989)],
}
BX, BZ = -8.9, -7.3           # mesa de sinuca
JOGOS = {
    A + "mesa_sinuca": [p(BX, 0, BZ)],
    A + "bolas_sinuca": [p(BX, 0.7655, BZ)],
    A + "taco": [p(BX - 0.72, 0.8055, BZ + 0.15, -45)],
    A + "giz": [p(BX + 0.42, 0.8055, BZ + 0.70, 25)],
    A + "luminaria_sinuca": [p(BX, 2.9, BZ)],
    A + "alvo_dardos": [p(-12.299, 1.73, -5.35, 90)],
    A + "placar": [p(-12.3, 1.68, -7.3, 90)],
    A + "taqueira": [p(-5.053, 0, -7.4, -90)],
    A + "estante_jogos": [p(-10.95, 0, -9.745)],
    A + "fotos_vitoria": [p(-8.3, 1.70, -10)],
    A + "banco": [p(-8.3, 0, -9.69)],
    A + "mesa_bistro": [p(-5.95, 0, -9.15)],
    A + "banqueta": [p(-6.60, 0, -8.98, 20), p(-5.72, 0, -8.50, 65)],
    A + "cervejas": [p(-5.95, 1.0505, -9.15)],
    A + "caixa_som": [p(-6.06, 1.0505, -9.04, 40)],
    O + "tomada": [p(-5, 0.35, -6.2, -90)],
}

SERVICO = {
    A + "porta_servico": [p(11, 0, -6.5, -90)],
    A + "porta_maquinas": [p(11.75, 0, -14)],
    A + "tanque": [p(13.02, 0, -4.70, -90)],
    A + "capas": [p(13.298, 0, -8.30, -90)],
    A + "botas": [p(13.17, 0, -8.32, -90)],
    A + "varal": [p(13.298, 0, -10.95, -90)],
    A + "lampada_nua": [p(12.225, 2.9, -8.9)],
    A + "mariposas": [p(12.15, 0, -8.95)],
    A + "pegadas_lodo": [p(0, 0, 0)],
    O + "tomada": [p(11.158, 1.10, -7.05, 90)],
}
GX, GZ = 10.3, -17.1          # gerador
MAQUINAS = {
    A + "gerador": [p(GX, 0, GZ)],
    A + "cabos": [p(0, 0, 0)],
    A + "painel": [p(10.0, 1.55, -19.798)],
    A + "medidor": [p(9.05, 1.60, -19.798)],
    A + "bancada_mauro": [p(7.625, 0, -17.2, 90)],
    A + "armario_ferramentas": [p(8.05, 0, -14.39, 180)],
    A + "viga": [p(10.3, 2.93, -15.60)],
    A + "mancha": [p(10.25, 0, -15.50)],
    A + "relogio_destruido": [p(10.95, 0, -14.75, 25)],
    A + "alcapao": [p(8.85, 0, -15.75)],
    A + "planta_antiga": [p(13.298, 1.62, -16.55, -90)],
    A + "lampada_grade": [p(9.75, 3.204, -16.65)],
    A + "galoes": [p(7.86, 0, -19.53)],
    O + "tomada": [p(7.302, 1.10, -15.55, 90)],
}

if __name__ == "__main__":
    comodos = {"sala_estar": SALA, "salao": SALAO, "escritorio": ESCRITORIO, "cozinha": COZINHA, "sala_jogos": JOGOS, "servico": SERVICO, "maquinas": MAQUINAS}
    txt = "{\n" + ",\n".join(f'"{n}": {{\n' + ",\n".join(f'  "{m}": {json.dumps(v)}' for m, v in d.items()) + "\n}" for n, d in comodos.items()) + "\n}\n"
    json.loads(txt)
    open(SAIDA, "w").write(txt)
    print("OK", SAIDA, {n: sum(map(len, d.values())) for n, d in comodos.items()})
