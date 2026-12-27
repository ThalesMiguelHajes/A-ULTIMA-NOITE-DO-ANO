"""Prepara o elenco a partir da biblioteca Microsoft Rocketbox (MIT): pessoas e animações compartilhadas.

Uso: python -I preparar_personagens.py <pasta com os FBX e TGA baixados> <pasta de saída> <pessoa...|animacoes>
(python com bpy 5.x, numpy e Pillow). A lista de arquivos de origem está em ORIGEM.md.

Cada pessoa: 1 malha com até 5 mil triângulos, 1 textura 1024, 2 superfícies, 57 ossos, sem clipes.
`animacoes.glb`: os clipes de todos, no mesmo esqueleto (rotações iguais para qualquer corpo da biblioteca).
Blender: frente para -Y (vira +Z no Godot), chão em z=0, metros.
"""
import math
import os
import sys

import bpy                              # antes de bmesh
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from PIL import Image, ImageDraw, ImageFilter

PASTA, SAIDA = sys.argv[1:3] if len(sys.argv) > 3 else ('', '')
FPS = 30

# ================================================================== ELENCO: é aqui que se muda uma pessoa
# corpo / tex      avatar da Rocketbox e prefixo das texturas dele
# cabeca_de        troca a cabeça pela de outro avatar (corpo, tex)
# altura           escala do corpo inteiro
# tri              triângulos do corpo e da cabeça antes dos acessórios
# tintas           lista de (áreas, cor, opções): repinta a roupa guardando as dobras. Áreas em fração da textura do corpo.
#                  opções: fora=áreas a pular; teto=brilho máximo; forca=contraste; chapado=True cobre estampa; s=(mín, máx) saturação e v=(mín, máx) brilho que entram; liso=True apaga listras, zíper e estampa
# volume           (áreas, metros): roupa mais larga
# pinturas         funções extras sobre a textura
# pecas            acessórios, ver PECAS no fim do arquivo
# la               cores de lã (gorro, cachecol, gola)
# clipes           nome usado no jogo -> clipe de animacoes.glb
MAOS_F = [(0, 0, .22, .27), (.79, 0, 1, .27)]
MAOS_M = [(0, .83, .25, 1), (.75, .83, 1, 1)]
CORPO_F = [(.17, 0, .79, .27), (0, .27, 1, .53), (.28, .5, .72, 1)]                   # casaco dos corpos femininos
CORPO_M = [(.29, 0, .71, .82), (0, .42, .31, .82), (.69, .42, 1, .82)]                # casaco dos corpos masculinos
PERNAS_F = [(0, .53, .30, 1), (.69, .53, 1, 1)]
PERNAS_M = [(0, 0, .30, .44), (.69, 0, 1, .44)]
PES_M = [(.20, .70, .325, 1), (.325, .83, .42, 1), (.58, .83, .675, 1), (.675, .70, .79, 1)]
PES_F = [(.17, .10, .305, .29), (.68, .10, .83, .29)]
PEITO_M = [(.45, .36, .555, .64)]

LIVIA_PECAS = [('caneta', {}), ('cracha', dict(x=.085, z=1.27, torto=16))]
ELENCO = {
    # ---- pousada
    'beatriz': dict(
        corpo='Female_Adult_09', tex='f009', limpa_fios=True, altura=1.0, tri=dict(corpo=2280, cabeca=1900),
        pinturas=['cardigan', 'olheiras', 'gola'], gola=(1.487, (92, 60, 78)), volume=('ameixa', .026),
        la=((92, 60, 78), (60, 40, 52)), pecas=[('gola_la', dict(z=1.462, alt=.040, folga=.007))],
        clipes=dict(parado='parado_f1', andar='andar_f1', falar='falar_f1', digitar='digitar', sentado='sentado_f1')),
    'osvaldo': dict(
        corpo='Male_Adult_03', tex='m004', altura=1.0, tri=dict(corpo=1250, cabeca=1900),
        pinturas=['paleto_la'], la=((38, 36, 38), (38, 36, 38)), pecas=[('poncho', {}), ('boina', {}), ('cuia', {})],
        clipes=dict(parado='parado_m1', andar='andar_m1', falar='falar_m1', acenar='acenar', sentado='sentado_m1')),
    'livia': dict(
        corpo='Medical_Female_02', tex='f153', altura=.97, tri=dict(corpo=2350, cabeca=1900),
        tintas=[(CORPO_F + [(.66, .5, 1, .64)], (160, 112, 34), dict(s=(0, .16), v=(50, 255), forca=1.25)),
                (CORPO_F + [(0, .49, .34, .64)], (176, 166, 148), dict(s=(.12, 1), matiz=(190, 260))),
                (PERNAS_F, (46, 54, 72), dict(s=(0, 1), v=(8, 90), fora=[(0, .5, .34, .64), (.66, .5, 1, .64)]))],
        pecas=LIVIA_PECAS, clipes=dict(parado='parado_f2', andar='andar_f2', falar='falar_f2', sentado='sentado_f1')),
    'livia_trabalho': dict(
        corpo='Business_Female_04', tex='f020', altura=.97, tri=dict(corpo=2300, cabeca=1900),
        tintas=[(CORPO_F, (58, 66, 38), dict(s=(0, .30), v=(6, 90), liso=True, fora=PES_F)),
                (PERNAS_F, (40, 45, 32), dict(s=(0, .30), v=(6, 90), liso=True))],
        pinturas=['sem_colar'], pecas=LIVIA_PECAS, clipes=dict(parado='parado_f2', andar='andar_f2', falar='falar_f2', sentado='sentado_f1')),
    'mauro': dict(
        corpo='Construction_Male_02', tex='m101', cabeca_de=('Gardener_Male_01', 'm106'), altura=.97, tri=dict(corpo=2150, cabeca=1800),
        tintas=[(CORPO_M, (92, 112, 136), dict(s=(.45, 1), v=(20, 255), liso=True, fora=[(.452, .60, .556, .84)])),
                (PERNAS_M + [(.452, .60, .556, .84)], (30, 48, 84), dict(s=(.45, 1), v=(10, 255), liso=True)),
                (CORPO_M + [(.3, .78, .7, .93)], (120, 116, 110), dict(s=(0, .3), v=(60, 255)))],
        pinturas=['jeans', 'graxa'], pecas=[('radio_cinto', {})],
        clipes=dict(parado='parado_m2', andar='andar_m2', falar='falar_m2', sentado='sentado_m1')),
    'helena': dict(
        corpo='Female_Adult_07', tex='f007', altura=.99, tri=dict(corpo=2200, cabeca=1850),
        tintas=[(CORPO_F, (112, 70, 48), dict(s=(.1, .62), v=(14, 120), fora=[(.45, .48, .56, .56), (0, .53, .31, 1), (.69, .53, 1, 1)] + PES_F))],
        pinturas=['sem_colar', 'cicatriz_sobrancelha'], pecas=[('camera', {})],
        clipes=dict(parado='parado_f3', andar='andar_f1', falar='falar_f1', sentado='sentado_f1')),
    'gustavo': dict(
        corpo='Male_Adult_07', tex='m013', altura=1.05, tri=dict(corpo=2100, cabeca=1700),
        tintas=[(CORPO_M, (54, 70, 102), dict(s=(0, .25), v=(14, 200), fora=[(.455, .42, .545, .84), (0, .4, .3, .445), (.7, .4, 1, .445)]))], volume=(CORPO_M, .040),
        pinturas=['gomos'], la=((132, 52, 42), (110, 40, 32)), pecas=[('gorro', {}), ('caixa_de_som', {})],
        clipes=dict(parado='parado_m3', andar='andar_m3', falar='falar_m3', sentado='sentado_m1')),
    # ---- agentes
    'kim': dict(
        corpo='Male_Adult_10', tex='m024', altura=.98, tri=dict(corpo=2100, cabeca=1900),
        tintas=[(CORPO_M + [(.325, .80, .675, 1)], (46, 58, 58), dict(s=(0, 1), v=(8, 255), liso=True, teto=1.12)),
                (PERNAS_M, (44, 44, 48), dict(s=(0, 1), v=(8, 255), liso=True, teto=1.12)),
                (PES_M, (44, 34, 28), dict(s=(0, 1), v=(8, 255), liso=True))],
        volume=(CORPO_M, .012), pinturas=['gola', 'zíper'], gola=(1.535, (28, 28, 32)),
        la=((28, 28, 32), (28, 28, 32)),
        pecas=[('gola_la', dict(z=1.512, alt=.042, folga=.007)), ('tapa_olho', dict(lado='d')), ('brincos', {})],
        clipes=dict(parado='parado_m4', andar='andar_m2', falar='falar_m2', sentado='sentado_m2', sentado_carro='carro_m2')),
    # os quatro abaixo são PROVISÓRIOS: o dono ainda vai descrever. Cor de roupa para reconhecer de longe.
    'kaio': dict(
        provisorio=True, corpo='Male_Adult_20', tex='m027', altura=.99, tri=dict(corpo=2500, cabeca=2150),
        tintas=[(CORPO_M + [(.33, .76, .67, .795), (.41, .76, .59, .97)], (160, 80, 42), dict(s=(0, 1), v=(8, 120))),
                ([(0, .69, .27, .86), (.73, .69, 1, .86)], (70, 70, 74), dict(s=(0, 1), v=(8, 255), liso=True))],
        pecas=[('anel', {})],
        clipes=dict(parado='parado_m5', andar='andar_m3', falar='falar_m2', sentado='sentado_m1', sentado_carro='carro_m1', dirigindo='dirigindo')),
    'leroy': dict(
        provisorio=True, corpo='Male_Adult_02', tex='m003', altura=1.02, tri=dict(corpo=1950, cabeca=1800),
        tintas=[(CORPO_M, (76, 98, 124), dict(s=(0, .6), v=(30, 255)))],
        la=((176, 166, 146), (150, 140, 120)), pecas=[('cachecol', {})],
        clipes=dict(parado='parado_m3', andar='andar_m2', falar='falar_m3', sentado='sentado_m2', sentado_carro='carro_m2')),
    'caio': dict(
        provisorio=True, corpo='Male_Adult_04', tex='m006', altura=.96, tri=dict(corpo=2250, cabeca=1800),
        tintas=[(CORPO_M, (62, 84, 54), dict(s=(0, .35), v=(8, 75))),
                (PEITO_M + [(.29, .78, .71, .87), (.29, 0, .36, .17), (.64, 0, .71, .17)], (60, 62, 66), dict(s=(.2, 1), v=(62, 255), chapado=True)),
                ([(.25, .80, .42, 1), (.58, .80, .75, 1)], (70, 62, 54), dict(s=(0, 1), v=(8, 255), liso=True)),
                ([(.23, .64, .31, .82), (.67, .64, .77, .82)], (52, 48, 44), dict(s=(0, .25), v=(105, 255)))],
        pecas=[], clipes=dict(parado='parado_m2', andar='andar_m3', falar='falar_m2', sentado='sentado_m1', sentado_carro='carro_m1')),
    'agnes': dict(
        provisorio=True, corpo='Female_Adult_15', tex='f018', altura=.95, tri=dict(corpo=2100, cabeca=1700),
        tintas=[(CORPO_F, (116, 74, 106), dict(s=(.12, 1), v=(20, 255), matiz=(200, 270))),
                ([(0, .70, .30, .87), (.69, .70, 1, .87)], (26, 25, 30), dict(s=(0, 1), v=(8, 255), liso=True))],
        pecas=[], clipes=dict(parado='parado_f4', andar='andar_f2', falar='falar_f2', sentado='sentado_f1', sentado_carro='carro_f1')),
}

