import { useState } from 'react';
import { Dices, Plus } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { EvidenceStatus, NpcStatus } from '../masterState';
import { Collapse, Editable, FavButton } from '../kit';
import { MapView } from '../../../features/map/MapView';
import { mapLocations } from '../../../content/shared/map';
import { rollDie, uid } from '../../../utils/random';
import { cycleLabel, fmtRealTime } from '../../../utils/time';
import { Modal } from '../../../components/ui';
import { DiceTool } from '../../../features/dice/DiceTool';

export function NpcModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const [sel, setSel] = useState(ctx.focus ?? vault.npcs[0].id);
  const n = vault.npcs.find((x) => x.id === sel) ?? vault.npcs[0];
  const k = (f: string) => `npc:${n.id}:${f}`;
  const status = ms.npcStatus[n.id] ?? 'vivo';
  return (
    <div className="m-page">
      <h1 className="m-h1">NPCs</h1>
      <div className="tabs">
        {vault.npcs.map((x) => (
          <button key={x.id} className={`tab ${x.id === n.id ? 'active' : ''}`} onClick={() => setSel(x.id)}>
            {ctx.txt(`npc:${x.id}:name`, x.name)} <span className={`npc-dot st-${ms.npcStatus[x.id] ?? 'vivo'}`} />
          </button>
        ))}
      </div>
      <article className="m-card npc-sheet">
        <header className="row">
          <div>
            <h2 className="m-h1"><Editable ctx={ctx} k={k('name')} original={n.name} multiline={false} /></h2>
            <p className="muted">{n.age} anos · {n.occupation}</p>
          </div>
          <div className="col">
            <FavButton ctx={ctx} k={`npc:${n.name}`} />
            <select value={status} onChange={(e) => { setMs((s) => ({ ...s, npcStatus: { ...s.npcStatus, [n.id]: e.target.value as NpcStatus } })); ctx.log(`${n.name}: ${e.target.value}`); }} aria-label="Estado atual">
              <option value="vivo">Vivo</option>
              <option value="desaparecido">Desaparecido</option>
              <option value="morto">Morto</option>
            </select>
          </div>
        </header>
        <blockquote className="quote">“{ctx.txt(k('quote'), n.quote)}”</blockquote>
        <div className="m-grid-2">
          <div><h3 className="m-h3">Aparência</h3><Editable ctx={ctx} k={k('appearance')} original={n.appearance} /></div>
          <div><h3 className="m-h3">Personalidade</h3><Editable ctx={ctx} k={k('personality')} original={n.personality} /></div>
          <div><h3 className="m-h3">Maneirismos</h3><ul>{n.mannerisms.map((m) => <li key={m}>{m}</li>)}</ul></div>
          <div><h3 className="m-h3">Função</h3><p>{n.role}</p></div>
        </div>
        <section className="block block-segredo"><span className="block-kind">SEGREDO</span><Editable ctx={ctx} k={k('secrets')} original={n.secrets} /></section>
        <div className="m-grid-3">
          <div><h3 className="m-h3">Rotina</h3><ul>{n.routine.map((m) => <li key={m}>{m}</li>)}</ul></div>
          <div><h3 className="m-h3">Sabe</h3><ul>{n.knows.map((m) => <li key={m}>{m}</li>)}</ul></div>
          <div><h3 className="m-h3">Relações</h3><ul>{n.relations.map((m) => <li key={m}>{m}</li>)}</ul></div>
        </div>
        <h3 className="m-h3">Reações aos jogadores</h3>
        <Editable ctx={ctx} k={k('reactions')} original={n.reactions} />
        <h3 className="m-h3">Alterações por ciclo</h3>
        <ul className="cycle-changes">
          {n.cycleChanges.map((c) => (
            <li key={c.cycle} className={Number(c.cycle) === ms.cycle ? 'current' : ''}><strong>Ciclo {c.cycle}:</strong> {c.text}</li>
          ))}
        </ul>
        {n.id === 'livia' && (
          <label className="field">
            <span>Nível de memória de Lívia: {ms.liviaMemory}/5</span>
            <input type="range" min={0} max={5} value={ms.liviaMemory} onChange={(e) => setMs((s) => ({ ...s, liviaMemory: Number(e.target.value) }))} />
          </label>
        )}
        <h3 className="m-h3">Anotações do mestre</h3>
        <textarea className="full" rows={4} value={ms.npcNotes[n.id] ?? ''} onChange={(e) => setMs((s) => ({ ...s, npcNotes: { ...s.npcNotes, [n.id]: e.target.value } }))} />
      </article>
    </div>
  );
}

