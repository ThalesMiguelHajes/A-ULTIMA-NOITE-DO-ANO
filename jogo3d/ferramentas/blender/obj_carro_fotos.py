"""Estúdio para julgar o carro: céu nublado e chão molhado. Usado só na conferência.

uso: python obj_carro_fotos.py arquivo.glb PASTA largura amostras vista[,vista...]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obj_comum import nova_cena  # noqa: E402

# nome: (olho, alvo, lente) em coordenadas do Godot
VISTAS = {
    'frente34': ((3.3, 1.45, -5.0), (.05, .72, -.45), 42), 'tras34': ((-3.3, 1.55, 5.1), (0, .74, .5), 42),
    'lado': ((7.6, 1.15, 0), (0, .80, 0), 50), 'frente': ((0, 1.1, -7), (0, .8, 0), 50), 'tras': ((0, 1.1, 7), (0, .8, 0), 50),
    'farol': ((1.75, 1.0, -3.55), (.62, .72, -2.1), 50), 'roda': ((2.5, .75, -2.3), (.9, .42, -1.43), 50),
    'alto': ((3.6, 3.6, -4.2), (0, .8, 0), 42), 'lanterna': ((-1.9, 1.15, 3.7), (-.6, .8, 2.15), 50),
}


def cenario(chao=True, forca=1.0):
    c = bpy.context.scene
    c.render.engine = 'CYCLES'
    c.cycles.use_denoising = True
    c.cycles.max_bounces = 6
    c.render.threads_mode = 'FIXED'
    c.render.threads = 2
    c.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('ceu')
    c.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    co = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    rampa = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(co.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], rampa.inputs[0])
    nt.links.new(rampa.outputs[0], bg.inputs[0])
    e = rampa.color_ramp.elements
    e[0].position, e[0].color = 0, (.10, .13, .11, 1)
    e[1].position, e[1].color = 1, (.62, .68, .74, 1)
    for p, cor in ((.03, (.12, .15, .13, 1)), (.10, (.42, .47, .50, 1)), (.45, (.80, .84, .88, 1))):
        n = e.new(p)
        n.color = cor
    bg.inputs[1].default_value = 1.15 * forca
    if chao:
        bpy.ops.mesh.primitive_plane_add(size=60)
        m = bpy.data.materials.new('chao_molhado')
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value = (.10, .085, .07, 1)
        p.inputs['Roughness'].default_value = .22
        bpy.context.object.data.materials.append(m)


def tons():
    """Liga a cor de vértice ao material, como o jogo faz."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith('chao'):
            continue
        nt = m.node_tree
        p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p is None:
            continue
        ligada = p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].is_linked else None
        if ligada and ligada.node.type != 'TEX_IMAGE':
            continue
        a = nt.nodes.new('ShaderNodeVertexColor')
        a.layer_name = 'Color'
        mult = nt.nodes.new('ShaderNodeMixRGB')
        mult.blend_type = 'MULTIPLY'
        mult.inputs[0].default_value = 1
        mult.inputs[1].default_value = p.inputs['Base Color'].default_value
        if ligada:
            nt.links.new(ligada, mult.inputs[1])
        nt.links.new(a.outputs[0], mult.inputs[2])
        nt.links.new(mult.outputs[0], p.inputs['Base Color'])


def foto(vista, destino, larg, amostras, prop=.6):
    olho, alvo, lente = VISTAS[vista] if isinstance(vista, str) else vista
    c = bpy.context.scene
    cam = bpy.data.cameras.new('c')
    cam.lens = lente
    cam.clip_start = .02
    o = bpy.data.objects.new('c', cam)
    c.collection.objects.link(o)
    conv = lambda p: Vector((p[0], -p[2], p[1]))
    o.location = conv(olho)
    o.rotation_euler = (conv(alvo) - conv(olho)).to_track_quat('-Z', 'Y').to_euler()
    c.camera = o
    c.cycles.samples = amostras
    c.render.resolution_x, c.render.resolution_y = larg, int(larg * prop)
    c.render.filepath = destino
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    arq, pasta, larg, am, vs = sys.argv[1:6]
    nova_cena()
    bpy.ops.import_scene.gltf(filepath=arq)
    for o in list(bpy.context.scene.objects):
        if 'colonly' in o.name:
            bpy.data.objects.remove(o)
    tem_cor = any(o.type == 'MESH' and o.data.color_attributes for o in bpy.context.scene.objects)
    if tem_cor:
        tons()
    cenario()
    nome = os.path.basename(arq)[:-4]
    for v in vs.split(','):
        foto(v, os.path.join(pasta, f'{nome}_{v}.png'), int(larg), int(am))