# clipe -> (arquivo da Rocketbox, opções). laco=(mín, máx) quadros; cap=quadros; quieto='e'|'d'|'ed' braços presos ao parado
CLIPES = {
    'parado_f1': ('f_idle_breathe_01', {}), 'parado_f2': ('f_idle_neutral_02', dict(laco=(150, 270))),
    'parado_f3': ('f_idle_neutral_05', dict(laco=(150, 270))), 'parado_f4': ('f_idle_move_01', dict(laco=(150, 270))),
    'parado_m1': ('m_idle_breathe_01', {}), 'parado_m2': ('m_idle_neutral_02', dict(laco=(150, 270))),
    'parado_m3': ('m_idle_neutral_05', dict(laco=(150, 270))), 'parado_m4': ('m_idle_breathe_02', dict(laco=(80, 200))),
    'parado_m5': ('m_idle_look_around_01', dict(laco=(150, 270))),
    'andar_f1': ('f_walk_neutral_01', dict(anda=True)), 'andar_f2': ('f_walk_neutral_02', dict(anda=True)),
    'andar_m1': ('m_walk_slow_01', dict(anda=True, quieto='ed')), 'andar_m2': ('m_walk_neutral_01', dict(anda=True)),
    'andar_m3': ('m_walk_cool_01', dict(anda=True, quieto='d', base='parado_m3')),
    'falar_f1': ('f_gestic_talk_neutral_01', dict(laco=(120, 210), fala=True)),
    'falar_f2': ('f_gestic_talk_relaxed_01', dict(laco=(120, 210), fala=True)),
    'falar_m1': ('m_gestic_talk_neutral_01', dict(laco=(120, 210), quieto='ed', fala=True)),
    'falar_m2': ('m_gestic_talk_neutral_01', dict(laco=(120, 210), fala=True)),
    'falar_m3': ('m_gestic_talk_relaxed_01', dict(laco=(120, 210), quieto='d', base='parado_m3', fala=True)),
    'acenar': ('m_wave_01', {}),
    'sentado_m1': ('m_sit_chair_idle_neutral_01', dict(laco=(120, 210), senta='cadeira')),
    'sentado_m2': ('m_sit_chair_breathe_01', dict(laco=(120, 210), senta='cadeira', abre=.03)),
    'sentado_f1': ('f_sit_chair_idle_neutral_01', dict(laco=(120, 210), senta='cadeira', abre=-.03)),
    'carro_m1': ('m_sit_chair_idle_neutral_01', dict(laco=(120, 210), senta='carro')),
    'carro_m2': ('m_sit_chair_breathe_01', dict(laco=(120, 210), senta='carro', abre=.03)),
    'carro_f1': ('f_sit_chair_idle_neutral_01', dict(laco=(120, 210), senta='carro', abre=-.03)),
    'dirigindo': ('m_sit_chair_idle_neutral_01', dict(laco=(120, 210), senta='carro', volante=True)),
    'digitar': ('f_idle_breathe_01', dict(teclado=True)),
}

# medidas do jogo, em metros, no espaço da pessoa (Blender: frente -Y)
ASSENTO = .45                           # altura do assento sobre a origem, em todos os clipes sentados
QUADRIL_NO_BANCO = .105                 # altura da junta do quadril sobre o assento
PISO_DO_CARRO = -.075                   # chão do carro em relação ao assento
VOLANTE = dict(centro=(0, -.315, .515), raio=.186, inclina=24)
TECLADO = dict(centro=(0, -.36, 1.08 + .030), largura=.36)      # topo das teclas; ver ORIGEM.md para a posição no balcão

# ------------------------------------------------------------------ nomes dos ossos
NOMES = {'Pelvis': 'quadril', 'Spine': 'coluna1', 'Spine1': 'coluna2', 'Spine2': 'coluna3', 'Neck': 'pescoco',
         'Head': 'cabeca', 'MJaw': 'queixo', 'REye': 'olho_d', 'LEye': 'olho_e', 'REyeBlinkTop': 'palpebra_d',
         'LEyeBlinkTop': 'palpebra_e'}
for _l, _s in (('L', 'e'), ('R', 'd')):
    for _a, _b in (('Clavicle', 'ombro'), ('UpperArm', 'braco'), ('Forearm', 'antebraco'), ('Hand', 'mao'),
                   ('Thigh', 'coxa'), ('Calf', 'perna'), ('Foot', 'pe'), ('Toe0', 'ponta')):
        NOMES[f'{_l} {_a}'] = f'{_b}_{_s}'
    for _d in range(5):
        for _f, _n in (('', 1), ('1', 2), ('2', 3)):
            NOMES[f'{_l} Finger{_d}{_f}'] = f'dedo{_d}{_n}_{_s}'
QUEIXO = {'MBottomLip', 'MTongue', 'LMouthBottom', 'RMouthBottom'}      # vão para o queixo; o resto do rosto, para a cabeça


def nome(osso):
    c = osso.replace('Bip01 ', '')
    return NOMES.get(c) or ('queixo' if c in QUEIXO else 'cabeca')


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS


def importar(arq):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(PASTA, arq))
    novos = [o for o in bpy.data.objects if o not in antes]
    return novos, next(o for o in novos if o.type == 'ARMATURE')


def rigida(m):
    """Tira a escala de uma matriz (os FBX vêm em centímetros)."""
    return Matrix.Translation(m.translation) @ m.to_quaternion().to_matrix().to_4x4()


# ------------------------------------------------------------------ corpo e esqueleto
def parte(mt):
    n = mt.name.lower()
    return 'cabeca' if 'head' in n else 'cabelo' if 'opacity' in n else 'corpo' if 'body' in n else 'fora'


def ler_corpo(fbx, partes):
    """Malha em metros só com as partes pedidas, pesos nos ossos novos; estetoscópio e capacete ficam de fora."""
    novos, a0 = importar(fbx + '.fbx')
    m0 = next(o for o in novos if o.type == 'MESH')
    repouso, pais, ordem = {}, {}, []
    for b in a0.data.bones:
        n = nome(b.name)
        if b.name.replace('Bip01 ', '') in NOMES:
            repouso[n] = rigida(a0.matrix_world @ b.matrix_local)
            pais[n] = nome(b.parent.name) if b.parent else None
            ordem.append(n)
    me = m0.data.copy()
    me.transform(m0.matrix_world)
    grupos = [nome(g.name) for g in m0.vertex_groups]
    pesos = []
    for v in m0.data.vertices:
        d = {}
        for g in v.groups:
            if g.weight > 0:
                d[grupos[g.group]] = d.get(grupos[g.group], 0) + g.weight
        s = sum(d.values()) or 1
        pesos.append({k: w / s for k, w in d.items()})
    for o in novos:
        bpy.data.objects.remove(o)
    ob = bpy.data.objects.new('corpo', me)
    bpy.context.collection.objects.link(ob)
    por_pesos(ob, pesos)
    ps = [parte(m) for m in me.materials]
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if ps[f.material_index] not in partes], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # ilhas pequenas presas ao corpo (crachá, colar, anel, pingente): não estão nas descrições
    vistos, fora = set(), []
    for v0 in bm.verts:
        if v0 in vistos:
            continue
        ilha, pilha = [], [v0]
        vistos.add(v0)
        while pilha:
            v = pilha.pop()
            ilha.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in vistos:
                    vistos.add(w)
                    pilha.append(w)
        tam = max((v.co - ilha[0].co).length for v in ilha)
        if len(ilha) < 45 and tam < .13 and all(ps[f.material_index] != 'cabelo' for v in ilha for f in v.link_faces):
            fora += ilha
    print('  adornos do modelo original tirados:', len(fora), 'vértices')
    bmesh.ops.delete(bm, geom=fora, context='VERTS')
    bm.to_mesh(me)
    bm.free()
    return ob, repouso, pais, ordem


def esqueleto(repouso, pais, ordem):
    ad = bpy.data.armatures.new('esqueleto')
    arm = bpy.data.objects.new('esqueleto', ad)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n in ordem:
        e = ad.edit_bones.new(n)
        e.head = (0, 0, 0)
        e.tail = (0, .06, 0)
        e.matrix = repouso[n]
        if pais[n]:
            e.parent = ad.edit_bones[pais[n]]
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


def por_pesos(ob, pesos):
    ob.vertex_groups.clear()
    gs = {}
    for i, d in enumerate(pesos):
        for n, w in sorted(d.items(), key=lambda q: -q[1])[:4]:
            if n not in gs:
                gs[n] = ob.vertex_groups.new(name=n)
            gs[n].add([i], w, 'REPLACE')


def ler_pesos(ob):
    ns = [g.name for g in ob.vertex_groups]
    return [{ns[g.group]: g.weight for g in v.groups} for v in ob.data.vertices]


# ------------------------------------------------------------------ clipes
def ler_clipe(arq, ordem, repouso, pais):
    """Lista de quadros: {osso: rotação no mundo} e posição do quadril. Os esqueletos têm os mesmos eixos."""
    novos, a = importar(arq + '.max.fbx')
    fim = int(a.animation_data.action.frame_range[1])
    inv = {nome(b.name): b.name for b in a.data.bones if b.name.replace('Bip01 ', '') in NOMES}
    q = []
    for f in range(1, fim + 1):
        bpy.context.scene.frame_set(f)
        rot = {n: (a.matrix_world @ a.pose.bones[inv[n]].matrix).to_quaternion() for n in ordem}
        q.append((rot, (a.matrix_world @ a.pose.bones[inv['quadril']].matrix).translation.copy()))
    alt = q[0][1].z
    for o in novos:
        bpy.data.objects.remove(o)
    k = repouso['quadril'].translation.z / alt if .8 < repouso['quadril'].translation.z / alt < 1.25 else 1
    return [(r, p * k) for r, p in q]


def distancia(a, b):
    return sum(1 - abs(a[0][n].dot(b[0][n])) for n in a[0])


def mistura(a, b, t):
    return {n: a[0][n].slerp(b[0][n] if a[0][n].dot(b[0][n]) >= 0 else -b[0][n], t) for n in a[0]}, a[1].lerp(b[1], t)


def fazer_laco(q, faixa, n=12):
    """Acha o trecho que melhor emenda e mistura os últimos n quadros com os que vêm antes do começo."""
    melhor = min(((distancia(q[i], q[j]), i, j) for i in range(n, len(q) - faixa[0], 6)
                  for j in range(i + faixa[0], min(i + faixa[1], len(q)), 6)), key=lambda x: x[0])
    _, i, j = melhor
    r = q[i:j]
    for k in range(n):
        t = (k + 1) / n
        r[len(r) - n + k] = mistura(r[len(r) - n + k], q[i - n + k], t)
    return r + [r[0]]


def no_lugar(q):
    """Tira o avanço do quadril (o jogo é que move a pessoa) e devolve a velocidade do passo."""
    d = q[-1][1] - q[0][1]
    d.z = 0
    n = len(q) - 1
    c = sum((p for _, p in q), Vector()) / len(q)
    r = [(rot, p - d * (k / n)) for k, (rot, p) in enumerate(q)]
    m = sum((p for _, p in r), Vector()) / len(r)
    return [(rot, Vector((p.x - m.x, p.y - m.y, p.z))) for rot, p in r], d.length / (n / FPS), c


def fk(quadro, ordem, repouso, pais):
    rot, pq = quadro
    M = {}
    for n in ordem:
        R = rot[n].to_matrix().to_4x4()
        if pais[n] is None:
            M[n] = Matrix.Translation(pq) @ R
        else:
            loc = (repouso[pais[n]].inverted() @ repouso[n]).translation
            M[n] = Matrix.Translation(M[pais[n]] @ loc) @ R
    return M


def gravar(arm, nm, quadros, ordem, repouso, pais, passo=2):
    base = {n: arm.data.bones[n].matrix_local for n in ordem}          # repouso do esqueleto que guarda os clipes
    ac = bpy.data.actions.new(nm)
    arm.animation_data_create()
    arm.animation_data.action = ac
    ant = {}
    lista = list(range(0, len(quadros), passo))
    if lista[-1] != len(quadros) - 1:
        lista.append(len(quadros) - 1)
    for f in lista:
        M = fk(quadros[f], ordem, repouso, pais)
        for n in ordem:
            pb = arm.pose.bones[n]
            pb.rotation_mode = 'QUATERNION'
            if pais[n]:
                b = (base[pais[n]].inverted() @ base[n]).inverted() @ (M[pais[n]].inverted() @ M[n])
            else:
                b = base[n].inverted() @ M[n]
                pb.location = b.translation
                pb.keyframe_insert('location', frame=f)
            qt = b.to_quaternion()
            if n in ant and ant[n].dot(qt) < 0:
                qt = -qt
            ant[n] = qt
            pb.rotation_quaternion = qt
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for fc in ac.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    arm.animation_data.action = None
    t = arm.animation_data.nla_tracks.new()
    t.name = nm
    t.strips.new(nm, 0, ac)
    return ac


def girar(quadro, ossos, raiz, eixo, graus):
    """Gira, no mundo, um ramo inteiro do esqueleto."""
    R = Quaternion(eixo, math.radians(graus))
    rot = dict(quadro[0])
    for n in ossos:
        rot[n] = R @ rot[n]
    return rot, quadro[1]


def ramo(raiz, pais, ordem):
    r = [raiz]
    for n in ordem:
        if pais[n] in r:
            r.append(n)
    return r


def aplicar(quadro, ossos, R):
    rot = dict(quadro[0])
    for n in ossos:
        rot[n] = R @ rot[n]
    return rot, quadro[1]


