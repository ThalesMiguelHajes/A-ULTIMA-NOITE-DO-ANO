// Placeholders sonoros procedurais (originais, sem arquivos externos).
// Cada "receita" gera um AudioBuffer distinto e identificável, usado
// enquanto o arquivo de áudio definitivo não for fornecido.

const SR = 22050;

function prng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash(s: string) {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
}

type Ch = Float32Array<ArrayBuffer>;

function lowpass(x: Ch, cutoff: number) {
  const a = Math.exp((-2 * Math.PI * cutoff) / SR);
  let y = 0;
  for (let i = 0; i < x.length; i++) {
    y = (1 - a) * x[i] + a * y;
    x[i] = y;
  }
}

function highpass(x: Ch, cutoff: number) {
  const a = Math.exp((-2 * Math.PI * cutoff) / SR);
  let y = 0;
  let px = 0;
  for (let i = 0; i < x.length; i++) {
    y = a * (y + x[i] - px);
    px = x[i];
    x[i] = y;
  }
}

function noise(x: Ch, rnd: () => number, amp = 1) {
  for (let i = 0; i < x.length; i++) x[i] += (rnd() * 2 - 1) * amp;
}

function tone(x: Ch, start: number, dur: number, freq: number, amp: number, type: 'sine' | 'saw' | 'square' = 'sine', attack = 0.01, release = 0.08) {
  const s0 = Math.floor(start * SR);
  const n = Math.floor(dur * SR);
  for (let i = 0; i < n && s0 + i < x.length; i++) {
    const t = i / SR;
    const ph = (t * freq) % 1;
    let v = type === 'sine' ? Math.sin(2 * Math.PI * ph) : type === 'saw' ? 2 * ph - 1 : ph < 0.5 ? 1 : -1;
    const env = Math.min(1, t / attack) * Math.min(1, (dur - t) / release);
    v *= amp * Math.max(0, env);
    x[s0 + i] += v;
  }
}

function decayNoise(x: Ch, rnd: () => number, start: number, dur: number, amp: number, cutoff = 4000) {
  const s0 = Math.floor(start * SR);
  const n = Math.floor(dur * SR);
  const tmp = new Float32Array(n);
  for (let i = 0; i < n; i++) tmp[i] = (rnd() * 2 - 1) * amp * Math.exp((-5 * i) / n);
  lowpass(tmp, cutoff);
  for (let i = 0; i < n && s0 + i < x.length; i++) x[s0 + i] += tmp[i];
}

/** Fala sintética ininteligível (placeholder de voz). */
function babble(x: Ch, rnd: () => number, start: number, dur: number, f0: number, amp: number) {
  const s0 = Math.floor(start * SR);
  const n = Math.floor(dur * SR);
  let phase = 0;
  let syl = 0;
  let sylLen = 0;
  let pitch = f0;
  let formant = 700;
  let lp = 0;
  for (let i = 0; i < n && s0 + i < x.length; i++) {
    if (syl <= 0) {
      sylLen = Math.floor(SR * (0.12 + rnd() * 0.18));
      syl = sylLen;
      pitch = f0 * (0.85 + rnd() * 0.35);
      formant = 400 + rnd() * 1400;
      if (rnd() < 0.12) syl += Math.floor(SR * 0.25); // pausa
    }
    const pos = 1 - syl / sylLen;
    const env = pos < 1 ? Math.sin(Math.PI * Math.min(1, pos)) : 0;
    phase += pitch / SR;
    const saw = 2 * (phase % 1) - 1;
    const a = Math.exp((-2 * Math.PI * formant) / SR);
    lp = (1 - a) * (saw + (rnd() * 2 - 1) * 0.15) + a * lp;
    x[s0 + i] += lp * env * amp * 2.2;
    syl--;
  }
}

