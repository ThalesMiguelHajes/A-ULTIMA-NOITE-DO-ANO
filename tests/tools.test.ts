import { describe, expect, it, vi } from 'vitest';
import { signalBars, signalFor, tune, clampFreq } from '../src/features/radio/radioMath';
import { stations } from '../src/content/shared/radio';
import { load, resetMain, toggleCircuit, comboActive, effectiveLoad } from '../src/features/electrical/panel';
import { initialCycleState } from '../src/features/player/state';

describe('rádio', () => {
  it('sinal máximo na frequência exata e zero longe dela', () => {
    const s = stations.find((x) => !x.minCycle)!;
    expect(signalFor(s, s.freq, 5)).toBeGreaterThan(0);
    expect(signalFor(s, s.freq + s.width + 0.1, 5)).toBe(0);
    expect(signalFor(s, s.freq, 5)).toBeGreaterThan(signalFor(s, s.freq + s.width / 2, 5));
  });
  it('estática domina fora das estações', () => {
    const t = tune(clampFreq(200), 1);
    expect(t.noise).toBeGreaterThan(0);
    expect(signalBars(0)).toBe(0);
    expect(signalBars(1)).toBe(5);
  });
  it('estações de ciclos posteriores ficam mudas antes', () => {
    const late = stations.find((x) => x.minCycle && x.minCycle > 1);
    if (late) expect(signalFor(late, late.freq, 1)).toBe(0);
  });
});

describe('painel elétrico', () => {
  const start = () => initialCycleState().electrical;
  it('estado inicial consome 850 W', () => {
    expect(load(start().on)).toBe(850);
  });
  it('sobrecarga desarma o geral', () => {
    const r = toggleCircuit(start(), 'subsolo');
    expect(r.overload).toBe(true);
    expect(r.state.tripped).toBe(true);
    expect(effectiveLoad(r.state)).toBe(0);
    expect(resetMain(r.state).ok).toBe(false);
  });
  it('combinação Subsolo + Câmeras + Rádio = 950 W', () => {
    let s = { on: [] as string[], tripped: false, secretSeen: false };
    for (const id of ['subsolo', 'cameras', 'radio']) s = toggleCircuit(s, id).state;
    expect(load(s.on)).toBe(950);
    expect(s.tripped).toBe(false);
    expect(comboActive(s, ['subsolo', 'cameras', 'radio'])).toBe(true);
  });
});

describe('áudio ausente', () => {
  it('usa placeholder procedural quando o arquivo não existe', async () => {
    class FakeCtx {
      sampleRate = 8000;
      createBuffer(ch: number, len: number, rate: number) {
        const data = Array.from({ length: ch }, () => new Float32Array(len));
        return { numberOfChannels: ch, length: len, sampleRate: rate, duration: len / rate, getChannelData: (i: number) => data[i], copyToChannel: (src: Float32Array, i: number) => data[i].set(src.subarray(0, len)) };
      }
      decodeAudioData() {
        throw new Error('não deveria decodificar');
      }
    }
    vi.stubGlobal('AudioContext', FakeCtx);
    vi.stubGlobal('fetch', async () => new Response('<html></html>', { status: 200, headers: { 'content-type': 'text/html' } }));
    const { loadAudio } = await import('../src/features/audio/engine');
    const r = await loadAudio('radio/inexistente.mp3', 'static');
    expect(r.placeholder).toBe(true);
    expect(r.buffer.length).toBeGreaterThan(0);
    vi.unstubAllGlobals();
  });
});