def ik(quadro, a, b, c, alvo, polo, E):
    """Leva o osso c (mão ou pé) ao alvo dobrando a e b; o cotovelo/joelho aponta para o polo."""
    ordem, repouso, pais = E
    M = fk(quadro, *E)
    pa, pb, pc = (M[n].translation for n in (a, b, c))
    la, lb = (pb - pa).length, (pc - pb).length
    v = alvo - pa
    d = max(abs(la - lb) + .01, min(v.length, (la + lb) * .995))
    u = v.normalized()
    p = Vector(polo)
    p = (p - u * p.dot(u)).normalized()
    k = (la * la - lb * lb + d * d) / (2 * d)
    e = pa + u * k + p * math.sqrt(max(0, la * la - k * k))
    quadro = aplicar(quadro, ramo(a, pais, ordem), (pb - pa).rotation_difference(e - pa))
    M = fk(quadro, *E)
    return aplicar(quadro, ramo(b, pais, ordem), (M[c].translation - M[b].translation).rotation_difference(pa + u * d - M[b].translation))


def base_mao(M, s):
    """Eixos da mão: dedos, lado do polegar e costas da mão."""
    d = (M[f'dedo21_{s}'].translation - M[f'mao_{s}'].translation).normalized()
    p = M[f'dedo11_{s}'].translation - M[f'dedo41_{s}'].translation
    p = (p - d * p.dot(d)).normalized()
    c = d.cross(p) if s == 'd' else p.cross(d)          # aponta para as costas da mão
    return d, p, c


def orientar_mao(quadro, s, dedos, costas, E):
    ordem, repouso, pais = E
    d, p, c = base_mao(fk(quadro, *E), s)
    D = Vector(dedos).normalized()
    C = Vector(costas)
    C = (C - D * C.dot(D)).normalized()
    A = Matrix((d, c, d.cross(c))).transposed()
    B = Matrix((D, C, D.cross(C))).transposed()
    return aplicar(quadro, ramo(f'mao_{s}', pais, ordem), (B @ A.transposed()).to_quaternion())


def fechar_dedos(quadro, s, graus, E, dedos=(1, 2, 3, 4)):
    """graus por falange, para dentro da palma."""
    ordem, repouso, pais = E
    _, p, c = base_mao(fk(quadro, *E), s)
    eixo = p if s == 'd' else -p
    d = base_mao(fk(quadro, *E), s)[0]
    if (Quaternion(eixo, .3) @ d).dot(c) > 0:
        eixo = -eixo
    for k in dedos:
        for j, g in zip((1, 2, 3), graus):
            quadro = aplicar(quadro, [f'dedo{k}{i}_{s}' for i in range(j, 4)], Quaternion(eixo, math.radians(g)))
    return quadro


def sentar(q, op, E):
    """Sentado: origem no chão, sob o centro do assento, que fica a ASSENTO de altura. Na cadeira, pés na origem;
    no SUV, o piso é quase na altura do banco, com os joelhos no alto. Mãos no colo ou no volante."""
    carro = op['senta'] == 'carro'
    piso, pe_y, recosta = (ASSENTO + PISO_DO_CARRO, -.44, -6) if carro else (0, -.40, -3)
    ordem, repouso, pais = E
    r = []
    m = sum((p for _, p in q), Vector()) / len(q)
    n = len(q) - 1
    tronco = ramo('coluna1', pais, ordem)
    for f, (rot, p) in enumerate(q):
        k = 2 * math.pi * f / n
        quad = (rot, Vector((p.x - m.x, p.y - m.y, ASSENTO + QUADRIL_NO_BANCO)))
        quad = aplicar(quad, tronco, Quaternion((1, 0, 0), math.radians(recosta)))
        quad = aplicar(quad, ramo('pescoco', pais, ordem), Quaternion((1, 0, 0), math.radians(-recosta * .8)))
        for s, x in (('e', 1), ('d', -1)):
            ab = .105 + op.get('abre', 0)
            quad = ik(quad, f'coxa_{s}', f'perna_{s}', f'pe_{s}', Vector((x * ab, pe_y, piso + .085)), (x * .10, -.35, 1), E)
            M = fk(quad, *E)
            d = M[f'ponta_{s}'].translation - M[f'pe_{s}'].translation
            alvo = Vector((x * .15, -1, 0)).normalized() * math.sqrt(max(1e-6, d.length_squared - .055 ** 2)) + Vector((0, 0, -.055))
            quad = aplicar(quad, [f'pe_{s}', f'ponta_{s}'], d.rotation_difference(alvo))
            if op.get('volante'):
                th = math.radians(20) + x * math.radians(2.2) * math.sin(k)
                i = math.radians(VOLANTE['inclina'])
                U, N = Vector((0, -math.sin(i), math.cos(i))), Vector((0, math.cos(i), math.sin(i)))
                aro = Vector(VOLANTE['centro']) + Vector((0, 0, ASSENTO)) + (Vector((x * math.cos(th), 0, 0)) + U * math.sin(th)) * VOLANTE['raio']
                fora = (Vector((x * math.cos(th), 0, 0)) + U * math.sin(th))
                tang = (U * math.cos(th) - Vector((x * math.sin(th), 0, 0)))
                dedos = (-N * .75 + tang * .55).normalized()
                costas = (fora * .8 + N * .45)
                quad = ik(quad, f'braco_{s}', f'antebraco_{s}', f'mao_{s}', aro + fora * .030 + N * .012 - dedos * .085, (x * .35, .1, -1), E)
                quad = orientar_mao(quad, s, dedos, costas, E)
                quad = fechar_dedos(quad, s, (38, 52, 40), E)
            else:
                M = fk(quad, *E)
                a, b = M[f'coxa_{s}'].translation, M[f'perna_{s}'].translation
                L = (b - a).normalized()
                N = Vector((1, 0, 0)).cross(L)
                N = N if N.z > 0 else -N
                pulso = a.lerp(b, .58 if s == 'e' else .48) + N * (.100 + .002 * math.sin(k)) + Vector((-x * .015, 0, 0))
                quad = ik(quad, f'braco_{s}', f'antebraco_{s}', f'mao_{s}', pulso, (x * .5, .8, -.5), E)
                quad = orientar_mao(quad, s, L + Vector((-x * .30, 0, 0)) - N * .12, N, E)
        r.append(quad)
    return r


def no_teclado(q, E):
    """Digitar em pé atrás do balcão, com a ponta dos dedos no topo das teclas."""
    ordem, repouso, pais = E
    n, r = 96, []
    C = Vector(TECLADO['centro'])
    base = q[0]
    cab = ramo('cabeca', pais, ordem)
    for f in range(n + 1):
        k = 2 * math.pi * f / n
        quad = aplicar(base, ramo('coluna2', pais, ordem), Quaternion((1, 0, 0), math.radians(7 + .5 * math.sin(k))))
        for s, x in (('d', -1), ('e', 1)):
            desl = Vector((.012 * math.sin(2 * k + x), .006 * math.sin(3 * k + x), 0))
            ponta = C + Vector((x * .085, .012, 0)) + desl
            quad = ik(quad, f'braco_{s}', f'antebraco_{s}', f'mao_{s}', ponta + Vector((x * .020, .135, .062)), (x * .75, .55, -.6), E)
            quad = orientar_mao(quad, s, (-x * .10, -1, -.10), (0, 0, 1), E)
            quad = fechar_dedos(quad, s, (12, 18, 14), E)
            for d in range(1, 5):
                fase = k * (6 + (d * 3 + (s == 'e')) % 4) + d * 1.7 + x
                quad = fechar_dedos(quad, s, (max(0, math.sin(fase)) ** 2 * 13, 3, 2), E, (d,))
        quad = aplicar(quad, cab, Quaternion((1, 0, 0), math.radians(9 + 1.5 * math.sin(k))))
        r.append(quad)
    M = fk(r[0], *E)
    print('  digitar: ponta dos indicadores', [[round(c, 3) for c in M[f'dedo13_{s}'].translation] for s in 'de'])
    return r


def piscar(q, E, cada=100):
    """Pálpebras: a biblioteca não anima o rosto."""
    ordem, repouso, pais = E
    r = []
    for f, quad in enumerate(q):
        t = (f + 40) % cada
        a = {0: .5, 1: 1, 2: 1, 3: 1, 4: .5}.get(t, 0) if f < len(q) - 6 else 0
        r.append(aplicar(quad, ['palpebra_d', 'palpebra_e'], Quaternion((1, 0, 0), math.radians(PISCA * a))) if a else quad)
    return r


def falar(q, E):
    """Abre e fecha a boca em ritmo de fala, com pausas."""
    r, n = [], len(q) - 1
    for f, quad in enumerate(q):
        k = 2 * math.pi * f / n
        voz = max(0, math.sin(k * 2 + .4) + .55)
        a = max(0, math.sin(k * round(n / 7.5))) * .6 + max(0, math.sin(k * round(n / 11) + 1)) * .5
        r.append(aplicar(quad, ['queixo'], Quaternion((1, 0, 0), math.radians(QUEIXO_ABRE * min(1, a * voz)))))
    return r


PISCA, QUEIXO_ABRE = 24, 7


def fazer_clipes(quais):
    """Todos os clipes no espaço do mundo; as rotações servem a qualquer corpo da biblioteca."""
    esq = {}
    for g, fbx in (('f', 'Female_Adult_09'), ('m', 'Male_Adult_03')):
        ob, repouso, pais, ordem = ler_corpo(fbx, ('corpo',))
        bpy.data.objects.remove(ob)
        esq[g] = (ordem, repouso, pais)
    feitos = {}

    def fazer(nm):
        if nm in feitos:
            return feitos[nm][0]
        arq, op = CLIPES[nm]
        E = esq[arq[0]]
        q = ler_clipe(arq, *E)
        extra = ''
        if op.get('anda'):
            q, vel, _ = no_lugar(q)
            extra = '%.2f m/s' % vel
        if op.get('laco') and len(q) > op['laco'][0] + 40:
            q = fazer_laco(q, op['laco'])
        if nm.startswith('parado'):                          # não sai do lugar
            m = sum((p for _, p in q), Vector()) / len(q)
            q = [(r, Vector((p.x - m.x, p.y - m.y, p.z))) for r, p in q]
        if op.get('quieto'):
            p0 = fazer(op.get('base', 'parado_m1'))[0][0]
            pre = tuple(f'{o}_{s}' for o in ('braco', 'antebraco', 'mao') for s in op['quieto'])
            quieto = lambda n: n in pre or (n.startswith('dedo') and n[-1] in op['quieto'])
            t = 1 if op['quieto'] != 'ed' else .8
            q = [({n: (r[n].slerp(p0[n] if r[n].dot(p0[n]) >= 0 else -p0[n], 1 if n.startswith(('dedo', 'mao')) else t) if quieto(n) else r[n]) for n in r}, z) for r, z in q]
        if op.get('senta'):
            q = sentar(q, op, E)
        if op.get('teclado'):
            q = no_teclado(q, E)
        if op.get('fala'):
            q = falar(q, E)
        q = piscar(q, E)
        feitos[nm] = (q, E)
        print('  %-11s %-30s %3d quadros %s' % (nm, arq, len(q), extra))
        return q
    for nm in quais:
        fazer(nm)
    return feitos


# ------------------------------------------------------------------ textura
def abre(tex, s):
    c = os.path.join(PASTA, f'{tex}_{s}_color.tga')
    return Image.open(c).convert('RGBA') if os.path.exists(c) else Image.new('RGBA', (512, 512), (0, 0, 0, 0))


PALETA = ['preto', 'grafite', 'branco', 'metal', 'ouro', 'caneta', 'verde', 'creme', 'couro', 'cuia', 'erva', 'foto', 'la1', 'la1b', 'la2', 'la2b']
TOM = dict(preto=(22, 22, 24), grafite=(58, 60, 64), branco=(226, 224, 216), metal=(176, 178, 182), ouro=(190, 150, 70), caneta=(28, 74, 190),
           verde=(70, 86, 46), creme=(214, 202, 178), couro=(74, 46, 30), cuia=(96, 60, 34), erva=(74, 96, 42), foto=(150, 126, 108))
ALT_CABELO = 480                        # os 32 px de baixo do quadrante do cabelo guardam a paleta


def cor_uv(nm, u=.5, v=.5):
    i = PALETA.index(nm)
    return .5 + (i * 32 + 6 + 20 * u) / 1024, 1 - (ALT_CABELO + 6 + 20 * v) / 1024