export function LocationsModule(ctx: MasterCtx) {
  const { vault } = ctx;
  const all = [...mapLocations, ...vault.hidden.hiddenLocations];
  const [sel, setSel] = useState<string | null>(ctx.focus ?? null);
  const npcName = (id: string) => vault.npcs.find((n) => n.id === id)?.name ?? id;
  const evName = (id: string) => vault.evidence.find((n) => n.id === id)?.title ?? id;
  return (
    <div className="m-page">
      <h1 className="m-h1">Locais</h1>
      <p className="muted">Versão do mestre: inclui locais ocultos (tracejados) e caminhos adicionais do ciclo 04.</p>
      <div className="locations-layout">
        <MapView master locations={all} extraPaths={vault.hidden.extraPaths} onSelect={setSel} selected={sel}
          renderDetail={(l) => {
            const s = vault.locations.find((x) => x.id === l.id);
            if (!s) return null;
            return (
              <div className="loc-secret">
                <section className="block block-segredo"><span className="block-kind">SEGREDO</span><Editable ctx={ctx} k={`loc:${l.id}`} original={s.secret} /></section>
                {s.objects.length > 0 && <p><strong>Objetos:</strong> {s.objects.join(', ')}</p>}
                {s.npcs.length > 0 && <p><strong>NPCs:</strong> {s.npcs.map(npcName).join(', ')}</p>}
                {s.evidence.length > 0 && <p><strong>Evidências:</strong> {s.evidence.map(evName).join(', ')}</p>}
                {s.tests.length > 0 && <p><strong>Testes:</strong> {s.tests.join(' · ')}</p>}
                {s.cycleChanges.length > 0 && <p><strong>Ciclos:</strong> {s.cycleChanges.join(' · ')}</p>}
              </div>
            );
          }}
        />
      </div>
    </div>
  );
}

const EV_STATUS: { id: EvidenceStatus; label: string }[] = [
  { id: 'nao', label: 'Não descoberta' },
  { id: 'disponivel', label: 'Disponível' },
  { id: 'descoberta', label: 'Descoberta' },
  { id: 'entregue', label: 'Entregue aos jogadores' },
  { id: 'interpretada', label: 'Interpretada' },
];

export function EvidenceModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const [adding, setAdding] = useState(false);
  const [draft, setDraft] = useState({ title: '', description: '', q: 'q1' });
  const evidence = [...vault.evidence, ...ms.customEvidence];
  const [hover, setHover] = useState<string | null>(null);
  return (
    <div className="m-page">
      <h1 className="m-h1">Evidências</h1>
      <p className="muted">Passe o mouse/toque numa evidência para destacar as perguntas ligadas a ela.</p>
      <div className="ev-board">
        {vault.questions.map((q) => {
          const items = evidence.filter((e) => e.questions.includes(q.id));
          const solved = items.filter((e) => ['entregue', 'interpretada'].includes(ms.evidence[e.id] ?? 'nao')).length;
          return (
            <section key={q.id} className={`m-card ev-col ${hover && evidence.find((e) => e.id === hover)?.questions.includes(q.id) ? 'linked' : ''}`}>
              <h2 className="m-h3">{q.title}</h2>
              <div className="progress"><i style={{ width: `${(solved / Math.max(1, items.length)) * 100}%` }} /></div>
              <p className="tiny muted">Pistas: {q.clues.join(' · ')}</p>
              {items.map((e) => {
                const st = ms.evidence[e.id] ?? 'nao';
                return (
                  <div key={e.id} className={`ev-card st-${st} ${hover === e.id ? 'hover' : ''}`} onMouseEnter={() => setHover(e.id)} onMouseLeave={() => setHover(null)} onFocus={() => setHover(e.id)}>
                    <strong>{e.title}</strong>
                    <p className="tiny">{e.description}</p>
                    <p className="tiny muted">Fonte: {e.source} {e.permanent ? '· permanente' : ''} · liga: {e.questions.map((x) => x.toUpperCase()).join(', ')}</p>
                    <select value={st} onChange={(ev) => { setMs((s) => ({ ...s, evidence: { ...s.evidence, [e.id]: ev.target.value as EvidenceStatus } })); ctx.log(`Evidência "${e.title}": ${ev.target.value}`); }} aria-label={`Estado de ${e.title}`}>
                      {EV_STATUS.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
                    </select>
                  </div>
                );
              })}
            </section>
          );
        })}
      </div>
      <button className="m-tbtn" onClick={() => setAdding(true)}><Plus size={14} /> Nova pista</button>
      <Collapse title="Documentos dos jogadores (arquivos administrativos e científicos)">
        {vault.hidden.documents.map((d) => (
          <div key={d.id} className="m-card"><strong>{d.title}</strong> <span className="tag tiny">{d.category}</span><p className="pre">{d.body}</p></div>
        ))}
      </Collapse>
      <Modal open={adding} onClose={() => setAdding(false)} title="Nova pista">
        <label className="field"><span>Título</span><input value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} /></label>
        <label className="field"><span>Descrição</span><textarea value={draft.description} onChange={(e) => setDraft({ ...draft, description: e.target.value })} /></label>
        <label className="field"><span>Pergunta</span><select value={draft.q} onChange={(e) => setDraft({ ...draft, q: e.target.value })}>{vault.questions.map((q) => <option key={q.id} value={q.id}>{q.title}</option>)}</select></label>
        <div className="row-end"><button className="m-tbtn gold" disabled={!draft.title} onClick={() => { setMs((s) => ({ ...s, customEvidence: [...s.customEvidence, { id: uid('ev-'), title: draft.title, description: draft.description, questions: [draft.q], source: 'Mestre', permanent: false }] })); setAdding(false); setDraft({ title: '', description: '', q: 'q1' }); }}>Adicionar</button></div>
      </Modal>
    </div>
  );
}

