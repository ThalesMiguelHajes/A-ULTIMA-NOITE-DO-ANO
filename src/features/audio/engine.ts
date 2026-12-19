// Motor de áudio (Web Audio API): contexto compartilhado, carregamento com
// fallback para placeholders, soundboard do mestre e utilidades.
import { recipeToBuffer } from './synth';

let ctx: AudioContext | null = null;

export function getCtx(): AudioContext {
  if (!ctx) {
    const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    ctx = new AC();
  }
  if (ctx.state === 'suspended') void ctx.resume();
  return ctx;
}

export function audioUrl(path: string): string {
  return `${import.meta.env.BASE_URL}assets/audio/${path}`;
}

const cache = new Map<string, Promise<{ buffer: AudioBuffer; placeholder: boolean }>>();
const imported = new Map<string, AudioBuffer>();

/** Registra um arquivo importado localmente (somente neste aparelho). */
export async function importLocalAudio(key: string, file: File): Promise<void> {
  const data = await file.arrayBuffer();
  const buffer = await getCtx().decodeAudioData(data);
  imported.set(key, buffer);
  cache.delete(key);
}

export function hasImported(key: string) {
  return imported.has(key);
}

/**
 * Carrega um áudio de public/assets/audio/<path>. Se o arquivo não existir
 * ou falhar, gera o placeholder procedural indicado por `recipe`.
 */
export function loadAudio(path: string, recipe: string): Promise<{ buffer: AudioBuffer; placeholder: boolean }> {
  const key = path;
  const imp = imported.get(key);
  if (imp) return Promise.resolve({ buffer: imp, placeholder: false });
  let p = cache.get(key);
  if (!p) {
    p = (async () => {
      const c = getCtx();
      try {
        const res = await fetch(audioUrl(path));
        const type = res.headers.get('content-type') ?? '';
        if (!res.ok || type.includes('text/html')) throw new Error('ausente');
        const buffer = await c.decodeAudioData(await res.arrayBuffer());
        return { buffer, placeholder: false };
      } catch {
        return { buffer: recipeToBuffer(c, recipe), placeholder: true };
      }
    })();
    cache.set(key, p);
  }
  return p;
}

export function makeNoiseBuffer(c: BaseAudioContext, seconds = 2): AudioBuffer {
  const len = Math.floor(c.sampleRate * seconds);
  const buf = c.createBuffer(1, len, c.sampleRate);
  const d = buf.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
  return buf;
}

/** Bipe curto (feedback de interface). */
export function blip(freq = 880, dur = 0.06, vol = 0.15) {
  try {
    const c = getCtx();
    const o = c.createOscillator();
    const g = c.createGain();
    o.frequency.value = freq;
    g.gain.setValueAtTime(vol, c.currentTime);
    g.gain.exponentialRampToValueAtTime(0.0001, c.currentTime + dur);
    o.connect(g).connect(c.destination);
    o.start();
    o.stop(c.currentTime + dur + 0.02);
  } catch {
    /* áudio indisponível */
  }
}

/** Som de dados rolando. */
export function diceSound() {
  try {
    const c = getCtx();
    const buf = makeNoiseBuffer(c, 0.4);
    const d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) {
      const t = i / c.sampleRate;
      const clack = Math.sin(t * 90) > 0.92 ? 1 : 0.08;
      d[i] *= clack * Math.exp(-t * 6) * 0.6;
    }
    const s = c.createBufferSource();
    s.buffer = buf;
    const f = c.createBiquadFilter();
    f.type = 'bandpass';
    f.frequency.value = 2500;
    s.connect(f).connect(c.destination);
    s.start();
  } catch {
    /* ignora */
  }
}

/* ---------- Soundboard ---------- */
export interface Channel {
  id: string;
  source: AudioBufferSourceNode;
  gain: GainNode;
  startedAt: number;
}

export class Soundboard {
  private master: GainNode | null = null;
  private channels = new Map<string, Channel>();
  private listeners = new Set<() => void>();
  volume = 0.8;

  private out(): GainNode {
    const c = getCtx();
    if (!this.master) {
      this.master = c.createGain();
      this.master.gain.value = this.volume;
      this.master.connect(c.destination);
    }
    return this.master;
  }

  subscribe(fn: () => void) {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  private emit() {
    this.listeners.forEach((f) => f());
  }

  isPlaying(id: string) {
    return this.channels.has(id);
  }

  playingIds() {
    return [...this.channels.keys()];
  }

  setMasterVolume(v: number) {
    this.volume = v;
    if (this.master) this.master.gain.setTargetAtTime(v, getCtx().currentTime, 0.05);
  }

  setVolume(id: string, v: number) {
    const ch = this.channels.get(id);
    if (ch) ch.gain.gain.setTargetAtTime(v, getCtx().currentTime, 0.05);
  }

  async play(id: string, path: string, recipe: string, opts: { loop: boolean; volume: number; fadeIn?: number }) {
    const c = getCtx();
    const { buffer, placeholder } = await loadAudio(path, recipe);
    this.stop(id, 0);
    const source = c.createBufferSource();
    source.buffer = buffer;
    source.loop = opts.loop;
    const gain = c.createGain();
    const fade = opts.fadeIn ?? 0;
    gain.gain.setValueAtTime(fade > 0 ? 0.0001 : opts.volume, c.currentTime);
    if (fade > 0) gain.gain.linearRampToValueAtTime(opts.volume, c.currentTime + fade);
    source.connect(gain).connect(this.out());
    source.onended = () => {
      if (this.channels.get(id)?.source === source) {
        this.channels.delete(id);
        this.emit();
      }
    };
    source.start();
    this.channels.set(id, { id, source, gain, startedAt: c.currentTime });
    this.emit();
    return { placeholder };
  }

  stop(id: string, fadeOut = 0) {
    const ch = this.channels.get(id);
    if (!ch) return;
    const c = getCtx();
    this.channels.delete(id);
    if (fadeOut > 0) {
      ch.gain.gain.cancelScheduledValues(c.currentTime);
      ch.gain.gain.setValueAtTime(ch.gain.gain.value, c.currentTime);
      ch.gain.gain.linearRampToValueAtTime(0.0001, c.currentTime + fadeOut);
      ch.source.stop(c.currentTime + fadeOut + 0.05);
    } else {
      try {
        ch.source.stop();
      } catch {
        /* já parado */
      }
    }
    this.emit();
  }

  stopAll(fadeOut = 0) {
    for (const id of [...this.channels.keys()]) this.stop(id, fadeOut);
  }
}

export const soundboard = new Soundboard();