def atlas(ob):
    """1024: cabeça (esq. acima), cabelo e paleta (dir. acima), corpo (metade de baixo)."""
    A = Image.new('RGBA', (1024, 1024), (0, 0, 0, 255))
    tc = P.get('cabeca_de', (P['corpo'], P['tex']))[1]
    cab, cor, opa = abre(tc, 'head').resize((512, 512), Image.LANCZOS), abre(P['tex'], 'body').resize((1024, 512), Image.LANCZOS), abre(tc, 'opacity')
    cab.putalpha(255)
    cor.putalpha(255)
    if P.get('limpa_fios'):                                     # canto de pele na raiz de uma mecha
        o = np.asarray(opa).copy()
        m = (o[..., 0] > 140) & (o[..., 0] > o[..., 2] * 1.35)
        o[m, :3] = np.median(o[(o[..., 3] > 200) & ~m][:, :3], 0)
        opa = Image.fromarray(o, 'RGBA')
    for areas, rgb, op in P.get('tintas', []):
        cor = tinta(cor, areas, rgb, **op)
    cor, cab = [np.asarray(i).astype(float) for i in (cor, cab)]
    for p in P.get('pinturas', []):
        cor, cab = PINTURAS[p](cor, cab, ob)
    cor, cab = [Image.fromarray(i.clip(0, 255).astype('uint8'), 'RGBA') for i in (cor, cab)]
    A.paste(cab, (0, 0))
    A.paste(cor, (0, 512))
    lc = 256 if METADE else 512
    A.paste(sangrar(opa).resize((lc, ALT_CABELO), Image.LANCZOS), (512, 0))
    if METADE:
        A.paste(pano_poncho(256, ALT_CABELO), (768, 0))
    rng = np.random.default_rng(5)
    faixa = np.zeros((32, 512, 3))
    la = P.get('la', ((90, 90, 90), (70, 70, 70)))
    tons = dict(TOM, la1=la[0], la1b=tuple(c * .72 for c in la[0]), la2=la[1], la2b=tuple(c * .72 for c in la[1]))
    for i, n in enumerate(PALETA):
        faixa[:, i * 32:i * 32 + 32] = tons[n]
        if n.startswith(('la', 'erva', 'couro')):
            faixa[:, i * 32:i * 32 + 32] *= 1 + rng.normal(0, .08, (32, 32, 1)) + (.10 * np.sin(np.arange(32) * 1.57)[None, :, None] if n[:2] == 'la' else 0)
    A.paste(Image.fromarray(faixa.clip(0, 255).astype('uint8')).convert('RGBA'), (512, ALT_CABELO))
    return A


def media_movel(z, r, eixo):
    c = np.cumsum(np.pad(z, [(r + 1, r) if i == eixo else (0, 0) for i in range(3)], mode='edge'), eixo)
    n = z.shape[eixo]
    return (np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), eixo) - np.take(c, np.arange(n), eixo)) / (2 * r + 1)


def sangrar(im):
    """Espalha a cor do cabelo para fora do recorte (senão as pontas ganham borda escura)."""
    a = np.asarray(im.resize((512, 512), Image.LANCZOS)).astype(float)
    k = (a[..., 3:] > 100).astype(float)
    if k.sum() < 10:
        return im
    ac, pe = a[..., :3] * k, k.copy()
    for r in (2, 4, 8, 16):
        f = lambda z: media_movel(media_movel(z, r, 0), r, 1)
        b, w = f(ac), f(pe)
        novo = (pe < .02) & (w > .002)
        ac, pe = np.where(novo, b / np.maximum(w, 1e-4), ac), np.where(novo, 1., pe)
    a[..., :3] = np.where(k > 0, a[..., :3], np.where(pe > 0, ac, a[..., :3]))
    return Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA')


def zona(areas, h, w):
    m = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in areas:
        m[int(y0 * h):int(math.ceil(y1 * h)), int(x0 * w):int(math.ceil(x1 * w))] = True
    return m


def tinta(im, areas, rgb, s=(0, 1), v=(0, 255), matiz=None, liso=False, fora=(), teto=1.55, forca=1., chapado=False):
    """Troca a cor da roupa guardando dobras e costuras; liso apaga listras, estampas e marcas."""
    a = np.asarray(im).astype(float)
    h, w = a.shape[:2]
    mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    m = zona(areas, h, w) & ~zona(fora, h, w)
    if chapado:
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        q = m & (mx >= v[0]) & (sat >= s[0]) & ((b > g * 1.12) | (r > g * 1.25))      # azul e rosa da estampa
    elif liso:
        q = m & (mx > v[0])                    # a área toda, menos o fundo preto
    else:
        q = m & (sat >= s[0]) & (sat <= s[1]) & (mx >= v[0]) & (mx <= v[1])
        if matiz:
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            d = np.maximum(mx - mn, 1e-3)
            hue = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
            q &= (hue >= matiz[0]) & (hue <= matiz[1])
    lum = a[..., :3].mean(-1)
    if liso and s != (0, 1):                   # só o que é da cor pedida conta para a luz de referência
        alvo = q & (sat >= s[0]) & (sat <= s[1]) & (mx <= v[1])
        q = np.asarray(Image.fromarray((alvo * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))) > 0
    ref = np.median(lum[q]) if q.any() else 1
    luz = lum / max(ref, 1)
    if liso:
        L = Image.fromarray(np.clip(np.where(q, luz, 1) * 100, 0, 255).astype('uint8')).filter(ImageFilter.MedianFilter(9))
        luz = np.asarray(L) / 100.
        luz = 1 + (luz - 1) * .8
    luz = 1 + (luz - 1) * forca
    if chapado:
        luz = np.asarray(Image.fromarray((np.clip(luz, 0, 2) * 100).astype('uint8')).filter(ImageFilter.GaussianBlur(14))) / 100. * .5 + .5
    k = np.asarray(Image.fromarray((q * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.9)))[..., None] / 255.
    a[..., :3] = a[..., :3] * (1 - k) + np.array(rgb) * luz.clip(.30, teto)[..., None] * k
    return Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA')


def rasterizar(ob, qual, val, w, h):
    """Leva um valor por vértice para a textura daquela parte (UV ainda original)."""
    H = np.full((h, w), np.nan)
    uv = ob.data.uv_layers.active.data
    for p in ob.data.polygons:
        if parte(ob.data.materials[p.material_index]) != qual:
            continue
        q = np.array([(uv[l].uv.x * w, (1 - uv[l].uv.y) * h) for l in p.loop_indices])
        z = [val[i] for i in p.vertices]
        if max(z) - min(z) > 1:                                    # emenda da manga com o tronco
            continue
        x0, y0 = np.floor(q.min(0)).astype(int) - 1
        x1, y1 = np.ceil(q.max(0)).astype(int) + 1
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-6:
            continue
        a = ((q[1, 1] - q[2, 1]) * (X - q[2, 0]) + (q[2, 0] - q[1, 0]) * (Y - q[2, 1])) / d
        b = ((q[2, 1] - q[0, 1]) * (X - q[2, 0]) + (q[0, 0] - q[2, 0]) * (Y - q[2, 1])) / d
        c = 1 - a - b
        den = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
        v = a * z[0] + b * z[1] + c * z[2]
        ok = den & (a > -.4) & (b > -.4) & (c > -.4)                # sangria: só onde ninguém escreveu
        ok[ok] &= np.isnan(H[Y[ok], X[ok]])
        H[Y[ok], X[ok]] = v[ok]
        ok = den & (a > -.01) & (b > -.01) & (c > -.01)
        H[Y[ok], X[ok]] = v[ok]
    return H


def borrar(m, r):
    return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)))[..., None] / 255.


def olheiras(cor, cab, ob):
    """Descrição: 'olheiras fundas'. Sombra arroxeada, macia, sob cada olho."""
    m = Image.new('L', (512, 512), 0)
    d = ImageDraw.Draw(m)
    for x in (220, 288):
        d.ellipse((x - 17, 148, x + 17, 160), fill=195)
        d.ellipse((x - 17, 143, x + 17, 153), fill=120)
    k = borrar(np.asarray(m) / 255., 3.2)
    cab[..., :3] = cab[..., :3] * (1 - k) + cab[..., :3] * np.array([.58, .52, .62]) * k
    return cor, cab


def gola(cor, cab, ob):
    """Pinta de lã o pescoço e o colo (a noite tem 11 graus): usa a altura 3D de cada ponto da textura."""
    topo, rgb = P['gola']
    frente = CARA_Y + .10
    H = rasterizar(ob, 'cabeca', [v.co.z - .30 * (v.co.y - frente) for v in ob.data.vertices], 512, 512)
    k = borrar(np.nan_to_num(H, nan=9.) < topo, .8)
    rng = np.random.default_rng(3)
    canelado = .84 + .10 * np.sin(np.arange(512) * 1.6)[None, :, None] + rng.normal(0, .05, (512, 512, 1))
    cab[..., :3] = cab[..., :3] * (1 - k) + np.array(rgb) * canelado * k
    return cor, cab


def cardigan(a, cab, ob):
    rgb = np.array(P['gola'][1])
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    H, W = mx.shape
    m = ((r >= g) & (g >= b) & (sat > .10) & (sat < .46) & (mx > 52) & (mx < 172)).astype('uint8') * 255
    m = Image.fromarray(m * zona([(.31, 0, .70, .93), (0, .27, 1, .53)], H, W)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    k = np.asarray(m)[..., None] / 255.
    a[..., :3] = a[..., :3] * (1 - k) + rgb * (a[..., :3].mean(-1, keepdims=True) / 98.) * k
    # camisa branca e a nesga de pele do decote viram a mesma lã, um tom abaixo
    claro = (mx > 95) & (sat < .16) & ~zona(MAOS_F, H, W)
    nesga = zona([(.44, .44, .55, .58)], H, W) & (mx > 120)
    km = np.asarray(Image.fromarray(((claro | nesga) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1)))[..., None] / 255.
    a[..., :3] = a[..., :3] * (1 - km) + rgb * (.45 + .35 * a[..., :3].mean(-1, keepdims=True) / 200.) * km
    return a, cab


def paleto_la(q, cab, ob):
    """O paletó xadrez vira lã escura: some sob o poncho."""
    mx, mn = q[..., :3].max(-1), q[..., :3].min(-1)
    k = ((mx > 45) & ((mx - mn) / np.maximum(mx, 1) < .30))[..., None]
    k[int(.80 * k.shape[0]):] = False
    q[..., :3] = np.where(k, q[..., :3].mean(-1, keepdims=True) / 95. * np.array([54, 42, 36]), q[..., :3])
    return q, cab


def campo_casaco(ob):
    """Distância ao longo da roupa: altura no tronco, comprimento do braço nas mangas."""
    val = []
    for v, d in zip(ob.data.vertices, ler_pesos(ob)):
        br = sum(w for n, w in d.items() if n.startswith(('braco', 'antebraco', 'mao', 'dedo')))
        s = 'e' if v.co.x > 0 else 'd'
        a, m = REPOUSO[f'braco_{s}'].translation, REPOUSO[f'mao_{s}'].translation
        val.append((v.co - a).dot((m - a).normalized()) + 5 if br > .5 else v.co.z)
    return val


def gomos(cor, cab, ob):
    """Casaco acolchoado: sulco escuro a cada 8,5 cm, com o gomo claro no meio."""
    F = rasterizar(ob, 'corpo', campo_casaco(ob), 1024, 512)
    fase = np.nan_to_num(F, nan=0) / .085 % 1
    onda = np.abs(np.sin(fase * math.pi)) ** .45
    m = zona(CORPO_M, 512, 1024) & (cor[..., 2] > cor[..., 0] * 1.25) & ~np.isnan(F)
    k = borrar(m, .8)
    cor[..., :3] = cor[..., :3] * (1 - k) + cor[..., :3] * (.52 + .62 * onda)[..., None] * k
    return cor, cab


def manchas(h, w, n, raio, semente):
    rng = np.random.default_rng(semente)
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    for _ in range(n):
        x, y, r = rng.random() * w, rng.random() * h, raio * (.3 + rng.random())
        for _ in range(5):
            dx, dy, q = *(rng.normal(0, r * .7, 2)), r * (.3 + .5 * rng.random())
            d.ellipse((x + dx - q * 1.3, y + dy - q, x + dx + q * 1.3, y + dy + q), fill=int(90 + 130 * rng.random()))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(1.6))) / 255.


def jeans(cor, cab, ob):
    """Trama e desbotado do jeans."""
    m = zona(CORPO_M, 512, 1024) & ~zona([(.42, .60, .58, .84)], 512, 1024) & (cor[..., 2] > cor[..., 0] * 1.15)
    rng = np.random.default_rng(11)
    trama = 1 + rng.normal(0, .07, (512, 1024)) + .035 * np.sin((np.arange(1024)[None, :] + np.arange(512)[:, None]) * 1.9)
    k = borrar(m, .7)
    cor[..., :3] = cor[..., :3] * (1 - k) + cor[..., :3] * trama[..., None] * k
    return cor, cab


