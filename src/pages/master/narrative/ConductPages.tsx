// CONDUZIR SESSÃO · LINHA DO TEMPO · EXPLORAR AMBIENTES
import { useEffect, useMemo, useState } from 'react';
import { AlertTriangle, BookOpen, Grid3x3, List, Map as MapIcon, Mic, Search, Users, Zap } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { Environment } from '../../../types/narrative';
import { fmtTime } from '../../../utils/time';
import { MAIN_CYCLES, envHasCycleChanges, npcAlerts, objectsForCycle, resolveCycle, cycleDef, OPEN_STATUSES } from '../../../features/narrative/engine';
import { MapView } from '../../../features/map/MapView';
import { mapLocations } from '../../../content/shared/map';
import { EventCode } from '../kit';
import { useNar, type Nar } from './useNar';
import { EnvDetail, HappeningCard, NarrationMode, NpcChip, QuickRef, Txt } from './parts';

/* ================================================================== */
/* CONDUZIR SESSÃO                                                     */
/* ================================================================== */
export function ConductModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const { ms } = ctx;
  const [narr, setNarr] = useState(false);
  const env = nar.env(nar.n.currentEnv) ?? nar.nv.environments[0];
  const go = (id: string) => nar.enter(id);
  const current = nar.list.filter((h) => nar.status(h) === 'acontecendo' || (h.time <= ms.time && h.time > ms.time - 10 && OPEN_STATUSES.includes(nar.status(h))));
  const upcoming = nar.list.filter((h) => h.time > ms.time && OPEN_STATUSES.includes(nar.status(h))).slice(0, 4);
  const alerts = npcAlerts(nar.list, ms.time, 60, nar.locate, (h) => nar.status(h), nar.envName, nar.npcName);
  const changesHere = nar.list.filter((h) => h.changes.length > 0 && h.time >= ms.time).slice(0, 5);
  const focus = nar.n.groups.find((g) => g.id === nar.n.focusGroup);

  return (
    <div className="m-page conduct">
      <div className="conduct-head">
        <div>
          <p className="eyebrow">Conduzir sessão · {fmtTime(ms.time)} · {nar.blackout ? 'sem energia' : 'energia normal'}</p>
          <h1 className="m-h1">Ciclo {String(ms.cycle).padStart(2, '0')} — {nar.def.name}</h1>
          <p className="muted">{nar.def.objective}</p>
        </div>
        <div className="row wrap">
          <button className="m-tbtn gold" onClick={() => setNarr(true)}><Mic size={14} /> Modo narração</button>
          <select value={nar.n.blackout} onChange={(e) => nar.setNar((x) => ({ ...x, blackout: e.target.value as 'auto' | 'on' | 'off' }))} aria-label="Energia">
            <option value="auto">Energia: automática</option>
            <option value="on">Forçar apagão</option>
            <option value="off">Forçar energia</option>
          </select>
          <select value={env.id} onChange={(e) => go(e.target.value)} aria-label="Ambiente atual">
            {nar.nv.environments.map((e) => <option key={e.id} value={e.id}>{String(e.number).padStart(2, '0')} · {e.name}</option>)}
          </select>
        </div>
      </div>
      {focus && <p className="focus-banner"><Users size={14} /> Foco narrativo: <strong>{focus.name}</strong> ({focus.members.map((m) => ms.nar.characters[m]?.character || m.toUpperCase()).join(', ')}) <button className="m-tbtn" onClick={() => ctx.go('grupos')}>Grupos</button></p>}

      <div className="conduct-grid">
        <section className="m-card">
          <EnvDetail ctx={ctx} nar={nar} env={env} onGo={go} here />
        </section>
        <aside className="conduct-side">
          <section className="m-card">
            <h3 className="m-h3">Consulta rápida</h3>
            <QuickRef ctx={ctx} nar={nar} env={env} />
          </section>
          {alerts.length > 0 && (
            <section className="m-card warn-card">
              <h3 className="m-h3"><AlertTriangle size={14} /> Incompatibilidades de NPC</h3>
              <ul>{alerts.map((a, i) => <li key={i}>{a.text}</li>)}</ul>
            </section>
          )}
          {current.length > 0 && (
            <section className="m-card">
              <h3 className="m-h3"><Zap size={14} /> Acontecendo agora</h3>
              {current.map((h) => <HappeningCard key={h.id} ctx={ctx} nar={nar} h={h} compact onGoEnv={go} />)}
            </section>
          )}
          <section className="m-card">
            <h3 className="m-h3">Próximos acontecimentos</h3>
            {upcoming.length ? upcoming.map((h, i) => <HappeningCard key={h.id} ctx={ctx} nar={nar} h={h} compact open={i === 0} onGoEnv={go} />) : <p className="muted tiny">Nada pendente até 23h59.</p>}
          </section>
          {changesHere.length > 0 && (
            <section className="m-card">
              <h3 className="m-h3">Mudanças deste ciclo (a seguir)</h3>
              <ul className="tiny">{changesHere.map((h) => <li key={h.id}><strong>{fmtTime(h.time)}</strong> {h.title}: {h.changes[h.changes.length - 1]}</li>)}</ul>
            </section>
          )}
          <section className="m-card">
            <h3 className="m-h3">Onde estão os NPCs</h3>
            <ul className="npc-where">
              {nar.allNpcIds.map((id) => {
                const l = nar.locate(id);
                return (
                  <li key={id}>
                    <NpcChip ctx={ctx} nar={nar} id={id} />
                    <button className="linkish" onClick={() => l.location && go(l.location)}>{l.location ? nar.envName(l.location) : '—'}</button>
                    {l.source === 'manual' && <span className="tag tiny">manual</span>}
                  </li>
                );
              })}
            </ul>
            <button className="m-tbtn" onClick={() => ctx.go('npcs')}>Rotinas e controle</button>
          </section>
          {nar.def.codes.length > 0 && (
            <section className="m-card">
              <h3 className="m-h3">Códigos do ciclo</h3>
              {nar.def.codes.map((c) => <p key={c.code} className="tiny"><EventCode code={c.code} compact /> {c.when}</p>)}
            </section>
          )}
        </aside>
      </div>
      {narr && <NarrationMode ctx={ctx} nar={nar} env={env} onClose={() => setNarr(false)} />}
    </div>
  );
}

