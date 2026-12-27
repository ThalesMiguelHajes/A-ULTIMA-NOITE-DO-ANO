"""Mede os GLB exportados: triangulos, objetos, materiais, vaos e cotas. Uso: python ext_conferir.py"""
import glob
import json
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_base import MATERIAIS, SAIDA  # noqa: E402

LIMITE = {"terreno": 6000, "casa_fora": 9000, "varanda": 6000, "portao": 3000, "araucaria_1": 1200, "araucaria_2": 1200}
TIPO = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}


def ler(nome):
    d = open(os.path.join(SAIDA, nome + ".glb"), "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    j, b = json.loads(d[20:20 + n]), d[28 + n:]

    def acc(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(b, TIPO[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    r = []
    for no in j["nodes"]:
        if "mesh" not in no:
            r.append((no["name"], no.get("translation", [0, 0, 0]), []))
            continue
        assert "rotation" not in no and "scale" not in no, (nome, no["name"], "transformacao nao aplicada")
        t = np.array(no.get("translation", [0, 0, 0]))
        ps = [(j["materials"][p["material"]]["name"] if "material" in p else "", (acc(p["attributes"]["POSITION"]) + t)[acc(p["indices"]).ravel()].reshape(-1, 3, 3))
              for p in j["meshes"][no["mesh"]]["primitives"]]
        r.append((no["name"], t, ps))
    return r


def invade(tris, lo, hi):
    """triangulos com algum ponto dentro da caixa (amostra densa)"""
    g = [(a / 24, b / 24) for a in range(25) for b in range(25 - a)]
    u = np.array([(1 - a - b, a, b) for a, b in g])
    p = np.einsum("ij,njk->nik", u, tris)
    return int(((p > lo) & (p < hi)).all(-1).any(-1).sum())


tudo = {os.path.basename(f)[:-4]: ler(os.path.basename(f)[:-4]) for f in sorted(glob.glob(os.path.join(SAIDA, "*.glb")))}
for nome, objs in tudo.items():
    tot, mats, vis, cols = 0, set(), [], 0
    for o, t, ps in objs:
        k = sum(len(x) for _, x in ps)
        if "colonly" in o:
            cols += 1
            continue
        tot += k
        mats |= {m for m, _ in ps}
        vis.append(f"{o}({k})" if ps else f"{o}[guia]")
    pts = np.concatenate([x.reshape(-1, 3) for o, _, ps in objs for _, x in ps if "colonly" not in o])
    print(f"\n{nome}: {tot} tri{'  ACIMA DO LIMITE' if tot > LIMITE.get(nome, 1e9) else ''} | {cols} colisoes | X {pts[:, 0].min():.2f}..{pts[:, 0].max():.2f}"
          f"  Y {pts[:, 1].min():.2f}..{pts[:, 1].max():.2f}  Z {pts[:, 2].min():.2f}..{pts[:, 2].max():.2f}\n  {', '.join(vis)}\n  {', '.join(sorted(mats))}")
    assert mats <= set(MATERIAIS), mats - set(MATERIAIS)

fora = np.concatenate([x for n in ("casa_fora", "varanda", "terreno") for o, _, ps in tudo[n] for _, x in ps if "capacho" not in o])
print("\nvao da porta (1,0 x 2,15) invadido por", invade(fora, (-2.6985, 0.03, 2.9), (-1.7015, 2.1485, 3.6)), "triangulos")
print("vao da janela (2,2 x 1,2) invadido por", invade(fora, (0.3015, 0.9015, 2.9), (2.4985, 2.0985, 3.6)), "triangulos")
casa = np.concatenate([x for o, _, ps in tudo["casa_fora"] for _, x in ps])
print("casa por dentro da parede da recepcao:", invade(casa, (-4.14, 0, -3.1), (4.14, 2.99, 3.1499)), "triangulos")
print("portao: vao livre", invade(np.concatenate([x for o, _, ps in tudo["portao"] for _, x in ps]), (-1.995, 0, 31.5), (1.995, 2.5, 34.6)), "triangulos entre X -2 e 2, ate Y 2,5 (a placa comeca em 2,57)")
