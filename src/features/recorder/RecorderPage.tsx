import { useEffect, useRef, useState } from 'react';
import { Bookmark, FastForward, Pause, Play, Rewind, Square, Upload } from 'lucide-react';
import type { PlayerCtx } from '../../pages/player/PlayerApp';
import type { TapeInfo } from '../../types';
import { TapePlayer, type ChannelMode } from './TapePlayer';
import { blip, importLocalAudio } from '../audio/engine';
import { Empty, toast } from '../../components/ui';

const SPEEDS = [0.5, 0.75, 1, 1.25, 1.5, 2];
const fmt = (s: number) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

export function RecorderPage(ctx: PlayerCtx) {
  const tapes = ctx.hidden.tapes.filter((t) => ctx.state.tapes.includes(t.id));
  return (
    <div className="page">
      <h1 className="page-title">Gravador</h1>
      {tapes.length === 0 ? (
        <Empty>Nenhuma fita disponível.</Empty>
      ) : (
        <Recorder
          tapes={tapes}
          marks={ctx.state.recorderMarks}
          setMarks={(id, list) => ctx.setState((s) => ({ ...s, recorderMarks: { ...s.recorderMarks, [id]: list } }))}
          mechanical={ctx.state.settings.sound}
        />
      )}
    </div>
  );
}

