"""Prepara os modelos externos (CC0) para o jogo: limpa, reduz, troca texturas, poe escala e origem.

Uso: python -I preparar_externos.py <pasta_dos_baixados> <jogo3d> [nome ...]
<pasta_dos_baixados> guarda cada pacote em ph_<id>/ (Poly Haven, glTF 1K) ou oga_<pagina>/x/ (OpenGameArt).
A lista de paginas esta em ORIGEM.md. Coordenadas aqui sao do Blender (Z para cima, frente em -Y).
"""
import bpy, bmesh, sys, os, math, random, shutil, tempfile
from mathutils import Vector, Matrix
from PIL import Image, ImageFilter

B, JOGO, SO = sys.argv[1], sys.argv[2], sys.argv[3:]
OUT = JOGO + '/externos'
TMP = tempfile.mkdtemp(prefix='externos_')
C = bpy.context


# ---------- ajudantes ----------
def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def malhas():
    return [o for o in C.scene.objects if o.type == 'MESH']

def so(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); C.view_layer.objects.active = o

def aplicar(o):
    so(o)
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    if o.data.users > 1: o.data = o.data.copy()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)

def ph(i, filtro=None):
    """importa um glTF do Poly Haven e devolve as malhas (com vertices repetidos ja unidos)"""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{B}/ph_{i}/{i}.gltf', merge_vertices=True)
    novos = [o for o in bpy.data.objects if o not in antes]
    r = []
    for o in [o for o in novos if o.type == 'MESH']:
        if filtro and not filtro(o.name): bpy.data.objects.remove(o); continue
        aplicar(o); r.append(o)
    for o in [o for o in bpy.data.objects if o.type != 'MESH']: bpy.data.objects.remove(o)
    return r

def juntar(objs, nome):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    C.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = C.view_layer.objects.active; o.name = nome; o.data.name = nome
    return o

def mod(o, tipo, **k):
    so(o); m = o.modifiers.new('m', tipo)
    for a, v in k.items(): setattr(m, a, v)
    bpy.ops.object.modifier_apply(modifier=m.name)

def alisar(o, graus=40):
    so(o)
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(graus))

def reduzir(o, alvo, graus=40):
    n = tris(o)
    if o.data.has_custom_normals: so(o); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if n > alvo: mod(o, 'DECIMATE', ratio=alvo / n, use_collapse_triangulate=True)
    alisar(o, graus); return o

def caixa(o):
    v = [o.matrix_world @ x.co for x in o.data.vertices]
    return Vector(map(min, zip(*v))), Vector(map(max, zip(*v)))

def assentar(o, modo='chao'):
    """origem: 'chao' = centro da base; 'parede' = centro da face de tras; 'como_esta' = nao mexe"""
    lo, hi = caixa(o)
    if modo == 'chao': d = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    elif modo == 'parede': d = Vector(((lo.x + hi.x) / 2, hi.y, (lo.z + hi.z) / 2))
    else: return o
    o.data.transform(Matrix.Translation(-d)); return o

def escalar(o, x, y=None, z=None):
    o.data.transform(Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1)))

