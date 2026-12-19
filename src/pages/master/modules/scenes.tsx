import { useState } from 'react';
import { BookOpenText, Check, Pause, Play, Plus } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { Scene } from '../../../types';
import { Collapse, Editable, EventCode, FavButton } from '../kit';
import { soundboard } from '../../../features/audio/engine';
import { useSoundboard } from './media';
import { cycleLabel, fmtTime, CYCLE_START, fmtRealTime } from '../../../utils/time';
import { uid } from '../../../utils/random';
import { Confirm, Modal } from '../../../components/ui';
import type { TimelineStatus } from '../masterState';

const KIND_LABEL: Record<string, string> = {
  narracao: 'NARRAÇÃO', segredo: 'SEGREDO DO MESTRE', teste: 'TESTE', evento: 'EVENTO DIGITAL', audio: 'ÁUDIO', consequencia: 'CONSEQUÊNCIA', preparacao: 'PREPARAÇÃO', instrucao: 'INSTRUÇÃO AO MESTRE',
};

export function SoundButton({ ctx, id }: { ctx: MasterCtx; id: string }) {
  useSoundboard();
  const s = ctx.vault.sounds.find((x) => x.id === id);
  if (!s) return <span className="muted">Áudio {id} não encontrado</span>;
  const playing = soundboard.isPlaying(s.id);
  return (
    <button className={`m-tbtn ${playing ? 'gold' : ''}`} onClick={() => (playing ? soundboard.stop(s.id, ctx.ms.sound.fade) : soundboard.play(s.id, s.file, s.recipe, { loop: s.loop, volume: ctx.ms.sound.volumes[s.id] ?? s.volume, fadeIn: s.loop ? ctx.ms.sound.fade : 0 }))}>
      {playing ? <Pause size={14} /> : <Play size={14} />} {s.name}
    </button>
  );
}

export function SceneModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const all = [...vault.scenes, ...ms.customScenes];
  const scene = all.find((s) => s.id === (ctx.focus && all.some((x) => x.id === ctx.focus) ? ctx.focus : ms.sceneId)) ?? all[0];
  const [creating, setCreating] = useState(false);
  const done = ms.completedScenes.includes(scene.id);
  const npcName = (id: string) => vault.npcs.find((n) => n.id === id)?.name ?? id;
  const evName = (id: string) => vault.evidence.find((n) => n.id === id)?.title ?? id;
  const k = (f: string) => `scene:${scene.id}:${f}`;
  return (
    <div className="m-page scene-layout">
      <aside className="scene-list">
        {all.map((s) => (
          <button key={s.id} className={`m-nav ${s.id === scene.id ? 'active' : ''}`} onClick={() => { setMs((st) => ({ ...st, sceneId: s.id })); ctx.go('cena', s.id); }}>
            {ms.completedScenes.includes(s.id) ? <Check size={14} /> : <span className="dot" />} <span className="muted tiny">{s.time}</span> {s.title}
          </button>
        ))}
        <button className="m-tbtn" onClick={() => setCreating(true)}><Plus size={14} /> Cena personalizada</button>
      </aside>
      <article className="scene-detail">
        <header className="scene-head">
          <div>
            <p className="m-label">{scene.time} · {scene.duration} · Ciclos: {scene.cycles} · {scene.location}</p>
            <h1 className="m-h1">{ctx.txt(k('title'), scene.title)}</h1>
            <p className="muted">Objetivo: {ctx.txt(k('goal'), scene.goal)}</p>
            {scene.npcs.length > 0 && <p className="tiny">NPCs: {scene.npcs.map(npcName).join(', ')}</p>}
          </div>
          <div className="col">
            <FavButton ctx={ctx} k={`cena:${scene.title}`} />
            <button className={`m-tbtn ${ms.sceneId === scene.id ? 'gold' : ''}`} onClick={() => setMs((s) => ({ ...s, sceneId: scene.id }))}>{ms.sceneId === scene.id ? 'Cena atual' : 'Tornar atual'}</button>
            <button className={`m-tbtn ${done ? 'ok' : ''}`} onClick={() => { setMs((s) => ({ ...s, completedScenes: done ? s.completedScenes.filter((x) => x !== scene.id) : [...s.completedScenes, scene.id] })); if (!done) ctx.log(`Cena concluída: ${scene.title}`); }}>
              <Check size={14} /> {done ? 'Concluída' : 'Marcar concluída'}
            </button>
          </div>
        </header>
        {scene.blocks.map((b, i) => (
          <section key={i} className={`m-card block block-${b.kind}`}>
            <div className="block-head">
              <span className="block-kind">{KIND_LABEL[b.kind]}</span>
              {b.kind === 'narracao' && <button className="m-tbtn" onClick={() => ctx.read(scene.title, ctx.txt(k(`b${i}`), b.text))}><BookOpenText size={14} /> Modo leitura</button>}
              {b.kind === 'evento' && b.ref && <EventCode code={b.ref} name={vault.events.find((e) => e.code === b.ref)?.name} />}
              {b.kind === 'audio' && b.ref && <SoundButton ctx={ctx} id={b.ref} />}
            </div>
            {b.kind === 'audio' ? <p>{b.text}</p> : <Editable ctx={ctx} k={k(`b${i}`)} original={b.text} readTitle={b.kind === 'narracao' ? scene.title : undefined} />}
          </section>
        ))}
        {scene.actions.length > 0 && <section className="m-card"><h2 className="m-h2">Ações possíveis</h2><ul>{scene.actions.map((a) => <li key={a}>{a}</li>)}</ul></section>}
        <div className="m-grid-2">
          <section className="m-card block block-consequencia"><span className="block-kind">SUCESSO</span><Editable ctx={ctx} k={k('success')} original={scene.success} /></section>
          <section className="m-card block block-consequencia"><span className="block-kind">FALHA</span><Editable ctx={ctx} k={k('failure')} original={scene.failure} /></section>
        </div>
        {scene.evidence.length > 0 && <p><strong>Evidências:</strong> {scene.evidence.map(evName).join(' · ')}</p>}
        {scene.events.length > 0 && <div className="row wrap"><strong>Eventos:</strong> {scene.events.map((c) => <EventCode key={c} code={c} compact />)}</div>}
        {scene.audio.length > 0 && <div className="row wrap"><strong>Áudios:</strong> {scene.audio.map((a) => <SoundButton key={a} ctx={ctx} id={a} />)}</div>}
        {scene.next.length > 0 && <div className="row wrap"><strong>Próximas cenas:</strong> {scene.next.map((n) => <button key={n} className="m-tbtn" onClick={() => { setMs((s) => ({ ...s, sceneId: n })); ctx.go('cena', n); }}>{all.find((s) => s.id === n)?.title}</button>)}</div>}
        <section className="m-card">
          <h2 className="m-h2">Observações livres</h2>
          <textarea className="full" rows={4} value={ctx.txt(k('notes'), scene.notes)} onChange={(e) => ctx.setOverride(k('notes'), e.target.value)} />
        </section>
      </article>
      <NewSceneModal open={creating} onClose={() => setCreating(false)} onCreate={(s) => { setMs((st) => ({ ...st, customScenes: [...st.customScenes, s], sceneId: s.id })); ctx.go('cena', s.id); }} />
    </div>
  );
}

