import { useEffect, useReducer, useRef, useState } from 'react';
import { Pause, Play, Repeat, Square, Star, Upload, VolumeX } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { SoundDef } from '../../../types';
import { Collapse, Editable } from '../kit';
import { getCtx, hasImported, importLocalAudio, loadAudio, soundboard } from '../../../features/audio/engine';
import { stations } from '../../../content/shared/radio';
import { Recorder } from '../../../features/recorder/RecorderPage';
import { toast } from '../../../components/ui';

/** Re-renderiza quando o soundboard muda. */
export function useSoundboard() {
  const [, force] = useReducer((x: number) => x + 1, 0);
  useEffect(() => {
    const un = soundboard.subscribe(force);
    return () => {
      un();
    };
  }, []);
}

function usePlaceholderCheck(paths: { key: string; path: string; recipe: string }[]) {
  const [missing, setMissing] = useState<Record<string, boolean>>({});
  const [checked, setChecked] = useState(false);
  const check = async () => {
    const out: Record<string, boolean> = {};
    for (const p of paths) out[p.key] = (await loadAudio(p.path, p.recipe)).placeholder;
    setMissing(out);
    setChecked(true);
  };
  return { missing, checked, check };
}

export function RadioModule(ctx: MasterCtx) {
  const { vault } = ctx;
  useSoundboard();
  const { missing, checked, check } = usePlaceholderCheck(stations.map((s) => ({ key: s.file, path: `radio/${s.file}`, recipe: s.recipe })));
  return (
    <div className="m-page">
      <h1 className="m-h1">Rádio — referência do mestre</h1>
      <p className="muted">Todas as frequências existem desde o desbloqueio (847291). Os jogadores não veem esta lista. Arquivos em <code>public/assets/audio/radio/</code>.</p>
      <button className="m-tbtn" onClick={check}>Verificar arquivos</button>
      <table className="m-table">
        <thead><tr><th>MHz</th><th>Transmissão</th><th>Arquivo</th><th>Faixa</th><th>Pista</th><th /></tr></thead>
        <tbody>
          {vault.radio.map((r) => {
            const st = stations.find((s) => s.freq.toFixed(2) === r.freq)!;
            const id = `radio-${r.freq}`;
            const playing = soundboard.isPlaying(id);
            return (
              <tr key={r.freq} className={ctx.focus === r.freq ? 'focused' : ''}>
                <td><strong>{r.freq}</strong></td>
                <td>{r.title}<div className="tiny muted">{r.cycles}</div></td>
                <td><code className="tiny">{r.file}</code>{checked && (missing[r.file] ? <span className="tag tiny warn">placeholder</span> : <span className="tag tiny ok">ok</span>)}</td>
                <td className="tiny">±{st.width.toFixed(2)} · pot. {st.power}{st.minCycle ? ` · ciclo ≥ ${st.minCycle}` : ''}</td>
                <td className="tiny">{r.clue}</td>
                <td>
                  <button className={`m-tbtn ${playing ? 'gold' : ''}`} onClick={() => (playing ? soundboard.stop(id) : soundboard.play(id, `radio/${st.file}`, st.recipe, { loop: true, volume: 0.8 }))}>
                    {playing ? <Pause size={14} /> : <Play size={14} />}
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <h2 className="m-h2">Roteiros das transmissões</h2>
      {vault.radio.filter((r) => r.script !== '—').map((r) => (
        <Collapse key={r.freq} title={`${r.freq} MHz — ${r.title}`} open={ctx.focus === r.freq}>
          <p className="muted">{r.description}</p>
          <Editable ctx={ctx} k={`radio:${r.freq}`} original={r.script} readTitle={`${r.freq} MHz`} />
        </Collapse>
      ))}
    </div>
  );
}

export function RecordingsModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  return (
    <div className="m-page">
      <h1 className="m-h1">Gravações</h1>
      <p className="muted">Fitas em <code>public/assets/audio/recordings/</code>. ◆ = permanece entre os ciclos. Arquivos importados localmente servem apenas para testar neste aparelho e não são enviados aos jogadores.</p>
      <Recorder tapes={vault.tapes} marks={ms.tapeMarks} setMarks={(id, list) => setMs((s) => ({ ...s, tapeMarks: { ...s.tapeMarks, [id]: list } }))} allowImport showTranscripts />
      <h2 className="m-h2">Transcrições</h2>
      {vault.tapes.map((t) => (
        <Collapse key={t.id} title={`${t.label} — ${t.title} (${t.file})`} open={ctx.focus === t.id}>
          <Editable ctx={ctx} k={`tape:${t.id}`} original={t.transcript ?? ''} readTitle={t.label} />
        </Collapse>
      ))}
    </div>
  );
}

const CATS: { id: SoundDef['category']; label: string }[] = [
  { id: 'ambiente', label: 'Ambientes' },
  { id: 'efeito', label: 'Efeitos' },
];

export function SoundboardModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  useSoundboard();
  const [unlocked, setUnlocked] = useState(false);
  const [missing, setMissing] = useState<Record<string, boolean>>({});
  const [bindFor, setBindFor] = useState<string | null>(null);
  const sounds = vault.sounds;
  const vol = (s: SoundDef) => ms.sound.volumes[s.id] ?? s.volume;

  const play = async (s: SoundDef, loopOverride?: boolean) => {
    const r = await soundboard.play(s.id, s.file, s.recipe, { loop: loopOverride ?? s.loop, volume: vol(s), fadeIn: s.loop ? ms.sound.fade : 0 });
    setMissing((m) => ({ ...m, [s.id]: r.placeholder }));
  };
  const toggle = (s: SoundDef) => (soundboard.isPlaying(s.id) ? soundboard.stop(s.id, s.loop ? ms.sound.fade : 0) : void play(s));

  useEffect(() => {
    soundboard.setMasterVolume(ms.sound.master);
  }, [ms.sound.master]);

  // Atalhos configuráveis
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement).tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || e.ctrlKey || e.metaKey || e.altKey) return;
      if (bindFor) {
        e.preventDefault();
        const key = e.key.toLowerCase();
        setMs((s) => ({ ...s, sound: { ...s.sound, shortcuts: { ...Object.fromEntries(Object.entries(s.sound.shortcuts).filter(([, v]) => v !== key)), [bindFor]: key } } }));
        setBindFor(null);
        return;
      }
      if (e.key === 'Escape') soundboard.stopAll(ms.sound.fade);
      const id = Object.entries(ms.sound.shortcuts).find(([, v]) => v === e.key.toLowerCase())?.[0];
      const s = sounds.find((x) => x.id === id);
      if (s) toggle(s);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  });

  const favs = sounds.filter((s) => ms.sound.favorites.includes(s.id));
  const card = (s: SoundDef) => {
    const playing = soundboard.isPlaying(s.id);
    const fav = ms.sound.favorites.includes(s.id);
    return (
      <div key={s.id} className={`sb-card ${playing ? 'playing' : ''}`}>
        <button className="sb-main" onClick={() => toggle(s)} aria-pressed={playing}>
          {playing ? <Pause size={18} /> : <Play size={18} />}
          <span>{s.name}</span>
          {s.loop && <Repeat size={12} className="muted" />}
        </button>
        <input type="range" min={0} max={1} step={0.05} value={vol(s)} aria-label={`Volume de ${s.name}`} onChange={(e) => { const v = Number(e.target.value); setMs((st) => ({ ...st, sound: { ...st.sound, volumes: { ...st.sound.volumes, [s.id]: v } } })); soundboard.setVolume(s.id, v); }} />
        <div className="sb-tools">
          <button className={`icon-btn fav ${fav ? 'on' : ''}`} onClick={() => setMs((st) => ({ ...st, sound: { ...st.sound, favorites: fav ? st.sound.favorites.filter((x) => x !== s.id) : [...st.sound.favorites, s.id] } }))} aria-label="Favoritar"><Star size={13} /></button>
          <button className="icon-btn" onClick={() => play(s, !s.loop)} title={s.loop ? 'Tocar uma vez' : 'Tocar em loop'}><Repeat size={13} /></button>
          <button className={`m-kbd ${bindFor === s.id ? 'binding' : ''}`} onClick={() => setBindFor(bindFor === s.id ? null : s.id)} title="Definir atalho de teclado">{bindFor === s.id ? '…' : ms.sound.shortcuts[s.id]?.toUpperCase() ?? '+'}</button>
          <label className="icon-btn" title="Importar arquivo local para teste">
            <Upload size={13} />
            <input type="file" accept="audio/*" hidden onChange={async (e) => { const f = e.target.files?.[0]; if (!f) return; try { await importLocalAudio(s.file, f); setMissing((m) => ({ ...m, [s.id]: false })); toast('Importado (somente neste aparelho).', 'ok'); } catch { toast('Arquivo de áudio inválido.', 'erro'); } }} />
          </label>
          {missing[s.id] && !hasImported(s.file) && <span className="tag tiny warn" title={`Arquivo ausente: ${s.file}`}>placeholder</span>}
        </div>
      </div>
    );
  };

  return (
    <div className="m-page">
      <h1 className="m-h1">Biblioteca de efeitos</h1>
      {!unlocked && (
        <div className="m-card warn-card">
          O navegador só libera áudio depois de uma interação. <button className="m-tbtn gold" onClick={() => { getCtx(); setUnlocked(true); toast('Áudio liberado.', 'ok'); }}>Testar som / liberar áudio</button>
        </div>
      )}
      <div className="row wrap sb-top">
        <label className="field inline"><span>Volume geral</span><input type="range" min={0} max={1} step={0.05} value={ms.sound.master} onChange={(e) => setMs((s) => ({ ...s, sound: { ...s.sound, master: Number(e.target.value) } }))} /></label>
        <label className="field inline"><span>Fade (s)</span><input type="number" min={0} max={10} step={0.5} value={ms.sound.fade} onChange={(e) => setMs((s) => ({ ...s, sound: { ...s.sound, fade: Number(e.target.value) } }))} /></label>
        <button className="m-tbtn danger" onClick={() => soundboard.stopAll(ms.sound.fade)}><VolumeX size={14} /> Parar todos (Esc)</button>
        <span className="muted tiny">Tocando: {soundboard.playingIds().length}</span>
      </div>
      <RestartSequence ctx={ctx} />
      {favs.length > 0 && (<><h2 className="m-h2">Favoritos</h2><div className="sb-grid">{favs.map(card)}</div></>)}
      {CATS.map((c) => (
        <section key={c.id}>
          <h2 className="m-h2">{c.label}</h2>
          <div className="sb-grid">{sounds.filter((s) => s.category === c.id).map(card)}</div>
        </section>
      ))}
      <section>
        <h2 className="m-h2">Gravações</h2>
        <div className="sb-grid">
          {sounds.filter((s) => s.category === 'gravacao').map(card)}
          {vault.tapes.map((t) => card({ id: `tape-${t.id}`, name: `${t.label} — ${t.title}`, category: 'gravacao', file: `recordings/${t.file}`, loop: false, volume: 0.9, recipe: `tape-${t.id}` }))}
          {stations.map((s) => card({ id: `radio-${s.freq.toFixed(2)}`, name: `Rádio ${s.freq.toFixed(2)}`, category: 'gravacao', file: `radio/${s.file}`, loop: true, volume: 0.8, recipe: s.recipe }))}
        </div>
      </section>
      <p className="tiny muted">Arquivos ausentes usam placeholders sonoros procedurais. Nada toca automaticamente sem um clique.</p>
    </div>
  );
}