def graxa(cor, cab, ob):
    m = manchas(512, 1024, 90, 9, 4) * zona(CORPO_M + PERNAS_M, 512, 1024)
    maos = manchas(512, 1024, 60, 4, 9) * zona(MAOS_M, 512, 1024) * .55
    k = np.maximum(m * .85, maos)[..., None]
    cor[..., :3] = cor[..., :3] * (1 - k) + np.array([26, 24, 24]) * k
    return cor, cab


def ziper(cor, cab, ob):
    """Jaqueta lisa: zíper escuro no meio da frente e costura do capuz nos ombros."""
    vs = ob.data.vertices
    X = rasterizar(ob, 'corpo', [v.co.x for v in vs], 1024, 512)
    Y = rasterizar(ob, 'corpo', [v.co.y for v in vs], 1024, 512)
    Z = rasterizar(ob, 'corpo', [v.co.z for v in vs], 1024, 512)
    m = (np.abs(X) < .008) & (Y < 0) & (Z > .95) & zona(CORPO_M, 512, 1024)
    k = borrar(m, .5)
    cor[..., :3] = cor[..., :3] * (1 - k) + np.array([22, 24, 26]) * k
    m = (np.abs(Z - 1.30) < .006) & zona(CORPO_M, 512, 1024) & (np.abs(X) < .3)
    k = borrar(m, .6) * .5
    cor[..., :3] = cor[..., :3] * (1 - k) + np.array([22, 24, 26]) * k
    return cor, cab


def sem_colar(cor, cab, ob):
    """Apaga o colar pintado no colo."""
    im = Image.fromarray(cab.clip(0, 255).astype('uint8'), 'RGBA').convert('RGB')
    liso = np.asarray(im.filter(ImageFilter.MedianFilter(21))).astype(float)
    m = (np.abs(cab[..., :3] - liso).max(-1) > 7) & zona([(.20, .56, .80, .84)], 512, 512) & (liso.max(-1) > 90)
    k = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)))[..., None] / 255.
    cab[..., :3] = cab[..., :3] * (1 - k) + liso * k
    return cor, cab


def cicatriz_sobrancelha(cor, cab, ob):
    risco = Image.new('L', (512, 512), 0)
    d = ImageDraw.Draw(risco)
    d.line((283, 108, 290, 121, 294, 138), fill=230, width=3)
    k = borrar(np.asarray(risco) / 255., .7)
    cab[..., :3] = cab[..., :3] * (1 - k) + np.array([222, 168, 150]) * k
    return cor, cab


PINTURAS = {'olheiras': olheiras, 'gola': gola, 'cardigan': cardigan, 'paleto_la': paleto_la, 'gomos': gomos, 'jeans': jeans, 'graxa': graxa,
            'zíper': ziper, 'sem_colar': sem_colar, 'cicatriz_sobrancelha': cicatriz_sobrancelha}


def pano_poncho(w, h):
    """Lã marrom com faixas."""
    rng = np.random.default_rng(7)
    a = np.zeros((h, w, 3)) + np.array([84, 58, 46])
    for y0, y1, c in ((.60, .625, (158, 144, 118)), (.64, .70, (44, 31, 28)), (.715, .735, (158, 144, 118)), (.80, .815, (44, 31, 28))):
        a[int(y0 * h):int(y1 * h)] = c
    ruido = rng.normal(0, 1, (h, w))
    fios = np.repeat(rng.normal(0, 1, (h, 1)), w, 1) * .5 + np.repeat(rng.normal(0, 1, (1, w)), h, 0) * .5
    a *= (1 + .07 * ruido + .06 * fios)[..., None]
    grande = Image.fromarray((rng.random((8, 6)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)
    a *= (.88 + .24 * np.asarray(grande) / 255.)[..., None]
    return Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')


def arrumar_uv(ob):
    uv = ob.data.uv_layers.active
    uv.name = 'UVMap'
    for t in ob.data.polygons:
        n = parte(ob.data.materials[t.material_index])
        for l in t.loop_indices:
            u, v = uv.data[l].uv
            if n == 'cabeca':
                uv.data[l].uv = (u * .5, .5 + v * .5)
            elif n == 'cabelo':
                uv.data[l].uv = (.5 + u * (.25 if METADE else .5), 1 - (1 - v) * ALT_CABELO / 1024)
            else:
                uv.data[l].uv = (u, v * .5)


# ------------------------------------------------------------------ malha
def material(nm, img, recorte):
    m = bpy.data.materials.new(nm)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .85
    b.inputs['Specular IOR Level'].default_value = .3
    if recorte:
        r = nt.nodes.new('ShaderNodeMath')
        r.operation = 'ROUND'
        nt.links.new(t.outputs['Alpha'], r.inputs[0])
        nt.links.new(r.outputs[0], b.inputs['Alpha'])
        m.use_backface_culling = False
    else:
        m.use_backface_culling = True
    return m


def reduzir(ob, alvos):
    """Reduz corpo e cabeça em separado, protegendo olhos, boca, dedos e a curva dos ombros."""
    partes = {}
    for i, mt in enumerate(ob.data.materials):
        partes.setdefault(parte(mt), []).append(i)
    objs = []
    for qual, ids in partes.items():
        o = ob.copy()
        o.data = ob.data.copy()
        bpy.context.collection.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in ids], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
        if not o.data.polygons:
            bpy.data.objects.remove(o)
            continue
        n = len(o.data.polygons)
        if n > alvos.get(qual, 9e9):
            g = o.vertex_groups.new(name='_solto')
            uv = o.data.uv_layers.active.data
            dentro = {o.data.loops[l].vertex_index for p in o.data.polygons for l in p.loop_indices if uv[l].uv.x < .345 * .5 and uv[l].uv.y < .5 + .405 * .5}
            for v in o.data.vertices:
                w = {o.vertex_groups[x.group].name: x.weight for x in v.groups}
                prot = sum(z for k, z in w.items() if k[:4] in ('olho', 'palp', 'quei')) + .6 * sum(z for k, z in w.items() if k[:4] == 'dedo')
                if qual == 'cabeca':
                    if v.index in dentro:                       # olhos e boca por dentro: quase não aparecem
                        prot = .25
                    elif v.co.y < CARA_Y:
                        prot = max(prot, .80)
                    elif v.co.z > REPOUSO['cabeca'].translation.z + .05:
                        prot = .45                              # contorno do cabelo
                if qual == 'corpo':
                    s = 'e' if v.co.x > 0 else 'd'
                    if (v.co - REPOUSO[f'braco_{s}'].translation).length < .125:      # ombro redondo
                        prot = max(prot, .62)
                g.add([v.index], max(0, 1 - prot), 'REPLACE')
            md = o.modifiers.new('r', 'DECIMATE')
            md.ratio = alvos[qual] / n
            md.vertex_group = '_solto'
            md.vertex_group_factor = 2.0
            bpy.context.view_layer.objects.active = o
            for s in bpy.context.selected_objects:
                s.select_set(False)
            o.select_set(True)
            bpy.ops.object.modifier_apply(modifier='r')
            o.vertex_groups.remove(o.vertex_groups['_solto'])
        objs.append(o)
        print('  parte', qual, n, '->', len(o.data.polygons))
    bpy.data.objects.remove(ob)
    return juntar(objs)


def normais_de(ob):
    """Normais da malha original, para devolver à malha reduzida (as dobras e os ombros continuam redondos)."""
    from mathutils.kdtree import KDTree
    kd, ns = {}, {}
    for v in ob.data.vertices:
        pass
    k = KDTree(len(ob.data.vertices))
    for v in ob.data.vertices:
        k.insert(v.co, v.index)
    k.balance()
    return k, [v.normal.copy() for v in ob.data.vertices]


def centro_cabeca():
    return REPOUSO['cabeca'].translation + Vector((0, .02, .07))


def virar_fios(ob):
    """Mechas com a frente para fora: o Godot escurece o verso das faces de dois lados."""
    ps = [parte(m) for m in ob.data.materials]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    c = centro_cabeca()
    f = [f for f in bm.faces if ps[f.material_index] == 'cabelo' and f.normal.dot(f.calc_center_median() - c) < 0]
    bmesh.ops.reverse_faces(bm, faces=f)
    bm.to_mesh(ob.data)
    bm.free()


def por_normais(ob, original, soltas, fios):
    """soltas: primeiro vértice dos acessórios, que ficam com a normal própria."""
    kd, ns = original
    junto = {}
    for v in ob.data.vertices:
        if v.index < soltas:
            junto.setdefault(tuple(round(c, 4) for c in v.co), Vector()).__iadd__(v.normal)
    r = []
    for v in ob.data.vertices:
        n = v.normal.copy()
        if v.index in fios:                                     # cabelo sombreia como um volume só
            n = (v.co - centro_cabeca()).normalized()
        elif v.index < soltas:
            n = junto[tuple(round(c, 4) for c in v.co)].normalized()
            _, i, d = kd.find(v.co)
            if d < .008 and ns[i].dot(n) > .75:
                n = ns[i]
        r.append(n)
    ob.data.normals_split_custom_set_from_vertices(r)


def alargar(ob, areas, folga):
    """Roupa larga: afasta o casaco do corpo, mais embaixo do que nos ombros. Antes de arrumar_uv."""
    uv = ob.data.uv_layers.active.data
    casaco = set()
    img = np.asarray(ATLAS)
    for p in ob.data.polygons:
        if parte(ob.data.materials[p.material_index]) != 'corpo':
            continue
        c = np.mean([uv[l].uv[:] for l in p.loop_indices], 0)
        if areas == 'ameixa':
            t = np.mean([img[512 + min(511, int((1 - uv[l].uv.y) * 512)), int(uv[l].uv.x * 1023) % 1024, :3] for l in p.loop_indices], 0)
            if t[0] > t[1] * 1.2 and t[2] > t[1] * 1.08 and t[0] > 30:
                casaco.update(p.vertices)
        elif any(x0 <= c[0] <= x1 and y0 <= 1 - c[1] <= y1 for x0, y0, x1, y1 in areas):
            casaco.update(p.vertices)
    pes = ler_pesos(ob)
    n = [v.normal.copy() for v in ob.data.vertices]
    yc = REPOUSO['coluna3'].translation.y
    for i in casaco:
        v = ob.data.vertices[i]
        t = max(0, min(1, (1.36 - v.co.z) / .30))
        braco = sum(w for k, w in pes[i].items() if k.startswith(('braco', 'antebraco')))
        punho = sum(w for k, w in pes[i].items() if k.startswith(('mao', 'dedo')))
        pesc = pes[i].get('pescoco', 0) + pes[i].get('cabeca', 0)
        f = (folga * max(t, .35) * (1 - braco) + folga * .75 * braco * (1 - punho)) * (1 - pesc)
        rad = Vector((v.co.x, v.co.y - yc, 0)).normalized()
        v.co += rad.lerp(n[i], min(1, braco * 1.3)) * f
    print('  casaco:', len(casaco), 'vértices alargados')


def juntar(objs):
    for s in bpy.context.selected_objects:
        s.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return objs[0]


def pele(quadro, ordem, repouso, pais):
    M = fk(quadro, ordem, repouso, pais)
    return {n: M[n] @ repouso[n].inverted() for n in ordem}


def matriz_pesos(S, d):
    r = Matrix.Diagonal((0, 0, 0, 0))
    for n, w in d.items():
        r += S[n] * w
    return r


def malha_solta(nm, vs, fs, uvs, pesos, S, mat):
    """Peça feita na pose de braços caídos e desfeita para a pose de repouso."""
    me = bpy.data.meshes.new(nm)
    me.from_pydata([matriz_pesos(S, d).inverted() @ Vector(v) for v, d in zip(vs, pesos)], [], fs)
    uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for k, l in enumerate(p.loop_indices):
            uv.data[l].uv = uvs(p.index, k, p.vertices[k])
    me.materials.append(mat)
    o = bpy.data.objects.new(nm, me)
    bpy.context.collection.objects.link(o)
    por_pesos(o, pesos)
    return o


# ------------------------------------------------------------------ acessórios: feitos na pose de braços caídos
class Corpo:
    """Corpo na pose parada, para medir e encostar as peças."""

    def __init__(self, ob, S):
        self.ob, self.S = ob, S
        self.pes = ler_pesos(ob)
        self.V = np.array([(matriz_pesos(S, d) @ v.co)[:] for v, d in zip(ob.data.vertices, self.pes)])
        ps = [parte(m) for m in ob.data.materials]
        self.T = np.array([p.vertices[:] for p in ob.data.polygons])
        self.parte = np.array([ps[p.material_index] for p in ob.data.polygons])
        self.grupo = np.array([max(d, key=d.get) for d in self.pes])

    def tris(self, partes, ossos=None, sem=()):
        m = np.isin(self.parte, partes)
        if ossos:
            m &= np.array([any(g.startswith(tuple(ossos)) for g in self.grupo[t]) for t in self.T])
        if sem:
            m &= np.array([not any(g.startswith(tuple(sem)) for g in self.grupo[t]) for t in self.T])
        return self.V[self.T[m]]

    def contorno(self, tris, o, u, v, n=24, suave=2):
        """Raio da seção do corpo no plano (o, u, v) em n direções, com o pano fazendo ponte nas reentrâncias."""
        o, u, v = (np.array(x, float) for x in (o, u, v))
        w = np.cross(u, v)
        h = (tris - o) @ w
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            c = h[:, i] * h[:, j] < 0
            t = (h[c, i] / (h[c, i] - h[c, j]))[:, None]
            pts.append((tris[c, i] * (1 - t) + tris[c, j] * t))
        P2 = np.concatenate(pts) - o
        if len(P2) < 6:
            return None
        X, Y = P2 @ u, P2 @ v
        from mathutils.geometry import convex_hull_2d
        idx = convex_hull_2d([Vector((a, b)) for a, b in zip(X, Y)])
        hx, hy = X[idx], Y[idx]
        r = []
        for k in range(n):
            a = 2 * math.pi * k / n
            d = np.array([math.cos(a), math.sin(a)])
            m = 0
            for i in range(len(hx)):
                p, q = np.array([hx[i], hy[i]]), np.array([hx[i - 1], hy[i - 1]])
                e = q - p
                den = d[0] * e[1] - d[1] * e[0]
                if abs(den) < 1e-9:
                    continue
                t = (p[0] * e[1] - p[1] * e[0]) / den
                s = (p[0] * d[1] - p[1] * d[0]) / den
                if t > 0 and -1e-6 <= s <= 1 + 1e-6:
                    m = max(m, t)
            r.append(m)
        return np.array(r)

    def frente(self, x, z, sem=('braco', 'antebraco', 'mao', 'dedo'), partes=('corpo',)):
        """Ponto da roupa mais à frente em (x, z), com a normal."""
        t = self.tris(partes, sem=sem)
        mel = None
        for a, b, c in t:
            d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(d) < 1e-9:
                continue
            u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d
            v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d
            if u >= 0 and v >= 0 and u + v <= 1:
                y = a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])
                if mel is None or y < mel[0]:
                    n = np.cross(b - a, c - a)
                    mel = (y, n * (-1 if n[1] > 0 else 1))
        return Vector((x, mel[0], z)), Vector(mel[1]).normalized()

    def pesos_perto(self, pts, evita=(), n=4):
        from mathutils.kdtree import KDTree
        ids = [i for i, g in enumerate(self.grupo) if not g.startswith(tuple(evita) or ('?',))]
        kd = KDTree(len(ids))
        for q, i in enumerate(ids):
            kd.insert(self.V[i], q)
        kd.balance()
        W = []
        for p in pts:
            d = {}
            for _, q, dist in kd.find_n(Vector(p), n):
                for k, w in self.pes[ids[q]].items():
                    d[k] = d.get(k, 0) + w / (dist + .01)
            f = sorted(d.items(), key=lambda z: -z[1])[:4]
            s = sum(w for _, w in f)
            W.append({k: w / s for k, w in f})
        return W


