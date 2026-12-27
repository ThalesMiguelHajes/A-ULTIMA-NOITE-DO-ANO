#!/usr/bin/env python3
"""Mede todos os sons entregues e, com um segundo argumento, desenha os espectrogramas.

  python conferir.py [espectros.png]

A coluna "celular" é o volume que sobra sem os graves, que um alto-falante pequeno não toca.
"""
import sys

import numpy as np

from comum import SONS, SR, db, filtro, ler, lufs

LACOS = {"chuva_interior", "ambiente_sala", "corrente_zumbido", "telefone_chiado"}


def main():
    arqs = sorted(SONS.glob("*.ogg"))
    ruim = 0
    print(f"{'arquivo':22}{'s':>7} {'canais':8}{'LUFS':>7}{'celular':>9}{'pico':>7}{'início ms':>10}{'emenda':>8}{'kB':>6}")
    for a in arqs:
        x = ler(a)
        laco = a.stem in LACOS
        env = np.abs(x).max(axis=1)
        ini = np.flatnonzero(env > env.max() * 0.01)[0] / SR * 1000
        emenda = ""
        if laco:  # salto na volta comparado com o maior 0,1 % dos saltos normais do próprio som
            d = np.abs(np.diff(x, axis=0)).max(axis=1)
            razao = np.abs(x[0] - x[-1]).max() / np.quantile(d, 0.999)
            emenda = f"{razao:.2f}"
            ruim += razao > 1
        pico = db(env.max())
        ruim += pico > -1 or (not laco and ini > 10)
        print(f"{a.stem:22}{len(x) / SR:7.2f} {'mono' if x.shape[1] == 1 else 'estéreo':8}{lufs(x, laco):7.1f}"
              f"{lufs(filtro(x, 'highpass', 350, 4), laco):9.1f}"
              f"{pico:7.1f}{ini:10.1f}{emenda:>8}{a.stat().st_size / 1000:6.0f}")
    total = sum(a.stat().st_size for a in arqs)
    ruim += total > 4e6
    print(f"{len(arqs)} arquivos, {total / 1e6:.2f} MB, {ruim} problema(s)")

    if len(sys.argv) > 1:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, eixos = plt.subplots(-(-len(arqs) // 4), 4, figsize=(20, 0.9 * len(arqs)), squeeze=False)
        for a, e in zip(arqs, eixos.flat):
            x = ler(a).mean(axis=1)
            e.specgram(x + 1e-9, NFFT=1024, Fs=SR, noverlap=512, vmin=-140, vmax=-45, cmap="magma")
            e.set_yscale("symlog", linthresh=500)
            e.set_ylim(40, 20000)
            e.set_title(a.stem, fontsize=9)
            m = max(1, len(x) // 1500)
            v = np.abs(x[: len(x) // m * m]).reshape(-1, m).max(axis=1)
            o = e.twinx()
            o.plot(np.arange(len(v)) * m / SR, v, "w", lw=0.6)
            o.set_yticks([])
        fig.tight_layout()
        fig.savefig(sys.argv[1], dpi=65)
    return 1 if ruim else 0


if __name__ == "__main__":
    sys.exit(main())