export function Recorder({ tapes, marks, setMarks, mechanical = true, allowImport = false, showTranscripts = false }: {
  tapes: TapeInfo[];
  marks: Record<string, number[]>;
  setMarks: (id: string, list: number[]) => void;
  mechanical?: boolean;
  allowImport?: boolean;
  showTranscripts?: boolean;
}) {
  const player = useRef<TapePlayer>(null as unknown as TapePlayer);
  if (!player.current) player.current = new TapePlayer();
  const p = player.current;
  const [tapeId, setTapeId] = useState(tapes[0]?.id ?? '');
  const [loading, setLoading] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [pos, setPos] = useState(0);
  const [rate, setRate] = useState(1);
  const [reverse, setReverse] = useState(false);
  const [channel, setChannel] = useState<ChannelMode>('stereo');
  const [lowpass, setLowpass] = useState(20000);
  const [highpass, setHighpass] = useState(20);
  const [volume, setVolume] = useState(0.9);
  const [transcript, setTranscript] = useState(showTranscripts);
  const canvas = useRef<HTMLCanvasElement>(null);
  const tape = tapes.find((t) => t.id === tapeId);

  useEffect(() => () => p.stop(), [p]);

  useEffect(() => {
    if (!tape) return;
    let alive = true;
    setLoading(true);
    setPlaying(false);
    p.load(`recordings/${tape.file}`, `tape-${tape.id}`).then(() => {
      if (!alive) return;
      setLoading(false);
      setPos(0);
    });
    p.onEnd = () => setPlaying(false);
    return () => {
      alive = false;
    };
  }, [tape, p]);

  // Contador e forma de onda
  useEffect(() => {
    let raf = 0;
    const data = new Uint8Array(1024);
    const draw = () => {
      setPos(p.position());
      const cv = canvas.current;
      const g = cv?.getContext('2d');
      if (cv && g) {
        const w = cv.width;
        const h = cv.height;
        g.fillStyle = '#0e1410';
        g.fillRect(0, 0, w, h);
        g.strokeStyle = '#3a5c48';
        g.beginPath();
        g.moveTo(0, h / 2);
        g.lineTo(w, h / 2);
        g.stroke();
        g.strokeStyle = '#9be38f';
        g.lineWidth = 2;
        g.beginPath();
        if (p.analyser && p.playing) {
          p.analyser.getByteTimeDomainData(data);
          for (let i = 0; i < data.length; i++) {
            const x = (i / data.length) * w;
            const y = (data[i] / 255) * h;
            if (i === 0) g.moveTo(x, y);
            else g.lineTo(x, y);
          }
        } else {
          g.moveTo(0, h / 2);
          g.lineTo(w, h / 2);
        }
        g.stroke();
      }
      raf = requestAnimationFrame(draw);
    };
    raf = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(raf);
  }, [p]);

  const click = () => mechanical && blip(180, 0.05, 0.2);

  function toggle() {
    click();
    if (p.playing) {
      p.pause();
      setPlaying(false);
    } else {
      p.play();
      setPlaying(true);
    }
  }

  const tapeMarks = (tape && marks[tape.id]) ?? [];

  return (
    <div className="recorder">
      <div className="tape-library" role="listbox" aria-label="Fitas">
        {tapes.map((t) => (
          <button key={t.id} role="option" aria-selected={t.id === tapeId} className={`tape-item ${t.id === tapeId ? 'active' : ''}`} onClick={() => setTapeId(t.id)}>
            <span className="tape-label">{t.label}</span>
            <span className="tape-title">{t.title}</span>
            {t.persistent && <span className="tape-flag" title="Permanece entre os ciclos">◆</span>}
          </button>
        ))}
      </div>

      <div className={`deck ${playing ? 'is-playing' : ''} ${reverse ? 'is-reverse' : ''}`}>
        <div className="cassette" aria-hidden="true">
          <div className="reel" style={{ animationDuration: `${2 / rate}s` }} />
          <div className="cassette-label">{tape?.label} — {tape?.title}</div>
          <div className="reel" style={{ animationDuration: `${2 / rate}s` }} />
        </div>
        <div className="counter" aria-live="off">
          <span>{fmt(pos)}</span>
          <span className="muted">/ {fmt(p.duration)}</span>
          {p.placeholder && <span className="tag tiny">sinal de teste</span>}
        </div>
        <canvas ref={canvas} width={600} height={90} className="wave" aria-label="Forma de onda" />
        <input
          type="range"
          className="seek"
          min={0}
          max={p.duration || 1}
          step={0.1}
          value={pos}
          onChange={(e) => p.seek(Number(e.target.value))}
          aria-label="Posição da fita"
          disabled={loading}
        />
        <div className="marks">
          {tapeMarks.map((m, i) => (
            <button key={i} className="chip" onClick={() => p.seek(m)} onDoubleClick={() => tape && setMarks(tape.id, tapeMarks.filter((_, j) => j !== i))} title="Toque para ir · toque duplo para remover">
              <Bookmark size={12} /> {fmt(m)}
            </button>
          ))}
        </div>
        <div className="deck-buttons">
          <button className="kbtn" onClick={() => { click(); p.seek(p.position() - 5); }} aria-label="Retroceder 5 segundos" disabled={loading}><Rewind size={20} /><small>5s</small></button>
          <button className="kbtn kbtn-main" onClick={toggle} aria-label={playing ? 'Pausar' : 'Reproduzir'} disabled={loading}>{playing ? <Pause size={24} /> : <Play size={24} />}</button>
          <button className="kbtn" onClick={() => { click(); p.stop(); setPlaying(false); }} aria-label="Parar" disabled={loading}><Square size={20} /></button>
          <button className="kbtn" onClick={() => { click(); p.seek(p.position() + 5); }} aria-label="Avançar 5 segundos" disabled={loading}><FastForward size={20} /><small>5s</small></button>
          <button className="kbtn" onClick={() => tape && setMarks(tape.id, [...tapeMarks, Math.round(p.position() * 10) / 10].sort((a, b) => a - b))} aria-label="Adicionar marcador" disabled={loading}><Bookmark size={20} /></button>
        </div>
      </div>

      <div className="deck-panel">
        <div className="field">
          <span>Velocidade</span>
          <div className="chips">
            {SPEEDS.map((s) => (
              <button key={s} className={`chip ${rate === s ? 'active' : ''}`} onClick={() => { setRate(s); p.restartWith(() => (p.rate = s)); }}>
                {String(s).replace('.', ',')}x
              </button>
            ))}
          </div>
        </div>
        <div className="field">
          <span>Canal</span>
          <div className="chips">
            {(['stereo', 'left', 'right'] as ChannelMode[]).map((c) => (
              <button key={c} className={`chip ${channel === c ? 'active' : ''}`} onClick={() => { setChannel(c); p.restartWith(() => (p.channel = c)); }}>
                {c === 'stereo' ? 'Estéreo' : c === 'left' ? 'Esquerdo' : 'Direito'}
              </button>
            ))}
          </div>
        </div>
        <label className="check">
          <input type="checkbox" checked={reverse} onChange={(e) => { setReverse(e.target.checked); p.restartWith(() => (p.reverse = e.target.checked)); }} /> Reprodução invertida
        </label>
        <label className="field">
          <span>Passa-baixas: {lowpass >= 20000 ? 'desligado' : `${Math.round(lowpass)} Hz`}</span>
          <input type="range" min={200} max={20000} step={50} value={lowpass} onChange={(e) => { const v = Number(e.target.value); setLowpass(v); p.lowpass = v; p.applyParams(); }} />
        </label>
        <label className="field">
          <span>Passa-altas: {highpass <= 20 ? 'desligado' : `${Math.round(highpass)} Hz`}</span>
          <input type="range" min={20} max={5000} step={10} value={highpass} onChange={(e) => { const v = Number(e.target.value); setHighpass(v); p.highpass = v; p.applyParams(); }} />
        </label>
        <label className="field">
          <span>Volume</span>
          <input type="range" min={0} max={1.5} step={0.05} value={volume} onChange={(e) => { const v = Number(e.target.value); setVolume(v); p.volume = v; p.applyParams(); }} />
        </label>
        {tape?.transcript && (
          <label className="check">
            <input type="checkbox" checked={transcript} onChange={(e) => setTranscript(e.target.checked)} /> Mostrar transcrição
          </label>
        )}
        {transcript && tape?.transcript && <blockquote className="transcript">{tape.transcript}</blockquote>}
        {allowImport && tape && (
          <label className="btn btn-outline">
            <Upload size={16} /> Importar arquivo local para {tape.label}
            <input
              type="file"
              accept="audio/*"
              hidden
              onChange={async (e) => {
                const f = e.target.files?.[0];
                if (!f) return;
                try {
                  await importLocalAudio(`recordings/${tape.file}`, f);
                  await p.load(`recordings/${tape.file}`, `tape-${tape.id}`);
                  toast('Arquivo importado (somente neste aparelho).', 'ok');
                } catch {
                  toast('Não foi possível ler este arquivo de áudio.', 'erro');
                }
              }}
            />
          </label>
        )}
      </div>
    </div>
  );
}