def faces_iguais(nm, vs, fs, cores, pesos, S, mat, uvs=None):
    if callable(pesos):
        pesos = pesos(vs)
    elif isinstance(pesos, dict):
        pesos = [pesos] * len(vs)
    return malha_solta(nm, vs, fs, uvs or (lambda f, k, v: cor_uv(cores[f] if isinstance(cores, list) else cores)), pesos, S, mat)


def caixa(nm, M, dims, cor, pesos, S, mat):
    """Caixa de arestas vivas (24 vértices); cor única ou uma por face: -x +x -y +y -z +z."""
    x, y, z = (d / 2 for d in dims)
    vs, fs, cs = [], [], []
    for e in range(3):
        for s in (-1, 1):
            a, b = (e + 1) % 3, (e + 2) % 3
            d = (x, y, z)
            q = []
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]
                c[e], c[a], c[b] = s * d[e], i * d[a], j * d[b]
                q.append(M @ Vector(c))
            fs.append(tuple(range(len(vs), len(vs) + 4)) if s > 0 else tuple(range(len(vs) + 3, len(vs) - 1, -1)))
            vs += q
            cs.append(cor if isinstance(cor, str) else cor[e * 2 + (s > 0)])
    return faces_iguais(nm, vs, fs, cs, pesos, S, mat)


def giratoria(nm, perfil, seg, M, pesos, S, mat, cores, amassa=None):
    vs, fs, cor = [], [], []
    for r, z in perfil:
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v = Vector((r * math.cos(a), r * math.sin(a), z))
            vs.append(M @ (amassa(v) if amassa else v))
    for k in range(len(perfil) - 1):
        for j in range(seg):
            q = (j + 1) % seg
            fs.append((k * seg + j, k * seg + q, (k + 1) * seg + q, (k + 1) * seg + j))
            cor.append(cores[k] if isinstance(cores, list) else cores)
    return faces_iguais(nm, vs, fs, cor, {pesos: 1.} if isinstance(pesos, str) else pesos, S, mat)


def aneis(nm, linhas, pesos, S, mat, cor, fechado=True, repete=8):
    """Superfície entre linhas de pontos (gola, faixa, gorro). A lã repete ao longo da volta."""
    n = len(linhas[0])
    vs = [p for l in linhas for p in l]
    fs = []
    for i in range(len(linhas) - 1):
        for j in range(n if fechado else n - 1):
            q = (j + 1) % n
            fs.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j))
    nl = len(linhas) - 1
    cols = n if fechado else n - 1

    def uvs(f, k, v):
        i, j = divmod(f, cols)
        u = (j + (1 if k in (1, 2) else 0)) * repete / cols
        u = 1 - abs((u % 2) - 1)
        return cor_uv(cor[i] if isinstance(cor, list) else cor, u, (i + (1 if k > 1 else 0)) / nl)
    return faces_iguais(nm, vs, fs, None, pesos, S, mat, uvs)


def linha(o, u, v, w, r, folga, sobe):
    n = len(r)
    o, u, v, w = (np.array(x, float) for x in (o, u, v, w))
    return [tuple(o + w * sobe + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * (r[k] + folga)) for k in range(n)]


def gola_la(C, z, alt, folga):
    """Gola rolê de verdade, por cima da pintada: cobre a emenda serrilhada."""
    y = C.S['pescoco'] @ REPOUSO['pescoco'].translation
    o = (0, y.y, z)
    inc = math.radians(16)
    u, v, w = (1, 0, 0), (0, math.cos(inc), math.sin(inc)), (0, -math.sin(inc), math.cos(inc))
    t = C.tris(['cabeca'], ossos=('pescoco', 'coluna3', 'cabeca'))
    ls = []
    for dz, f in ((-.012, -.004), (0, folga), (alt * .5, folga + .003), (alt, folga), (alt + .002, -.003)):
        novo = C.contorno(t, np.array(o) + np.array(w) * dz, u, v, 20)
        r = novo if novo is not None else r if ls else np.full(20, .056)
        ls.append(linha(o, u, v, w, r, f, dz))
    pw = C.pesos_perto([p for l in ls for p in l], evita=('ombro', 'braco', 'queixo'))
    return [aneis('gola', ls, pw, C.S, MAT2, 'la1', repete=16)]


def cachecol(C):
    y = C.S['pescoco'] @ REPOUSO['pescoco'].translation
    o = np.array((0, y.y - .012, y.z + .005))
    inc = math.radians(20)
    u, v, w = np.array((1, 0, 0)), np.array((0, math.cos(inc), math.sin(inc))), np.array((0, -math.sin(inc), math.cos(inc)))
    t = C.tris(['cabeca', 'corpo'], ossos=('pescoco', 'coluna3'), sem=('braco', 'queixo'))
    ls = []
    for dz, f in ((-.036, -.004), (-.032, .014), (-.010, .024), (.010, .020), (.016, .013), (.032, .021), (.048, .014), (.052, -.002)):
        r = np.minimum(C.contorno(t, o + w * dz, u, v, 20), .092)
        ls.append(linha(o, u, v, w, r, f, dz))
    pw = C.pesos_perto([p for l in ls for p in l], evita=('ombro', 'braco', 'queixo', 'cabeca'))
    r = [aneis('cachecol', ls, pw, C.S, MAT2, ['la1b', 'la1', 'la1', 'la1b', 'la1', 'la1', 'la1b'], repete=20)]
    return r


def tirar_fios(ob, S, z, inc=0):
    """Fios soltos que o chapéu cobriria (guarda sobrancelhas e cílios, que ficam na frente)."""
    pes = ler_pesos(ob)
    V = [matriz_pesos(S, d) @ v.co for v, d in zip(ob.data.vertices, pes)]
    ys = [v.y for v, d in zip(V, pes) if d.get('cabeca', 0) > .9]
    meio, ym = min(ys) + .045, (min(ys) + max(ys)) / 2
    ps = [parte(m) for m in ob.data.materials]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    f = []
    for q in bm.faces:
        if ps[q.material_index] == 'cabelo':
            c = sum((V[v.index] for v in q.verts), Vector()) / len(q.verts)
            if c.z > z - (c.y - ym) * inc and (c.y > meio or abs(c.x) > .055):
                f.append(q)
    bmesh.ops.delete(bm, geom=f, context='FACES')
    bm.to_mesh(ob.data)
    bm.free()
    print('  fios tirados:', len(f))


def cabeca_medidas(C):
    cab = C.tris(['cabeca'], ossos=('cabeca',)).reshape(-1, 3)
    return cab[:, 2].max()


def gorro(C, desce=.098):
    zt = cabeca_medidas(C)
    t = C.tris(['cabeca'], ossos=('cabeca',))
    inc = math.radians(-14)                                   # mais alto na testa, mais baixo na nuca
    u, v, w = np.array((1, 0, 0)), np.array((0, math.cos(inc), math.sin(inc))), np.array((0, -math.sin(inc), math.cos(inc)))
    cy = float(np.median(t.reshape(-1, 3)[:, 1]))
    o = np.array((0, cy, zt - desce))
    tirar_fios(C.ob, C.S, zt - desce - .012, -math.tan(inc))
    r0 = C.contorno(t, o, u, v, 20)
    ls = [linha(o, u, v, w, r0, -.002, -.004), linha(o, u, v, w, r0, .012, -.002), linha(o, u, v, w, r0, .016, .020), linha(o, u, v, w, r0, .012, .042),
          linha(o, u, v, w, r0, .006, .044)]
    cores = ['la1b', 'la1', 'la1', 'la1b']
    for dz in (.062, .080, .096):
        r = C.contorno(t, o + w * dz, u, v, 20)
        r = np.maximum(r if r is not None else r0 * 0, r0 * math.sqrt(max(0, 1 - ((dz - .03) / .100) ** 2)))
        ls.append(linha(o, u, v, w, r, .009, dz + .008))
        cores.append('la1')
    ls.append(linha(o, u, v, w, r0 * .30, 0, .122))
    ls.append(linha(o, u, v, w, r0 * .0, .001, .124))
    cores += ['la1', 'la1']
    return [aneis('gorro', ls, {'cabeca': 1.}, C.S, MAT2, cores, repete=20)]


def boina(C):
    zt = cabeca_medidas(C)
    cab = C.tris(['cabeca'], ossos=('cabeca',)).reshape(-1, 3)
    faixa = cab[(cab[:, 2] > zt - .075) & (cab[:, 2] < zt - .045)]
    (x0, y0, _), (x1, y1, _) = faixa.min(0), faixa.max(0)
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    tirar_fios(C.ob, C.S, zt - .105)
    M = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2 + .004, zt - .070)) @ Matrix.Rotation(math.radians(-11), 4, 'X') @ Matrix.Rotation(math.radians(8), 4, 'Y')
    ex = Matrix.Diagonal((rx + .007, ry + .009, 1, 1))
    perfil = [(1.0, .0), (1.01, .020), (1.18, .030), (1.27, .041), (1.18, .054), (.86, .067), (.45, .074), (.0001, .076)]

    def cai(v):                                 # o pano pende para trás e para um lado
        r = math.hypot(v.x, v.y)
        return v + Vector((.05, .10, -.016)) * max(0, r - 1) * 1.4 if v.z > .03 else v
    return [giratoria('boina', perfil, 20, M @ ex, 'cabeca', C.S, MAT2, 'la1', cai)]


def dedos_em(C, *ns):
    return [(C.S[n] @ REPOUSO[n]).translation for n in ns]