function NewSceneModal({ open, onClose, onCreate }: { open: boolean; onClose: () => void; onCreate: (s: Scene) => void }) {
  const [f, setF] = useState({ title: '', time: '', location: '', goal: '', narration: '', secret: '' });
  const set = (k: keyof typeof f) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => setF({ ...f, [k]: e.target.value });
  return (
    <Modal open={open} onClose={onClose} title="Nova cena personalizada" wide>
      <div className="form-grid">
        <label className="field"><span>Título</span><input value={f.title} onChange={set('title')} /></label>
        <label className="field"><span>Horário</span><input value={f.time} onChange={set('time')} placeholder="21h00" /></label>
        <label className="field"><span>Local</span><input value={f.location} onChange={set('location')} /></label>
        <label className="field"><span>Objetivo</span><input value={f.goal} onChange={set('goal')} /></label>
        <label className="field wide"><span>Narração</span><textarea rows={5} value={f.narration} onChange={set('narration')} /></label>
        <label className="field wide"><span>Segredo do mestre</span><textarea rows={3} value={f.secret} onChange={set('secret')} /></label>
      </div>
      <div className="row-end">
        <button className="m-tbtn gold" disabled={!f.title} onClick={() => {
          onCreate({ id: uid('cena-'), title: f.title, time: f.time, duration: '—', cycles: 'Personalizada', location: f.location, npcs: [], goal: f.goal, blocks: [{ kind: 'narracao', text: f.narration }, { kind: 'segredo', text: f.secret }], actions: [], success: '', failure: '', evidence: [], audio: [], events: [], next: [], notes: '' });
          onClose();
        }}>Criar cena</button>
      </div>
    </Modal>
  );
}

const STATUS: { id: TimelineStatus; label: string }[] = [
  { id: 'previsto', label: 'Previsto' },
  { id: 'ocorrido', label: 'Ocorrido' },
  { id: 'antecipado', label: 'Antecipado' },
  { id: 'atrasado', label: 'Atrasado' },
  { id: 'cancelado', label: 'Cancelado' },
];