/* ================================================================== */
/* LINHA DO TEMPO                                                      */
/* ================================================================== */
export function NarrativeTimelineModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const { ms } = ctx;
  const [cycle, setCycle] = useState(ms.cycle);
  const [filter, setFilter] = useState<'todos' | 'pendentes' | 'mudancas'>('todos');
  const list = useMemo(() => (cycle === ms.cycle ? nar.list : resolveCycle(nar.nv, cycle)), [cycle, ms.cycle, nar.list, nar.nv]);
  const def = cycleDef(nar.nv, cycle);
  useEffect(() => {
    if (ctx.focus) document.getElementById(`h-${ctx.focus}`)?.scrollIntoView({ block: 'center' });
  }, [ctx.focus]);
  const shown = list.filter((h) => filter === 'todos' || (filter === 'pendentes' ? OPEN_STATUSES.includes(nar.status(h, cycle)) : h.changes.length > 0 || h.isExtra));
  const cycles = Array.from({ length: nar.maxCycle }, (_, i) => i + 1);
  return (
    <div className="m-page">
      <h1 className="m-h1">Linha do tempo</h1>
      <div className="tabs">
        {cycles.map((c) => (
          <button key={c} className={`tab ${c === cycle ? 'active' : ''}`} onClick={() => setCycle(c)}>
            {String(c).padStart(2, '0')} {c === ms.cycle ? '•' : ''}
          </button>
        ))}
      </div>
      <section className="m-card cycle-meta">
        <h2 className="m-h2">Ciclo {String(cycle).padStart(2, '0')} — {def.name}</h2>
        <div className="m-grid-2">
          <div><h3 className="m-h3">Objetivo</h3><p>{def.objective}</p></div>
          <div><h3 className="m-h3">Resumo</h3><p>{def.summary}</p></div>
          <div><h3 className="m-h3">Deterioração</h3><p className="deter">{'▮'.repeat(def.deterioration)}{'▯'.repeat(Math.max(0, 5 - def.deterioration))} {def.deterioration}/5</p></div>
          <div><h3 className="m-h3">Duração sugerida</h3><p>{def.duration}</p></div>
          <div><h3 className="m-h3">Memória dos NPCs</h3><p>{def.npcMemory}</p></div>
          <div><h3 className="m-h3">Ambiente</h3><p>{def.environment}</p></div>
        </div>
        <section className="block block-narracao"><span className="block-kind">ABERTURA</span><Txt text={def.openingNarration} /><button className="m-tbtn" onClick={() => ctx.read(`Abertura — ciclo ${cycle}`, def.openingNarration)}><BookOpen size={14} /> Ler</button></section>
        {def.guidance && def.guidance.length > 0 && <section className="block block-instrucao"><span className="block-kind">ORIENTAÇÕES</span><ul>{def.guidance.map((g, i) => <li key={i}>{g}</li>)}</ul></section>}
        {def.anomalies && def.anomalies.length > 0 && <section className="block block-instrucao"><span className="block-kind">ANOMALIAS DO CICLO</span><ul>{def.anomalies.map((g, i) => <li key={i}>{g}</li>)}</ul></section>}
        <div className="chips">{def.codes.map((c) => <span key={c.code} className="tiny"><EventCode code={c.code} compact /> {c.when}</span>)}</div>
        <p className="tiny"><strong>Pistas do ciclo:</strong> {def.clues.map((c) => `${c}${nar.clueFound(c) ? ' ✓' : ''}`).join(' · ') || '—'}</p>
        <section className="block block-narracao"><span className="block-kind">ENCERRAMENTO</span><Txt text={def.closingNarration} /></section>
        {cycle > MAIN_CYCLES && <p className="tiny muted">Ciclo extra baseado no ciclo {def.baseCycle ?? MAIN_CYCLES}. Personalize em Histórico de ciclos.</p>}
      </section>
      <div className="row wrap">
        {(['todos', 'pendentes', 'mudancas'] as const).map((f) => (
          <button key={f} className={`chip ${filter === f ? 'active' : ''}`} onClick={() => setFilter(f)}>{f === 'todos' ? 'Todos' : f === 'pendentes' ? 'Pendentes' : 'Mudanças do ciclo'}</button>
        ))}
        <span className="tiny muted">{list.length} acontecimentos · {list.filter((h) => h.changes.length).length} alterados neste ciclo</span>
      </div>
      <div className="hp-timeline">
        {shown.map((h) => {
          const isNow = cycle === ms.cycle && h.time <= ms.time && (list.find((x) => x.time > h.time)?.time ?? 9999) > ms.time;
          return (
            <div key={h.id} className={`hp-row ${isNow ? 'now' : ''}`}>
              {isNow && <span className="now-mark">agora · {fmtTime(ms.time)}</span>}
              <HappeningCard ctx={ctx} nar={nar} h={h} compact open={ctx.focus === h.id} />
            </div>
          );
        })}
      </div>
    </div>
  );
}

