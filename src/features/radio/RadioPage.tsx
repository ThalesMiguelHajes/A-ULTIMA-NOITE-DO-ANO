import { useEffect, useRef, useState } from 'react';
import { ChevronsLeft, ChevronsRight, ChevronLeft, ChevronRight, Power, Star, Trash2 } from 'lucide-react';
import type { PlayerCtx } from '../../pages/player/PlayerApp';
import { RADIO_MAX, RADIO_MIN } from '../../content/shared/radio';
import { RadioEngine } from './RadioEngine';
import { clampFreq, signalBars, tune } from './radioMath';
import { toast } from '../../components/ui';

/** Receptor portátil de rádio com sintonia contínua e estática procedural. */
export function RadioPage(ctx: PlayerCtx) {
  const { state, setState } = ctx;
  const engine = useRef<RadioEngine | null>(null);
  const [on, setOn] = useState(false);
  const [freq, setFreqState] = useState(state.radio.freq);
  const [volume, setVolume] = useState(state.radio.volume);
  const [favName, setFavName] = useState('');
  const dialRef = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; f: number } | null>(null);

  if (!engine.current) engine.current = new RadioEngine();
  const eng = engine.current;
  eng.cycle = state.cycle;

  useEffect(() => () => eng.stop(), [eng]);

  // Salva última frequência (com atraso para não gravar a cada pixel)
  useEffect(() => {
    const t = setTimeout(() => setState((s) => (s.radio.freq === freq && s.radio.volume === volume ? s : { ...s, radio: { ...s.radio, freq, volume } })), 400);
    return () => clearTimeout(t);
  }, [freq, volume, setState]);

  const setFreq = (f: number) => {
    const c = clampFreq(f);
    setFreqState(c);
    eng.setFreq(c);
  };

  function toggle() {
    if (on) {
      eng.stop();
      setOn(false);
    } else {
      eng.freq = freq;
      eng.volume = volume;
      eng.start();
      setOn(true);
    }
  }

  const info = tune(freq, state.cycle);
  const bars = on ? signalBars(info.strongest) : 0;
  const favs = state.radio.favorites;
  const isFav = favs.some((f) => Math.abs(f.freq - freq) < 0.001);

  function onPointerDown(e: React.PointerEvent) {
    (e.target as HTMLElement).setPointerCapture?.(e.pointerId);
    drag.current = { x: e.clientX, f: freq };
  }
  function onPointerMove(e: React.PointerEvent) {
    if (!drag.current) return;
    const dx = e.clientX - drag.current.x;
    // 1 px ≈ 0,01 MHz (arraste fino)
    setFreq(drag.current.f + dx * 0.01);
  }
  function onPointerUp() {
    drag.current = null;
  }

  const pct = ((freq - RADIO_MIN) / (RADIO_MAX - RADIO_MIN)) * 100;
  const ticks = Array.from({ length: 21 }, (_, i) => RADIO_MIN + i * ((RADIO_MAX - RADIO_MIN) / 20));

  return (
    <div className="page radio-page">
      <h1 className="page-title">Rádio</h1>
      <div className={`radio-body ${on ? 'is-on' : ''}`}>
        <div className="radio-top">
          <div className="radio-antenna" aria-hidden="true" />
          <span className="radio-model">VDC · RX-77 · FM</span>
          <button className={`radio-power ${on ? 'on' : ''}`} onClick={toggle} aria-pressed={on} aria-label={on ? 'Desligar rádio' : 'Ligar rádio'}>
            <Power size={20} />
          </button>
        </div>
        <div className="radio-lcd" aria-live="polite">
          <div className="lcd-row">
            <span className="lcd-freq">{on ? freq.toFixed(2) : '---.--'}</span>
            <span className="lcd-unit">MHz</span>
          </div>
          <div className="lcd-row small">
            <span className="lcd-bars" aria-label={`Sinal ${bars} de 5`}>
              {[1, 2, 3, 4, 5].map((b) => <i key={b} className={b <= bars ? 'on' : ''} style={{ height: 4 + b * 3 }} />)}
            </span>
            <span>{on ? (isFav ? '★ ' + (favs.find((f) => Math.abs(f.freq - freq) < 0.001)?.name ?? '') : info.strongest > 0.6 ? 'ESTÉREO' : info.strongest > 0.15 ? 'SINAL FRACO' : 'SEM SINAL') : ''}</span>
            <span>VOL {Math.round(volume * 10)}</span>
          </div>
        </div>
        <div
          className="radio-dial"
          ref={dialRef}
          onPointerDown={onPointerDown}
          onPointerMove={onPointerMove}
          onPointerUp={onPointerUp}
          onPointerCancel={onPointerUp}
          role="slider"
          tabIndex={0}
          aria-label="Sintonia"
          aria-valuemin={RADIO_MIN}
          aria-valuemax={RADIO_MAX}
          aria-valuenow={freq}
          aria-valuetext={`${freq.toFixed(2)} megahertz`}
          onKeyDown={(e) => {
            const step = e.shiftKey ? 0.1 : 0.01;
            if (e.key === 'ArrowRight' || e.key === 'ArrowUp') { setFreq(freq + step); e.preventDefault(); }
            if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') { setFreq(freq - step); e.preventDefault(); }
            if (e.key === 'PageUp') setFreq(freq + 1);
            if (e.key === 'PageDown') setFreq(freq - 1);
          }}
        >
          <div className="dial-scale">
            {ticks.map((t, i) => (
              <span key={i} className={`dial-tick ${i % 4 === 0 ? 'major' : ''}`} style={{ left: `${(i / 20) * 100}%` }}>
                {i % 4 === 0 && <em>{Math.round(t)}</em>}
              </span>
            ))}
            <span className="dial-needle" style={{ left: `${pct}%` }} />
          </div>
          <p className="dial-hint">Arraste para sintonizar</p>
        </div>
        <div className="radio-grille" aria-hidden="true" />
        <div className="radio-controls">
          <button className="rbtn" onClick={() => setFreq(freq - 1)} aria-label="Diminuir 1,00 MHz"><ChevronsLeft size={18} /><small>1,00</small></button>
          <button className="rbtn" onClick={() => setFreq(freq - 0.1)} aria-label="Diminuir 0,10 MHz"><ChevronLeft size={18} /><small>0,10</small></button>
          <button className="rbtn" onClick={() => setFreq(freq - 0.01)} aria-label="Diminuir 0,01 MHz">−<small>0,01</small></button>
          <button className="rbtn" onClick={() => setFreq(freq + 0.01)} aria-label="Aumentar 0,01 MHz">+<small>0,01</small></button>
          <button className="rbtn" onClick={() => setFreq(freq + 0.1)} aria-label="Aumentar 0,10 MHz"><ChevronRight size={18} /><small>0,10</small></button>
          <button className="rbtn" onClick={() => setFreq(freq + 1)} aria-label="Aumentar 1,00 MHz"><ChevronsRight size={18} /><small>1,00</small></button>
        </div>
        <label className="radio-volume">
          <span>Volume</span>
          <input
            type="range"
            min={0}
            max={1}
            step={0.05}
            value={volume}
            onChange={(e) => {
              const v = Number(e.target.value);
              setVolume(v);
              eng.setVolume(v);
            }}
            aria-label="Volume"
          />
        </label>
      </div>

      <section className="radio-favs">
        <h2 className="section-title">Frequências salvas</h2>
        <div className="row">
          <input className="grow" value={favName} onChange={(e) => setFavName(e.target.value.slice(0, 24))} placeholder={`Nome para ${freq.toFixed(2)}`} aria-label="Nome da frequência favorita" />
          <button
            className="btn btn-outline"
            onClick={() => {
              const name = favName.trim() || `${freq.toFixed(2)} MHz`;
              setState((s) => ({ ...s, radio: { ...s.radio, favorites: [...s.radio.favorites.filter((f) => Math.abs(f.freq - freq) > 0.001), { freq, name }].sort((a, b) => a.freq - b.freq) } }));
              setFavName('');
              toast('Frequência salva.', 'ok');
            }}
          >
            <Star size={16} /> Salvar
          </button>
        </div>
        {favs.length === 0 && <p className="muted tiny">Nenhuma frequência salva ainda.</p>}
        <ul className="fav-list">
          {favs.map((f) => (
            <li key={f.freq}>
              <button className="link-btn" onClick={() => setFreq(f.freq)}>
                <strong>{f.freq.toFixed(2)}</strong> {f.name}
              </button>
              <button className="icon-btn" aria-label={`Remover ${f.name}`} onClick={() => setState((s) => ({ ...s, radio: { ...s.radio, favorites: s.radio.favorites.filter((x) => x.freq !== f.freq) } }))}>
                <Trash2 size={16} />
              </button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
