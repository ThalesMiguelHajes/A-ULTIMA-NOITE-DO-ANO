// NPCs (rotinas) · Grupos · Pistas · Procedimento e finais · Personagens · Histórico de ciclos
import { useState } from 'react';
import { AlertTriangle, ArrowLeftRight, Check, Lock, Plus, Trash2 } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import { NpcModule } from '../modules/world';
import { emptySheet, type CharacterSheet } from '../masterState';
import { PLAYER_IDS, type PlayerId } from '../../../types';
import { fmtRealTime, fmtTime, parseTime } from '../../../utils/time';
import { uid } from '../../../utils/random';
import { profilesBundle } from '../../../services/vault';
import {
  compareSnapshots, defaultExtraCycle, finalAvailability, MAIN_CYCLES, mysteryProgress, npcAlerts, routineLocation, suggestedAdvance,
  type ClueStatus, type NpcLock, type ObjectiveStatus, type PartyGroup,
} from '../../../features/narrative/engine';
import { useNar } from './useNar';
import { Txt } from './parts';

const pname = (ctx: MasterCtx, p: PlayerId) => ctx.ms.nar.characters[p]?.character || ctx.vault.narrative.characters?.[p]?.character || profilesBundle.profiles.find((x) => x.id === p)?.characterName || p;

