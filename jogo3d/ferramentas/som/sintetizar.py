#!/usr/bin/env python3
"""Sons próprios do jogo, feitos do zero. Mesma semente, mesmo resultado.

Os laços são periódicos por construção: todo ruído nasce de um espectro (FFT) e toda
frequência cabe um número inteiro de vezes no laço, então não há emenda.
O alto-falante do celular quase não toca abaixo de 300 Hz: cada som grave tem também
uma parte entre 300 e 2000 Hz, para existir sem fone.
"""
import sys

import numpy as np
from scipy import signal

from comum import SR, filtro, finalizar

T2 = 2 * np.pi


def rng(nome):
    return np.random.default_rng([2024, *nome.encode()])


def tempo(seg):
    return np.arange(int(seg * SR)) / SR


def ruido(r, n, curva):
    """Ruído periódico com o espectro dado por curva(freq). RMS 1."""
    f = np.fft.rfftfreq(n, 1 / SR)
    m = curva(np.maximum(f, 0.01))
    m[0] = 0
    y = np.fft.irfft(m * np.exp(1j * r.uniform(0, T2, len(f))), n)
    return y / y.std()


def faixa(a, b, incl=0.0, ordem=4):
    return lambda f: (f / a) ** incl / np.sqrt((1 + (a / f) ** (2 * ordem)) * (1 + (f / b) ** (2 * ordem)))


def lento(r, n, hz):
    """Curva de 0 a 1 que muda devagar e também fecha no laço."""
    y = ruido(r, n, lambda f: 1.0 * (f <= hz))
    return np.clip(0.5 + y / 4, 0, 1)


def cabe(f, dur):
    """Frequência mais próxima que fecha no laço."""
    return round(f * dur) / dur


def somar(y, i, e):
    """Soma o evento e na posição i, dando a volta no fim do laço."""
    np.add.at(y, (i + np.arange(len(e))) % len(y), e)


def modos(dur, lista):
    """Objeto batido: soma de (frequência, volume, tempo de queda em s)."""
    t = tempo(dur)
    return sum(a * np.sin(T2 * f * t) * np.exp(-t / d) for f, a, d in lista)


def ambiente_sala():
    """Casa fechada: ar grave, um pouco de vento na estrutura, madeira que assenta de vez em quando."""
    r, dur = rng("sala"), 30
    n = dur * SR
    centro = ruido(r, n, faixa(45, 150, -0.5))
    canais = []
    for _ in range(2):
        ar = 0.8 * centro + 0.6 * ruido(r, n, faixa(45, 150, -0.5))
        corpo = ruido(r, n, faixa(200, 750, -1.0, 2))
        vento = ruido(r, n, faixa(320, 480, 0, 3)) * lento(r, n, 0.12) ** 2
        canais.append(ar + 0.30 * corpo + 0.22 * vento)
    y = np.array(canais)
    # Seis estalos fracos, cada um diferente, para a repetição não ser reconhecida.
    for i, s in enumerate([2.7, 6.1, 13.4, 18.9, 20.2, 27.3]):
        f = r.uniform(260, 620)
        e = modos(0.25, [(f, 1, 0.022), (f * 2.31, 0.5, 0.012), (f * 3.9, 0.22, 0.006)])
        e *= r.uniform(0.35, 0.8)
        pan = r.uniform(0.25, 0.75)
        for c, g in ((0, 1 - pan), (1, pan)):
            somar(y[c], int(s * SR), e * g)
            somar(y[c], int((s + r.uniform(0.011, 0.023)) * SR), 0.35 * e * g)
    return y.T


