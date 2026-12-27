"""Confere os GLB montados na recepcao. Uso: python arq_render.py <pasta_saida> [vista ...]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arq_base import *  # noqa: E402,F403

# arquivo: [(posicao Godot, giro Y em graus)]  -> os mesmos numeros servem para a cena do Godot
MONTAGEM = {
    "recepcao_casca.glb": [((0, 0, 0), 0)],
    "porta_varanda.glb": [((-1.7, 0, 3), 180)],
    "porta_simples.glb": [((-3.55, 0, -3), 0), ((4, 0, 1.55), -90)],
    "porta_dupla.glb": [((-4, 0, 0.4), 90)],
    "balcao.glb": [((0.4, 0, -1.1), 0)],
    "lustre.glb": [((0, 2.9, 0.6), 0)],
    "banco.glb": [((3.65, 0, 0.2), -90)],
    "quadro_moldura.glb": [((2.9, 1.65, -3), 0)],
}
# nome: (olho, alvo, campo de visao vertical, largura, altura)
VISTAS = {
    "entrada": ((-2.1, 1.6, 2.6), (0.5, 1.25, -2.0), 68, 640, 480),
    "balcao": ((0.5, 1.6, -2.55), (-0.6, 1.2, 2.5), 68, 640, 480),
    "leste": ((-3.3, 1.6, -0.6), (3.5, 1.2, 0.7), 68, 640, 480),
    "oeste": ((3.2, 1.6, 2.4), (-3.5, 1.2, -0.9), 68, 640, 480),
    "celular": ((-1.9, 1.6, 2.5), (0.4, 1.3, -2.0), 75, 360, 640),
    "cima": ((0, 11.5, 0.01), (0, 0, 0), 40, 640, 480),
    "tras": ((0.9, 1.75, -2.75), (0.3, 0.55, -1.1), 62, 640, 480),
    # de perto, com portas e gaveta abertas
    "aberto_gaveta": ((0.75, 1.62, -2.35), (0.35, 0.85, -1.4), 55, 480, 400),
    "aberto_portas": ((1.2, 1.6, -0.2), (-3.6, 1.05, 0.9), 62, 640, 480),
    "aberto_perto_banco": ((2.2, 1.35, 0.95), (3.7, 0.45, 0.2), 52, 480, 400),
    "aberto_perto_lustre": ((-0.75, 1.75, 1.35), (0, 2.5, 0.6), 48, 480, 400),
    "aberto_macaneta": ((-2.55, 1.35, -2.1), (-2.85, 1.0, -3.0), 45, 480, 400),
    "portas": ((-2.6, 1.5, 0.3), (-3.9, 1.1, 0.4), 80, 640, 480),
}


def b(p):
    return Vector((p[0], -p[2], p[1]))


def cor_de_vertice():
    """O importador liga so a cor base; aqui multiplica pela cor de vertice, como o Godot faz."""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not p or p.inputs["Alpha"].default_value < 1:
            continue
        for l in list(p.inputs["Base Color"].links):
            nt.links.remove(l)
        at, mx = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        mx.inputs[6].default_value = (*cor_linear(m.name.split(".")[0]), 1)
        nt.links.new(at.outputs[0], mx.inputs[7])
        nt.links.new(mx.outputs[2], p.inputs["Base Color"])


def montar():
    limpar()
    for arq, lugares in MONTAGEM.items():
        cam = os.path.join(SAIDA, arq)
        if not os.path.exists(cam):
            continue
        for pos, giro in lugares:
            antes = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=cam)
            novos = set(bpy.data.objects) - antes
            e = bpy.data.objects.new(arq, None)
            bpy.context.scene.collection.objects.link(e)
            for o in novos:
                if o.parent is None:
                    o.parent = e
                if "convcolonly" in o.name:
                    o.hide_render = True
                o["arq"] = arq
            e.location, e.rotation_euler = b(pos), (0, 0, math.radians(giro))
    cor_de_vertice()


def abrir():
    """Gira as folhas e puxa a gaveta como o jogo fara, para conferir origens e folgas."""
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        n = o.name.split(".")[0]
        if n in ("porta_varanda", "porta_simples", "folha_e", "folha_d"):
            if n == "porta_simples" and o.parent.location.x < 0:
                continue  # a do escritorio fica fechada
            o.rotation_mode = "XYZ"
            o.rotation_euler = (0, 0, math.radians(60 if n == "folha_d" else -75))
        if n == "gaveta":
            o.location.y += 0.32


def luz(tipo, pos, forca, cor, tam=0.15, alvo=None, dim=None):
    d = bpy.data.lights.new("l", tipo)
    d.energy, d.color = forca, cor
    if tipo == "POINT":
        d.shadow_soft_size = tam
    if dim:
        d.shape, d.size, d.size_y = "RECTANGLE", *dim
    o = bpy.data.objects.new("l", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = b(pos)
    if alvo:
        o.rotation_euler = (b(alvo) - b(pos)).to_track_quat("-Z", "Y").to_euler()


def main():
    pasta, pedidas = sys.argv[1], sys.argv[2:] or list(VISTAS)
    os.makedirs(pasta, exist_ok=True)
    montar()
    luz("POINT", (0, 2.2, 0.6), 95, (1, 0.80, 0.55), 0.3)
    luz("POINT", (0.05, 1.5, -1.1), 14, (1, 0.72, 0.42), 0.06)
    luz("AREA", (1.4, 1.6, 3.5), 60, (0.62, 0.75, 1.0), alvo=(1.0, 0.6, 0), dim=(2.4, 1.4))
    s = bpy.context.scene
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.42, 0.55, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CPU", 20, True
    s.cycles.max_bounces = 4
    s.render.threads_mode, s.render.threads = "FIXED", 2
    s.view_settings.view_transform = "AgX"
    s.view_settings.exposure = 0.6
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(c)
    s.camera = c
    c.data.clip_start = 0.02
    for v in sorted(pedidas, key=lambda n: n.startswith("aberto")):
        if v.startswith("aberto") and not s.get("aberto"):
            abrir()
            s["aberto"] = True
        olho, alvo, fov, lx, ly = VISTAS[v]
        c.location = b(olho)
        c.rotation_euler = (b(alvo) - b(olho)).to_track_quat("-Z", "Y").to_euler()
        c.data.sensor_fit = "VERTICAL"
        c.data.angle = math.radians(fov)
        s.render.resolution_x, s.render.resolution_y = lx, ly
        teto = {o.name for o in bpy.data.objects if v == "cima" and o.type == "MESH" and
                (o.name.split(".")[0] in ("forro", "vigas", "paredes_fora") or o.get("arq") == "lustre.glb")}
        for o in bpy.data.objects:
            if o.type == "MESH" and "convcolonly" not in o.name:
                o.hide_render = o.name in teto
        s.render.filepath = os.path.join(pasta, v + ".png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", s.render.filepath)


if __name__ == "__main__":
    main()