/* ================================================================== */
/* NPCs: onde estão + rotinas + fichas                                 */
/* ================================================================== */
export function NpcRoutinesModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const { ms } = ctx;
  const alerts = npcAlerts(nar.list, ms.time, 90, nar.locate, (h) => nar.status(h), nar.envName, nar.npcName);
  const setManual = (npc: string, patch: { location?: string; lock?: NpcLock | null }) =>
    nar.setNar((x) => ({ ...x, npcManual: { ...x.npcManual, [npc]: { ...(x.npcManual[npc] ?? {}), ...patch, at: ms.time } } }));
  const reset = (npc: string) => nar.setNar((x) => { const m = { ...x.npcManual }; delete m[npc]; return { ...x, npcManual: m }; });
  return (
    <div className="m-page">
      <h1 className="m-h1">NPCs — onde estão às {fmtTime(ms.time)}</h1>
      {alerts.length > 0 && (
        <div className="m-card warn-card"><h3 className="m-h3"><AlertTriangle size={14} /> Incompatibilidades</h3><ul>{alerts.map((a, i) => <li key={i}>{a.text}</li>)}</ul></div>
      )}
      <table className="m-table">
        <thead><tr><th>NPC</th><th>Local agora</th><th>Próxima parada</th><th>Mover para</th><th>Bloqueio</th><th /></tr></thead>
        <tbody>
          {nar.allNpcIds.map((id) => {
            const l = nar.locate(id);
            const next = routineLocation(nar.routine(id), ms.time)?.next;
            const m = nar.n.npcManual[id];
            return (
              <tr key={id}>
                <td><button className="linkish" onClick={() => document.getElementById(`rt-${id}`)?.scrollIntoView({ block: 'start' })}><strong>{nar.npcName(id)}</strong></button></td>
                <td>
                  <button className="linkish" onClick={() => { if (l.location) { nar.enter(l.location); ctx.go('conduzir'); } }}>{l.location ? nar.envName(l.location) : '—'}</button>
                  {l.source === 'manual' && <span className="tag tiny">manual</span>} {l.note && <span className="tiny muted">({l.note})</span>}
                </td>
                <td className="tiny">{next ? `${fmtTime(next.time)} → ${nar.envName(next.location)}` : '—'}</td>
                <td>
                  <select value={m?.location ?? ''} onChange={(e) => (e.target.value ? setManual(id, { location: e.target.value }) : reset(id))} aria-label={`Mover ${nar.npcName(id)}`}>
                    <option value="">Seguir rotina</option>
                    {nar.nv.environments.map((e) => <option key={e.id} value={e.id}>{e.name}</option>)}
                  </select>
                </td>
                <td>
                  <select value={m?.lock ?? ''} onChange={(e) => setManual(id, { lock: (e.target.value || null) as NpcLock | null, location: m?.location ?? l.location ?? undefined })} aria-label="Bloquear localização">
                    <option value="">Livre</option>
                    <option value="acompanhando">Acompanhando o grupo</option>
                    <option value="ferido">Ferido</option>
                    <option value="morto">Morto</option>
                    <option value="impedido">Impedido</option>
                  </select>
                </td>
                <td>{m && <button className="m-tbtn" onClick={() => reset(id)}>Restaurar rotina</button>}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="tiny muted">Mover sem bloqueio: o NPC volta à rotina na próxima parada prevista. Com bloqueio, permanece onde está até você liberar.</p>
      <h2 className="m-h2">Rotinas</h2>
      <div className="routine-grid">
        {nar.nv.routines.map((r) => (
          <section key={r.npc} className="m-card" id={`rt-${r.npc}`}>
            <h3 className="m-h3">{nar.npcName(r.npc)}</h3>
            <table className="m-table compact">
              <tbody>
                {r.stops.map((s, i) => {
                  const active = s.time <= ms.time && (r.stops[i + 1]?.time ?? 9999) > ms.time;
                  return <tr key={i} className={active ? 'sel' : ''}><td>{fmtTime(s.time)}</td><td>{nar.envName(s.location)}{s.note ? <span className="tiny muted"> · {s.note}</span> : null}</td></tr>;
                })}
              </tbody>
            </table>
          </section>
        ))}
      </div>
      <h2 className="m-h2">Fichas</h2>
      <NpcModule {...ctx} />
    </div>
  );
}

/* ================================================================== */
/* GRUPOS SEPARADOS                                                    */
/* ================================================================== */
export function GroupsModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const { ms } = ctx;
  const groups = nar.n.groups;
  const set = (id: string, patch: Partial<PartyGroup>) => nar.setNar((x) => ({ ...x, groups: x.groups.map((g) => (g.id === id ? { ...g, ...patch } : g)) }));
  const add = () => nar.setNar((x) => ({ ...x, groups: [...x.groups, { id: uid('g'), name: `Grupo ${x.groups.length + 1}`, members: [], npcs: [], location: x.currentEnv, startTime: ms.time, actionMinutes: 10, clues: [], notes: '' }] }));
  const adv = suggestedAdvance(groups);
  return (
    <div className="m-page">
      <h1 className="m-h1">Grupos separados</h1>
      <p className="muted">Ações simultâneas avançam o relógio global pela maior duração, não pela soma.</p>
      <div className="row wrap">
        <button className="m-tbtn" onClick={add}><Plus size={14} /> Novo grupo</button>
        {groups.length > 1 && adv > 0 && <button className="m-tbtn gold" onClick={() => ctx.requestTime(ms.time + adv)}>Resolver ações simultâneas: avançar {adv} min (até {fmtTime(ms.time + adv)})</button>}
        {nar.n.focusGroup && <button className="m-tbtn" onClick={() => nar.setNar((x) => ({ ...x, focusGroup: null }))}>Sem foco</button>}
      </div>
      <div className="group-grid">
        {groups.map((g) => (
          <section key={g.id} className={`m-card group ${nar.n.focusGroup === g.id ? 'focus' : ''}`}>
            <div className="row">
              <input className="group-name" value={g.name} onChange={(e) => set(g.id, { name: e.target.value })} aria-label="Nome do grupo" />
              <button className={`m-tbtn ${nar.n.focusGroup === g.id ? 'gold' : ''}`} onClick={() => { nar.setNar((x) => ({ ...x, focusGroup: g.id, currentEnv: g.location })); }}><ArrowLeftRight size={14} /> Alternar foco narrativo</button>
              <button className="icon-btn" onClick={() => nar.setNar((x) => ({ ...x, groups: x.groups.filter((y) => y.id !== g.id), focusGroup: x.focusGroup === g.id ? null : x.focusGroup }))} aria-label="Remover grupo"><Trash2 size={14} /></button>
            </div>
            <p className="m-label">Integrantes</p>
            <div className="chips">
              {PLAYER_IDS.map((p) => (
                <label key={p} className={`chip ${g.members.includes(p) ? 'on' : ''}`}>
                  <input type="checkbox" checked={g.members.includes(p)} onChange={(e) => set(g.id, { members: e.target.checked ? [...g.members, p] : g.members.filter((x) => x !== p) })} /> {pname(ctx, p)}
                </label>
              ))}
            </div>
            <p className="m-label">NPCs presentes</p>
            <div className="chips">
              {nar.allNpcIds.map((n) => (
                <label key={n} className={`chip ${g.npcs.includes(n) ? 'on' : ''}`}>
                  <input type="checkbox" checked={g.npcs.includes(n)} onChange={(e) => set(g.id, { npcs: e.target.checked ? [...g.npcs, n] : g.npcs.filter((x) => x !== n) })} /> {nar.npcName(n)}
                </label>
              ))}
            </div>
            <div className="form-grid">
              <label className="m-label">Local
                <select value={g.location} onChange={(e) => set(g.id, { location: e.target.value })}>{nar.nv.environments.map((e) => <option key={e.id} value={e.id}>{e.name}</option>)}</select>
              </label>
              <label className="m-label">Início<input value={fmtTime(g.startTime)} onChange={(e) => { const t = parseTime(e.target.value); if (t != null) set(g.id, { startTime: t }); }} /></label>
              <label className="m-label">Tempo da ação (min)<input type="number" min={0} value={g.actionMinutes} onChange={(e) => set(g.id, { actionMinutes: Number(e.target.value) })} /></label>
            </div>
            <label className="m-label">Pistas encontradas<input value={g.clues.join(', ')} onChange={(e) => set(g.id, { clues: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} placeholder="E05, E12…" /></label>
            <label className="m-label">Observações<textarea rows={2} value={g.notes} onChange={(e) => set(g.id, { notes: e.target.value })} /></label>
            <p className="tiny muted">Ação termina às {fmtTime(g.startTime + g.actionMinutes)}.</p>
          </section>
        ))}
      </div>
    </div>
  );
}

/* ================================================================== */
/* PISTAS E01–E22 + árvore de mistérios                                */
/* ================================================================== */
export function CluesModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const [open, setOpen] = useState<string | null>(ctx.focus);
  const progress = mysteryProgress(nar.nv, nar.clueFound);
  const setClue = (id: string, patch: Partial<{ status: ClueStatus; by: string; cycle: number; outOfOrder: boolean }>) =>
    nar.setNar((x) => ({ ...x, clues: { ...x.clues, [id]: { ...(x.clues[id] ?? { status: 'nao' as ClueStatus }), ...patch } } }));
  return (
    <div className="m-page">
      <h1 className="m-h1">Pistas</h1>
      <section className="m-card">
        <h2 className="m-h2">Árvore de investigação</h2>
        <div className="mystery-tree">
          {progress.map((m) => (
            <div key={m.id} className={`mystery ${m.solved ? 'solved' : ''}`}>
              <strong>{m.id} · {m.title}</strong>
              <span className="tiny">{m.got.length}/{m.needed} necessárias ({m.related.length} relacionadas)</span>
              <div className="chips">
                {m.related.map((c) => <button key={c.id} className={`chip clue ${nar.clueFound(c.id) ? 'on' : ''}`} onClick={() => setOpen(c.id)}>{c.id}</button>)}
              </div>
            </div>
          ))}
        </div>
      </section>
      <div className="clue-list">
        {nar.nv.clues.map((c) => {
          const st = nar.n.clues[c.id];
          const status = st?.status ?? 'nao';
          return (
            <article key={c.id} className={`m-card clue-card st-${status}`} id={`clue-${c.id}`}>
              <header className="row" onClick={() => setOpen(open === c.id ? null : c.id)}>
                <strong className="clue-id">{c.id}</strong>
                <strong>{c.name}</strong>
                <span className="tiny muted">{nar.envName(c.location)} · ciclo {c.cycle}</span>
                {st?.outOfOrder && <span className="tag tiny">fora de sequência</span>}
                <span className={`tag tiny st-${status}`}>{status === 'nao' ? 'não descoberta' : status}</span>
              </header>
              {open === c.id && (
                <div>
                  <p>{c.description}</p>
                  <p><strong>Revela:</strong> {c.reveals}</p>
                  <p className="tiny"><strong>Formas alternativas:</strong> {c.alternatives.join(' · ')}</p>
                  <p className="tiny"><strong>Relacionadas:</strong> {c.related.map((r) => <button key={r} className="chip clue" onClick={() => setOpen(r)}>{r}</button>)}</p>
                  {c.masterOnly && c.masterOnly !== '—' && <section className="block block-segredo"><span className="block-kind">SÓ O MESTRE</span><p>{c.masterOnly}</p></section>}
                  <p className="tiny"><strong>Relevância para os finais:</strong> {c.finals}</p>
                  <div className="row wrap">
                    <select value={status} onChange={(e) => setClue(c.id, { status: e.target.value as ClueStatus, cycle: st?.cycle ?? ctx.ms.cycle })} aria-label="Estado da pista">
                      <option value="nao">Não descoberta</option>
                      <option value="descoberta">Descoberta</option>
                      <option value="interpretada">Interpretada</option>
                    </select>
                    <select value={st?.by ?? ''} onChange={(e) => setClue(c.id, { by: e.target.value })} aria-label="Quem encontrou">
                      <option value="">Quem encontrou?</option>
                      {PLAYER_IDS.map((p) => <option key={p} value={pname(ctx, p)}>{pname(ctx, p)}</option>)}
                    </select>
                    <label className="check"><input type="checkbox" checked={!!st?.outOfOrder} onChange={(e) => setClue(c.id, { outOfOrder: e.target.checked })} /> Fora de sequência</label>
                    <button className="m-tbtn" onClick={() => { nar.enter(c.location); ctx.go('conduzir'); }}>Ir ao local</button>
                    {st?.cycle && <span className="tiny muted">ciclo {st.cycle}</span>}
                  </div>
                </div>
              )}
            </article>
          );
        })}
      </div>
    </div>
  );
}

/* ================================================================== */
/* PROCEDIMENTO FINAL + disponibilidade dos finais                     */
/* ================================================================== */
const OBJ_LABEL: Record<ObjectiveStatus, string> = { pendente: 'Pendente', andamento: 'Em andamento', concluido: 'Concluído', falha: 'Falha' };

export function ProcedureModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const get = (id: string) => nar.n.procedure[id] ?? { status: 'pendente' as ObjectiveStatus, who: '', notes: '' };
  const set = (id: string, patch: Partial<{ status: ObjectiveStatus; who: string; notes: string }>) => nar.setNar((x) => ({ ...x, procedure: { ...x.procedure, [id]: { ...get(id), ...patch } } }));
  const finals = finalAvailability(nar.nv, nar.clueFound, (id) => get(id).status);
  return (
    <div className="m-page">
      <h1 className="m-h1">Procedimento final</h1>
      <p className="muted">O painel indica o que está disponível; quem decide é sempre o mestre.</p>
      <div className="proc-list">
        {nar.nv.procedure.map((p, i) => {
          const s = get(p.id);
          return (
            <section key={p.id} className={`m-card proc st-${s.status}`}>
              <header className="row"><span className="env-num">{String(i + 1).padStart(2, '0')}</span><strong>{p.title}</strong><button className="chip env" onClick={() => { nar.enter(p.location); ctx.go('conduzir'); }}>{nar.envName(p.location)}</button></header>
              <p>{p.description}</p>
              <section className="block block-teste"><span className="block-kind">TESTE</span><p>{p.test}</p></section>
              <section className="block block-consequencia"><span className="block-kind">CONSEQUÊNCIA</span><p>{p.consequence}</p></section>
              <div className="row wrap">
                <div className="seg">{(Object.keys(OBJ_LABEL) as ObjectiveStatus[]).map((k) => <button key={k} className={`seg-btn ${s.status === k ? 'on' : ''}`} onClick={() => { set(p.id, { status: k }); ctx.log(`Procedimento ${p.id}: ${OBJ_LABEL[k]}`); }}>{OBJ_LABEL[k]}</button>)}</div>
                <select value={s.who} onChange={(e) => set(p.id, { who: e.target.value })} aria-label="Responsável">
                  <option value="">Responsável…</option>
                  {PLAYER_IDS.map((pl) => <option key={pl} value={pname(ctx, pl)}>{pname(ctx, pl)}</option>)}
                  {nar.allNpcIds.map((n) => <option key={n} value={nar.npcName(n)}>{nar.npcName(n)} (NPC)</option>)}
                </select>
              </div>
              <input className="hp-note" value={s.notes} onChange={(e) => set(p.id, { notes: e.target.value })} placeholder="Observações…" aria-label="Observações" />
            </section>
          );
        })}
      </div>
      <h2 className="m-h2">Finais</h2>
      <div className="final-grid">
        {finals.map((f) => (
          <section key={f.id} className={`m-card final ${f.ready ? 'ready' : ''}`}>
            <h3 className="m-h3">Final {f.id} — {f.title}</h3>
            <ul>{f.conditions.map((c) => <li key={c}>{c}</li>)}</ul>
            {f.ready ? <p className="ok"><Check size={14} /> Condições registradas no painel.</p> : (
              <p className="tiny">
                {f.missingClues.length > 0 && <>Faltam pistas: {f.missingClues.join(', ')}. </>}
                {f.missingObjectives.length > 0 && <>Faltam etapas: {f.missingObjectives.join(', ')}.</>}
              </p>
            )}
            <button className="m-tbtn" onClick={() => ctx.go('desfechos', f.id)}>Abrir desfecho {f.id}</button>
          </section>
        ))}
      </div>
    </div>
  );
}

/* ================================================================== */
/* FICHAS DOS PERSONAGENS                                              */
/* ================================================================== */
const SHEET_FIELDS: [keyof CharacterSheet, string, 'text' | 'area' | 'num'][] = [
  ['player', 'Jogador', 'text'], ['character', 'Personagem', 'text'], ['pronoun', 'Pronome', 'text'], ['age', 'Idade', 'text'], ['klass', 'Classe', 'text'], ['trail', 'Trilha', 'text'],
  ['nex', 'NEX', 'text'], ['patente', 'Patente', 'text'], ['pv', 'PV', 'text'], ['pvMax', 'PV máx.', 'text'], ['pe', 'PE', 'text'], ['peMax', 'PE máx.', 'text'], ['san', 'SAN', 'text'], ['sanMax', 'SAN máx.', 'text'], ['defense', 'Defesa', 'text'],
  ['location', 'Localização atual', 'text'], ['group', 'Grupo atual', 'text'], ['deaths', 'Mortes / reinícios', 'num'],
  ['appearance', 'Aparência', 'area'], ['object', 'Objeto sentimental', 'area'], ['happyMemory', 'Memória feliz', 'area'], ['forget', 'Algo que deseja esquecer', 'area'], ['couldntLose', 'Pessoa que não conseguiria perder', 'area'], ['gift', 'Presente desejado (amigo secreto)', 'area'],
  ['skills', 'Perícias principais', 'area'], ['equipment', 'Equipamentos', 'area'], ['clues', 'Pistas conhecidas', 'area'], ['notes', 'Observações', 'area'],
];

export function CharactersModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const [sel, setSel] = useState<PlayerId>((ctx.focus as PlayerId) || 'j1');
  const seed = (nar.nv.characters?.[sel] ?? {}) as Partial<CharacterSheet>;
  const stored = nar.n.characters[sel] ?? emptySheet();
  const sheet = Object.fromEntries(Object.entries({ ...emptySheet(), ...stored }).map(([k, v]) => [k, v === '' && seed[k as keyof CharacterSheet] != null ? seed[k as keyof CharacterSheet] : v])) as unknown as CharacterSheet;
  const set = (k: keyof CharacterSheet, v: string | number) => nar.setNar((x) => ({ ...x, characters: { ...x.characters, [sel]: { ...(x.characters[sel] ?? emptySheet()), [k]: v } } }));
  return (
    <div className="m-page">
      <h1 className="m-h1">Personagens</h1>
      <p className="tiny muted">Fichas privadas do mestre (não vão para os celulares).</p>
      <div className="tabs">
        {PLAYER_IDS.map((p) => <button key={p} className={`tab ${p === sel ? 'active' : ''}`} onClick={() => setSel(p)}>{p.toUpperCase()} · {pname(ctx, p)}</button>)}
      </div>
      <section className="m-card sheet">
        <p className="tiny muted">{profilesBundle.profiles.find((x) => x.id === sel)?.chalet} {ctx.ms.chalets[sel] ? `→ ${ctx.ms.chalets[sel]}` : ''}</p>
        <div className="sheet-grid">
          {SHEET_FIELDS.map(([k, label, kind]) => (
            <label key={k} className={`m-label ${kind === 'area' ? 'wide' : ''}`}>{label}
              {kind === 'area' ? <textarea rows={2} value={String(sheet[k] ?? '')} onChange={(e) => set(k, e.target.value)} />
                : kind === 'num' ? <input type="number" min={0} value={Number(sheet[k]) || 0} onChange={(e) => set(k, Number(e.target.value))} />
                : <input value={String(sheet[k] ?? '')} onChange={(e) => set(k, e.target.value)} />}
            </label>
          ))}
        </div>
      </section>
    </div>
  );
}

/* ================================================================== */
/* HISTÓRICO DE CICLOS + ciclos extras                                 */
/* ================================================================== */
export function CycleHistoryModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const snaps = nar.n.snapshots;
  const [a, setA] = useState<string>('');
  const [b, setB] = useState<string>('');
  const sa = snaps.find((s) => s.id === a);
  const sb = snaps.find((s) => s.id === b);
  const cmp = sa && sb ? compareSnapshots(sa, sb) : null;
  const edit = (id: string, patch: Record<string, string>) => nar.setNar((x) => ({ ...x, snapshots: x.snapshots.map((s) => (s.id === id ? { ...s, ...patch } : s)) }));
  const extra = nar.n.customCycles;
  const nextExtra = Math.max(MAIN_CYCLES, ...extra.map((c) => c.cycle)) + 1;
  const setExtra = (cycle: number, patch: Record<string, unknown>) => nar.setNar((x) => ({ ...x, customCycles: x.customCycles.map((c) => (c.cycle === cycle ? { ...c, ...patch } : c)) }));
  return (
    <div className="m-page">
      <h1 className="m-h1">Histórico de ciclos</h1>
      <div className="row wrap">
        <button className="m-tbtn" onClick={() => nar.setNar((x) => ({ ...x, snapshots: [nar.snapshot('Registro manual'), ...x.snapshots] }))}><Plus size={14} /> Registrar o ciclo atual agora</button>
      </div>
      {snaps.length === 0 && <p className="muted">Nenhum ciclo registrado ainda. Encerrar ou reiniciar um ciclo cria um registro automaticamente.</p>}
      {snaps.length >= 2 && (
        <section className="m-card">
          <h2 className="m-h2">Comparar</h2>
          <div className="row">
            {[[a, setA], [b, setB]].map(([v, fn], i) => (
              <select key={i} value={v as string} onChange={(e) => (fn as (s: string) => void)(e.target.value)} aria-label={`Registro ${i + 1}`}>
                <option value="">Escolha…</option>
                {snaps.map((s) => <option key={s.id} value={s.id}>Ciclo {s.cycle} · {s.reason} · {fmtRealTime(s.savedAt)}</option>)}
              </select>
            ))}
          </div>
          {cmp && sa && sb && (
            <table className="m-table">
              <thead><tr><th /><th>Só no ciclo {sa.cycle}</th><th>Em ambos</th><th>Só no ciclo {sb.cycle}</th></tr></thead>
              <tbody>
                {(['visited', 'clues', 'events'] as const).map((k) => (
                  <tr key={k}>
                    <th>{k === 'visited' ? 'Locais' : k === 'clues' ? 'Pistas' : 'Eventos'}</th>
                    <td>{cmp[k].onlyA.map((x) => (k === 'visited' ? nar.envName(x) : x)).join(', ') || '—'}</td>
                    <td>{cmp[k].both.map((x) => (k === 'visited' ? nar.envName(x) : x)).join(', ') || '—'}</td>
                    <td>{cmp[k].onlyB.map((x) => (k === 'visited' ? nar.envName(x) : x)).join(', ') || '—'}</td>
                  </tr>
                ))}
                <tr><th>Mortes</th><td colSpan={3}>{sa.deaths || '—'} ⟷ {sb.deaths || '—'}</td></tr>
                <tr><th>Encerramento</th><td colSpan={3}>{fmtTime(sa.endedAt)} ({sa.reason}) ⟷ {fmtTime(sb.endedAt)} ({sb.reason})</td></tr>
              </tbody>
            </table>
          )}
        </section>
      )}
      {snaps.map((s) => (
        <details key={s.id} className="m-card snap">
          <summary><strong>Ciclo {String(s.cycle).padStart(2, '0')}</strong> · encerrado às {fmtTime(s.endedAt)} · {s.reason} <span className="tiny muted">({fmtRealTime(s.savedAt)})</span></summary>
          <dl className="sense">
            <div><dt>Locais visitados</dt><dd>{s.visited.map(nar.envName).join(', ') || '—'}</dd></div>
            <div><dt>Evidências</dt><dd>{s.clues.join(', ') || '—'}</dd></div>
            <div><dt>Mortes</dt><dd>{s.deaths || '—'}</dd></div>
            <div><dt>NPCs afetados</dt><dd>{s.npcsAffected || '—'}</dd></div>
            <div><dt>Anomalias</dt><dd>{s.anomalies.join(', ') || '—'}</dd></div>
            <div><dt>Eventos enviados</dt><dd>{s.events.join(', ') || '—'}</dd></div>
            <div><dt>Acontecimentos</dt><dd className="tiny">{s.happenings.filter((h) => h.status !== 'pendente').map((h) => `${h.title}: ${h.status}`).join(' · ') || '—'}</dd></div>
          </dl>
          {(['decisions', 'actions', 'notes'] as const).map((k) => (
            <label key={k} className="m-label">{k === 'decisions' ? 'Decisões importantes' : k === 'actions' ? 'Ações dos jogadores' : 'Observações'}
              <textarea rows={2} value={s[k]} onChange={(e) => edit(s.id, { [k]: e.target.value })} />
            </label>
          ))}
        </details>
      ))}

      <h2 className="m-h2">Ciclos extras (06+)</h2>
      <p className="muted">Baseados no ciclo 05, com anomalias progressivas. Não removem pistas indispensáveis.</p>
      <button className="m-tbtn" onClick={() => nar.setNar((x) => ({ ...x, customCycles: [...x.customCycles, { ...defaultExtraCycle(nextExtra), anomalies: nar.nv.collapseIdeas.slice(0, Math.min(nar.nv.collapseIdeas.length, nextExtra - MAIN_CYCLES + 1)) }] }))}><Plus size={14} /> Preparar ciclo {String(nextExtra).padStart(2, '0')}</button>
      {extra.map((c) => (
        <section key={c.cycle} className="m-card">
          <div className="row"><strong>Ciclo {String(c.cycle).padStart(2, '0')}</strong>
            <button className="icon-btn" onClick={() => nar.setNar((x) => ({ ...x, customCycles: x.customCycles.filter((y) => y.cycle !== c.cycle) }))} aria-label="Remover"><Trash2 size={14} /></button>
          </div>
          <div className="form-grid">
            <label className="m-label">Nome<input value={c.name} onChange={(e) => setExtra(c.cycle, { name: e.target.value })} /></label>
            <label className="m-label">Deterioração (0–5)<input type="number" min={0} max={5} value={c.deterioration} onChange={(e) => setExtra(c.cycle, { deterioration: Number(e.target.value) })} /></label>
          </div>
          <label className="m-label">Objetivo<textarea rows={2} value={c.objective} onChange={(e) => setExtra(c.cycle, { objective: e.target.value })} /></label>
          <label className="m-label">Abertura<textarea rows={3} value={c.openingNarration} onChange={(e) => setExtra(c.cycle, { openingNarration: e.target.value })} /></label>
          <label className="m-label">Anomalias (uma por linha)<textarea rows={4} value={(c.anomalies ?? []).join('\n')} onChange={(e) => setExtra(c.cycle, { anomalies: e.target.value.split('\n').filter(Boolean) })} /></label>
          <details><summary className="tiny">Ideias de colapso</summary><ul className="tiny">{nar.nv.collapseIdeas.map((i) => <li key={i}>{i}</li>)}</ul></details>
        </section>
      ))}
      {extra.length === 0 && <p className="tiny muted">Sem ciclos extras preparados: ao avançar além do 05, o painel usa um ciclo de colapso padrão.</p>}
      <section className="m-card"><h3 className="m-h3"><Lock size={14} /> Observação</h3><Txt text="O histórico fica salvo no navegador e entra no backup das Configurações. Reiniciar um ciclo não apaga registros." /></section>
    </div>
  );
}