def corrente_zumbido():
    """Rede de 60 Hz sentida por dentro: zumbido de 120 Hz, um latejar lento e arrepio no agudo."""
    r, dur = rng("corrente"), 10
    n, t = dur * SR, tempo(dur)
    y = np.zeros(n)
    for k in range(1, 15):
        f = 120 * k
        v = 1.0 / k**0.85 * (1.0 if k % 2 else 0.7)
        v *= 1 + 1.2 * np.exp(-(((f - 720) / 260) ** 2))  # corpo que o celular consegue tocar
        for desvio in (-0.1, 0.0, 0.2):  # cópias desafinadas: a corrente nunca fica parada
            y += v * np.sin(T2 * cabe(f + desvio * k**0.5, dur) * t + r.uniform(0, T2)) / 3
    y += 0.35 * np.sin(T2 * 60 * t)
    pulso = 0.5 + 0.5 * np.cos(T2 * cabe(0.8, dur) * t)
    y *= 0.62 + 0.25 * pulso + 0.13 * lento(r, n, 1.2)
    rede = np.abs(np.sin(T2 * 60 * t)) ** 3
    y += 0.20 * ruido(r, n, faixa(2200, 5200, 0, 2)) * rede * (0.3 + 0.7 * lento(r, n, 0.8))
    for _ in range(26):  # faíscas miúdas
        i = int(r.integers(n))
        m = int(r.uniform(0.002, 0.006) * SR)
        e = filtro(r.standard_normal(m * 3) * np.exp(-np.arange(m * 3) / m * 3), "bandpass", [1500, 6500])
        somar(y, i, r.uniform(0.15, 0.6) * e)
    return y


# (liga, desliga) em segundos. O jogo pode apagar e acender a luz nos mesmos instantes.
FALHA = [(0.00, 0.07), (0.13, 0.17), (0.31, 0.58), (0.63, 0.66), (0.70, 0.74), (0.97, 1.42)]


def luminaria_falha():
    """Mau contato: a luz tenta voltar. Cada troca dá um estalinho e faz o vidro do bulbo tinir."""
    r, dur = rng("luminaria"), 2.1
    t = tempo(dur)
    n = len(t)
    liga = np.zeros(n)
    for a, b in FALHA:
        liga[int(a * SR) : int(b * SR)] = 1
    liga = filtro(liga, "lowpass", 160, 1)
    s = np.sin(T2 * 60 * t)
    arco = np.sign(s) * np.abs(s) ** 0.25 + 0.5 * signal.sawtooth(T2 * 120 * t)
    arco = filtro(arco, "bandpass", [180, 3800], 1)
    chia = filtro(r.standard_normal(n), "bandpass", [2500, 8000]) * np.abs(s) ** 4
    instavel = 0.75 + 0.25 * filtro(r.standard_normal(n), "lowpass", 25) * 20
    y = liga * np.clip(instavel, 0.3, 1.4) * (0.33 * arco + 0.5 * chia)
    for a, b in FALHA:
        for s0, v in ((a, 0.8), (b, 0.5)):
            v *= r.uniform(0.7, 1.1)
            m = int(0.004 * SR)
            est = filtro(r.standard_normal(m) * np.exp(-np.arange(m) / 40), "highpass", 1200)
            tin = modos(0.4, [(r.uniform(3050, 3150), 0.10, 0.09), (5230, 0.06, 0.05), (780, 0.16, 0.012)])
            for e in (est * 0.7, tin):
                i = int(s0 * SR)
                e = e[: n - i] * v
                y[i : i + len(e)] += e
    return y


