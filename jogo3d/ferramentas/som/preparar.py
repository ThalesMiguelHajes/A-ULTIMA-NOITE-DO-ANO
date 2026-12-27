#!/usr/bin/env python3
"""Prepara uma gravação (MP3, WAV, OGG ou FLAC) para o jogo.

  python preparar.py chuva.mp3 ../../sons/chuva_interior.ogg --inicio 5 --fim 32 --laco --lufs -28 --abafar 1800
  python preparar.py toque.mp3 ../../sons/telefone_toque.ogg --mono --lufs -16

Faz, nesta ordem: corte, mono, abafamento, silêncio das pontas, emenda do laço, volume, OGG 44,1 kHz.
Sem --laco, tira o silêncio inicial (sobram 2 ms) e suaviza o fim.
Com --laco, funde o fim no começo; o arquivo sai mais curto que o trecho escolhido.
"""
import argparse

import numpy as np

from comum import SR, ajustar_volume, aparar, bordas, db, emendar, filtro, gravar, ler, lufs


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("entrada")
    p.add_argument("saida")
    p.add_argument("--inicio", type=float, default=0.0, help="segundo onde começa o trecho")
    p.add_argument("--fim", type=float, help="segundo onde termina o trecho")
    p.add_argument("--mono", action="store_true", help="para sons que saem de um ponto da sala")
    p.add_argument("--laco", action="store_true", help="repete sem emenda")
    p.add_argument("--lufs", type=float, default=-23.0,
                   help="volume: integrado nos laços, 400 ms mais fortes nos efeitos (padrão -23)")
    p.add_argument("--emenda", type=float, default=1.5, help="segundos de fusão do laço (padrão 1.5)")
    p.add_argument("--abafar", type=float, help="corta agudos acima desta frequência, em Hz")
    p.add_argument("--fade", type=float, default=30, help="fim suave dos efeitos, em ms (padrão 30)")
    a = p.parse_args()
    if not a.saida.lower().endswith(".ogg"):
        p.error("a saída precisa terminar em .ogg")

    x = ler(a.entrada)
    total = len(x) / SR
    if a.inicio < 0 or a.inicio >= total or (a.fim is not None and a.fim <= a.inicio):
        p.error(f"trecho inválido: a entrada tem {total:.2f} s")
    if a.fim is not None and a.fim > total:
        print(f"  aviso: a entrada acaba em {total:.2f} s")
    x = x[int(a.inicio * SR) : None if a.fim is None else int(a.fim * SR)]
    if np.abs(x).max() < 1e-4:
        p.error("o trecho escolhido está em silêncio")
    if a.mono:
        x = x.mean(axis=1, keepdims=True)
    x = filtro(x, "highpass", 25)
    if a.abafar:
        x = filtro(x, "lowpass", a.abafar)
    x = aparar(x)
    x = emendar(x, a.emenda) if a.laco else bordas(x, saida_ms=a.fade)
    x = ajustar_volume(x, a.lufs, a.laco)
    gravar(a.saida, x)

    y = ler(a.saida)
    salto = f", salto na emenda {np.abs(y[0] - y[-1]).max():.4f}" if a.laco else ""
    print(f"{a.saida}: {len(y) / SR:.2f} s, {'mono' if y.shape[1] == 1 else 'estéreo'}, "
          f"{lufs(y, a.laco):.1f} LUFS, pico {db(np.abs(y).max()):.1f} dBFS{salto}")


if __name__ == "__main__":
    main()
