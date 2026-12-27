"""Prepara pessoas da biblioteca Microsoft Rocketbox (MIT) para o jogo.

Uso: python -I preparar_personagens.py <pasta com os FBX e TGA baixados> <saida.glb> <beatriz|osvaldo>
(python com bpy 5.x, numpy e Pillow). A lista de arquivos de origem está em ORIGEM.md.

Saída: 1 malha com até 6 mil triângulos, 1 textura 1024, 54 ossos, clipes em trilhas NLA.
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

PASTA, SAIDA, QUEM = sys.argv[-3:]
FPS = 30

PESSOAS = {
    'beatriz': dict(fbx='Female_Adult_09', tex='f009', tri=dict(corpo=2750, cabeca=2350),
                    clipes=dict(parado=('f_idle_breathe_01', None), andar=('f_walk_neutral_01', None),
                                falar=('f_gestic_talk_neutral_01', (120, 210)))),
    'osvaldo': dict(fbx='Male_Adult_03', tex='m004', tri=dict(corpo=1900, cabeca=2350),
                    clipes=dict(parado=('m_idle_breathe_01', None), andar=('m_walk_slow_01', None),
                                falar=('m_gestic_talk_neutral_01', (120, 210)), acenar=('m_wave_01', None))),
}
P = PESSOAS[QUEM]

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
def montar_base():
    novos, a0 = importar(P['fbx'] + '.fbx')
    m0 = next(o for o in novos if o.type == 'MESH')
    repouso, pais, ordem = {}, {}, []
    for b in a0.data.bones:
        n = nome(b.name)
        if b.name.replace('Bip01 ', '') in NOMES:
            repouso[n] = rigida(a0.matrix_world @ b.matrix_local)
            pais[n] = nome(b.parent.name) if b.parent else None
            ordem.append(n)
    # malha em metros, com os pesos já nos ossos novos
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
    return ob, arm, repouso, pais, ordem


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
                b = (repouso[pais[n]].inverted() @ repouso[n]).inverted() @ (M[pais[n]].inverted() @ M[n])
            else:
                b = repouso[n].inverted() @ M[n]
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


# ------------------------------------------------------------------ textura
def atlas(poncho):
    """1024: cabeça (esq. acima), cabelo e cílios (dir. acima), corpo (metade de baixo)."""
    def abre(s):
        return Image.open(os.path.join(PASTA, f"{P['tex']}_{s}_color.tga")).convert('RGBA')
    A = Image.new('RGBA', (1024, 1024), (0, 0, 0, 255))
    cab, cor, opa = abre('head'), abre('body'), abre('opacity')
    cab = cab.resize((512, 512), Image.LANCZOS)
    cor = cor.resize((1024, 512), Image.LANCZOS)
    cab.putalpha(255)
    cor.putalpha(255)
    if QUEM == 'beatriz':
        cab = gola_alta(olheiras(cab), ob, 'head')
        cor = tingir_cardigan(cor)
    else:
        q = np.asarray(cor).astype(float)               # paletó xadrez vira lã escura: some sob o poncho
        mx, mn = q[..., :3].max(-1), q[..., :3].min(-1)
        k = ((mx > 45) & ((mx - mn) / np.maximum(mx, 1) < .30))[..., None]
        k[int(.80 * k.shape[0]):] = False
        q[..., :3] = np.where(k, q[..., :3].mean(-1, keepdims=True) / 95. * np.array([54, 42, 36]), q[..., :3])
        cor = Image.fromarray(q.clip(0, 255).astype('uint8'), 'RGBA')
    A.paste(cab, (0, 0))
    A.paste(cor, (0, 512))
    # sangra a cor do cabelo para fora do recorte (senão as pontas ganham borda escura)
    if poncho:
        opa = opa.resize((256, 512), Image.LANCZOS)
        A.paste(opa, (512, 0))
        A.paste(pano_poncho(256, 512), (768, 0))
    else:
        opa = opa.resize((512, 512), Image.LANCZOS)
        A.paste(opa, (512, 0))
    return A


def olheiras(im):
    """Descrição: 'olheiras fundas'. Sombra arroxeada, macia, sob cada olho."""
    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    for x in (220, 288):
        d.ellipse((x - 17, 148, x + 17, 160), fill=195)
        d.ellipse((x - 17, 143, x + 17, 153), fill=120)
    m = m.filter(ImageFilter.GaussianBlur(3.2))
    a = np.asarray(im).astype(float)
    k = np.asarray(m)[..., None] / 255.
    esc = a[..., :3] * np.array([.58, .52, .62])
    a[..., :3] = a[..., :3] * (1 - k) + esc * k
    return Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA')


AMEIXA = (92, 60, 78)


def gola_alta(im, ob, area):
    """Pinta de lã o pescoço e o colo (a noite tem 11 graus): usa a altura 3D de cada ponto da textura."""
    H = np.full((512, 512), 9.)
    uv = ob.data.uv_layers.active.data
    for p in ob.data.polygons:
        if area not in ob.data.materials[p.material_index].name.lower():
            continue
        q = np.array([(uv[l].uv.x * 512, (1 - uv[l].uv.y) * 512) for l in p.loop_indices])
        z = [ob.data.vertices[i].co.z + .30 * (ob.data.vertices[i].co.y - .06) * -1 for i in p.vertices]
        x0, y0 = np.floor(q.min(0)).astype(int) - 1
        x1, y1 = np.ceil(q.max(0)).astype(int) + 1
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-6:
            continue
        a = ((q[1, 1] - q[2, 1]) * (X - q[2, 0]) + (q[2, 0] - q[1, 0]) * (Y - q[2, 1])) / d
        b = ((q[2, 1] - q[0, 1]) * (X - q[2, 0]) + (q[0, 0] - q[2, 0]) * (Y - q[2, 1])) / d
        c = 1 - a - b
        den = (X >= 0) & (X < 512) & (Y >= 0) & (Y < 512)
        val = a * z[0] + b * z[1] + c * z[2]
        ok = den & (a > -.4) & (b > -.4) & (c > -.4)                # sangria: só onde ninguém escreveu
        ok[ok] &= H[Y[ok], X[ok]] > 8
        H[Y[ok], X[ok]] = val[ok]
        ok = den & (a > -.01) & (b > -.01) & (c > -.01)
        H[Y[ok], X[ok]] = val[ok]
    m = Image.fromarray(((H < GOLA) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))
    k = np.asarray(m)[..., None] / 255.
    a = np.asarray(im).astype(float)
    rng = np.random.default_rng(3)
    canelado = .84 + .10 * np.sin(np.arange(512) * 1.6)[None, :, None] + rng.normal(0, .05, (512, 512, 1))
    sombra = np.clip(.62 + (GOLA - np.minimum(H, GOLA))[..., None] * 0 + .2, 0, 1)
    a[..., :3] = a[..., :3] * (1 - k) + np.array(AMEIXA) * canelado * sombra * k
    return Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA')


GOLA = 1.487


def tingir_cardigan(im):
    a = np.asarray(im).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    m = ((r >= g) & (g >= b) & (sat > .10) & (sat < .46) & (mx > 52) & (mx < 172)).astype('uint8') * 255
    # só a área do casaco: tronco e mangas (fora mãos, sapatos e calça)
    H, W = m.shape
    area = np.zeros_like(m)
    area[int(.0 * H):int(.93 * H), int(.31 * W):int(.70 * W)] = 1
    area[int(.27 * H):int(.53 * H), :] = 1
    m = Image.fromarray(m * area).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    k = np.asarray(m)[..., None] / 255.
    luz = a[..., :3].mean(-1, keepdims=True) / 98.
    novo = np.array(AMEIXA) * luz
    a[..., :3] = a[..., :3] * (1 - k) + novo * k
    # camisa branca e a nesga de pele do decote viram a mesma lã, um tom abaixo
    y, x = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    claro = (mx > 95) & (sat < .16) & ~((y < .29) & ((x < .22) | (x > .78)))      # menos as mãos
    nesga = (x > .44) & (x < .55) & (y > .44) & (y < .58) & (mx > 120)
    km = np.asarray(Image.fromarray(((claro | nesga) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1)))[..., None] / 255.
    a[..., :3] = a[..., :3] * (1 - km) + np.array(AMEIXA) * (.45 + .35 * a[..., :3].mean(-1, keepdims=True) / 200.) * km
    return Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA')


def pano_poncho(w, h):
    """Lã marrom com faixas; o fim da imagem guarda as cores lisas da boina e da cuia."""
    rng = np.random.default_rng(7)
    a = np.zeros((h, w, 3)) + np.array([84, 58, 46])
    for y0, y1, c in ((.60, .625, (158, 144, 118)), (.64, .70, (44, 31, 28)), (.715, .735, (158, 144, 118)), (.80, .815, (44, 31, 28))):
        a[int(y0 * h):int(y1 * h)] = c
    ruido = rng.normal(0, 1, (h, w))
    fios = np.repeat(rng.normal(0, 1, (h, 1)), w, 1) * .5 + np.repeat(rng.normal(0, 1, (1, w)), h, 0) * .5
    a *= (1 + .07 * ruido + .06 * fios)[..., None]
    grande = Image.fromarray((rng.random((8, 6)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)
    a *= (.88 + .24 * np.asarray(grande) / 255.)[..., None]
    n = int(.94 * h)
    a[n:, :w // 4] = np.array([38, 36, 38]) * (1 + .10 * ruido[n:, :w // 4, None])       # boina
    a[n:, w // 4:w // 2] = np.array([96, 60, 34]) * (1 + .05 * ruido[n:, w // 4:w // 2, None])   # cuia
    a[n:, w // 2:3 * w // 4] = (176, 178, 182)                                          # bomba e aro
    a[n:, 3 * w // 4:] = np.array([74, 96, 42]) * (1 + .16 * ruido[n:, 3 * w // 4:, None])      # erva
    return Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')


CORES = {'boina': (.78125, 1 - .485), 'cuia': (.84375, 1 - .485), 'metal': (.90625, 1 - .485), 'erva': (.96875, 1 - .485)}


def arrumar_uv(ob):
    uv = ob.data.uv_layers.active
    uv.name = 'UVMap'
    for t in ob.data.polygons:
        n = ob.data.materials[t.material_index].name.lower()
        for l in t.loop_indices:
            u, v = uv.data[l].uv
            if 'head' in n:
                uv.data[l].uv = (u * .5, .5 + v * .5)
            elif 'opacity' in n:
                uv.data[l].uv = (.5 + u * (.25 if QUEM == 'osvaldo' else .5), .5 + v * .5)
            else:
                uv.data[l].uv = (u, v * .5)


# ------------------------------------------------------------------ malha
def tirar_colar(ob):
    """O colar do modelo não está na descrição: apaga as ilhas pequenas em volta do pescoço."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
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
        z = [v.co.z for v in ilha]
        if min(z) > 1.36 and max(z) < 1.50 and max(z) - min(z) < .09 and all('body' in ob.data.materials[f.material_index].name.lower() for v in ilha for f in v.link_faces):
            fora += ilha
        elif min(abs(v.co.x) for v in ilha) > .50 and len(ilha) < 60 and max((v.co - ilha[0].co).length for v in ilha) < .035:
            fora += ilha                        # anel
    bmesh.ops.delete(bm, geom=fora, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    print('  colar e anel: %d vértices tirados' % len(fora))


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
    """Reduz corpo e cabeça em separado, protegendo olhos, boca e dedos."""
    partes = {}
    for i, mt in enumerate(ob.data.materials):
        partes['cabeca' if 'head' in mt.name.lower() else 'cabelo' if 'opacity' in mt.name.lower() else 'corpo'] = i
    objs = []
    for parte, i in partes.items():
        o = ob.copy()
        o.data = ob.data.copy()
        bpy.context.collection.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
        if parte in alvos:
            n = len(o.data.polygons)
            if n > alvos[parte]:
                g = o.vertex_groups.new(name='_solto')
                for v in o.data.vertices:
                    w = {o.vertex_groups[x.group].name: x.weight for x in v.groups}
                    prot = sum(z for k, z in w.items() if k[:4] in ('olho', 'palp', 'quei')) + .6 * sum(z for k, z in w.items() if k[:4] == 'dedo')
                    if parte == 'cabeca' and v.co.y < CARA_Y:
                        prot = max(prot, .85)
                    g.add([v.index], max(0, 1 - prot), 'REPLACE')
                md = o.modifiers.new('r', 'DECIMATE')
                md.ratio = alvos[parte] / n
                md.vertex_group = '_solto'
                md.vertex_group_factor = 2.0
                md.use_symmetry = False
                bpy.context.view_layer.objects.active = o
                for s in bpy.context.selected_objects:
                    s.select_set(False)
                o.select_set(True)
                bpy.ops.object.modifier_apply(modifier='r')
                o.vertex_groups.remove(o.vertex_groups['_solto'])
        objs.append(o)
        print('  parte', parte, len(o.data.polygons))
    bpy.data.objects.remove(ob)
    return juntar(objs)


def juntar(objs):
    for s in bpy.context.selected_objects:
        s.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return objs[0]


def alargar(ob, folga):
    """Suéter 'largo': afasta o casaco do corpo, mais embaixo do que nos ombros."""
    ob.data.calc_loop_triangles()
    uv = ob.data.uv_layers.active.data
    img = np.asarray(ATLAS)
    casaco = set()
    for p in ob.data.polygons:
        if 'body' not in ob.data.materials[p.material_index].name.lower():
            continue
        c = np.mean([img[min(1023, int((1 - uv[l].uv.y) * 1024)) % 1024, int(uv[l].uv.x * 1023) % 1024, :3] for l in p.loop_indices], 0)
        if c[0] > c[1] * 1.2 and c[2] > c[1] * 1.08 and c[0] > 30:       # cor de ameixa
            casaco.update(p.vertices)
    pes = ler_pesos(ob)
    n = [v.normal.copy() for v in ob.data.vertices]
    for i in casaco:
        v = ob.data.vertices[i]
        z = v.co.z
        t = max(0, min(1, (1.36 - z) / .30))
        braco = sum(w for k, w in pes[i].items() if k.startswith(('braco', 'antebraco')))
        punho = sum(w for k, w in pes[i].items() if k.startswith(('mao', 'dedo')))
        f = folga * t * (1 - braco) + folga * .75 * braco * (1 - punho)
        rad = Vector((v.co.x, v.co.y - .045, 0)).normalized()
        d = rad.lerp(n[i], min(1, braco * 1.3))
        v.co += d * f
    print('  casaco:', len(casaco), 'vértices alargados')


# ------------------------------------------------------------------ poncho, boina e cuia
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


def giratoria(nm, perfil, seg, M, osso, S, mat, cores, amassa=None):
    vs, fs, cor = [], [], []
    for k, (r, z) in enumerate(perfil):
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v = Vector((r * math.cos(a), r * math.sin(a), z))
            vs.append(M @ (amassa(v) if amassa else v))
    for k in range(len(perfil) - 1):
        for j in range(seg):
            q = (j + 1) % seg
            fs.append((k * seg + j, k * seg + q, (k + 1) * seg + q, (k + 1) * seg + j))
            cor.append(cores[k])
    return malha_solta(nm, vs, fs, lambda f, k, v: CORES[cor[f]], [{osso: 1.}] * len(vs), S, mat)


def tirar_fios(ob, S, z):
    """Fios soltos que a boina cobriria (guarda sobrancelhas e cílios, que ficam na frente)."""
    cab = [i for i, m in enumerate(ob.data.materials) if 'opacity' in m.name.lower()][0]
    ys = [v.co.y for v in ob.data.vertices if v.co.z > 1.6]
    meio = min(ys) + .045
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    f = [f for f in bm.faces if f.material_index == cab and f.calc_center_median().z > z and (f.calc_center_median().y > meio or abs(f.calc_center_median().x) > .055)]
    bmesh.ops.delete(bm, geom=f, context='FACES')
    bm.to_mesh(ob.data)
    bm.free()
    print('  fios tirados:', len(f))


def boina(ob, S, mat):
    pes = ler_pesos(ob)
    cab = [matriz_pesos(S, d) @ v.co for v, d in zip(ob.data.vertices, pes) if d.get('cabeca', 0) > .9]
    zt = max(v.z for v in cab)
    faixa = [v for v in cab if zt - .075 < v.z < zt - .045]
    cx = (min(v.x for v in faixa) + max(v.x for v in faixa)) / 2
    y0, y1 = min(v.y for v in faixa), max(v.y for v in faixa)
    rx, ry = (max(v.x for v in faixa) - min(v.x for v in faixa)) / 2, (y1 - y0) / 2
    tirar_fios(ob, S, zt - .105)
    print('  cabeça topo %.3f raio %.3f x %.3f' % (zt, rx, ry))
    M = Matrix.Translation((cx, (y0 + y1) / 2 + .004, zt - .070)) @ Matrix.Rotation(math.radians(-11), 4, 'X') @ Matrix.Rotation(math.radians(8), 4, 'Y')
    ex = Matrix.Diagonal((rx + .007, ry + .009, 1, 1))
    perfil = [(1.0, .0), (1.01, .020), (1.18, .030), (1.27, .041), (1.18, .054), (.86, .067), (.45, .074), (.0001, .076)]

    def cai(v):                                 # o pano pende para trás e para um lado
        r = math.hypot(v.x, v.y)
        return v + Vector((.05, .10, -.016)) * max(0, r - 1) * 1.4 if v.z > .03 else v
    return giratoria('boina', perfil, 20, M @ ex, 'cabeca', S, mat, ['boina'] * 7, cai)


def cuia(S, repouso, mat):
    mao = S['mao_e'] @ repouso['mao_e']
    p = [(S[n] @ repouso[n]).translation for n in ('dedo11_e', 'dedo21_e', 'dedo31_e', 'dedo22_e', 'dedo02_e')]
    c = (p[1] + p[3] + p[4]) / 3
    print('  mão esquerda', [round(x, 3) for x in mao.translation], 'cuia em', [round(x, 3) for x in c])
    M = Matrix.Translation(c + Vector((-.005, -.030, -.012))) @ Matrix.Rotation(math.radians(10), 4, 'X')
    perfil = [(.0001, -.052), (.022, -.050), (.038, -.036), (.044, -.014), (.041, .008), (.033, .026), (.031, .040), (.037, .052), (.037, .058), (.031, .058), (.0001, .053)]
    cores = ['cuia'] * 6 + ['metal'] * 3 + ['erva']
    a = giratoria('cuia', perfil, 12, M, 'mao_e', S, mat, cores)
    B = M @ Matrix.Translation((.010, .004, .05)) @ Matrix.Rotation(math.radians(20), 4, 'Y')
    b = giratoria('bomba', [(.0035, 0), (.0035, .085), (.0055, .088), (.0001, .098)], 5, B, 'mao_e', S, mat, ['metal'] * 3)
    return [a, b]


# ------------------------------------------------------------------ montagem
limpar()
ob, arm, repouso, pais, ordem = montar_base()
CARA_Y = min(v.co.y for v in ob.data.vertices if v.co.z > repouso['cabeca'].translation.z) + .075
if QUEM == 'beatriz':
    tirar_colar(ob)
ATLAS = atlas(QUEM == 'osvaldo')
arrumar_uv(ob)

clipes = {}
for nm, (arq, faixa) in P['clipes'].items():
    q = ler_clipe(arq, ordem, repouso, pais)
    if nm == 'andar':
        q, vel, _ = no_lugar(q)
        print('  passo: %.2f m/s, %d quadros' % (vel, len(q)))
    if faixa:
        q = fazer_laco(q, faixa)
    if QUEM == 'osvaldo' and nm in ('andar', 'falar'):                # quem leva a cuia anda de braços quietos (e a manga não fura o poncho)
        p0 = clipes['parado'][0][0]
        q = [({n: (r[n].slerp(p0[n] if r[n].dot(p0[n]) >= 0 else -p0[n], .7) if n.startswith(('braco', 'antebraco', 'mao', 'dedo')) else r[n]) for n in r}, z) for r, z in q]
    clipes[nm] = q
if QUEM == 'beatriz':
    # digitar: não existe na biblioteca; pernas do parado + tronco e braços da pose à mesa + dedos
    mesa = ler_clipe('f_sit_table_idle_neutral_01', ordem, repouso, pais)[200:320]
    base = clipes['parado']
    n = 72
    q = []
    cima = [o for o in ordem if o.startswith(('coluna', 'pescoco', 'cabeca', 'ombro', 'braco', 'antebraco', 'mao', 'dedo', 'queixo', 'olho', 'palp'))]
    for f in range(n + 1):
        k = 2 * math.pi * f / n
        rot = dict(base[0][0])
        for o in cima:
            rot[o] = (base if o.startswith(('coluna', 'pescoco', 'cabeca', 'queixo', 'olho', 'palp')) else mesa)[0][0][o].copy()
        quad = (rot, base[0][1].copy())
        for s, lado in (('d', -1), ('e', 1)):
            ramo = [o for o in ordem if o.endswith('_' + s) and o.startswith(('braco', 'antebraco', 'mao', 'dedo'))]
            quad = girar(quad, ramo, None, (0, 0, 1), lado * 3)                 # abre os cotovelos
            ante = [o for o in ramo if not o.startswith('braco')]
            quad = girar(quad, ante, None, (0, 0, 1), lado * (5 + 1.5 * math.sin(k + lado)))
            for d in range(1, 5):
                fase = k * (5 + (d * 3 + (s == 'e')) % 4) + d * 1.7 + lado
                bate = 10 + max(0, math.sin(fase)) ** 2 * 16
                eixo = quad[0][f'mao_{s}'] @ Vector((0, 0, 1))
                quad = girar(quad, [f'dedo{d}{j}_{s}' for j in (1, 2, 3)], None, eixo, bate)
        quad = girar(quad, ['cabeca', 'queixo', 'olho_d', 'olho_e', 'palpebra_d', 'palpebra_e'], None, (1, 0, 0), 15 + 1.2 * math.sin(k))
        q.append(quad)
    clipes['digitar'] = q

ob = reduzir(ob, P['tri'])
S = pele(clipes['parado'][0], ordem, repouso, pais)

caminho = os.path.join(os.path.dirname(SAIDA), f'{QUEM}_textura.png')
ATLAS.save(caminho)
img = bpy.data.images.load(caminho)
img.pack()
mat = material(f'mat_ext_{QUEM}', img, False)
mat2 = material(f'mat_ext_{QUEM}_cabelo', img, True)
extras = []
if QUEM == 'beatriz':
    alargar(ob, .026)
else:
    extras = [poncho(ob, S, mat2), boina(ob, S, mat2)] + cuia(S, repouso, mat)
for i, m in enumerate(ob.data.materials):
    ob.data.materials[i] = mat2 if 'opacity' in m.name.lower() else mat
ob = juntar([ob] + extras)
# junta as casas de material repetidas
idx = [0 if ob.data.materials[p.material_index] == mat else 1 for p in ob.data.polygons]
ob.data.materials.clear()
ob.data.materials.append(mat)
ob.data.materials.append(mat2)
for p, i in zip(ob.data.polygons, idx):
    p.material_index = i
    p.use_smooth = True
ob.name = ob.data.name = 'corpo'
bpy.ops.object.vertex_group_limit_total(limit=4)
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
ob.parent = arm
md = ob.modifiers.new('esqueleto', 'ARMATURE')
md.object = arm

for nm, q in clipes.items():
    gravar(arm, nm, q, ordem, repouso, pais)
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
ob.data.calc_loop_triangles()
print(QUEM, 'triângulos:', len(ob.data.loop_triangles), 'ossos:', len(ordem), 'altura: %.3f' % max(v.co.z for v in ob.data.vertices),
      {k: len(q) for k, q in clipes.items()})
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', export_yup=True, export_apply=False, export_skins=True,
                          export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False,
                          export_optimize_animation_size=True, export_image_format='AUTO',
                          export_materials='EXPORT', export_cameras=False, export_lights=False)