def telefone_chiado():
    """Linha ruim. Por baixo, algo com ritmo e timbre de voz, mas só vogais borradas: nenhuma palavra."""
    r, dur = rng("chiado"), 16
    n, t = dur * SR, tempo(dur)
    # Voz: harmônicos de uma nota que sobe e desce, moldados por formantes que se mexem.
    passos = 48  # 3 por segundo, ritmo de fala lenta
    vogais = np.array([[650, 1080, 2500], [420, 1850, 2550], [320, 820, 2350], [520, 1500, 2450], [380, 1050, 2300]])
    ts = np.arange(passos) * dur / passos

    def curva(v):
        c = np.interp(t, np.append(ts, dur), np.append(v, v[0]))
        j = signal.windows.hann(int(0.14 * SR))
        return np.fft.irfft(np.fft.rfft(c) * np.fft.rfft(j / j.sum(), n), n)

    alvo = vogais[r.integers(len(vogais), size=passos)] * r.uniform(0.93, 1.07, (passos, 3))
    form = [curva(alvo[:, i]) for i in range(3)]
    f0 = 104 + curva(r.uniform(-16, 18, passos)) + 1.5 * (lento(r, n, 6) - 0.5)
    f0 *= round(f0.mean() * dur) / (f0.mean() * dur)  # a fase fecha no laço
    fase = T2 * np.cumsum(f0) / SR
    voz = np.zeros(n)
    for k in range(2, 32):
        f = k * f0
        a = sum(g / (1 + ((f - fo) / la) ** 2) for fo, la, g in zip(form, (90, 120, 180), (1, 0.6, 0.25)))
        voz += a / k**0.4 * np.sin(k * fase + r.uniform(0, T2))
    silaba = curva(r.choice([0.05, 0.5, 0.8, 1.0], size=passos, p=[0.3, 0.2, 0.25, 0.25]))
    # Duas aproximações por laço; no resto a voz quase some.
    perto = np.clip(np.exp(-(((t - 5.2) / 1.7) ** 2)) + 0.75 * np.exp(-(((t - 12.0) / 1.3) ** 2)), 0.10, 1)
    voz *= silaba * perto
    # Reverberação ao contrário: a sílaba cresce antes de chegar, por isso não parece uma pessoa.
    m = int(0.35 * SR)
    eco = r.standard_normal(m) * np.exp(-np.arange(m) / (0.09 * SR))
    esp = np.fft.rfft(voz)
    voz = 0.45 * voz / voz.std() + (lambda e: e / e.std())(np.fft.irfft(esp * np.conj(np.fft.rfft(eco, n)), n))
    voz /= voz.std()

    linha = ruido(r, n, faixa(380, 3100, -0.25, 3)) * (0.75 + 0.5 * lento(r, n, 0.7))
    zum = sum(np.sin(T2 * 60 * k * t + r.uniform(0, T2)) / k for k in (5, 7, 9, 11, 15))
    y = linha + 0.62 * voz + 0.25 * zum
    for _ in range(70):
        e = r.standard_normal(260) * np.exp(-np.arange(260) / r.uniform(12, 60))
        somar(y, int(r.integers(n)), r.pareto(2.5) * 1.3 * e)
    esp = np.fft.rfft(np.tanh(y / 3.2))  # cápsula de carbono satura
    return np.fft.irfft(esp * faixa(300, 3400, 0, 5)(np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)), n)


def examinar():
    """Ponta do dedo na madeira: curto, sem nota definida."""
    r = rng("examinar")
    y = modos(0.16, [(395, 1, 0.020), (930, 0.55, 0.011), (1710, 0.28, 0.006)])
    a = filtro(r.standard_normal(len(y)), "bandpass", [900, 3600]) * np.exp(-tempo(0.16)[: len(y)] / 0.007)
    return (y + 0.35 * a) * np.minimum(1, np.arange(len(y)) / 60)


def ideia():
    """Duas notas baixas de carrilhão abafado (ré e lá). Conclui, mas não comemora."""
    y = np.zeros(int(2.4 * SR))
    for s, f, v in ((0.0, 293.66, 0.8), (0.19, 440.0, 1.0)):
        e = modos(2.2, [(f, 0.7, 0.55), (f * 2.0, 0.55, 0.38), (f * 2.0 * 1.004, 0.30, 0.42),
                        (f * 3.01, 0.20, 0.20), (f * 5.43, 0.07, 0.07)])
        e *= np.minimum(1, np.arange(len(e)) / (0.007 * SR)) * np.cos(np.linspace(0, np.pi / 2, len(e))) ** 2
        i = int(s * SR)
        y[i : i + len(e)] += v * e[: len(y) - i]
    return filtro(y, "lowpass", 2600)


