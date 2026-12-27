"""Ferramentas comuns dos scripts obj_*.py e pers_*.py (objetos e personagens).

Tudo aqui é escrito em coordenadas do GODOT (X direita, Y cima, +Z frente do objeto).
A conversão para o Blender (x = X, y = -Z, z = Y) acontece só em Peca.objeto().
"""
import math
import os

import bpy  # precisa vir antes de bmesh e mathutils
import bmesh
from mathutils import Euler, Matrix, Vector

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SAIDA_OBJETOS = os.path.join(RAIZ, 'modelos', 'objetos')
SAIDA_PERSONAGENS = os.path.join(RAIZ, 'modelos', 'personagens')

GODOT_PARA_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

# nome: (cor sRGB, rugosidade, metálico, alfa, emissão)
MATERIAIS = {
    'mat_madeira_escura': ('#452510', 0.55, 0, 1, 0),
    'mat_madeira_clara': ('#a87848', 0.6, 0, 1, 0),
    'mat_metal_escuro': ('#35322f', 0.5, 0.7, 1, 0),
    'mat_latao': ('#c39a4c', 0.32, 0.85, 1, 0),
    'mat_vidro': ('#dfeaea', 0.08, 0, 0.08, 0),
    'mat_papel': ('#ece0c2', 0.9, 0, 1, 0),
    'mat_plastico_bege': ('#cdbf9f', 0.5, 0, 1, 0),
    'mat_ceramica': ('#e6ded0', 0.3, 0, 1, 0),
    'mat_tecido': ('#4b4a52', 0.95, 0, 1, 0),
    'mat_planta': ('#6f6a3c', 0.9, 0, 1, 0),
    'mat_tela': ('#2f6f62', 0.3, 0, 1, 1.0),
    'mat_lampada': ('#ffd79a', 0.4, 0, 1, 3.0),
    'mat_preto': ('#14110f', 0.6, 0, 1, 0),
}


def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def cor(hexa):
    return tuple(_linear(int(hexa[i:i + 2], 16) / 255) for i in (1, 3, 5))


