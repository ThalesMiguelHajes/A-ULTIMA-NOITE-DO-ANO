"""Separa a máquina fotográfica do corpo da Helena: ela vira a terceira superfície da malha.
O jogo esconde essa superfície e põe uma cópia nas mãos dela na hora da foto (scripts/pessoa.gd).
Rodar depois de preparar_personagens.py: python -I ferramentas/separar_maquina.py modelos/personagens/helena.glb"""
import json, struct, sys
import numpy as np

arq = sys.argv[1]
b = open(arq, 'rb').read()
n = struct.unpack('<I', b[12:16])[0]
j = json.loads(b[20:20 + n])
bin_ = bytearray(b[28 + n:])
tipos = {5123: 'u2', 5125: 'u4', 5126: 'f4'}


def ler(i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    k = {'SCALAR': 1, 'VEC3': 3}[a['type']]
    return np.frombuffer(bytes(bin_), tipos[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)


prims = j['meshes'][0]['primitives']
assert len(prims) == 2, 'já separada'
p = prims[0]
P = ler(p['attributes']['POSITION'])
T = ler(p['indices']).reshape(-1, 3)
_, solda = np.unique(np.round(P, 5), axis=0, return_inverse=True)
solda = solda.ravel()
pai = list(range(solda.max() + 1))


def raiz(x):
    while pai[x] != x:
        pai[x] = pai[pai[x]]
        x = pai[x]
    return x


for t in T:
    a = raiz(solda[t[0]])
    pai[raiz(solda[t[1]])] = a
    pai[raiz(solda[t[2]])] = raiz(a)
peca = np.array([raiz(solda[t[0]]) for t in T])
da_maquina = np.zeros(len(T), bool)
for c in np.unique(peca):
    q = P[np.unique(T[peca == c])]
    if (peca == c).sum() < 200 and q[:, 1].max() < 1.2 and q[:, 2].min() > 0.05:      # peças soltas no peito
        da_maquina |= peca == c
print('triângulos da máquina:', da_maquina.sum())


def indices(t):
    while len(bin_) % 4:
        bin_.append(0)
    d = t.astype('<u2').tobytes()
    j['bufferViews'].append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(d), 'target': 34963})
    bin_.extend(d)
    j['accessors'].append({'bufferView': len(j['bufferViews']) - 1, 'componentType': 5123, 'count': t.size, 'type': 'SCALAR'})
    return len(j['accessors']) - 1


p['indices'] = indices(T[~da_maquina])
prims.append({**p, 'indices': indices(T[da_maquina])})
while len(bin_) % 4:
    bin_.append(0)
j['buffers'][0]['byteLength'] = len(bin_)
js = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
with open(arq, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(bin_)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(bin_), b'BIN\0') + bin_)