def cuia(C):
    p = dedos_em(C, 'dedo21_e', 'dedo22_e', 'dedo02_e')
    c = sum(p, Vector()) / 3
    M = Matrix.Translation(c + Vector((-.005, -.030, -.012))) @ Matrix.Rotation(math.radians(10), 4, 'X')
    perfil = [(.0001, -.052), (.022, -.050), (.038, -.036), (.044, -.014), (.041, .008), (.033, .026), (.031, .040), (.037, .052), (.037, .058), (.031, .058), (.0001, .053)]
    a = giratoria('cuia', perfil, 12, M, 'mao_e', C.S, MAT, ['cuia'] * 6 + ['metal'] * 3 + ['erva'])
    B = M @ Matrix.Translation((.010, .004, .05)) @ Matrix.Rotation(math.radians(20), 4, 'Y')
    b = giratoria('bomba', [(.0035, 0), (.0035, .085), (.0055, .088), (.0001, .098)], 5, B, 'mao_e', C.S, MAT, 'metal')
    return [a, b]


def caneta(C):
    """Caneta azul atravessada no rabo de cabelo."""
    cab = C.tris(['cabeca'], ossos=('cabeca',)).reshape(-1, 3)
    p = cab[np.argmax(cab[:, 1])]                             # ponto mais atrás: o nó do cabelo
    M = Matrix.Translation((0, p[1] - .012, p[2] + .012)) @ Matrix.Rotation(math.radians(62), 4, 'Y') @ Matrix.Rotation(math.radians(12), 4, 'X')
    print('  nó do cabelo', [round(float(x), 3) for x in p])
    return [giratoria('caneta', [(.0001, -.083), (.0052, -.080), (.0052, .060), (.0044, .061), (.0040, .078), (.0001, .080)], 6, M, 'cabeca', C.S, MAT,
                      ['caneta', 'caneta', 'caneta', 'branco', 'branco'])]


def encostar(C, x, z, torto=0, sai=.004):
    p, n = C.frente(x, z)
    X = Vector((0, 0, 1)).cross(-n).normalized()
    X = -X if X.x < 0 else X
    Z = X.cross(-n).normalized()
    Z = -Z if Z.z < 0 else Z
    R = Matrix((X, n * -1, Z)).transposed().to_4x4()
    return Matrix.Translation(p + n * sai) @ R @ Matrix.Rotation(math.radians(torto), 4, 'Y')


def cracha(C, x, z, torto):
    M = encostar(C, x, z, torto, .006)
    pw = C.pesos_perto([M.translation], evita=('braco', 'ombro'))[0]
    f = lambda nm, c, d, cor: caixa(nm, M @ Matrix.Translation(c), d, cor, pw, C.S, MAT)
    return [f('cracha', (0, 0, 0), (.056, .004, .078), 'branco'), f('cracha_faixa', (0, -.0015, .028), (.0562, .004, .018), 'verde'),
            f('cracha_foto', (-.010, -.0015, -.001), (.022, .003, .028), 'foto'), f('presilha', (0, -.001, .043), (.014, .007, .014), 'metal')]


def radio_cinto(C):
    """Receptor portátil modificado, no lado direito do cinto."""
    t = C.tris(['corpo'], sem=('braco', 'antebraco', 'mao', 'dedo'))
    o = np.array((0, float(np.median(t[..., 1])), 1.00))
    r = C.contorno(t, o, (1, 0, 0), (0, 1, 0), 24)
    a = math.radians(222)
    k = int(round(math.degrees(a) / 15)) % 24
    p = o + np.array((math.cos(a), math.sin(a), 0)) * (r[k] + .020)
    M = Matrix.Translation(p) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(5), 4, 'Y')
    f = lambda nm, c, d, cor: caixa(nm, M @ Matrix.Translation(c), d, cor, {'quadril': 1.}, C.S, MAT)
    pecas = [f('radio', (0, 0, 0), (.072, .036, .125), 'grafite'), f('radio_grade', (0, -.0185, -.026), (.054, .003, .052), 'preto'),
             f('radio_visor', (0, -.0185, .030), (.050, .003, .022), 'erva'), f('radio_presilha', (0, .024, .040), (.030, .020, .050), 'couro'),
             giratoria('antena', [(.0045, 0), (.003, .10), (.0045, .102), (.0001, .108)], 5, M @ Matrix.Translation((-.024, 0, .060)) @ Matrix.Rotation(math.radians(-7), 4, 'Y'),
                       'quadril', C.S, MAT, ['preto', 'metal', 'metal']),
             giratoria('botao', [(.009, 0), (.009, .012), (.0001, .013)], 6, M @ Matrix.Translation((.018, 0, .062)), 'quadril', C.S, MAT, 'metal')]
    return pecas