def nova_cena():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(nome, hexa=None, rugosidade=0.7, metalico=0.0, imagem=None):
    """Devolve o material do guia ou cria um mat_cor_<nome> próprio."""
    m = bpy.data.materials.get(nome)
    if m:
        return m
    alfa, emissao = 1.0, 0.0
    if hexa is None and imagem is None:
        hexa, rugosidade, metalico, alfa, emissao = MATERIAIS[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.use_backface_culling = nome not in ('mat_vidro',)
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Roughness'].default_value = rugosidade
    p.inputs['Metallic'].default_value = metalico
    if imagem:
        n = m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(imagem)
        m.node_tree.links.new(n.outputs['Color'], p.inputs['Base Color'])
    else:
        rgb = cor(hexa)
        p.inputs['Base Color'].default_value = (*rgb, 1)
        if emissao:
            p.inputs['Emission Color'].default_value = (*rgb, 1)
            p.inputs['Emission Strength'].default_value = emissao
        if alfa < 1:
            p.inputs['Alpha'].default_value = alfa
            m.surface_render_method = 'BLENDED'
    return m


def rot(x=0, y=0, z=0):
    """Rotação em graus, eixos do Godot."""
    return Euler([math.radians(a) for a in (x, y, z)]).to_matrix().to_4x4()


def mover(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


class Peca:
    """Junta formas simples numa malha só. Cada forma recebe um material."""

    def __init__(self, nome):
        self.nome = nome
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new('UVMap')
        self.liso = self.bm.faces.layers.int.new('liso')
        self.grupo = 0
        self.mats = []

    # ---- base ----
    def _mat(self, m):
        m = material(m) if isinstance(m, str) else m
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _juntar(self, verts, faces, mat, matriz=None, liso=False, uvs=None, recalcular=True):
        """uvs: lista paralela a faces, com um UV por canto; sem ela, projeção em metros."""
        matriz = matriz or Matrix.Identity(4)
        idx = self._mat(mat)
        self.grupo += 1
        vs = [self.bm.verts.new(matriz @ Vector(v)) for v in verts]
        novas = []
        for i, f in enumerate(faces):
            if len({vs[k] for k in f}) < 3:
                continue
            try:
                face = self.bm.faces.new([vs[k] for k in f])
            except ValueError:
                continue
            face.material_index = idx
            face[self.liso] = self.grupo if liso else 0
            face.smooth = True
            if uvs:
                for laco, uv in zip(face.loops, uvs[i]):
                    laco[self.uv].uv = uv
            novas.append(face)
        if recalcular:
            bmesh.ops.recalc_face_normals(self.bm, faces=novas)
        for f in novas:
            f.normal_update()
        if not uvs:
            self._projetar(novas)
        return novas

    def _projetar(self, faces):
        for f in faces:
            n = [abs(c) for c in f.normal]
            eixo = n.index(max(n))
            for laco in f.loops:
                c = laco.vert.co
                laco[self.uv].uv = ((c.z, c.y), (c.x, c.z), (c.x, c.y))[eixo]

    # ---- formas ----
    def caixa(self, centro, medida, mat, chanfro=0.0, matriz=None, sem=(), seg=1):
        """Caixa alinhada aos eixos. chanfro em metros. sem: lados a omitir ('y-', 'z-'...)."""
        x, y, z = (m / 2 for m in medida)
        m = (matriz or Matrix.Identity(4)) @ mover(*centro)
        if chanfro <= 0:
            v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            f = {'x-': (0, 1, 3, 2), 'x+': (4, 6, 7, 5), 'y-': (0, 4, 5, 1),
                 'y+': (2, 3, 7, 6), 'z-': (0, 2, 6, 4), 'z+': (1, 5, 7, 3)}
            return self._juntar(v, [q for k, q in f.items() if k not in sem], mat, m, recalcular=False)
        c = min(chanfro, x * .95, y * .95, z * .95)
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1, matrix=Matrix.Diagonal((2 * x, 2 * y, 2 * z, 1)))
        bmesh.ops.bevel(t, geom=t.edges[:], offset=c, segments=seg, affect='EDGES', profile=0.5)
        t.verts.index_update()
        v = [tuple(p.co) for p in t.verts]
        f = [[p.index for p in q.verts] for q in t.faces]
        t.free()
        return self._juntar(v, f, mat, m)

    def torno(self, perfil, mat, seg=24, matriz=None, escala=(1, 1), fechar=False, avesso=False):
        """Gira o perfil [(raio, y)] em torno de Y. escala achata X e Z.

        fechar: perfil em anel. avesso: perfil descrito de cima para baixo, para ver por dentro."""
        verts, aneis = [], []
        for r, y in perfil:
            if r <= 1e-6:
                aneis.append([len(verts)] * seg)
                verts.append((0, y, 0))
            else:
                aneis.append(list(range(len(verts), len(verts) + seg)))
                for i in range(seg):
                    a = 2 * math.pi * i / seg
                    verts.append((r * math.sin(a) * escala[0], y, r * math.cos(a) * escala[1]))
        faces = []
        pares = list(zip(aneis, aneis[1:])) + ([(aneis[-1], aneis[0])] if fechar else [])
        for a, b in pares:
            for i in range(seg):
                j = (i + 1) % seg
                q = [a[i], a[j], b[j], b[i]]
                q = [k for n, k in enumerate(q) if k not in q[:n]]
                if len(q) > 2:
                    faces.append(q)
        aberto = avesso or perfil[0][0] > 1e-6 and perfil[-1][0] > 1e-6 and not fechar
        # perfil de baixo para cima com raio à direita: a ordem acima já aponta para fora
        return self._juntar(verts, faces, mat, matriz, recalcular=not aberto)

    def esfera(self, centro, raio, mat, seg=16, aneis=10, matriz=None, y0=-1.0, y1=1.0):
        """Elipsoide; raio pode ser número ou (rx, ry, rz). y0/y1 cortam a altura (-1 a 1)."""
        r = (raio,) * 3 if isinstance(raio, (int, float)) else raio
        t0, t1 = math.asin(y0), math.asin(y1)
        perfil = [(0, y0)] if y0 > -1 else []
        for i in range(aneis + 1):
            t = t0 + (t1 - t0) * i / aneis
            perfil.append((max(0, math.cos(t)) if abs(math.sin(t)) < 1 - 1e-9 else 0, math.sin(t)))
        if y1 < 1:
            perfil.append((0, y1))
        m = (matriz or Matrix.Identity(4)) @ mover(*centro) @ Matrix.Diagonal((*r, 1))
        return self.torno(perfil, mat, seg, m)

    def tubo(self, pontos, raio, mat, lados=6, tampas=True, fechado=False):
        """Tubo ao longo de pontos. raio: número ou lista por ponto."""
        p = [Vector(q) for q in pontos]
        n = len(p)
        raios = raio if isinstance(raio, (list, tuple)) else [raio] * n
        verts, faces = [], []
        normal = None
        for i in range(n):
            if fechado:
                d = (p[(i + 1) % n] - p[i - 1]).normalized()
            else:
                d = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized()
            if normal is None:
                normal = d.orthogonal().normalized()
            normal = (normal - d * normal.dot(d)).normalized()
            bi = d.cross(normal)
            for k in range(lados):
                a = 2 * math.pi * k / lados
                verts.append(p[i] + (normal * math.cos(a) + bi * math.sin(a)) * raios[i])
        for i in range(n if fechado else n - 1):
            for k in range(lados):
                a, b = i * lados + k, i * lados + (k + 1) % lados
                c, d2 = ((i + 1) % n) * lados + (k + 1) % lados, ((i + 1) % n) * lados + k
                faces.append((a, b, c, d2))
        novas = self._juntar(verts, faces, mat, liso=True, recalcular=False)
        if tampas and not fechado:
            self._juntar(verts[:lados], [tuple(reversed(range(lados)))], mat, recalcular=False)
            self._juntar(verts[-lados:], [tuple(range(lados))], mat, recalcular=False)
        return novas

    def forma(self, contornos, espessura, mat, matriz=None, chanfro=0.0, fundo=False, funcao=None, inverter=False):
        """Desenho plano no XY (com furos), extrudado para +Z. Costas omitidas, salvo fundo=True.

        funcao dobra o resultado (recebe e devolve um ponto); inverter vira as faces se ela espelhar."""
        c = bpy.data.curves.new('tmp', 'CURVE')
        c.dimensions = '2D'
        c.fill_mode = 'BOTH' if fundo else 'FRONT'
        for pts in contornos:
            s = c.splines.new('POLY')
            s.points.add(len(pts) - 1)
            for q, (x, y) in zip(s.points, pts):
                q.co = (x, y, 0, 1)
            s.use_cyclic_u = True
        return self._curva(c, espessura, mat, matriz, chanfro, funcao, inverter)

    def _curva(self, c, espessura, mat, matriz, chanfro=0.0, funcao=None, inverter=False):
        c.extrude = max(0, espessura / 2 - chanfro)
        c.bevel_depth = chanfro
        c.bevel_resolution = 0
        c.offset = -chanfro
        ob = bpy.data.objects.new('tmp', c)
        me = bpy.data.meshes.new_from_object(ob)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]) if c.fill_mode == 'BOTH' else None
        bm.verts.index_update()
        v = [Vector((p.co.x, p.co.y, p.co.z + espessura / 2)) for p in bm.verts]
        if funcao:
            v = [funcao(p) for p in v]
        f = [[p.index for p in q.verts] for q in bm.faces]
        # a frente da curva preenchida precisa olhar para +Z
        topo = max(bm.faces, key=lambda q: (q.calc_center_median().z, q.calc_area()))
        if topo.normal.z < 0:
            f = [list(reversed(q)) for q in f]
        if inverter:
            f = [list(reversed(q)) for q in f]
        bm.free()
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        bpy.data.curves.remove(c)
        return self._juntar(v, f, mat, matriz, recalcular=False)

    def texto(self, texto, altura, mat, matriz=None, fonte=None, espessura=0.0, res=1,
              alinhar='CENTER', funcao=None, entrelinha=1.0):
        c = bpy.data.curves.new('tmp', 'FONT')
        c.body = texto
        if fonte:
            c.font = bpy.data.fonts.load(fonte, check_existing=True)
        c.size = altura / 0.72          # altura pedida = altura da maiúscula
        c.align_x, c.align_y = alinhar, 'CENTER'
        c.space_line = entrelinha
        c.resolution_u = res
        c.fill_mode = 'FRONT'
        return self._curva(c, espessura, mat, matriz, funcao=funcao)

    def quadro(self, centro, larg, alt, mat, matriz=None, uv=((0, 0), (1, 1))):
        """Retângulo voltado para +Z com UV inteiro, em pé e sem espelhar."""
        x, y = larg / 2, alt / 2
        (u0, v0), (u1, v1) = uv
        m = (matriz or Matrix.Identity(4)) @ mover(*centro)
        return self._juntar([(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)], [(0, 1, 2, 3)], mat, m,
                            uvs=[((u0, v0), (u1, v0), (u1, v1), (u0, v1))], recalcular=False)

    def loft(self, secoes, mat, matriz=None, liso=False, tampas=True):
        """Une seções (listas de pontos 3D com a mesma quantidade)."""
        n = len(secoes[0])
        v = [p for s in secoes for p in s]
        f = []
        for i in range(len(secoes) - 1):
            for k in range(n):
                f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        if tampas:
            f += [tuple(range(n)), tuple(range(len(v) - n, len(v)))]
        return self._juntar(v, f, mat, matriz, liso=liso)

    def grade(self, f, nu, nv, mat, inverter=False, uv_inteiro=False, matriz=None):
        """Superfície f(u, v) com u e v de 0 a 1. Frente: du x dv. uv_inteiro: UV de 0 a 1."""
        v = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        n = nu + 1
        fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nv) for i in range(nu)]
        if inverter:
            fs = [tuple(reversed(q)) for q in fs]
        uvs = [[((k % n) / nu, (k // n) / nv) for k in q] for q in fs] if uv_inteiro else None
        return self._juntar(v, fs, mat, matriz, liso=True, uvs=uvs, recalcular=False)

    # ---- fim ----
    def objeto(self, origem=(0, 0, 0), angulo=50):
        """Cria o objeto no Blender com a origem pedida (coordenadas do Godot)."""
        bm = self.bm
        bm.normal_update()
        limite = math.radians(angulo)
        for e in bm.edges:
            if len(e.link_faces) == 2:
                a, b = e.link_faces
                mesmo = a[self.liso] and a[self.liso] == b[self.liso]
                e.smooth = bool(mesmo or e.calc_face_angle(0) < limite) and a.material_index == b.material_index
        o = Vector(origem)
        for v in bm.verts:
            v.co = GODOT_PARA_BLENDER @ (v.co - o)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        me = bpy.data.meshes.new(self.nome)
        bm.to_mesh(me)
        bm.free()
        me.attributes.remove(me.attributes['liso'])
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.nome, me)
        ob.location = GODOT_PARA_BLENDER @ o
        bpy.context.scene.collection.objects.link(ob)
        w = ob.modifiers.new('normais', 'WEIGHTED_NORMAL')
        w.keep_sharp = True
        return ob


def circulo(r, seg, cx=0, cy=0, inicio=0):
    return [(cx + r * math.sin(inicio + 2 * math.pi * i / seg),
             cy + r * math.cos(inicio + 2 * math.pi * i / seg)) for i in range(seg)]


def posicionar(ob, x, y, z, graus_x=0.0, graus_y=0.0):
    """Põe um objeto na posição e giro dados em eixos do Godot (o giro fica no nó)."""
    ob.location = (x, -z, y)
    ob.rotation_mode = 'QUATERNION'
    m = GODOT_PARA_BLENDER @ rot(x=graus_x, y=graus_y) @ GODOT_PARA_BLENDER.inverted()
    ob.rotation_quaternion = m.to_quaternion()
    return ob


def vazio(nome, x, y, z, graus_y=0.0):
    """Marcador sem malha (Node3D no Godot)."""
    ob = bpy.data.objects.new(nome, None)
    bpy.context.scene.collection.objects.link(ob)
    return posicionar(ob, x, y, z, graus_y=graus_y)


def colisao(nome, centro, medida):
    p = Peca(nome + '-convcolonly')
    p.caixa(centro, medida, 'mat_preto')
    ob = p.objeto()
    ob.modifiers.clear()
    ob.data.materials.clear()
    return ob


def exportar(arquivo, pasta=SAIDA_OBJETOS):
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, arquivo)
    bpy.ops.export_scene.gltf(filepath=caminho, export_format='GLB', export_yup=True,
                              export_apply=True, export_animations=False,
                              export_image_format='JPEG', export_image_quality=88,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    tri = 0
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or 'colonly' in ob.name:
            continue
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        me.calc_loop_triangles()
        tri += len(me.loop_triangles)
    print(f'{arquivo}: {tri} triângulos, {len(bpy.data.objects)} objetos')