/* ================================================================== */
/* EXPLORAR AMBIENTES                                                  */
/* ================================================================== */
type EnvFilter = 'todos' | 'visitados' | 'nao' | 'pistas' | 'npcs' | 'mudancas' | 'coletaveis';
const FILTERS: [EnvFilter, string][] = [
  ['todos', 'Todos'], ['visitados', 'Visitados'], ['nao', 'Não visitados'], ['pistas', 'Com pistas pendentes'], ['npcs', 'Com NPCs'], ['mudancas', 'Com alterações neste ciclo'], ['coletaveis', 'Com objetos coletáveis'],
];
const CAT: Record<Environment['category'], string> = { exterior: 'Exterior', pousada: 'Pousada', chale: 'Chalés', servico: 'Serviço', subterraneo: 'Subterrâneo' };

export function EnvironmentsModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const [view, setView] = useState<'mapa' | 'grade' | 'lista'>(() => (localStorage.getItem('vdc:v1:mestre:envview') as 'mapa') || 'grade');
  const [filter, setFilter] = useState<EnvFilter>('todos');
  const [q, setQ] = useState('');
  const [sel, setSel] = useState<string | null>(ctx.focus);
  const [mapSel, setMapSel] = useState<string | null>(null);
  useEffect(() => localStorage.setItem('vdc:v1:mestre:envview', view), [view]);
  const visited = (e: Environment) => nar.visitedNow.has(e.id) || nar.n.currentEnv === e.id;
  const match = (e: Environment) => {
    const qq = q.trim().toLowerCase();
    if (qq && !`${e.number} ${e.name} ${e.short} ${e.objects.map((o) => o.name).join(' ')}`.toLowerCase().includes(qq)) return false;
    switch (filter) {
      case 'visitados': return visited(e);
      case 'nao': return !visited(e);
      case 'pistas': return nar.nv.clues.some((c) => c.location === e.id && !nar.clueFound(c.id)) || e.objects.some((o) => o.evidence?.some((x) => !nar.clueFound(x)));
      case 'npcs': return nar.npcsAt(e.id).length > 0;
      case 'mudancas': return envHasCycleChanges(e, ctx.ms.cycle, nar.list);
      case 'coletaveis': return objectsForCycle(e, ctx.ms.cycle).some((o) => o.collectable && !nar.objState(o.id).collected) || !!e.items?.length;
      default: return true;
    }
  };
  const envs = nar.nv.environments.filter(match);
  const selected = sel ? nar.env(sel) : undefined;
  const go = (id: string) => { nar.enter(id); ctx.go('conduzir'); };
  const card = (e: Environment) => {
    const npcs = nar.npcsAt(e.id);
    const here = nar.n.currentEnv === e.id;
    return (
      <button key={e.id} className={`env-card ${visited(e) ? 'visited' : ''} ${here ? 'here' : ''} ${sel === e.id ? 'sel' : ''}`} onClick={() => setSel(e.id)}>
        <span className="env-num">{String(e.number).padStart(2, '0')}</span>
        <strong>{e.name}</strong>
        <span className="tiny muted">{CAT[e.category]}{here ? ' · cena atual' : ''}</span>
        <span className="tiny">{e.short}</span>
        <span className="obj-tags">
          {npcs.length > 0 && <em><Users size={10} /> {npcs.map(nar.npcName).join(', ')}</em>}
          {envHasCycleChanges(e, ctx.ms.cycle, nar.list) && <em className="hot">muda neste ciclo</em>}
          {visited(e) && <em>visitado</em>}
        </span>
      </button>
    );
  };
  const hiddenLocs = ctx.vault.hidden.hiddenLocations;
  return (
    <div className="m-page">
      <h1 className="m-h1">Explorar ambientes</h1>
      <div className="row wrap env-tools">
        <div className="seg">
          <button className={`seg-btn ${view === 'mapa' ? 'on' : ''}`} onClick={() => setView('mapa')}><MapIcon size={14} /> Mapa</button>
          <button className={`seg-btn ${view === 'grade' ? 'on' : ''}`} onClick={() => setView('grade')}><Grid3x3 size={14} /> Cartões</button>
          <button className={`seg-btn ${view === 'lista' ? 'on' : ''}`} onClick={() => setView('lista')}><List size={14} /> Lista</button>
        </div>
        <label className="m-search inline"><Search size={14} /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Buscar ambiente ou objeto…" aria-label="Buscar ambiente" /></label>
      </div>
      <div className="row wrap">
        {FILTERS.map(([k, l]) => <button key={k} className={`chip ${filter === k ? 'active' : ''}`} onClick={() => setFilter(k)}>{l}</button>)}
        <span className="tiny muted">{envs.length} de {nar.nv.environments.length}</span>
      </div>
      <div className={`env-layout ${selected ? 'with-detail' : ''}`}>
        <div>
          {view === 'mapa' && (
            <div className="m-card">
              <MapView locations={[...mapLocations, ...hiddenLocs]} master selected={mapSel} onSelect={(id) => setMapSel(id)} />
              {mapSel && (
                <div className="chips">
                  {envs.filter((e) => e.mapId === mapSel).map((e) => <button key={e.id} className="chip env" onClick={() => setSel(e.id)}>{String(e.number).padStart(2, '0')} {e.name}</button>)}
                  {envs.filter((e) => e.mapId === mapSel).length === 0 && <span className="tiny muted">Nenhum ambiente (com o filtro atual) neste ponto.</span>}
                </div>
              )}
            </div>
          )}
          {view === 'grade' && <div className="env-grid">{envs.map(card)}</div>}
          {view === 'lista' && (
            <table className="m-table env-list">
              <thead><tr><th>#</th><th>Ambiente</th><th>Categoria</th><th>NPCs agora</th><th>Objetos</th><th>Estado</th></tr></thead>
              <tbody>
                {envs.map((e) => (
                  <tr key={e.id} className={sel === e.id ? 'sel' : ''} onClick={() => setSel(e.id)}>
                    <td>{String(e.number).padStart(2, '0')}</td>
                    <td><strong>{e.name}</strong></td>
                    <td>{CAT[e.category]}</td>
                    <td>{nar.npcsAt(e.id).map(nar.npcName).join(', ') || '—'}</td>
                    <td>{objectsForCycle(e, ctx.ms.cycle).length}</td>
                    <td>{nar.n.currentEnv === e.id ? 'cena atual' : visited(e) ? 'visitado' : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
        {selected && (
          <aside className="m-card env-aside">
            <button className="icon-btn env-close" onClick={() => setSel(null)} aria-label="Fechar">×</button>
            <EnvDetail ctx={ctx} nar={nar} env={selected} onGo={(id) => setSel(id)} onTake={go} here={nar.n.currentEnv === selected.id} />
          </aside>
        )}
      </div>
    </div>
  );
}

export type { Nar };

/* ================================================================== */
/* SEGREDOS (visão consolidada)                                         */
/* ================================================================== */
export function SecretsModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const [q, setQ] = useState('');
  const rows: { where: string; text: string; go: () => void }[] = [
    ...nar.list.filter((h) => h.secret).map((h) => ({ where: `${fmtTime(h.time)} · ${h.title}`, text: h.secret!, go: () => ctx.go('linha', h.id) })),
    ...nar.nv.environments.flatMap((e) => [
      ...e.secrets.map((s) => ({ where: e.name, text: s, go: () => ctx.go('ambientes', e.id) })),
      ...e.objects.filter((o) => o.secret).map((o) => ({ where: `${e.name} › ${o.name}`, text: o.secret!, go: () => ctx.go('ambientes', e.id) })),
    ]),
    ...ctx.vault.npcs.map((n) => ({ where: `NPC · ${n.name}`, text: ctx.txt(`npc:${n.id}:secrets`, n.secrets), go: () => ctx.go('npcs', n.id) })),
    ...nar.nv.clues.filter((c) => c.masterOnly && c.masterOnly !== '—').map((c) => ({ where: `Pista ${c.id} · ${c.name}`, text: c.masterOnly, go: () => ctx.go('pistas', c.id) })),
  ];
  const qq = q.trim().toLowerCase();
  const shown = qq ? rows.filter((r) => `${r.where} ${r.text}`.toLowerCase().includes(qq)) : rows;
  return (
    <div className="m-page">
      <h1 className="m-h1">Segredos</h1>
      <p className="muted">Tudo o que só o mestre sabe, reunido de acontecimentos do ciclo atual, ambientes, objetos, NPCs e pistas.</p>
      <label className="m-search inline"><Search size={14} /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Filtrar segredos…" aria-label="Filtrar segredos" /></label>
      <div className="secret-list">
        {shown.map((r, i) => (
          <section key={i} className="block block-segredo">
            <button className="linkish block-kind" onClick={r.go}>{r.where}</button>
            <p>{r.text}</p>
          </section>
        ))}
      </div>
    </div>
  );
}