def camera(C):
    """Câmera instantânea a tiracolo: alça do ombro esquerdo ao lado direito do quadril."""
    t = C.tris(['corpo', 'cabeca'], ossos=('coluna', 'quadril', 'ombro', 'coxa', 'pescoco'), sem=('braco', 'antebraco', 'mao', 'dedo', 'cabeca'))
    a, b = np.array((.105, 0, 1.44)), np.array((-.165, 0, .99))
    u = (a - b) / np.linalg.norm(a - b)
    v = np.array((0, 1., 0))
    o = (a + b) / 2 + np.array((0, float(np.median(t[..., 1])), 0))
    r = C.contorno(t, o, u, v, 28)
    w = np.cross(u, v)
    ls = [linha(o, u, v, w, r, f, s) for s, f in ((-.017, .003), (-.015, .009), (.015, .009), (.017, .003))]
    pw = C.pesos_perto([p for l in ls for p in l], evita=('braco', 'antebraco', 'mao', 'dedo', 'cabeca'))
    alca = aneis('alca', ls, pw, C.S, MAT2, 'couro', repete=1)
    k = int(round((math.pi + math.radians(38)) / (2 * math.pi) * 28)) % 28                    # embaixo, à frente
    p = Vector(linha(o, u, v, w, r, .030, 0)[k])
    n = Vector((p.x - o[0], p.y - o[1], 0)).normalized()
    n = (n + Vector((0, -.9, 0))).normalized()
    M = Matrix.Translation(p + n * .022 + Vector((0, 0, -.02))) @ Matrix.Rotation(math.atan2(n.x, -n.y), 4, 'Z') @ Matrix.Rotation(math.radians(-6), 4, 'Y')
    pp = {'quadril': .7, 'coluna1': .3}
    f = lambda nm, c, d, cor: caixa(nm, M @ Matrix.Translation(c), d, cor, pp, C.S, MAT)
    lente = M @ Matrix.Translation((0, -.036, .008)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    return [alca, f('camera', (0, 0, 0), (.118, .070, .088), 'creme'), f('camera_base', (0, -.006, -.036), (.120, .084, .022), 'grafite'),
            f('camera_flash', (.036, -.034, .030), (.030, .008, .018), 'branco'), f('camera_visor', (-.036, -.034, .030), (.018, .008, .016), 'preto'),
            giratoria('lente', [(.026, 0), (.024, .020), (.019, .021), (.018, .014), (.0001, .012)], 12, lente, pp, C.S, MAT, ['grafite', 'metal', 'preto', 'preto'])]


def caixa_de_som(C):
    """Caixa de som portátil pendurada na mão direita pela alça."""
    p = dedos_em(C, 'dedo12_d', 'dedo22_d', 'dedo32_d', 'dedo42_d')
    c = sum(p, Vector()) / 4
    M = Matrix.Translation(c + Vector((-.012, 0, -.010))) @ Matrix.Rotation(math.radians(90), 4, 'Z')
    m = {'mao_d': 1.}
    f = lambda nm, q, d, cor: caixa(nm, M @ Matrix.Translation(q), d, cor, m, C.S, MAT)
    r = [f('caixa', (0, 0, -.125), (.230, .085, .130), 'grafite'), f('caixa_painel', (0, .002, -.055), (.150, .087, .012), 'metal'),
         f('alca', (0, 0, 0), (.150, .016, .012), 'preto'), f('alca_a', (-.070, 0, -.030), (.012, .016, .060), 'preto'), f('alca_b', (.070, 0, -.030), (.012, .016, .060), 'preto')]
    for x in (-.058, .058):
        L = M @ Matrix.Translation((x, .042, -.130)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
        r.append(giratoria('falante', [(.048, 0), (.046, .006), (.040, .006), (.018, -.001 + .002), (.012, .006), (.0001, .008)], 12, L, m, C.S, MAT, ['metal', 'metal', 'preto', 'preto', 'metal']))
    return r


def tapa_olho(C, lado='d'):
    """Tapa-olho com faixa. lado: 'd' ou 'e' da pessoa."""
    x = -1 if lado == 'd' else 1
    ol = dedos_em(C, f'olho_{lado}')[0]
    t = C.tris(['cabeca'], ossos=('cabeca', 'palp', 'olho', 'queixo'))
    cy = float(np.median(t[..., 1]))
    inc = math.radians(21) * x                                 # sobe para o outro lado da testa
    u, v = np.array((math.cos(inc), 0, -math.sin(inc))), np.array((0, 1., 0))
    w = np.cross(u, v)
    w = -w if w[2] < 0 else w
    o = np.array((0, cy, ol.z + .008 + math.tan(math.radians(21)) * abs(ol.x)))
    r = C.contorno(t, o, u, v, 28)
    ls = [linha(o, u, v, w, r, f, s) for s, f in ((-.0065, .0005), (-.005, .004), (.005, .004), (.0065, .0005))]
    faixa = aneis('faixa', ls, {'cabeca': 1.}, C.S, MAT2, 'preto', repete=1)
    n, linhas = 14, []                                         # a pala: domo raso que segue a testa e a maçã do rosto
    face = lambda a, b: C.frente(a, b, sem=(), partes=('cabeca',))[0].y
    for k, dobra in ((1.0, .001), (.92, .006), (.55, .010), (.0, .011)):
        l = []
        for j in range(n):
            a = 2 * math.pi * j / n
            px, pz = ol.x + x * .003 + .0265 * k * math.cos(a), ol.z - .001 + (.021 if math.sin(a) > 0 else .025) * k * math.sin(a)
            borda = face(ol.x + x * .003 + .0265 * math.cos(a), ol.z - .001 + (.021 if math.sin(a) > 0 else .025) * math.sin(a))
            meio = min(face(ol.x, ol.z), face(ol.x, ol.z + .018))
            l.append((px, borda * k + meio * (1 - k) - dobra, pz))
        linhas.append(l)
    return [faixa, aneis('pala', linhas, {'cabeca': 1.}, C.S, MAT2, 'preto', repete=1)]


def brincos(C):
    t = C.tris(['cabeca'], ossos=('cabeca',)).reshape(-1, 3)
    r = []
    for s in (-1, 1):
        ol = dedos_em(C, 'olho_e')[0]
        orelha = t[(t[:, 0] * s > .055) & (t[:, 2] < ol.z - .025) & (t[:, 2] > ol.z - .075) & (t[:, 1] > ol.y + .05)]
        p = orelha[np.argmax(orelha[:, 0] * s - .6 * orelha[:, 2])]
        r.append(giratoria('brinco', [(.0001, -.004), (.004, 0), (.0001, .004)], 6, Matrix.Translation(p + np.array((s * .002, -.001, .004))), 'cabeca', C.S, MAT, 'metal'))
    return r


def anel(C):
    a, b = dedos_em(C, 'dedo31_e', 'dedo32_e')
    M = Matrix.Translation(a.lerp(b, .55)) @ (b - a).to_track_quat('Z', 'X').to_matrix().to_4x4()
    return [giratoria('anel', [(.0098, -.003), (.0112, 0), (.0098, .003)], 8, M, 'dedo31_e', C.S, MAT, 'ouro')]


def poncho(ob, S, mat, barra=.84, nt=32, ns=13):
    pes = ler_pesos(ob)
    V = [matriz_pesos(S, d) @ v.co for v, d in zip(ob.data.vertices, pes)]
    corpo = [i for i, m in enumerate(ob.data.materials) if 'body' in m.name.lower()][0]
    pts = []
    for p in ob.data.polygons:
        if p.material_index != corpo or any('mao' in k or 'dedo' in k for i in p.vertices for k in pes[i]):
            continue
        a, b, c = (V[i] for i in p.vertices)
        for u in (.0, .33, .66, 1):
            for w in (.0, .33, .66, 1):
                if u + w <= 1.001:
                    pts.append(a + (b - a) * u + (c - a) * w)
    pts = np.array(pts)
    cx, cy = 0., float(np.median(pts[(pts[:, 2] > 1.2) & (pts[:, 2] < 1.45)][:, 1]))
    th = np.arctan2(pts[:, 0] - cx, -(pts[:, 1] - cy))
    ra = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
    topo = 1.525
    zs = np.linspace(topo, barra, 90)
    R = np.zeros((nt, len(zs)))
    for j in range(nt):
        a = 2 * math.pi * j / nt
        dt = np.abs((th - a + math.pi) % (2 * math.pi) - math.pi)
        s = dt < math.radians(10)
        for k, z in enumerate(zs):
            q = ra[s & (pts[:, 2] > z)]
            R[j, k] = max(.088, q.max() if len(q) else 0)
    R = np.maximum.accumulate(R, 1)
    for _ in range(4):                      # o pano faz ponte entre peito e braços
        R = np.maximum(R, (np.roll(R, 1, 0) + np.roll(R, -1, 0)) / 2)
    R0 = R.copy()
    for _ in range(3):
        R = np.maximum((np.roll(R, 1, 0) + 2 * R + np.roll(R, -1, 0)) / 4, R0)
    for _ in range(14):                     # arredonda os ombros
        R[:, 1:-1] = np.maximum((R[:, :-2] + 2 * R[:, 1:-1] + R[:, 2:]) / 4, R0[:, 1:-1] - .004)
    R = np.maximum.accumulate(R, 1)
    vs, us = [], []
    for j in range(nt):
        a = 2 * math.pi * j / nt
        r, z = R[j] + .020, zs + .014
        r, z = np.concatenate([[r[0] - .012, r[0] - .006], r]), np.concatenate([[z[0] + .030, z[0] + .022], z])   # gola em pé
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(z)))])
        for k in range(ns):
            t = (k / (ns - 1)) ** 1.25 * s[-1]
            rr, zz = np.interp(t, s, r), np.interp(t, s, z)
            c = max(0, (k / (ns - 1) - .35) / .65)
            rr += .022 * c * abs(math.sin(a)) ** 4                             # folga para o cotovelo
            rr += c * (.012 * math.cos(a * 6 + .6) + .008 * math.cos(a * 10))  # pregas
            zz -= c * .035 * abs(math.cos(a)) ** 3                             # pontas na frente e atrás
            vs.append((cx + rr * math.sin(a), cy - rr * math.cos(a), zz))
            us.append((j / nt, (k / (ns - 1)) ** 1.25))
    # gola: um anel dobrado para dentro
    fs = []
    for j in range(nt):
        q = (j + 1) % nt
        for k in range(ns - 1):
            fs.append((j * ns + k, j * ns + k + 1, q * ns + k + 1, q * ns + k))
    # pesos: ponto do corpo mais perto, sem antebraço nem mão; frente e costas presas ao tronco
    from mathutils.kdtree import KDTree
    ids = [i for i, d in enumerate(pes) if not any(k.startswith(('antebraco', 'mao', 'dedo', 'coxa', 'perna', 'cabeca', 'queixo', 'olho', 'palp')) and w > .3 for k, w in d.items())
           and V[i].z > .85]
    kd = KDTree(len(ids))
    for q, i in enumerate(ids):
        kd.insert(V[i], q)
    kd.balance()
    W = []
    for v, (u, t) in zip(vs, us):
        d = {}
        for co, q, dist in kd.find_n(Vector(v), 8):
            for k, w in pes[ids[q]].items():
                if k.startswith('antebraco'):
                    k = k.replace('ante', '')
                if k in ('cabeca', 'queixo') or k.startswith(('coxa', 'mao', 'dedo')):
                    k = 'coluna3' if k in ('cabeca', 'queixo') else 'quadril'
                d[k] = d.get(k, 0) + w / (dist + .02)
        s = sum(d.values())
        W.append({k: w / s for k, w in d.items()})
    for _ in range(5):
        N = []
        for i in range(len(vs)):
            j, k = divmod(i, ns)
            viz = [i, i, ((j + 1) % nt) * ns + k, ((j - 1) % nt) * ns + k] + ([i - 1] if k else []) + ([i + 1] if k < ns - 1 else [])
            d = {}
            for q in viz:
                for n, w in W[q].items():
                    d[n] = d.get(n, 0) + w / len(viz)
            N.append(d)
        W = N
    for i, (x, y, z) in enumerate(vs):
        a = us[i][0] * 2 * math.pi
        lado = max(0, (abs(math.sin(a)) - .72) / .28) * max(0, min(1, (1.42 - z) / .12))
        if lado:
            b = 'braco_e' if x > 0 else 'braco_d'
            W[i] = {k: w * (1 - .45 * lado) for k, w in W[i].items()}
            W[i][b] = W[i].get(b, 0) + .45 * lado
    for i, d in enumerate(W):
        f = sorted(d.items(), key=lambda q: -q[1])[:4]
        s = sum(w for _, w in f)
        W[i] = {k: w / s for k, w in f}

    def uvs(f, k, v):
        j = f // (ns - 1)
        u = (j + (1 if k in (2, 3) else 0)) / nt * 2
        u = u if u <= 1 else 2 - u
        return .755 + .24 * u, 1 - (.005 + .455 * us[v][1])
    o = malha_solta('poncho', vs, fs, uvs, W, S, mat)
    # some com o que o poncho sempre esconde (peito, costas, ombros)
    def oculto(i):
        d = pes[i]
        tr = sum(w for k, w in d.items() if k.startswith(('coluna', 'ombro', 'quadril')))
        a = math.atan2(V[i].x, -(V[i].y - cy)) % (2 * math.pi)
        rr = R[int(round(a / (2 * math.pi) * nt)) % nt, int(np.clip((topo - V[i].z) / (topo - barra) * 89, 0, 89))]
        return tr > .55 and barra + .10 < V[i].z < 1.46 and math.hypot(V[i].x, V[i].y - cy) < rr + .004
    fora = {i for i in range(len(V)) if oculto(i)}
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == corpo and all(v.index in fora for v in f.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    return o


def vestir_poncho(C):
    ob, S = C.ob, C.S
    o = poncho(ob, S, MAT2)
    # a manga some por dentro do pano: braço fino e sem a parte que o poncho sempre cobre
    pes = ler_pesos(ob)
    ps = [parte(m) for m in ob.data.materials]
    topo = set()
    for v, d in zip(ob.data.vertices, pes):
        s = 'e' if v.co.x > 0 else 'd'
        a, c, m = (REPOUSO[f'{n}_{s}'].translation for n in ('braco', 'antebraco', 'mao'))
        br = sum(w for k, w in d.items() if k.startswith(('braco', 'antebraco', 'ombro')))
        if br < .5:
            continue
        p, q = (a, c) if (v.co - a).dot((c - a).normalized()) < (c - a).length else (c, m)
        e = (q - p).normalized()
        t = (v.co - p).dot(e)
        eixo = p + e * t
        ao_longo = t if p is a else (c - a).length + t
        total = (c - a).length + (m - c).length
        fino = max(0, min(1, (total - ao_longo - .03) / .10))
        v.co = v.co.lerp(eixo, .30 * fino)
        if ao_longo < .40 * total:
            topo.add(v.index)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    f = [f for f in bm.faces if ps[f.material_index] == 'corpo' and all(v.index in topo for v in f.verts)]
    bmesh.ops.delete(bm, geom=f, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    print('  manga escondida:', len(f), 'triângulos tirados')
    return [o]


PECAS = {'poncho': vestir_poncho, 'boina': boina, 'cuia': cuia, 'gola_la': gola_la, 'cachecol': cachecol, 'gorro': gorro, 'caneta': caneta, 'cracha': cracha,
         'radio_cinto': radio_cinto, 'camera': camera, 'caixa_de_som': caixa_de_som, 'tapa_olho': tapa_olho, 'brincos': brincos, 'anel': anel}


# ------------------------------------------------------------------ montagem
def exportar(arq, animacoes=False):
    bpy.ops.export_scene.gltf(filepath=arq, export_format='GLB', export_yup=True, export_apply=False, export_skins=True,
                              export_animations=animacoes, export_animation_mode='NLA_TRACKS', export_force_sampling=False,
                              export_optimize_animation_size=True, export_image_format='AUTO',
                              export_materials='EXPORT', export_cameras=False, export_lights=False)


def fazer_pessoa(quem):
    global P, METADE, CARA_Y, ATLAS, REPOUSO, MAT, MAT2
    P = ELENCO[quem]
    METADE = any(p[0] == 'poncho' for p in P['pecas'])          # o pano do poncho divide o quadrante do cabelo
    limpar()
    if P.get('cabeca_de'):
        ob, repouso, pais, ordem = ler_corpo(P['corpo'], ('corpo',))
        o2 = ler_corpo(P['cabeca_de'][0], ('cabeca', 'cabelo'))[0]
        ob = juntar([ob, o2])
    else:
        ob, repouso, pais, ordem = ler_corpo(P['corpo'], ('corpo', 'cabeca', 'cabelo'))
    REPOUSO = repouso
    CARA_Y = min(v.co.y for v in ob.data.vertices if v.co.z > repouso['cabeca'].translation.z) + .075
    ATLAS = atlas(ob)
    if P.get('volume'):
        alargar(ob, *P['volume'])
    arrumar_uv(ob)
    originais = normais_de(ob)
    q = ler_clipe(CLIPES[P['clipes']['parado']][0], ordem, repouso, pais)
    S = pele(q[0], ordem, repouso, pais)
    ob = reduzir(ob, P['tri'])
    virar_fios(ob)
    caminho = os.path.join(SAIDA, f'{quem}_textura.png')
    ATLAS.save(caminho)
    img = bpy.data.images.load(caminho)
    img.pack()
    MAT, MAT2 = material(f'mat_ext_{quem}', img, False), material(f'mat_ext_{quem}_cabelo', img, True)
    extras = []
    for nm, op in P['pecas']:
        antes = len(ob.data.loop_triangles) if ob.data.calc_loop_triangles() is None else 0
        novas = PECAS[nm](Corpo(ob, S), **op)
        for o in novas:
            o.data.calc_loop_triangles()
        print('  peça %-12s %4d triângulos' % (nm, sum(len(o.data.loop_triangles) for o in novas)))
        extras += novas
    for i, m in enumerate(ob.data.materials):
        ob.data.materials[i] = MAT2 if parte(m) == 'cabelo' else MAT
    n0 = len(ob.data.vertices)
    fios = {i for p in ob.data.polygons if ob.data.materials[p.material_index] == MAT2 for i in p.vertices}
    ob = juntar([ob] + extras)
    idx = [0 if ob.data.materials[p.material_index] == MAT else 1 for p in ob.data.polygons]
    ob.data.materials.clear()
    ob.data.materials.append(MAT)
    ob.data.materials.append(MAT2)
    for p, i in zip(ob.data.polygons, idx):
        p.material_index = i
        p.use_smooth = True
    ob.name = ob.data.name = 'corpo'
    por_pesos(ob, ler_pesos(ob))
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    por_normais(ob, originais, n0, fios)
    arm = esqueleto(repouso, pais, ordem)
    ob.parent = arm
    md = ob.modifiers.new('esqueleto', 'ARMATURE')
    md.object = arm
    arm.scale = (P['altura'],) * 3
    ob.data.calc_loop_triangles()
    alt = max((matriz_pesos(S, d) @ v.co).z for v, d in zip(ob.data.vertices, ler_pesos(ob))) * P['altura']
    print('%s: %d triângulos, %d ossos, altura %.2f m' % (quem, len(ob.data.loop_triangles), len(ordem), alt))
    exportar(os.path.join(SAIDA, quem + '.glb'))


def fazer_animacoes(quais=None):
    limpar()
    feitos = fazer_clipes(quais or CLIPES)
    ordem, repouso, pais = next(iter(feitos.values()))[1]
    arm = esqueleto(repouso, pais, ordem)
    # um triângulo de nada, só para o Godot criar o Skeleton3D
    me = bpy.data.meshes.new('ossos')
    me.from_pydata([(0, 0, 0), (.001, 0, 0), (0, .001, 0)], [], [(0, 1, 2)])
    ob = bpy.data.objects.new('ossos', me)
    bpy.context.collection.objects.link(ob)
    por_pesos(ob, [{'quadril': 1.}] * 3)
    ob.parent = arm
    ob.modifiers.new('esqueleto', 'ARMATURE').object = arm
    for nm, (q, E) in feitos.items():
        gravar(arm, nm, q, *E, passo=3 if nm.startswith(('parado', 'sentado', 'dirig')) else 2)
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    exportar(os.path.join(SAIDA, 'animacoes.glb'), True)


if __name__ == '__main__' and SAIDA:
    for quem in sys.argv[3:]:
        fazer_animacoes() if quem == 'animacoes' else fazer_pessoa(quem)