def chuva_interior():
    """Chuva em telhado de madeira ouvida de dentro: massa abafada, gotas próximas e a calha pingando."""
    r, dur = rng("chuva"), 28
    n = dur * SR
    forca = 0.55 + 0.45 * lento(r, n, 0.22) + 0.25 * (lento(r, n, 1.0) - 0.5)  # a chuva engrossa e afina

    def volta(sinal, curto):
        return np.fft.irfft(np.fft.rfft(sinal) * np.fft.rfft(curto, n), n)

    canais = np.zeros((2, n))
    meio = ruido(r, n, faixa(140, 900, -0.55, 2))
    for c in range(2):
        longe = 0.6 * meio + 0.8 * ruido(r, n, faixa(140, 900, -0.55, 2))
        fina = ruido(r, n, faixa(900, 3400, -0.8, 2))
        canais[c] = (0.42 * longe + 0.15 * fina) * forca

    # Gotas nas tábuas. Cada família é um ponto do telhado, com timbre e lugar próprios.
    prob = forca / forca.mean()
    for i in range(48):
        perto = i % 4 == 0
        f = r.uniform(230, 620) if perto else r.uniform(420, 1700)
        q = r.uniform(0.012, 0.026) if perto else r.uniform(0.004, 0.011)
        gota = modos(0.12, [(f, 1, q), (f * r.uniform(1.6, 2.1), 0.55, q * 0.6), (f * r.uniform(2.7, 3.4), 0.25, q * 0.4)])
        gota += 0.5 * filtro(r.standard_normal(len(gota)), "bandpass", [500, 3000]) * np.exp(-tempo(0.12) / 0.004)
        gota *= np.minimum(1, np.arange(len(gota)) / 25)
        por_s = r.uniform(0.3, 0.75) if perto else r.uniform(6, 16)
        trem = (r.random(n) < por_s * prob / SR) * np.minimum(r.pareto(2.2, n) + 0.25, 4)
        som = volta(trem, gota) * (0.85 if perto else 0.42)
        pan = r.uniform(0.1, 0.9)
        atraso = int((pan - 0.5) * 0.0012 * SR)
        canais[0] += np.sqrt(1 - pan) * np.roll(som, max(0, atraso))
        canais[1] += np.sqrt(pan) * np.roll(som, max(0, -atraso))

    # Calha: a bolha de ar na água faz a nota subir. Poucas e fracas, sempre do mesmo lado.
    s = 0.6
    while s < dur - 0.3:
        t = tempo(0.09)
        f = r.uniform(720, 1050)
        e = np.sin(T2 * (f * t + 0.5 * f * 5.5 * t**2)) * np.exp(-t / 0.018) * np.minimum(1, t / 0.002)
        v = r.uniform(0.25, 0.7)
        somar(canais[0], int(s * SR), 0.30 * v * e)
        somar(canais[1], int(s * SR) + 17, 0.75 * v * e)
        s += r.choice([r.uniform(0.35, 0.6), r.uniform(0.9, 2.1)])

    # Telhado e forro: atenuação crescente nos agudos, ressonância larga da madeira em 330 Hz.
    fr = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)
    forro = faixa(90, 1700, 0, 1)(fr) * (1 + 0.7 * np.exp(-((np.log2(fr / 330) / 0.6) ** 2)))
    return np.fft.irfft(np.fft.rfft(canais, axis=1) * forro, n, axis=1).T


