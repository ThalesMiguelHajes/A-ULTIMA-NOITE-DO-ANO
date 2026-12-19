// Reprodutor de fita: velocidade, reprodução invertida, isolamento de canais,
// filtros passa-baixas/passa-altas, volume e análise de forma de onda.
import { getCtx, loadAudio } from '../audio/engine';

export type ChannelMode = 'stereo' | 'left' | 'right';

export class TapePlayer {
  buffer: AudioBuffer | null = null;
  reversed: AudioBuffer | null = null;
  placeholder = false;
  private src: AudioBufferSourceNode | null = null;
  private gain: GainNode | null = null;
  private lp: BiquadFilterNode | null = null;
  private hp: BiquadFilterNode | null = null;
  private splitter: ChannelSplitterNode | null = null;
  private merger: ChannelMergerNode | null = null;
  analyser: AnalyserNode | null = null;
  playing = false;
  rate = 1;
  reverse = false;
  channel: ChannelMode = 'stereo';
  volume = 0.9;
  lowpass = 20000;
  highpass = 20;
  private startCtxTime = 0;
  private startPos = 0; // posição na fita (segundos, sentido normal)

  async load(path: string, recipe: string) {
    this.stop();
    const { buffer, placeholder } = await loadAudio(path, recipe);
    this.buffer = buffer;
    this.placeholder = placeholder;
    this.reversed = null;
    this.startPos = 0;
  }

  get duration() {
    return this.buffer?.duration ?? 0;
  }

  /** Posição atual em segundos (sentido normal da fita). */
  position(): number {
    if (!this.playing) return this.startPos;
    const elapsed = (getCtx().currentTime - this.startCtxTime) * this.rate;
    const p = this.reverse ? this.startPos - elapsed : this.startPos + elapsed;
    return Math.max(0, Math.min(this.duration, p));
  }

  private reversedBuffer(): AudioBuffer {
    if (this.reversed || !this.buffer) return this.reversed!;
    const b = this.buffer;
    const r = getCtx().createBuffer(b.numberOfChannels, b.length, b.sampleRate);
    for (let c = 0; c < b.numberOfChannels; c++) {
      const src = b.getChannelData(c);
      const dst = r.getChannelData(c);
      for (let i = 0, n = src.length; i < n; i++) dst[i] = src[n - 1 - i];
    }
    this.reversed = r;
    return r;
  }

  private ensureGraph() {
    const c = getCtx();
    if (this.gain) return;
    this.gain = c.createGain();
    this.lp = c.createBiquadFilter();
    this.lp.type = 'lowpass';
    this.hp = c.createBiquadFilter();
    this.hp.type = 'highpass';
    this.splitter = c.createChannelSplitter(2);
    this.merger = c.createChannelMerger(2);
    this.analyser = c.createAnalyser();
    this.analyser.fftSize = 2048;
    this.hp.connect(this.lp).connect(this.gain).connect(this.analyser).connect(c.destination);
    this.applyParams();
  }

  private routeChannels() {
    const s = this.splitter!;
    const m = this.merger!;
    s.disconnect();
    if (this.channel === 'stereo') {
      s.connect(m, 0, 0);
      s.connect(m, 1, 1);
    } else {
      const ch = this.channel === 'left' ? 0 : 1;
      s.connect(m, ch, 0);
      s.connect(m, ch, 1);
    }
  }

  applyParams() {
    if (!this.gain) return;
    const t = getCtx().currentTime;
    this.gain.gain.setTargetAtTime(this.volume, t, 0.03);
    this.lp!.frequency.setTargetAtTime(this.lowpass, t, 0.03);
    this.hp!.frequency.setTargetAtTime(this.highpass, t, 0.03);
    if (this.src) this.src.playbackRate.setValueAtTime(this.rate, t);
  }

  play() {
    if (!this.buffer) return;
    const c = getCtx();
    this.ensureGraph();
    this.halt();
    let pos = this.startPos;
    if (!this.reverse && pos >= this.duration - 0.05) pos = 0;
    if (this.reverse && pos <= 0.05) pos = this.duration;
    this.startPos = pos;
    const src = c.createBufferSource();
    src.buffer = this.reverse ? this.reversedBuffer() : this.buffer;
    src.playbackRate.value = this.rate;
    src.connect(this.splitter!);
    this.splitter!.disconnect();
    this.merger!.disconnect();
    this.routeChannels();
    this.merger!.connect(this.hp!);
    const offset = this.reverse ? this.duration - pos : pos;
    src.start(0, Math.max(0, Math.min(this.duration - 0.01, offset)));
    src.onended = () => {
      if (this.src === src) {
        this.startPos = this.reverse ? 0 : this.duration;
        this.playing = false;
        this.src = null;
        this.onEnd?.();
      }
    };
    this.src = src;
    this.startCtxTime = c.currentTime;
    this.playing = true;
  }

  onEnd?: () => void;

  private halt() {
    if (this.src) {
      const s = this.src;
      this.src = null;
      try {
        s.stop();
      } catch {
        /* ignora */
      }
    }
  }

  pause() {
    this.startPos = this.position();
    this.halt();
    this.playing = false;
  }

  stop() {
    this.halt();
    this.playing = false;
    this.startPos = 0;
  }

  seek(seconds: number) {
    const was = this.playing;
    if (was) this.pause();
    this.startPos = Math.max(0, Math.min(this.duration, seconds));
    if (was) this.play();
  }

  /** Muda um parâmetro que exige reiniciar a fonte (sentido, canal, velocidade). */
  restartWith(fn: () => void) {
    const was = this.playing;
    if (was) this.pause();
    fn();
    if (was) this.play();
    else this.applyParams();
  }
}