def eixo_por_peca(o):
    """para cada face, o eixo mais comprido da peca solta a que ela pertence (sentido do veio da madeira)"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bm.verts.ensure_lookup_table()
    arvore = {}; visto = set()
    for v in bm.verts:
        if v in visto: continue
        pilha, ilha = [v], []
        while pilha:
            q = pilha.pop()
            if q in visto: continue
            visto.add(q); ilha.append(q.co.copy()); pilha += [e.other_vert(q) for e in q.link_edges]
        d = [max(c[k] for c in ilha) - min(c[k] for c in ilha) for k in range(3)]
        for c in ilha: arvore[tuple(round(x, 3) for x in c)] = d.index(max(d))
    bm.free()
    return lambda p: arvore.get(tuple(round(x, 3) for x in o.data.vertices[p.vertices[0]].co), 0)

def uv_metros(o, veio=None):
    """UV em caixa, 1 UV = 1 m. veio(face) -> eixo (0, 1, 2) que o U acompanha"""
    me = o.data; uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n = [abs(x) for x in p.normal]; e = n.index(max(n))
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co
            a = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][e]
            if veio:
                g = veio(p); outros = [k for k in range(3) if k != e]
                if g in outros: a = (c[g], c[[k for k in outros if k != g][0]])
            uv.data[l].uv = a

# ---------- materiais ----------
def mat(nome, cor, rug=.6, metal=0, emi=None, alfa=1, dupla=False):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug
    b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alfa
    if emi: b.inputs['Emission Color'].default_value = (*emi, 1); b.inputs['Emission Strength'].default_value = 1
    m.use_backface_culling = not dupla
    return m

MADEIRA = lambda: mat('mat_madeira_escura', (.075, .026, .012), .6)
FERRO = lambda: mat('mat_metal_escuro', (.03, .03, .033), .5, .8)

def salvar(im, nome, lado, q=82):
    im = im if max(im.size) <= lado else im.resize((round(im.size[0] * lado / max(im.size)), round(im.size[1] * lado / max(im.size))), Image.LANCZOS)
    p = f'{TMP}/{nome}'; im.save(p, quality=q) if p.endswith('.jpg') else im.save(p, optimize=True)
    return p

def mat_foto(nome, cor, normal=None, arm=None, rug=.8, lado=512, recorte=False, dupla=False, filtro=None):
    """material com texturas proprias (nao e trocado pelo jogo): mat_ext_<nome>. arm = oclusao/rugosidade/metal"""
    m = bpy.data.materials.new('mat_ext_' + nome); m.use_nodes = True
    t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rug
    m.use_backface_culling = not (dupla or recorte)
    def no(p, espaco):
        n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p); n.image.colorspace_settings.name = espaco; return n
    im = cor if isinstance(cor, Image.Image) else Image.open(cor)
    if filtro: im = filtro(im.convert('RGB'))
    n = no(salvar(im.convert('RGBA' if recorte else 'RGB'), nome + ('_cor.png' if recorte else '_cor.jpg'), lado), 'sRGB')
    t.links.new(n.outputs[0], b.inputs['Base Color'])
    if recorte:
        r = t.nodes.new('ShaderNodeMath'); r.operation = 'ROUND'
        t.links.new(n.outputs[1], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Alpha'])
    if normal:
        n = no(salvar(Image.open(normal).convert('RGB'), nome + '_normal.jpg', lado, 86), 'Non-Color')
        q = t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs[0], q.inputs['Color']); t.links.new(q.outputs[0], b.inputs['Normal'])
    if arm:
        n = no(salvar(Image.open(arm).convert('RGB'), nome + '_arm.jpg', max(256, lado // 2), 80), 'Non-Color')
        q = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(n.outputs[0], q.inputs[0])
        t.links.new(q.outputs['Green'], b.inputs['Roughness']); t.links.new(q.outputs['Blue'], b.inputs['Metallic'])
    return m

def tex(i, parte, qual):
    p = f'{B}/ph_{i}/textures/{parte}_{qual}_1k'
    return next((p + e for e in ('.jpg', '.png') if os.path.exists(p + e)), None)

def mat_ph(i, parte=None, nome=None, **k):
    parte = parte or i
    return mat_foto(nome or parte.lower(), tex(i, parte, 'diff'), tex(i, parte, 'nor_gl'), tex(i, parte, 'arm'), **k)

def trocar(o, regra):
    """regra: {trecho_do_nome_original: material}; o trecho mais especifico vem primeiro"""
    for s in o.material_slots:
        s.material = next((m for k, m in regra.items() if k in s.material.name), s.material)

def por_face(o, f):
    """f(poligono) -> material"""
    ms = []
    for p in o.data.polygons:
        m = f(p)
        if m not in ms: ms.append(m)
        p.material_index = ms.index(m)
    ind = [p.material_index for p in o.data.polygons]
    o.data.materials.clear()
    for m in ms: o.data.materials.append(m)
    for p, k in zip(o.data.polygons, ind): p.material_index = k

# ---------- saida ----------
def colisao(o, folga=1.0, cx=None):
    lo, hi = cx or caixa(o)
    c = (lo + hi) / 2; d = (hi - lo) / 2
    v = [(c.x + sx * d.x * folga, c.y + sy * d.y * folga, c.z + sz * d.z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(o.name + '-convcolonly'); me.from_pydata(v, [], f)
    k = bpy.data.objects.new(me.name, me); C.scene.collection.objects.link(k); return k

def exportar(nome):
    os.makedirs(f'{OUT}/{nome}', exist_ok=True)
    for o in malhas():
        o.data.validate()
        for i in reversed(range(len(o.data.uv_layers))):
            if i > 0: o.data.uv_layers.remove(o.data.uv_layers[i])
    for o in malhas():
        if o.data.materials:
            nomes = [s.material.name for s in o.material_slots]  # vagas repetidas do mesmo material viram uma so
            for p in o.data.polygons: p.material_index = nomes.index(nomes[p.material_index])
            so(o); bpy.ops.object.material_slot_remove_unused()
    p = f'{OUT}/{nome}/{nome}.glb'
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_yup=True, export_apply=True, export_animations=False,
                              export_skins=False, export_morph=False, export_vertex_color='NONE', export_extras=False, export_image_format='AUTO')
    n = sum(tris(o) for o in malhas() if not o.name.endswith('convcolonly'))
    print(f'@@ {nome} {n} tri {os.path.getsize(p) // 1024} KB', flush=True)

def simples(nome, i, alvo, mats, modo='chao', col=True, graus=40, filtro=None, antes=None):
    o = juntar(ph(i, filtro), nome); trocar(o, mats())
    if antes: antes(o)
    reduzir(o, alvo, graus); assentar(o, modo)
    if col: colisao(o)


# ---------- recepcao ----------
def poltrona():
    simples('poltrona', 'modern_arm_chair_01', 4900, lambda: {'legs': mat_ph('modern_arm_chair_01', 'modern_arm_chair_01_legs', 'poltrona_madeira'),
            'pillow': mat_ph('modern_arm_chair_01', 'modern_arm_chair_01_pillow', 'poltrona_couro', filtro=couro)})

def couro(im):  # o original e preto; aqui vira couro marrom gasto
    g = im.convert('L')
    return Image.merge('RGB', [g.point(lambda v, a=a, b=b: min(255, int(a + v * b))) for a, b in ((34, 1.55), (15, 1.0), (7, .7))])

def cadeira_balanco():
    simples('cadeira_balanco', 'Rockingchair_01', 4900, lambda: {'': mat_ph('Rockingchair_01', nome='cadeira_balanco')})

def mala():
    simples('mala', 'vintage_suitcase', 2600, lambda: {'': mat_ph('vintage_suitcase', 'vintage_suitcase_01', 'mala')}, filtro=lambda n: '_01_' in n)

def caixa_papelao():
    simples('caixa_papelao', 'cardboard_box_01', 900, lambda: {'': mat_ph('cardboard_box_01', nome='caixa_papelao')})

def bau():
    simples('bau', 'wooden_crate_01', 3000, lambda: {'': mat_ph('wooden_crate_01', nome='bau')})

def mesa_canto():
    simples('mesa_canto', 'side_table_01', 1400, lambda: {'': MADEIRA()}, antes=lambda o: uv_metros(o, eixo_por_peca(o)))

def cesto_vime():
    simples('cesto_vime', 'wicker_basket_01', 3000, lambda: {'': mat_ph('wicker_basket_01', nome='cesto_vime')})

def galochas():
    def sem_marca(im):  # apaga a etiqueta "MICKY" copiando o verde vizinho
        w = im.size[0] / 800
        for x, y in ((345, 36), (502, 309)):
            a = [round(v * w) for v in (x, y, x + 52, y + 24)]
            im.paste(im.crop((a[0], a[1] + round(40 * w), a[2], a[3] + round(40 * w))), a[:2])
        return im
    simples('galochas', 'rubber_boots', 2400, lambda: {'': mat_foto('galochas', tex('rubber_boots', 'rubber_boots', 'diff'), rug=.3, filtro=sem_marca, dupla=True)},
            filtro=lambda n: n in ('rubber_boots_l', 'rubber_boots_r'), col=False)

def livros():
    todos = sorted(ph('book_encyclopedia_set_01'), key=lambda o: caixa(o)[0].x); objs = todos[:9]
    for o in todos[9:]: bpy.data.objects.remove(o)
    for o in objs: reduzir(o, 330, 35)
    o = juntar(objs, 'livros')
    trocar(o, {'paper': mat('mat_papel', (.55, .47, .34), .9), '': mat_ph('book_encyclopedia_set_01', 'book_encyclopedia_set_01_cover', 'livros', lado=1024)})
    alisar(o, 35); assentar(o)

def quadro_paisagem():
    simples('quadro_paisagem', 'fancy_picture_frame_01', 940, lambda: {'canvas': mat_foto('quadro_tela', tex('fancy_picture_frame_01', 'fancy_picture_frame_01_canvas', 'diff'), rug=.6),
            '': mat_ph('fancy_picture_frame_01', nome='quadro_moldura')}, 'parede', col=False)

def moldura():
    def antes(o):
        bm = bmesh.new(); bm.from_mesh(o.data)  # tira o vidro
        v = [i for i, s in enumerate(o.material_slots) if s.material.name.startswith('VIDRO')]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in v], context='FACES'); bm.to_mesh(o.data); bm.free()
        art = [i for i, s in enumerate(o.material_slots) if s.material.name == 'mat_papel']
        me = o.data; uv = me.uv_layers[0]; fs = [p for p in me.polygons if p.material_index in art]
        ps = [me.vertices[i].co for p in fs for i in p.vertices]; x0, x1 = min(p.x for p in ps), max(p.x for p in ps); z0, z1 = min(p.z for p in ps), max(p.z for p in ps)
        guard = {l: ((me.vertices[me.loops[l].vertex_index].co.x - x0) / (x1 - x0), (me.vertices[me.loops[l].vertex_index].co.z - z0) / (z1 - z0)) for p in fs for l in p.loop_indices}
        lo, hi = caixa(o); mx, mz = (lo.x + hi.x) / 2, (lo.z + hi.z) / 2
        uv_metros(o, lambda p: 2 if (hi.x - lo.x) / 2 - abs(p.center.x - mx) < (hi.z - lo.z) / 2 - abs(p.center.z - mz) else 0)
        for l, c in guard.items(): uv.data[l].uv = c  # a imagem ocupa a UV inteira (0 a 1)
    simples('moldura', 'hanging_picture_frame_02', 700, lambda: {'glass': mat('VIDRO', (1, 1, 1)), 'artwork': mat('mat_papel', (.62, .54, .40), .9), '': MADEIRA()}, 'parede', col=False, antes=antes)

def vaso_samambaia():
    v = juntar(ph('planter_pot_clay'), 'vaso'); trocar(v, {'': mat_ph('planter_pot_clay', nome='vaso_barro')}); reduzir(v, 600); assentar(v); escalar(v, 1.25); terra(v)
    f = [juntar(ph('fern_02', lambda n, k=k: n == k), k) for k in ('fern_02_b', 'fern_02_a')]
    m = mat_foto('samambaia', tex_alfa('fern_02'), tex('fern_02', 'fern_02', 'nor_gl'), rug=.7, recorte=True)
    for k, o in enumerate(f):
        trocar(o, {'': m}); assentar(o); escalar(o, .85); o.data.transform(Matrix.Translation((0, 0, .19 + .03 * k)) @ Matrix.Rotation(k * 1.3, 4, 'Z'))
    o = juntar([v] + f, 'vaso_samambaia'); colisao(o, 1, (Vector((-.17, -.17, 0)), Vector((.17, .17, .3))))

def terra(v):
    """tampa de terra a 80% da altura do vaso"""
    lo, hi = caixa(v); z = hi.z * .8; bm = bmesh.new(); bm.from_mesh(v.data); v.data.materials.append(mat('mat_cor_terra', (.035, .022, .014), 1))
    c = [bm.verts.new((math.cos(t * math.pi / 6) * hi.x * .82, math.sin(t * math.pi / 6) * hi.y * .82, z)) for t in range(12)]
    f = bm.faces.new(c); f.material_index = len(v.data.materials) - 1; bm.to_mesh(v.data); bm.free()

def tex_alfa(i):
    """junta cor e recorte num RGBA, com verde medio por baixo do transparente para nao dar halo"""
    im = Image.open(tex(i, i, 'diff'))
    if im.mode != 'RGBA':
        a = tex(i, i, 'alpha') or tex(i, i, 'opacity'); im = im.convert('RGB'); im.putalpha(Image.open(a).convert('L').resize(im.size))
    return sangrar(im)

def sangrar(im):
    im = im.convert('RGBA'); a = im.getchannel('A'); fundo = im.convert('RGB'); m = a.point(lambda v: 255 * (v > 100))
    peq = [x.resize((1, 1), Image.BOX).getpixel((0, 0)) for x in (Image.composite(fundo, Image.new('RGB', im.size), m), m)]
    med = tuple(min(255, int(c * 255 / max(1, peq[1]))) for c in peq[0])
    r = Image.composite(fundo, Image.new('RGB', im.size, med), m); r.putalpha(a); return r

def anturio():
    v = juntar(ph('planter_pot_clay'), 'vaso'); trocar(v, {'': mat_ph('planter_pot_clay', nome='vaso_barro')}); reduzir(v, 600); assentar(v); escalar(v, 1.45); terra(v)
    p = juntar(ph('anthurium_botany_01', lambda n: n.endswith('_01_a')), 'p'); trocar(p, {'': mat_ph('anthurium_botany_01', nome='anturio', dupla=True)})
    reduzir(p, 4300, 80); assentar(p); escalar(p, 1.05); p.data.transform(Matrix.Translation((0, 0, .24)))
    o = juntar([v, p], 'vaso_folhagem'); colisao(o, 1, (Vector((-.2, -.2, 0)), Vector((.2, .2, .34))))

def cabideiro():
    bpy.ops.wm.obj_import(filepath=f'{B}/oga_furniture-kit/x/Models/coatRackStanding.obj'); o = juntar(malhas(), 'cabideiro'); aplicar(o); assentar(o)
    escalar(o, .2, .2, 1.78 / 7.70)
    mod(o, 'WELD', merge_threshold=.0005); mod(o, 'BEVEL', width=.006, segments=2, limit_method='ANGLE', angle_limit=math.radians(35))
    por_face(o, lambda p: MADEIRA()); uv_metros(o, eixo_por_peca(o)); alisar(o, 35); colisao(o, .45)

def guarda_chuva(nome, fechado):
    arq = f'{B}/oga_umbrella-1/x/UmbrellasExport_001.blend'
    with bpy.data.libraries.load(arq) as (a, b): b.objects = ['Umbrella_Big']
    o = b.objects[0]; C.scene.collection.objects.link(o); o.name = nome; so(o)
    ks = o.data.shape_keys.key_blocks
    if fechado:
        co = [k.co.copy() for k in ks['Close'].data]
        o.shape_key_clear()
        for v, c in zip(o.data.vertices, co): v.co = c
    else: o.shape_key_clear()
    aplicar(o)
    pano = mat('mat_cor_guarda_chuva', (.02, .045, .035), .75, dupla=True); cabo = mat('mat_cor_cabo', (.09, .035, .015), .45)
    ferro = mat('mat_metal_escuro', (.03, .03, .033), .5, .8)
    lo, hi = caixa(o); panos = [i for i, s in enumerate(o.material_slots) if 'Cloth' in s.material.name]
    por_face(o, lambda p: pano if p.material_index in panos else cabo if p.center.z < lo.z + .17 else ferro)
    alisar(o, 50)
    if fechado: assentar(o)
    else:  # aberto e pousado no chao, tombado sobre a borda
        o.data.transform(Matrix.Rotation(math.radians(43), 4, 'X')); assentar(o)

def tapete():
    bpy.ops.wm.obj_import(filepath=f'{B}/oga_furniture-kit/x/Models/rugRectangle.obj'); o = juntar(malhas(), 'tapete'); aplicar(o); assentar(o)
    escalar(o, 2.2 / 15.7, 1.4 / 9.2, .11)
    a, b = mat('mat_tecido', (.12, .016, .014), .9), mat('mat_cor_tapete', (.28, .19, .10), .95)
    dentro = lambda p: .74 < max(abs(p.center.x) / 1.1, abs(p.center.y) / .7) < .93 and p.normal.z > .5
    nomes = sorted({s.material.name for s in o.material_slots}); print('  tapete', nomes)
    idx = {i: s.material.name for i, s in enumerate(o.material_slots)}
    por_face(o, lambda p: b if 'dark' in idx[p.material_index].lower() else a)
    uv_metros(o); alisar(o, 30)


# ---------- parte 2: varanda e estacionamento ----------
def lampada_mats(i, nome):
    return lambda: {'glass': mat('mat_vidro', (.75, .72, .62), .15, alfa=.35, dupla=True), 'bulb': mat('mat_lampada', (1, .78, .45), .5, emi=(1, .72, .38)), '': mat_ph(i, nome=nome)}

def poste_ferro():
    simples('poste_ferro', 'street_lamp_01', 4900, lampada_mats('street_lamp_01', 'poste_ferro'), col=False)
    colisao(malhas()[0], 1, (Vector((-.12, -.12, 0)), Vector((.12, .12, 3.8))))

def arandela_ferro():
    simples('arandela_ferro', 'street_lamp_02', 4000, lampada_mats('street_lamp_02', 'arandela_ferro'), 'parede', col=False)
    escalar(malhas()[0], .6)

def luminaria_tartaruga():
    simples('luminaria_tartaruga', 'industrial_wall_lamp', 2600, lambda: {'glass': mat('mat_lampada', (1, .78, .45), .5, emi=(1, .72, .38)), '': mat_ph('industrial_wall_lamp', nome='tartaruga')}, 'parede', col=False)

def pedras():
    m = mat_ph('rock_moss_set_01', nome='pedras', lado=1024); x = 0
    for k, o in enumerate(sorted(ph('rock_moss_set_01'), key=lambda o: o.name)):
        o.name = o.data.name = 'pedra_' + 'abcdef'[k]; trocar(o, {'': m}); reduzir(o, 700, 60); assentar(o)
        o.data.transform(Matrix.Translation((0, 0, -.06))); lo, hi = caixa(o); w = hi.x - lo.x  # enterra 6 cm
        c = colisao(o, .8); o.location.x = c.location.x = x + w / 2; x += w + .4

def carro_coberto():
    objs = ph('covered_car'); c = [o for o in objs if o.name == 'covered_car']; r = [o for o in objs if o not in c]
    m = mat_ph('covered_car', nome='carro_coberto', lado=1024)
    for o in r: reduzir(o, 300)
    for o in c: reduzir(o, 3600, 60)
    o = juntar(c + r, 'carro_coberto'); trocar(o, {'': m}); assentar(o); colisao(o, .94)

VIDRO_CARRO = lambda: mat('mat_cor_vidro_carro', (.012, .016, .02), .08)
PNEU = lambda: mat('mat_cor_pneu', (.012, .012, .013), .9)
CROMADO = lambda: mat('mat_cor_cromado', (.42, .42, .42), .28, .9)
FAROL = lambda: mat('mat_farol', (.85, .82, .7), .2)
LANTERNA = lambda: mat('mat_lanterna', (.28, .012, .01), .3)
PLASTICO = lambda: mat('mat_cor_plastico_carro', (.02, .02, .022), .7)

def carro():
    bpy.ops.wm.obj_import(filepath=f'{B}/oga_3d-vehicles-pack/x/dist/obj_mtl/car_02.obj'); o = malhas()[0]; aplicar(o); so(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
    tinta = mat('mat_cor_carro', (.10, .13, .15), .32, .25)
    vidro = [(.18, -.2, .83), (.44, -.2, .83), (.54, .22, .84), (.55, -.12, .78), (.54, .55, .84), (.54, .65, .84), (.18, .9, .84), (.18, .99, .75), (.18, .8, .94), (.44, .9, .84), (.43, .79, .94), (.45, .98, .75)]
    farol = [(.49, -1.48, .52)]; lant = [(.5, 1.5, .49)]
    escuro = [(.49, -1.55, .34), (.35, -1.58, .34), (.2, -1.58, .5), (.18, -1.59, .41), (.16, -1.59, .34), (.17, -1.58, .27), (.18, 1.54, .35), (.54, 1.54, .35), (.18, 1.5, .49)]
    def perto(p, l): return any((Vector((abs(p.center.x), p.center.y, p.center.z)) - Vector(q)).length < .016 for q in l)
    for q in malhas():
        lo, hi = caixa(q); n = len(q.data.polygons)
        if n > 500: por_face(q, lambda p: VIDRO_CARRO() if perto(p, vidro) else FAROL() if perto(p, farol) else LANTERNA() if perto(p, lant) else PLASTICO() if perto(p, escuro) else tinta)
        elif n == 116: por_face(q, lambda p: CROMADO())
        elif n == 112: por_face(q, lambda p: PNEU())
        elif n == 34: por_face(q, lambda p: CROMADO())
        else: por_face(q, lambda p: PLASTICO())
    o = juntar(malhas(), 'carro'); escalar(o, 1.22, 1.45, 1.42); alisar(o, 30); assentar(o); colisao(o, .96)

def caminhonete():
    with bpy.data.libraries.load(f'{B}/oga_vehicles-0/x/vehicles.blend') as (a, b): b.objects = ['pickup truck']
    o = b.objects[0]; C.scene.collection.objects.link(o); C.view_layer.update(); o.rotation_euler = (0, 0, 0); o.name = 'caminhonete'; aplicar(o); assentar(o)
    im = next(m.node_tree.nodes[k].image for m in o.data.materials for k in m.node_tree.nodes.keys() if m.node_tree.nodes[k].type == 'TEX_IMAGE') if any(m.node_tree for m in o.data.materials) else [i for i in bpy.data.images if i.size[0]][0]
    px = im.pixels[:]; W, H = im.size; uv = o.data.uv_layers[0].data
    tinta = mat('mat_cor_caminhonete', (.20, .022, .014), .5, .1); faixa = mat('mat_cor_caminhonete_faixa', (.55, .47, .33), .55)
    ref = {(.23, .37, .55): tinta, (.2, .2, .2): None, (.62, .77, .92): VIDRO_CARRO(), (.29, .47, .72): faixa, (1, 1, .78): FAROL(), (.73, .73, .73): CROMADO(), (.53, .19, .19): LANTERNA(), (.42, .42, .42): CROMADO()}
    grade = mat('mat_cor_grade', (.01, .01, .011), .8)
    def f(p):
        if p.normal.y < -.9 and abs(p.center.x) < .4 and .42 < p.center.z < .75 and p.center.y < -1.0 - .45: return grade
        c = [uv[l].uv for l in p.loop_indices]; u, v = sum(x[0] for x in c) / len(c), sum(x[1] for x in c) / len(c)
        i = (int(v * H) % H * W + int(u * W) % W) * 4; k = min(ref, key=lambda r: sum((a - b) ** 2 for a, b in zip(r, px[i:i + 3])))
        return ref[k] or PNEU()
    por_face(o, f); escalar(o, 1.40, 1.55, 1.55)
    mod(o, 'WELD', merge_threshold=.001); mod(o, 'BEVEL', width=.022, segments=2, limit_method='ANGLE', angle_limit=math.radians(32), use_clamp_overlap=True)
    ms = [m.name for m in o.data.materials]
    def area(nome, lado=0):
        v = [o.data.vertices[i].co for p in o.data.polygons if ms[p.material_index] == nome and p.center.y < 0 and (not lado or p.center.x * lado > 0) for i in p.vertices]
        return Vector(map(min, zip(*v))), Vector(map(max, zip(*v)))
    extra = []; a, b = area('mat_cor_grade')
    for k in range(6):  # frisos da grade
        bpy.ops.mesh.primitive_cube_add(size=1, location=((a.x + b.x) / 2, a.y - .008, a.z + (b.z - a.z) * (k + .5) / 6), scale=(b.x - a.x, .03, .022)); q = C.object; q.data.materials.append(CROMADO()); aplicar(q); extra.append(q)
    for e in (-1, 1):  # farois redondos com aro
        a, b = area('mat_farol', e); c = (a + b) / 2
        for raio, y, m in ((.128, .0, CROMADO()), (.105, -.022, FAROL())):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=raio, depth=.05, location=(c.x, a.y + y, c.z), rotation=(math.pi / 2, 0, 0)); q = C.object; q.data.materials.append(m); aplicar(q); extra.append(q)
    for q in o.material_slots:
        if q.material.name == 'mat_farol': q.material = tinta  # o farol original era um hexagono
    o = juntar([o] + extra, 'caminhonete'); alisar(o, 35); assentar(o); colisao(o, .96)

def cerca():
    with bpy.data.libraries.load(f'{B}/oga_basic-wooden-fence/x/picketfence_0.blend') as (a, b): b.objects = a.objects
    for q in b.objects:
        if q.type == 'MESH': C.scene.collection.objects.link(q)
    C.view_layer.update()
    for q in malhas(): aplicar(q)
    o = juntar(malhas(), 'cerca'); lo, hi = caixa(o)
    escalar(o, 1, 1, .62); assentar(o); escalar(o, 4 / (hi.x - lo.x), .55, 1)
    p = f'{B}/ph_weathered_planks'
    por_face(o, lambda q, m=mat_foto('cerca', p + '/diffuse.jpg', p + '/nor_gl.jpg', rug=.9): m)
    uv_metros(o)
    me = o.data
    for q in me.polygons:  # o veio desta textura corre em V: nas travessas gira 90 graus
        if abs(q.normal.x) < .5 and max(me.vertices[i].co.x for i in q.vertices) - min(me.vertices[i].co.x for i in q.vertices) > .8:
            for l in q.loop_indices: u = me.uv_layers[0].data[l].uv; me.uv_layers[0].data[l].uv = (u[1], u[0])
    for l in me.uv_layers[0].data: l.uv *= .5  # a textura cobre 2 m
    mod(o, 'BEVEL', width=.008, segments=1, limit_method='ANGLE', angle_limit=math.radians(50)); alisar(o, 40); colisao(o)

def arbustos():
    x = 0
    for k, n in enumerate(ARB):
        bpy.ops.wm.obj_import(filepath=f'{B}/oga_bushes/x/{n}/bush_{n}.obj'); o = C.selected_objects[0]; aplicar(o); o.name = o.data.name = 'arbusto_' + 'abc'[k]
        im = Image.open(f'{B}/oga_bushes/x/{n}/diffuse.tga').convert('RGBA'); ca = im.split(); k15 = 1.5 if n == '01' else 1  # o primeiro e escuro demais
        im = sangrar(Image.merge('RGBA', [c.point(lambda v: min(255, int(v * k15))) for c in ca[:3]] + [ca[3]])); por_face(o, lambda p, m=mat_foto(o.name, im, rug=.75, recorte=True): m)
        escalar(o, .01); normais_copa(o, Vector((0, 0, .1))); o.location.x = x; x += 1.8
ARB = ('01', '05')

def samambaias_chao():
    m = mat_foto('samambaia', tex_alfa('fern_02'), tex('fern_02', 'fern_02', 'nor_gl'), rug=.7, recorte=True)
    for k, o in enumerate(sorted(ph('fern_02'), key=lambda o: o.name)):
        o.name = o.data.name = 'samambaia_' + 'abcd'[k]; trocar(o, {'': m}); assentar(o); o.location.x = k * 1.1

def normais_copa(o, centro):
    """normais apontando para fora da copa: a folhagem em placas recebe luz como volume"""
    me = o.data; virar(me, centro)
    me.normals_split_custom_set([((me.vertices[l.vertex_index].co - centro).normalized() + Vector((0, 0, .35))).normalized() for l in me.loops])

def virar(me, centro, quais=lambda p: True):
    """deixa a frente de cada placa para fora/cima da copa; senao metade das folhas fica preta"""
    for p in me.polygons:
        if quais(p) and p.normal.dot((p.center - centro).normalized() + Vector((0, 0, .3))) < 0: p.flip()
    me.update()

def folhagem_abeto():
    """dois galhos recortados da textura do abeto do Poly Haven, lado a lado (U 0-0,5 e 0,5-1)"""
    d = f'{B}/ph_fir_tree_01'; c = Image.open(d + '/twig_diff.jpg').convert('RGB'); a = Image.open(d + '/twig_alpha.png').convert('L').resize(c.size)
    c.putalpha(a); s = c.size[0] / 800; at = Image.new('RGBA', (1024, 512))
    for k, q in enumerate(((246, 318, 516, 624), (504, 358, 766, 668))): at.paste(c.crop([round(v * s) for v in q]).resize((512, 512), Image.LANCZOS), (512 * k, 0))
    return mat_foto('galho_abeto', sangrar(at), rug=.8, lado=1024, recorte=True)

def casca():
    d = f'{B}/ph_pine_tree_01'; return mat_foto('casca_pinheiro', d + '/bark_diff.jpg', d + '/bark_nor_gl.jpg', rug=.95)

class Arvore:
    """monta tronco, galhos e placas de folhagem"""
    def __init__(s): s.v, s.f, s.uv, s.m = [], [], [], []
    def tubo(s, pts, raios, lados):
        base = len(s.v); comp = 0
        for k, (p, r) in enumerate(zip(pts, raios)):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized(); a = d.orthogonal().normalized() if abs(d.z) < .9 else Vector((1, 0, 0)); a = (a - d * a.dot(d)).normalized(); b = d.cross(a)
            for j in range(lados + 1):
                t = 2 * math.pi * j / lados; s.v.append(p + (a * math.cos(t) + b * math.sin(t)) * r)
        for k in range(len(pts) - 1):
            n = comp + (pts[k + 1] - pts[k]).length; rep = max(1, round(raios[0] * 2 * math.pi))
            for j in range(lados):
                q = base + k * (lados + 1) + j; s.f.append((q, q + 1, q + lados + 2, q + lados + 1)); s.m.append(0)
                s.uv.append([(j / lados * rep, comp), ((j + 1) / lados * rep, comp), ((j + 1) / lados * rep, n), (j / lados * rep, n)])
            comp = n
    def placa(s, p, d, lado, comp, larg, qual, curva=0):
        """galho: sai de p na direcao d; dobrado no meio (4 triangulos)"""
        d = d.normalized(); lado = (lado - d * lado.dot(d)).normalized(); n = lado.cross(d); b = len(s.v); u = .5 * qual
        for t in (0, .5, 1):
            c = p + d * comp * t + n * curva * comp * (t * t)
            s.v += [c - lado * larg / 2, c + lado * larg / 2]
        for k in (0, 1): s.f.append((b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2)); s.m.append(1); s.uv.append([(u + .01, k / 2), (u + .49, k / 2), (u + .49, k / 2 + .5), (u + .01, k / 2 + .5)])
    def fim(s, nome, centro):
        me = bpy.data.meshes.new(nome); me.from_pydata(s.v, [], s.f); uv = me.uv_layers.new(name='UVMap')
        for p, c, m in zip(me.polygons, s.uv, s.m):
            p.material_index = m; p.use_smooth = True
            for l, x in zip(p.loop_indices, c): uv.data[l].uv = x
        o = bpy.data.objects.new(nome, me); C.scene.collection.objects.link(o); me.materials.append(casca()); me.materials.append(folhagem_abeto())
        virar(me, centro, lambda p: p.material_index == 1)
        folha = {l for p in me.polygons if p.material_index for l in p.loop_indices}; base = [tuple(c.vector) for c in me.corner_normals]
        me.normals_split_custom_set([((me.vertices[l.vertex_index].co - centro).normalized() + Vector((0, 0, .3))).normalized() if l.index in folha else base[l.index] for l in me.loops])
        colisao(o, 1, (Vector((-.35, -.35, 0)), Vector((.35, .35, 3)))); return o

def araucaria():
    random.seed(7); r = random.uniform; a = Arvore(); H = 15
    a.tubo([Vector((r(-.06, .06) if z else 0, r(-.06, .06) if z else 0, z)) for z in (0, .6, 3, 6, 9, 12, H)], (.48, .36, .32, .29, .26, .21, .08), 9)
    for z, n, L, sobe in ((10.6, 7, 3.6, 1.5), (11.7, 8, 4.4, 1.7), (12.8, 8, 4.1, 1.7), (13.8, 7, 3.0, 1.5), (14.7, 5, 1.6, 1.0)):
        f0 = r(0, 6)
        for k in range(n):  # galhos em candelabro: saem na horizontal e viram para cima na ponta
            t = f0 + 2 * math.pi * k / n + r(-.15, .15); d = Vector((math.cos(t), math.sin(t), 0)); l = L * r(.85, 1.1); z0 = z + r(-.2, .2)
            pts = [d * .1 + Vector((0, 0, z0)), d * l * .5 + Vector((0, 0, z0 - .12)), d * l * .85 + Vector((0, 0, z0 + sobe * .3)), d * l + Vector((0, 0, z0 + sobe * .75))]
            a.tubo(pts, (.075, .055, .04, .02), 3)
            for p, q, m in ((pts[3], d * .35 + Vector((0, 0, 1)), 1.0), (pts[2], d * .8 + Vector((0, 0, .8)), .85)):  # tufos
                for j in range(5):
                    s = 2 * math.pi * j / 5 + r(-.3, .3); w = Vector((math.cos(s), math.sin(s), 0)); a.placa(p - q.normalized() * .25, q * .55 + w * .8, w.cross(Vector((0, 0, 1))), 1.25 * m * r(.85, 1.1), 1.15 * m, j % 2, .22)
    a.fim('araucaria', Vector((0, 0, 10.8)))

def pinheiro():
    random.seed(3); r = random.uniform; a = Arvore(); H = 13
    a.tubo([Vector((0, 0, z)) for z in (0, .5, 3, 7, 10, H)], (.36, .26, .22, .15, .09, .02), 8)
    z = 2.0; i = 0
    while z < H - .5:
        L = 3.3 * (1 - (z - 1.2) / (H - .6)) ** .8 + .45; n = 8 if L > 2 else 7 if L > 1.1 else 5
        for k in range(n):
            t = i * .7 + 2 * math.pi * k / n + r(-.2, .2); d = Vector((math.cos(t), math.sin(t), 0)); l = L * r(.85, 1.12)
            a.placa(Vector((0, 0, z + r(-.15, .15))) + d * .05, d + Vector((0, 0, r(-.05, .22))), Vector((0, 0, 1)).cross(d) + Vector((0, 0, r(-.35, .35))), l, l * r(.95, 1.15), (k + i) % 2, -.22)
            if L > .8:
                for e in (-1, 1): a.placa(d * l * .3 + Vector((0, 0, z)), d + Vector((0, 0, 1)).cross(d) * .35 * e + Vector((0, 0, -.2)), Vector((0, 0, 1)).cross(d) + Vector((0, 0, .8 * e)), l * .66, l * .62, k % 2, -.18)
        z += .34 + L * .11; i += 1
    for k in range(4): t = k * math.pi / 2; d = Vector((math.cos(t), math.sin(t), 0)); a.placa(Vector((0, 0, H - .9)), Vector((0, 0, 1)) + d * .12, d, 1.3, .8, k % 2)
    a.fim('pinheiro', Vector((0, 0, 4)))


ITENS = {f.__name__: f for f in (poltrona, cadeira_balanco, mala, caixa_papelao, bau, mesa_canto, cesto_vime, galochas, livros, quadro_paisagem, moldura, vaso_samambaia, cabideiro, tapete,
                                  poste_ferro, arandela_ferro, luminaria_tartaruga, pedras, carro_coberto, carro, caminhonete, cerca, arbustos, samambaias_chao, araucaria, pinheiro)}
ITENS['vaso_folhagem'] = anturio
ITENS['guarda_chuva_fechado'] = lambda: guarda_chuva('guarda_chuva_fechado', True)
ITENS['guarda_chuva_aberto'] = lambda: guarda_chuva('guarda_chuva_aberto', False)

for nome, f in ITENS.items():
    if SO and nome not in SO: continue
    limpar()
    try: f(); exportar(nome)
    except Exception as e:
        import traceback; traceback.print_exc(); print('@@ ERRO', nome, e, flush=True)
shutil.rmtree(TMP)