function morse(x: Ch, start: number, pattern: string, freq: number, unit: number, amp: number) {
  let t = start;
  for (const ch of pattern) {
    if (ch === '.') { tone(x, t, unit, freq, amp, 'sine', 0.005, 0.01); t += unit * 2; }
    else if (ch === '-') { tone(x, t, unit * 3, freq, amp, 'sine', 0.005, 0.01); t += unit * 4; }
    else t += unit * 3;
  }
  return t;
}

const SCALES: Record<string, number[]> = {
  folk: [0, 2, 4, 5, 7, 9, 11, 12],
  waltz: [0, 3, 5, 7, 8, 10, 12],
  lounge: [0, 2, 3, 7, 9, 10, 14],
};

function melody(x: Ch, rnd: () => number, dur: number, scale: number[], root: number, bpm: number, amp: number, skips = false) {
  const beat = 60 / bpm;
  let t = 0;
  while (t < dur) {
    const step = scale[Math.floor(rnd() * scale.length)];
    const f = root * Math.pow(2, step / 12);
    const len = beat * (rnd() < 0.3 ? 2 : 1);
    tone(x, t, len * 0.95, f, amp, 'sine', 0.02, 0.15);
    tone(x, t, len * 0.95, f / 2, amp * 0.35, 'sine', 0.02, 0.15);
    t += skips && rnd() < 0.2 ? -len * 2 + len : len;
    if (t < 0) t = len;
  }
}

function normalize(chs: Ch[], peak = 0.8) {
  let m = 0;
  for (const c of chs) for (let i = 0; i < c.length; i++) m = Math.max(m, Math.abs(c[i]));
  if (m > 0) for (const c of chs) for (let i = 0; i < c.length; i++) c[i] = (c[i] / m) * peak;
}

