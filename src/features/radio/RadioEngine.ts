// Receptor de rádio: estática procedural + estações em loop com mixagem
// contínua conforme a proximidade da frequência sintonizada.
import { getCtx, loadAudio, makeNoiseBuffer } from '../audio/engine';
import { tune } from './radioMath';

interface Live {
  source: AudioBufferSourceNode;
  gain: GainNode;
}

export class RadioEngine {
  private out: GainNode | null = null;
  private staticGain: GainNode | null = null;
  private staticSrc: AudioBufferSourceNode | null = null;
  private crackle: GainNode | null = null;
  private live = new Map<number, Live>();
  private loading = new Set<number>();
  on = false;
  volume = 0.7;
  freq = 98.1;
  cycle = 1;
  placeholders = new Set<number>();

  start() {
    const c = getCtx();
    if (this.on) return;
    this.on = true;
    this.out = c.createGain();
    this.out.gain.value = 0;
    this.out.gain.linearRampToValueAtTime(this.volume, c.currentTime + 0.4);
    // "voz" de rádio: banda limitada e leve saturação
    const hp = c.createBiquadFilter();
    hp.type = 'highpass';
    hp.frequency.value = 220;
    const lp = c.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 4200;
    this.out.connect(hp).connect(lp).connect(c.destination);

    this.staticGain = c.createGain();
    this.staticSrc = c.createBufferSource();
    this.staticSrc.buffer = makeNoiseBuffer(c, 3);
    this.staticSrc.loop = true;
    const bp = c.createBiquadFilter();
    bp.type = 'bandpass';
    bp.frequency.value = 2400;
    bp.Q.value = 0.6;
    // modulação lenta da estática (chiado "respirando")
    this.crackle = c.createGain();
    const lfo = c.createOscillator();
    lfo.frequency.value = 0.7;
    const lfoGain = c.createGain();
    lfoGain.gain.value = 0.15;
    lfo.connect(lfoGain).connect(this.crackle.gain);
    lfo.start();
    this.staticSrc.connect(bp).connect(this.crackle).connect(this.staticGain).connect(this.out);
    this.staticSrc.start();
    this.update();
  }

  stop() {
    if (!this.on) return;
    this.on = false;
    const c = getCtx();
    const out = this.out;
    out?.gain.setTargetAtTime(0, c.currentTime, 0.08);
    const s = this.staticSrc;
    const lives = [...this.live.values()];
    setTimeout(() => {
      try {
        s?.stop();
        lives.forEach((l) => l.source.stop());
        out?.disconnect();
      } catch {
        /* ignora */
      }
    }, 400);
    this.live.clear();
    this.out = null;
    this.staticSrc = null;
  }

  setVolume(v: number) {
    this.volume = v;
    if (this.out) this.out.gain.setTargetAtTime(v, getCtx().currentTime, 0.05);
  }

  setFreq(f: number) {
    this.freq = f;
    this.update();
  }

  /** Atualiza a mixagem. Transições graduais via setTargetAtTime. */
  update() {
    if (!this.on || !this.out) return;
    const c = getCtx();
    const info = tune(this.freq, this.cycle);
    this.staticGain?.gain.setTargetAtTime(0.55 * info.noise, c.currentTime, 0.06);
    const activeFreqs = new Set(info.levels.map((l) => l.station.freq));
    for (const { station, level } of info.levels) {
      const live = this.live.get(station.freq);
      if (live) live.gain.gain.setTargetAtTime(level * station.volume, c.currentTime, 0.06);
      else if (!this.loading.has(station.freq)) {
        this.loading.add(station.freq);
        void loadAudio(`radio/${station.file}`, station.recipe).then(({ buffer, placeholder }) => {
          this.loading.delete(station.freq);
          if (placeholder) this.placeholders.add(station.freq);
          if (!this.on || !this.out || this.live.has(station.freq)) return;
          const src = c.createBufferSource();
          src.buffer = buffer;
          src.loop = station.loop;
          const g = c.createGain();
          g.gain.value = 0;
          src.connect(g).connect(this.out);
          // estações "ao vivo": começam em ponto pseudoaleatório do loop
          src.start(0, (c.currentTime * 0.37) % Math.max(0.1, buffer.duration));
          this.live.set(station.freq, { source: src, gain: g });
          this.update();
        });
      }
    }
    for (const [f, live] of this.live) {
      if (!activeFreqs.has(f)) {
        live.gain.gain.setTargetAtTime(0, c.currentTime, 0.05);
        const src = live.source;
        setTimeout(() => {
          try {
            src.stop();
          } catch {
            /* ignora */
          }
        }, 300);
        this.live.delete(f);
      }
    }
  }
}
