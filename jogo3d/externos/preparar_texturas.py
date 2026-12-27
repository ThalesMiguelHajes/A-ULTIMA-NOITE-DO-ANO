# Monta jogo3d/texturas a partir dos mapas 1K do Poly Haven.
# Uso: python -I preparar_texturas.py <pasta_dos_baixados> <jogo3d>/texturas
import sys,os
from PIL import Image,ImageEnhance,ImageOps,ImageStat
B,D=sys.argv[1],sys.argv[2]
def mul(im,c): return Image.merge('RGB',[ch.point(lambda v,k=k:min(255,int(v*k+.5))) for ch,k in zip(im.split(),c)])
def tint(im,dark,light): return ImageOps.colorize(ImageOps.autocontrast(im.convert('L'),cutoff=1),dark,light)
def rot(im): return im.transpose(Image.ROTATE_90)
T={ # material: (id, funcao de cor)
 'mat_madeira_escura':('dark_wood',lambda i:mul(ImageEnhance.Color(i).enhance(.75),(.92,.98,.92))),
 'mat_madeira_clara':('plywood',lambda i:mul(i,(1.18,1.10,1.0))),
 'mat_piso':('wood_floor_worn',lambda i:mul(ImageEnhance.Color(i).enhance(.85),(.80,.78,.78))),
 'mat_parede':('plastered_wall',lambda i:mul(i,(1.16,1.10,.98))),
 'mat_teto':('hinoki_planks',lambda i:mul(i,(.88,.80,.70))),
 'mat_tecido':('poly_wool_herringbone',lambda i:tint(i,(62,18,20),(138,52,46))),
}
for m,(i,f) in T.items():
    d=f'{D}/{m}';os.makedirs(d,exist_ok=True)
    ab=lambda n,k:(lambda x:x if x.size==(1024,1024) else x.resize((1024,1024),Image.LANCZOS))(Image.open(f'{B}/ph_{i}/{n}.jpg').convert(k))
    c=f(ab('diffuse','RGB'))
    c.save(d+'/cor.jpg',quality=85)
    ab('nor_gl','RGB').save(d+'/normal.jpg',quality=88,subsampling=0)
    ab('rough','L').save(d+'/rugosidade.jpg',quality=85)
    print(m,i,c.size,[int(x) for x in ImageStat.Stat(c).mean],'rug',[round(x/255,2) for x in ImageStat.Stat(Image.open(d+'/rugosidade.jpg')).mean],sum(os.path.getsize(d+'/'+x) for x in os.listdir(d))//1024,'KB')