/** Gera os canais [L, R] de uma receita. */
export function renderRecipe(recipe: string, seconds?: number): { left: Ch; right: Ch; sampleRate: number } {
  const rnd = prng(hash(recipe));
  const dur = seconds ?? (recipe.startsWith('tape') ? 30 : /^(fx-|thud|glass|pop|static|metal|thunder|powerdown|scream|rewind|steps|phone)/.test(recipe) ? 3 : 10);
  const len = Math.floor(dur * SR);
  const L = new Float32Array(len);
  let R: Ch | null = null;

  switch (recipe) {
    case 'rain-light': noise(L, rnd, 0.5); lowpass(L, 3000); highpass(L, 400); for (let k = 0; k < 120; k++) decayNoise(L, rnd, rnd() * dur, 0.03, 0.6, 6000); break;
    case 'rain-heavy': noise(L, rnd, 1); lowpass(L, 5000); highpass(L, 200); break;
    case 'storm': noise(L, rnd, 1); lowpass(L, 4000); for (let k = 0; k < 2; k++) decayNoise(L, rnd, rnd() * (dur - 3), 3, 3, 150); break;
    case 'wind': { noise(L, rnd, 1); lowpass(L, 600); for (let i = 0; i < len; i++) L[i] *= 0.5 + 0.5 * Math.sin((2 * Math.PI * i) / (SR * 5)); break; }
    case 'forest': noise(L, rnd, 0.2); lowpass(L, 1500); for (let k = 0; k < 8; k++) { const t0 = rnd() * dur; for (let j = 0; j < 3; j++) tone(L, t0 + j * 0.09, 0.06, 2500 + rnd() * 1500, 0.3); } break;
    case 'drone': [55, 55.7, 82.4, 110.3].forEach((f) => tone(L, 0, dur, f, 0.3, 'sine', 1, 1)); noise(L, rnd, 0.05); lowpass(L, 800); break;
    case 'generator': tone(L, 0, dur, 50, 0.4, 'saw', 0.2, 0.2); tone(L, 0, dur, 100, 0.2, 'square', 0.2, 0.2); noise(L, rnd, 0.1); lowpass(L, 900); break;
    case 'hum': tone(L, 0, dur, 60, 0.5, 'sine', 0.2, 0.2); tone(L, 0, dur, 120, 0.3, 'sine', 0.2, 0.2); tone(L, 0, dur, 180, 0.1, 'saw', 0.2, 0.2); break;
    case 'engine': { tone(L, 0, dur, 38, 0.6, 'saw', 0.3, 0.3); noise(L, rnd, 0.2); lowpass(L, 300); for (let i = 0; i < len; i++) L[i] *= 0.8 + 0.2 * Math.sin((2 * Math.PI * i * 7) / SR); break; }
    case 'wiper': for (let t = 0; t < dur; t += 1.4) decayNoise(L, rnd, t, 0.5, 0.5, 2500); break;
    case 'fire': noise(L, rnd, 0.15); lowpass(L, 500); for (let k = 0; k < 90; k++) decayNoise(L, rnd, rnd() * dur, 0.015, 0.8, 7000); break;
    case 'murmur': for (let v = 0; v < 5; v++) babble(L, rnd, rnd() * 0.5, dur, 100 + rnd() * 120, 0.15); lowpass(L, 1500); break;
    case 'thud': decayNoise(L, rnd, 0.05, 0.35, 1, 300); tone(L, 0.05, 0.2, 90, 0.6, 'sine', 0.002, 0.15); break;
    case 'glass': for (let k = 0; k < 40; k++) { const t0 = 0.05 + rnd() * 0.8; tone(L, t0, 0.3 + rnd() * 0.6, 2000 + rnd() * 5000, 0.15, 'sine', 0.001, 0.3); } decayNoise(L, rnd, 0.05, 0.4, 0.6, 8000); break;
    case 'phone': for (let k = 0; k < 2; k++) { tone(L, k * 1.5, 0.8, 440, 0.4, 'sine'); tone(L, k * 1.5, 0.8, 480, 0.4, 'sine'); } break;
    case 'static': noise(L, rnd, 1); highpass(L, 800); for (let i = 0; i < len; i++) L[i] *= rnd() < 0.002 ? 3 : 1; break;
    case 'powerdown': { let ph = 0; for (let i = 0; i < len; i++) { const t = i / SR; const f = 220 * Math.exp(-t * 1.5); ph += f / SR; L[i] = Math.sin(2 * Math.PI * ph) * Math.exp(-t); } break; }
    case 'thunder': decayNoise(L, rnd, 0, dur, 1.5, 120); decayNoise(L, rnd, 0.02, 0.4, 0.8, 2000); break;
    case 'steps': for (let t = 0.1; t < dur; t += 0.55) decayNoise(L, rnd, t, 0.12, 1, 400); break;
    case 'metal': [211, 347, 529, 811, 1201].forEach((f) => tone(L, 0, dur, f, 0.2, 'sine', 0.002, dur * 0.9)); for (let i = 0; i < len; i++) L[i] *= Math.exp((-3 * i) / len); break;
    case 'clock': for (let t = 0; t < dur; t += 1) { decayNoise(L, rnd, t, 0.03, 1, 6000); tone(L, t, 0.04, t % 2 ? 1800 : 2200, 0.5, 'sine', 0.001, 0.03); } break;
    case 'heart': for (let t = 0; t < dur; t += 0.9) { tone(L, t, 0.12, 55, 1, 'sine', 0.005, 0.1); tone(L, t + 0.22, 0.1, 50, 0.7, 'sine', 0.005, 0.08); } break;
    case 'scream': { let ph = 0; for (let i = 0; i < len; i++) { const t = i / SR; const f = 600 + 300 * Math.sin(t * 2) + 40 * Math.sin(t * 40); ph += f / SR; L[i] = (2 * (ph % 1) - 1) * Math.min(1, t * 8) * Math.exp(-t * 0.6) * 0.6; } lowpass(L, 3000); break; }
    case 'pop': for (let k = 0; k < 6; k++) decayNoise(L, rnd, k * 0.25 + rnd() * 0.1, 0.08, 1.2, 9000); break;
    case 'rewind': { let ph = 0; for (let i = 0; i < len; i++) { const t = i / SR; const f = 200 + 1800 * (t / dur) ** 2; ph += f / SR; L[i] = Math.sin(2 * Math.PI * ph) * 0.4 * Math.min(1, (dur - t) * 2); } noise(L, rnd, 0.1); break; }
    case 'melody-folk': melody(L, rnd, dur, SCALES.folk, 294, 132, 0.4); break;
    case 'melody-waltz': melody(L, rnd, dur, SCALES.waltz, 220, 90, 0.4); break;
    case 'melody-lounge': melody(L, rnd, dur, SCALES.lounge, 262, 76, 0.35); break;
    case 'melody-skip': melody(L, rnd, dur, SCALES.folk, 330, 110, 0.4, true); break;
    case 'jingle': [0, 4, 7, 12, 7, 12].forEach((s, k) => tone(L, 0.5 + k * 0.3, 0.28, 392 * Math.pow(2, s / 12), 0.5)); babble(L, rnd, 3, 4, 140, 0.4); break;
    case 'talk-1': case 'talk-sport': case 'talk-weather': case 'talk-walkie': case 'talk-echo':
      babble(L, rnd, 0.2, dur - 0.4, recipe === 'talk-sport' ? 170 : recipe === 'talk-walkie' ? 105 : 125, 0.6);
      if (recipe === 'talk-walkie') { highpass(L, 500); lowpass(L, 2500); }
      if (recipe === 'talk-echo') { const d = Math.floor(SR * 0.33); for (let i = len - 1; i >= d; i--) L[i] += L[i - d] * 0.5; }
      break;
    case 'room': babble(L, rnd, 0.3, dur, 140, 0.2); decayNoise(L, rnd, 3, 0.3, 0.4, 7000); noise(L, rnd, 0.05); lowpass(L, 1200); break;
    case 'beacon-science': { let t = 0.3; while (t < dur - 2) t = morse(L, t, '-.- .-. ..--- ', 880, 0.07, 0.5) + 0.6; babble(L, rnd, 4, 5, 115, 0.3); break; }
    case 'countdown': for (let k = 0; k < 10; k++) tone(L, 0.3 + k * 0.85, 0.15, 660 - k * 30, 0.6); tone(L, 9.3, 0.6, 220, 0.4, 'saw'); break;
    case 'sos': { let t = 0.4; while (t < dur - 2.5) t = morse(L, t, '... --- ...  ', 700, 0.08, 0.6) + 0.5; babble(L, rnd, 1, dur - 2, 210, 0.15); break; }
    default: {
      if (recipe.startsWith('tape')) {
        // Fita: voz no canal esquerdo; pista escondida (morse/tom) no direito.
        R = new Float32Array(len);
        babble(L, rnd, 0.5, dur - 1, 120 + (hash(recipe) % 80), 0.6);
        noise(L, rnd, 0.03);
        let t = 2;
        while (t < dur - 3) t = morse(R, t, '.-.. .. ...- .. .-  ', 520 + (hash(recipe) % 300), 0.09, 0.35) + 1.5;
        noise(R, rnd, 0.03);
        lowpass(R, 2000);
      } else {
        // Receita desconhecida: tom identificável
        tone(L, 0, dur, 440, 0.3, 'sine', 0.05, 0.3);
      }
    }
  }
  const right = R ?? L.slice();
  normalize([L, right]);
  return { left: L, right, sampleRate: SR };
}

export function recipeToBuffer(ctx: BaseAudioContext, recipe: string, seconds?: number): AudioBuffer {
  const { left, right, sampleRate } = renderRecipe(recipe, seconds);
  const buf = ctx.createBuffer(2, left.length, sampleRate);
  buf.copyToChannel(left, 0);
  buf.copyToChannel(right, 1);
  return buf;
}