export function TimelineModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  return (
    <div className="m-page">
      <h1 className="m-h1">Linha do tempo</h1>
      <p className="muted">Horário atual: <strong>{fmtTime(ms.time)}</strong>. Altere, antecipe, atrase ou cancele acontecimentos conforme as ações dos jogadores.</p>
      <ol className="timeline">
        {vault.timeline.map((t) => {
          const st = ms.timeline[t.id] ?? { status: 'previsto' as TimelineStatus };
          const past = t.minutes < ms.time;
          return (
            <li key={t.id} id={t.id} className={`tl-item st-${st.status} ${past ? 'past' : ''} ${ctx.focus === t.id ? 'focused' : ''}`}>
              <div className="tl-time">
                <input value={st.time ?? t.time} onChange={(e) => setMs((s) => ({ ...s, timeline: { ...s.timeline, [t.id]: { ...st, time: e.target.value } } }))} aria-label={`Horário de ${t.title}`} />
                <button className="m-tbtn" onClick={() => setMs((s) => ({ ...s, time: t.minutes }))} title="Ir para este horário">ir</button>
              </div>
              <div className="tl-body">
                <strong>{t.title}</strong> <span className="muted">· {t.location}</span>
                <Editable ctx={ctx} k={`tl:${t.id}`} original={t.detail} />
              </div>
              <select value={st.status} onChange={(e) => { setMs((s) => ({ ...s, timeline: { ...s.timeline, [t.id]: { ...st, status: e.target.value as TimelineStatus } } })); if (e.target.value === 'ocorrido') ctx.log(`${t.time} ${t.title}`); }} aria-label="Estado">
                {STATUS.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
              </select>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

export function CyclesModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const [confirm, setConfirm] = useState<number | null>(null);
  function setCycle(c: number) {
    setMs((s) => ({ ...s, cycle: c, time: CYCLE_START, timeline: {}, cycleLog: [{ cycle: c, at: new Date().toISOString(), note: '' }, ...s.cycleLog] }));
    ctx.log(`Ciclo alterado para ${cycleLabel(c)}`);
  }
  return (
    <div className="m-page">
      <h1 className="m-h1">Gerenciador de ciclos</h1>
      <div className="row wrap">
        <button className="m-tbtn" disabled={ms.cycle <= 1} onClick={() => setConfirm(ms.cycle - 1)}>← Voltar ciclo</button>
        <strong className="big">{cycleLabel(ms.cycle)}</strong>
        <button className="m-tbtn gold" disabled={ms.cycle >= 6} onClick={() => setConfirm(ms.cycle + 1)}>Avançar ciclo →</button>
      </div>
      <p className="muted">Avançar o ciclo aqui reinicia o horário para 17h40 e limpa os estados da linha do tempo NESTE painel. Os celulares só mudam ao receber o código do ciclo (ou o link de sincronização).</p>
      <div className="m-grid-2">
        {vault.cycles.map((c) => (
          <section key={c.cycle} className={`m-card cycle-card ${c.cycle === ms.cycle ? 'current' : ''}`}>
            <div className="row">
              <h2 className="m-h2">{cycleLabel(c.cycle)} — {c.name}</h2>
              {c.cycle !== ms.cycle && <button className="m-tbtn" onClick={() => setConfirm(c.cycle)}>Ir para</button>}
            </div>
            <p>{c.summary}</p>
            <p className="tiny">Anomalias sugeridas: {c.anomalies || '—'}</p>
            {c.code ? <EventCode code={c.code} name={`Ativar ${cycleLabel(c.cycle)}`} /> : <span className="tiny muted">Estado inicial (sem código)</span>}
          </section>
        ))}
      </div>
      <Collapse title="Regras do loop" open>
        <Editable ctx={ctx} k="story:regras" original={vault.rules[0].body} />
        <p><strong>Recuperação:</strong> {ms.recovery}</p>
      </Collapse>
      <section className="m-card">
        <h2 className="m-h2">Histórico de ciclos</h2>
        <ul className="m-list small">{ms.cycleLog.map((l, i) => <li key={i}>{cycleLabel(l.cycle)} · {fmtRealTime(l.at)}</li>)}</ul>
      </section>
      <Confirm open={confirm != null} onClose={() => setConfirm(null)} title="Mudar de ciclo?" text={`Ir para ${confirm != null ? cycleLabel(confirm) : ''}. O horário volta a 17h40 neste painel.`} onConfirm={() => confirm != null && setCycle(confirm)} />
    </div>
  );
}
