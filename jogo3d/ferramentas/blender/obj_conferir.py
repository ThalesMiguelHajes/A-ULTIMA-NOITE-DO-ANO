"""Confere GLBs: mede (triângulos, dimensões, origens, materiais) e renderiza de frente e em 3/4.

uso: python obj_conferir.py PASTA_SAIDA arquivo.glb[:azimute,elevacao[,zoom]] ...
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_comum import nova_cena  # noqa: E402

GUIA = {'mat_' + n for n in ('madeira_escura madeira_clara piso parede teto metal_escuro latao vidro papel '
                             'plastico_bege ceramica tecido planta tela lampada preto').split()}


def carregar(arq):
    nova_cena()
    bpy.ops.import_scene.gltf(filepath=arq)
    bpy.context.view_layer.update()
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in bpy.context.scene.objects:
        if o.type == 'EMPTY':
            l = o.matrix_world.translation
            print(f'   marcador {o.name} ({l.x:.3f}, {l.z:.3f}, {-l.y:.3f})')
        elif 'colonly' in o.name:
            o.hide_render = True
    return [o for o in obs if 'colonly' not in o.name]


def medir(arq, obs):
    total, mn, mx = 0, Vector((9e9,) * 3), Vector((-9e9,) * 3)
    print(f'== {os.path.basename(arq)}  {os.path.getsize(arq) // 1024} KB')
    for o in obs:
        o.data.calc_loop_triangles()
        n = len(o.data.loop_triangles)
        total += n
        for v in o.data.vertices:
            c = o.matrix_world @ v.co
            g = Vector((c.x, c.z, -c.y))
            mn = Vector(map(min, mn, g))
            mx = Vector(map(max, mx, g))
        l = o.matrix_world.translation
        mats = [m.name for m in o.data.materials]
        ruins = [m for m in mats if m not in GUIA and not m.startswith('mat_cor_')]
        print(f'   {o.name:17s} {n:5d} tri  origem ({l.x:.3f}, {l.z:.3f}, {-l.y:.3f})  {mats}{" FORA DO GUIA " + str(ruins) if ruins else ""}')
    d = mx - mn
    print(f'   TOTAL {total} tri  medida {d.x:.3f} x {d.y:.3f} x {d.z:.3f}  de ({mn.x:.3f}, {mn.y:.3f}, {mn.z:.3f}) a ({mx.x:.3f}, {mx.y:.3f}, {mx.z:.3f})')
    return mn, mx


def cena_de_foto(mn, mx, parede):
    c = bpy.context.scene
    c.render.engine = 'CYCLES'
    c.cycles.device = 'CPU'
    c.cycles.samples = 24
    c.cycles.use_denoising = True
    c.cycles.max_bounces = 4
    c.render.threads_mode = 'FIXED'
    c.render.threads = 2
    c.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('m')
    c.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.5, .55, .62, 1)
    bg.inputs[1].default_value = .55
    t = max((mx - mn).length, .1)
    centro = (mn + mx) / 2
    for d, e, s in (((-.8, 1.1, 1.2), 60, .8), ((1.3, .4, .7), 14, 1.2)):
        l = bpy.data.lights.new('l', 'AREA')
        l.energy = e * t * t
        l.size = s * t
        o = bpy.data.objects.new('l', l)
        p = centro + Vector(d) * t
        o.location = (p.x, -p.z, p.y)
        o.rotation_euler = Vector((d[0], -d[2], d[1])).to_track_quat('Z', 'Y').to_euler()
        c.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=t * 12)
    f = bpy.context.object
    if parede:
        f.rotation_euler = (math.radians(90), 0, 0)
        f.location = (0, .001, 0)
    else:
        f.location = (0, 0, mn.y - .0005)
    m = bpy.data.materials.new('fundo')
    m.use_nodes = True
    next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (.33, .31, .28, 1)
    f.data.materials.append(m)
    return centro, t


def foto(centro, t, az, el, zoom, destino, res=(480, 480), alvo=None):
    c = bpy.context.scene
    cam = bpy.data.cameras.new('c')
    cam.lens = 50
    cam.clip_start = .005
    o = bpy.data.objects.new('c', cam)
    c.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    ce = alvo or centro
    o.location = Vector((ce.x, -ce.z, ce.y)) + d * t * 1.55 / zoom
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    c.camera = o
    c.render.resolution_x, c.render.resolution_y = res
    c.render.filepath = destino
    bpy.ops.render.render(write_still=True)


def main():
    from PIL import Image
    pasta = sys.argv[1]
    os.makedirs(pasta, exist_ok=True)
    for arg in sys.argv[2:]:
        arq, _, op = arg.partition(':')
        obs = carregar(arq)
        mn, mx = medir(arq, obs)
        nome = os.path.basename(arq)[:-4]
        parede = nome in ('relogio', 'quadro_chaves', 'mapa_turistico', 'tomada')
        vistas = [(0, 0 if parede else 12, 1), (35, 12 if parede else 28, 1)]
        for v in filter(None, op.split(';')):
            n = [float(x) for x in v.split(',')]
            vistas.append((n[0], n[1], n[2] if len(n) > 2 else 1, Vector(n[3:6]) if len(n) > 5 else None))
        centro, t = cena_de_foto(mn, mx, parede)
        ims = []
        for i, v in enumerate(vistas):
            d = os.path.join(pasta, f'_{nome}_{i}.png')
            foto(centro, t, v[0], v[1], v[2], d, alvo=v[3] if len(v) > 3 else None)
            ims.append(Image.open(d).convert('RGB'))
        folha = Image.new('RGB', (480 * len(ims), 480))
        for i, im in enumerate(ims):
            folha.paste(im, (480 * i, 0))
        folha.save(os.path.join(pasta, nome + '.png'))
        for i in range(len(ims)):
            os.remove(os.path.join(pasta, f'_{nome}_{i}.png'))


if __name__ == '__main__':
    main()