const STEPS = ['Interromper ambientes', 'Silêncio programado', 'Efeito de morte (grito + lâmpadas)', 'Iniciar chuva fina', 'Iniciar motor do carro', 'Exibir narração inicial'];

/** Sequência REINÍCIO: manual por etapas ou automática após clique do mestre. */
function RestartSequence({ ctx }: { ctx: MasterCtx }) {
  const [step, setStep] = useState(0);
  const [auto, setAuto] = useState(false);
  const [silence, setSilence] = useState(4);
  const timers = useRef<number[]>([]);
  const sound = (id: string) => ctx.vault.sounds.find((s) => s.id === id)!;
  const fade = ctx.ms.sound.fade;

  async function run(i: number) {
    switch (i) {
      case 0: soundboard.stopAll(1.2); break;
      case 1: break;
      case 2: { const g = sound('fx-grito'); const p = sound('fx-lampadas'); await soundboard.play(g.id, g.file, g.recipe, { loop: false, volume: 0.7 }); setTimeout(() => void soundboard.play(p.id, p.file, p.recipe, { loop: false, volume: 0.7 }), 900); break; }
      case 3: { const r = sound('amb-chuva-fina'); await soundboard.play(r.id, r.file, r.recipe, { loop: true, volume: 0.6, fadeIn: fade * 2 }); break; }
      case 4: { const m = sound('amb-motor'); await soundboard.play(m.id, m.file, m.recipe, { loop: true, volume: 0.5, fadeIn: fade * 2 }); break; }
      case 5: { const n = ctx.vault.narrations.find((x) => x.id === 'abertura')!; ctx.read(n.title, ctx.txt(`narr:${n.id}`, n.body)); break; }
    }
    setStep(i + 1);
  }

  function runAuto() {
    timers.current.forEach(clearTimeout);
    setAuto(true);
    const delays = [0, 1.5, 1.5 + silence, 1.5 + silence + 4, 1.5 + silence + 6, 1.5 + silence + 9];
    timers.current = delays.map((d, i) => window.setTimeout(() => { void run(i); if (i === 5) setAuto(false); }, d * 1000));
    setStep(0);
  }
  useEffect(() => () => timers.current.forEach(clearTimeout), []);

  return (
    <section className="m-card restart">
      <h2 className="m-h2">Sequência REINÍCIO</h2>
      <ol className="restart-steps">
        {STEPS.map((s, i) => (
          <li key={i} className={i < step ? 'done' : i === step ? 'next' : ''}>
            {s}{i === 1 && <> — <input type="number" min={0} max={30} value={silence} onChange={(e) => setSilence(Number(e.target.value))} className="dt-input" aria-label="Segundos de silêncio" /> s</>}
          </li>
        ))}
      </ol>
      <div className="row wrap">
        <button className="m-tbtn gold" onClick={() => void run(step)} disabled={step >= STEPS.length || auto}>Executar etapa {Math.min(step + 1, STEPS.length)}</button>
        <button className="m-tbtn" onClick={runAuto} disabled={auto}>Execução automática</button>
        <button className="m-tbtn" onClick={() => { timers.current.forEach(clearTimeout); setAuto(false); setStep(0); }}><Square size={14} /> Reiniciar sequência</button>
      </div>
    </section>
  );
}