export function TestsModule(ctx: MasterCtx) {
  const { vault } = ctx;
  const [roll, setRoll] = useState(false);
  return (
    <div className="m-page">
      <h1 className="m-h1">Testes sugeridos</h1>
      <p className="muted">DTs são sugestões da aventura e podem ser editadas. Nenhuma pista essencial depende de uma única rolagem: em falhas, use perda de tempo, exposição a anomalia, informação incompleta ou pista alternativa.</p>
      <table className="m-table">
        <thead><tr><th>Perícia</th><th>DT</th><th>Finalidade</th><th>Em caso de falha</th><th /></tr></thead>
        <tbody>
          {vault.tests.map((t) => (
            <tr key={t.id}>
              <td><strong>{t.skill}</strong></td>
              <td><input className="dt-input" value={ctx.txt(`test:${t.id}:dt`, String(t.dt))} onChange={(e) => ctx.setOverride(`test:${t.id}:dt`, e.target.value)} aria-label={`DT de ${t.skill}`} /></td>
              <td><Editable ctx={ctx} k={`test:${t.id}:purpose`} original={t.purpose} /></td>
              <td><Editable ctx={ctx} k={`test:${t.id}:failure`} original={t.failure} /></td>
              <td><button className="m-tbtn" onClick={() => setRoll(true)}><Dices size={14} /></button></td>
            </tr>
          ))}
        </tbody>
      </table>
      <Modal open={roll} onClose={() => setRoll(false)} title="Rolagem" wide><DiceTool host={ctx.diceHost} /></Modal>
    </div>
  );
}

export function AnomaliesModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const [last, setLast] = useState<number | null>(null);
  function rollAnomaly() {
    const used = new Set(ms.anomalyHistory.map((h) => h.n));
    let n = rollDie(20);
    if (ms.anomalyNoRepeat && used.size < 20) while (used.has(n)) n = rollDie(20);
    setLast(n);
    setMs((s) => ({ ...s, anomalyHistory: [{ n, at: new Date().toISOString(), cycle: s.cycle }, ...s.anomalyHistory] }));
    ctx.log(`Anomalia ${n}: ${vault.anomalies[n - 1].text}`);
  }
  return (
    <div className="m-page">
      <h1 className="m-h1">Tabela de anomalias</h1>
      <div className="row wrap">
        <button className="m-tbtn gold big-btn" onClick={rollAnomaly}><Dices size={18} /> Rolar 1d20</button>
        <label className="check"><input type="checkbox" checked={ms.anomalyNoRepeat} onChange={(e) => setMs((s) => ({ ...s, anomalyNoRepeat: e.target.checked }))} /> Evitar repetições</label>
        <button className="m-tbtn" onClick={() => setMs((s) => ({ ...s, anomalyHistory: [] }))}>Limpar histórico</button>
      </div>
      {last && <div className="m-card anomaly-result"><span className="big">{last}</span> {ctx.txt(`anom:${last}`, vault.anomalies[last - 1].text)}</div>}
      <p className="muted">Intensidade sugerida: {vault.anomalyIntensity.map((a) => `${a.cycle}: ${a.text}`).join(' · ')}</p>
      <ol className="anomaly-list">
        {vault.anomalies.map((a) => (
          <li key={a.n} className={`${ms.anomalyHistory.some((h) => h.n === a.n) ? 'used' : ''} ${last === a.n ? 'current' : ''}`}>
            <span className="anom-n">{a.n}</span>
            <Editable ctx={ctx} k={`anom:${a.n}`} original={a.text} />
          </li>
        ))}
      </ol>
      <section className="m-card">
        <h2 className="m-h2">Histórico</h2>
        <ul className="m-list small">{ms.anomalyHistory.map((h, i) => <li key={i}>{h.n} · {cycleLabel(h.cycle)} · {fmtRealTime(h.at)}</li>)}</ul>
      </section>
    </div>
  );
}
