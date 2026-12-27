"""Funções compartilhadas: ler, filtrar, medir volume, emendar laço e gravar OGG."""
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

SR = 44100
PICO_MAX = -1.5  # dBFS antes de comprimir; o Vorbis pode passar um pouco disso
SONS = Path(__file__).resolve().parents[2] / "sons"


def db(v):
    return 20 * math.log10(max(float(v), 1e-9))


def ganho(d):
    return 10 ** (d / 20)


def ler(caminho):
    """Lê WAV/OGG/MP3/FLAC e devolve matriz (amostras, canais) em 44,1 kHz."""
    x, sr = sf.read(str(caminho), always_2d=True, dtype="float64")
    if sr != SR:
        g = math.gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g, axis=0)
    return x


def filtro(x, tipo, freq, ordem=2):
    sos = signal.butter(ordem, freq, tipo, fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def _ponderar(x):
    """Ponderação K da BS.1770 para 44,1 kHz (mesmos coeficientes por fórmula do padrão)."""
    f0, g, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = math.tan(math.pi * f0 / SR)
    vh, vb = 10 ** (g / 20), (10 ** (g / 20)) ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    b = [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0]
    a = [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    y = signal.lfilter(b, a, x, axis=0)
    f0, q = 38.13547087602444, 0.5003270373238773
    k = math.tan(math.pi * f0 / SR)
    a0 = 1 + k / q + k * k
    return signal.lfilter([1, -2, 1], [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], y, axis=0)


def lufs(x, laco):
    """Laço: volume integrado. Efeito curto: o trecho de 400 ms mais forte."""
    x = x.reshape(len(x), -1)
    janela, passo = int(0.4 * SR), int(0.1 * SR)
    x = np.vstack([x, np.zeros((max(0, janela - len(x)), x.shape[1]))])
    e = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(_ponderar(x) ** 2, axis=0)])
    if not laco:
        passo = 441
    i = np.arange(0, len(x) - janela + 1, passo)
    p = ((e[i + janela] - e[i]) / janela).sum(axis=1)
    nivel = lambda v: -0.691 + 10 * math.log10(max(float(v), 1e-12))
    if not laco:
        return nivel(p.max())
    p = p[p > 10 ** ((-70 + 0.691) / 10)]
    if not len(p):
        return -120.0
    return nivel(p[p > p.mean() / 10].mean())


def ajustar_volume(x, alvo, laco):
    """Leva ao volume pedido sem comprimir a dinâmica. Se o pico não deixar, avisa e fica abaixo."""
    d = alvo - lufs(x, laco)
    teto = PICO_MAX - db(np.abs(x).max())
    if d > teto:
        print(f"  aviso: o pico só permite {alvo - (d - teto):.1f} LUFS (pedido {alvo:.1f})")
        d = teto
    return x * ganho(d)


def emendar(x, segundos=1.5):
    """Funde o fim no começo. O resultado é mais curto que a entrada em `segundos`."""
    x = x.reshape(len(x), -1)
    n = min(int(segundos * SR), len(x) // 4)
    ini, fim = x[:n], x[-n:]
    t = np.linspace(0, 1, n)[:, None]
    a, b = np.sin(t * np.pi / 2), np.cos(t * np.pi / 2)
    rho = float((ini * fim).sum() / (np.sqrt((ini**2).sum() * (fim**2).sum()) + 1e-12))
    rho = min(max(rho, 0.0), 1.0)  # trechos parecidos somariam mais alto no meio
    y = x[:-n].copy()
    y[:n] = (ini * a + fim * b) / np.sqrt(1 + 2 * a * b * rho)
    return y


def aparar(x, antes_ms=2, limiar=-45, limiar_fim=-60):
    """Tira o silêncio do começo e do fim, medido em relação ao pico."""
    env = np.abs(x.reshape(len(x), -1)).max(axis=1)
    p = env.max()
    ini = np.flatnonzero(env > p * ganho(limiar))[0]
    fim = np.flatnonzero(env > p * ganho(limiar_fim))[-1]
    return x[max(0, ini - int(antes_ms * SR / 1000)) : fim + 1]


def bordas(x, entrada_ms=1, saida_ms=30):
    """Rampas curtas nas pontas para não estalar."""
    x = x.reshape(len(x), -1).copy()
    a, b = max(1, int(entrada_ms * SR / 1000)), min(len(x) // 2, int(saida_ms * SR / 1000))
    x[:a] *= np.linspace(0, 1, a)[:, None]
    x[-b:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b)))[:, None]
    return x


def gravar(caminho, x, qualidade=0.4):
    """OGG Vorbis. qualidade vai de 0 a 1. Grava em blocos: a libsndfile falha com blocos enormes."""
    x = x.reshape(len(x), -1)
    if not np.isfinite(x).all():
        raise ValueError(f"{caminho}: som com valores inválidos")
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with sf.SoundFile(str(caminho), "w", SR, x.shape[1], format="OGG", subtype="VORBIS",
                      compression_level=1 - qualidade) as f:
        for i in range(0, len(x), 4096):
            f.write(x[i : i + 4096])


def finalizar(nome, x, alvo, laco=False, qualidade=0.4, saida_ms=30, pasta=SONS):
    x = x.reshape(len(x), -1)
    if not laco:
        x = bordas(aparar(x), saida_ms=saida_ms)
    x = ajustar_volume(x, alvo, laco)
    gravar(Path(pasta) / f"{nome}.ogg", x, qualidade)
    print(f"{nome}.ogg  {len(x) / SR:.2f} s")