def carro_chega():
    """Diesel em marcha baixa chega pelo cascalho, reduz, para (7,6 s), bate lento e desliga (10,2 s)."""
    r, dur = rng("carro"), 12.0
    n, t = int(dur * SR), tempo(dur)
    parou, desliga = 7.6, 10.2

    giro = np.interp(t, [0, 2.6, 3.0, 3.35, 5.6, 7.1, 7.7, 8.1, desliga, desliga + 0.8, desliga + 0.85],
                     [1480, 1330, 1010, 1290, 1020, 760, 700, 780, 780, 90, 0])
    giro += 9 * np.clip(filtro(r.standard_normal(n), "lowpass", 3) * 90, -3, 3) * (giro > 300)
    veloc = np.interp(t, [0, 2.6, 5.6, parou - 0.15, parou], [1, 0.85, 0.5, 0.12, 0])

    # Uma explosão a cada meia volta (4 cilindros, 4 tempos). Cada cilindro bate um pouco diferente.
    fase = np.cumsum(giro) / 60 * 2 / SR
    batidas = np.searchsorted(fase, np.arange(1, int(fase[-1]) + 1))
    cil = np.array([1.0, 0.80, 0.93, 0.72])
    seco, mole = np.zeros(n), np.zeros(n)
    for j, i in enumerate(batidas):
        if i >= n:
            break
        v = cil[j % 4] * r.uniform(0.88, 1.12)
        queima = 1.0 if t[i] < desliga else 0.45  # sem combustível só resta a compressão
        seco[i] = v * (queima if t[i] < desliga else 0.0)
        mole[i] = v * queima
    grave = modos(0.20, [(58, 1.0, 0.035), (96, 0.9, 0.030), (171, 0.6, 0.020), (305, 0.45, 0.013)])
    bate = modos(0.05, [(610, 0.5, 0.0045), (1240, 0.45, 0.0030), (2150, 0.35, 0.0018)])
    bate += 0.5 * filtro(r.standard_normal(len(bate)), "bandpass", [700, 2600]) * np.exp(-tempo(0.05) / 0.003)
    motor = signal.fftconvolve(mole, grave)[:n] + 0.9 * signal.fftconvolve(seco, bate)[:n]
    carga = np.interp(t, [0, 2.6, 3.0, 3.35, 5.6, 7.7, dur], [1, 0.9, 0.6, 0.95, 0.75, 0.62, 0.62])
    escape = filtro(r.standard_normal(n), "bandpass", [70, 420]) * np.interp(giro, [0, 400, 1500], [0, 0.10, 0.45])
    motor = motor * carga + escape

    # Cascalho: pedras soltas que estalam sob o pneu, mais o rolar grave.
    casc = np.zeros(n)
    amassa = 1 + 1.6 * np.exp(-(((t - parou + 0.25) / 0.22) ** 2))  # o último aperto antes de parar
    grupo = np.clip(1 + filtro(r.standard_normal(n), "lowpass", 7) * 45, 0.1, 3)
    for _ in range(9):
        f, q = r.uniform(480, 2600), r.uniform(0.0015, 0.005)
        pedra = modos(0.03, [(f, 1, q), (f * 1.73, 0.6, q * 0.7)])
        trem = (r.random(n) < 60 * veloc**0.8 * grupo / SR) * np.minimum(r.pareto(1.9, n) + 0.2, 5)
        casc += signal.fftconvolve(trem, pedra)[:n]
    rola = filtro(r.standard_normal(n), "bandpass", [90, 520]) * veloc * np.sqrt(grupo)
    casc = (0.30 * casc + 1.1 * rola) * amassa

    # Distância e parede: chega de longe e nunca perde o abafamento.
    y = 0.85 * motor / motor.std() + 0.75 * casc / casc.std()
    longe = filtro(y, "lowpass", 260, 1)
    perto = filtro(y, "lowpass", 950, 1)
    d = np.interp(t, [0, 3.5, 7.0, dur], [0, 0.45, 1, 1])
    y = (longe * (1 - d) + perto * d) * np.interp(t, [0, 0.9, 3.5, 7.0, dur], [0.04, 0.10, 0.38, 1, 1])
    y = filtro(filtro(y, "lowpass", 1500, 1), "highpass", 45)
    eco = r.standard_normal(int(0.5 * SR)) * np.exp(-tempo(0.5) / 0.10)
    eco = signal.fftconvolve(y, filtro(eco, "lowpass", 700))[:n]
    return y + 0.35 * eco / eco.std() * y.std()


SONS = {  # função: (volume, laço, qualidade, fim suave em ms)
    ambiente_sala: (-40, True, 0.6, 0),
    chuva_interior: (-30, True, 0.4, 0),
    carro_chega: (-22, False, 0.4, 400),
    corrente_zumbido: (-26, True, 0.4, 0),
    luminaria_falha: (-22, False, 0.4, 80),
    telefone_chiado: (-24, True, 0.4, 0),
    examinar: (-30, False, 0.5, 20),
    ideia: (-24, False, 0.5, 300),
}

if __name__ == "__main__":
    for f, (vol, laco, q, fim) in SONS.items():
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            finalizar(f.__name__, f(), vol, laco, q, fim)
