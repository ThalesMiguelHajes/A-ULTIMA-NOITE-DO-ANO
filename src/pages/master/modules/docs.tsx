import { useState } from 'react';
import { BookOpenText, Download, Plus, Trash2, Upload } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import { Collapse, Editable, EventCode, FavButton } from '../kit';
import { cycleLabel, fmtTime, fmtRealTime } from '../../../utils/time';
import { uid } from '../../../utils/random';
import { downloadText, readFileText } from '../../../utils/download';
import { Confirm, toast } from '../../../components/ui';
import { PLAYER_IDS } from '../../../types';
import { profilesBundle } from '../../../services/vault';

export function Overview(ctx: MasterCtx) {
  const { vault, ms, go } = ctx;
  const scene = [...vault.scenes, ...ms.customScenes].find((s) => s.id === ms.sceneId);
  const cyc = vault.cycles.find((c) => c.cycle === ms.cycle);
  const upcoming = vault.timeline.filter((t) => t.minutes >= ms.time && ms.timeline[t.id]?.status !== 'cancelado').slice(0, 5);
  const evCounts = Object.values(ms.evidence).reduce<Record<string, number>>((a, s) => ({ ...a, [s]: (a[s] ?? 0) + 1 }), {});
  const nextCycle = vault.cycles.find((c) => c.cycle === ms.cycle + 1);
  return (
    <div className="m-page">
      <h1 className="m-h1">Visão geral</h1>
      <div className="m-grid-3">
        <div className="m-card stat-card">
          <span className="m-label">Ciclo</span>
          <strong>{cycleLabel(ms.cycle)} — {cyc?.name}</strong>
          <p className="muted">{cyc?.summary}</p>
          {nextCycle && (
            <p>Próximo: {nextCycle.name} <EventCode code={nextCycle.code} name={`Ativar ${cycleLabel(nextCycle.cycle)}`} compact /></p>
          )}
        </div>
        <div className="m-card stat-card">
          <span className="m-label">Horário narrativo</span>
          <strong className="big">{fmtTime(ms.time)}</strong>
          <p className="muted">Cena: {scene?.title}</p>
          <button className="m-tbtn" onClick={() => go('cena')}>Abrir cena</button>
        </div>
        <div className="m-card stat-card">
          <span className="m-label">Memória de Lívia</span>
          <input type="range" min={0} max={5} value={ms.liviaMemory} onChange={(e) => ctx.setMs((s) => ({ ...s, liviaMemory: Number(e.target.value) }))} aria-label="Memória de Lívia" />
          <strong>{['Nenhuma', 'Déjà-vu', 'Reconhecimento', 'Recorda fragmentos', 'Lembra dos ciclos', 'Memória completa'][ms.liviaMemory]}</strong>
        </div>
      </div>
      <div className="m-grid-2">
        <section className="m-card">
          <h2 className="m-h2">Próximos acontecimentos</h2>
          <ul className="m-list">
            {upcoming.map((t) => (
              <li key={t.id}><strong>{ms.timeline[t.id]?.time ?? t.time}</strong> {t.title} <span className="muted">· {t.location}</span></li>
            ))}
          </ul>
          <button className="m-tbtn" onClick={() => go('linha')}>Linha do tempo</button>
        </section>
        <section className="m-card">
          <h2 className="m-h2">Jogadores (planejado/enviado)</h2>
          <table className="m-table">
            <tbody>
              {PLAYER_IDS.map((p) => {
                const plan = ms.players[p];
                const prof = profilesBundle.profiles.find((x) => x.id === p);
                return (
                  <tr key={p}>
                    <td>{prof?.characterName}</td>
                    <td className="muted">{plan.modules.length} ferramentas</td>
                    <td className="muted">{plan.lastSentAt ? `enviado ${fmtRealTime(plan.lastSentAt)}` : 'nunca sincronizado'}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <button className="m-tbtn" onClick={() => go('jogadores')}>Gerenciar jogadores</button>
        </section>
        <section className="m-card">
          <h2 className="m-h2">Evidências</h2>
          <p>Descobertas: {evCounts.descoberta ?? 0} · Entregues: {evCounts.entregue ?? 0} · Interpretadas: {evCounts.interpretada ?? 0} / {vault.evidence.length}</p>
          <button className="m-tbtn" onClick={() => go('evidencias')}>Quadro de evidências</button>
        </section>
        <section className="m-card">
          <h2 className="m-h2">Registro recente</h2>
          <QuickLog ctx={ctx} />
          <ul className="m-list small">
            {ms.log.slice(0, 6).map((l) => (
              <li key={l.id}><span className="muted">C{l.cycle} {fmtTime(l.time)}</span> {l.text}</li>
            ))}
          </ul>
        </section>
      </div>
      {ms.favorites.length > 0 && (
        <section className="m-card">
          <h2 className="m-h2">Favoritos</h2>
          <div className="chips">{ms.favorites.map((f) => <span key={f} className="chip">{f}</span>)}</div>
        </section>
      )}
    </div>
  );
}

export function QuickLog({ ctx }: { ctx: MasterCtx }) {
  const [t, setT] = useState('');
  return (
    <form className="row" onSubmit={(e) => { e.preventDefault(); if (t.trim()) { ctx.log(t.trim()); setT(''); } }}>
      <input className="grow" value={t} onChange={(e) => setT(e.target.value)} placeholder="Registrar acontecimento / ação dos jogadores…" />
      <button className="m-tbtn gold">Registrar</button>
    </form>
  );
}

export function StoryModule(ctx: MasterCtx) {
  const { vault } = ctx;
  return (
    <div className="m-page">
      <h1 className="m-h1">História completa</h1>
      <p className="muted">Versão inicial editável. Edições ficam apenas neste navegador (ver Configurações para exportar).</p>
      {[...vault.story, ...vault.rules].map((s) => (
        <Collapse key={s.id} id={s.id} title={s.title} open={ctx.focus === s.id || s.id === 'verdade'} right={<FavButton ctx={ctx} k={`historia:${s.title}`} />}>
          <Editable ctx={ctx} k={`story:${s.id}`} original={s.body} readTitle={s.title} />
        </Collapse>
      ))}
      <Collapse title="Regras de recuperação (configurável)" open>
        <textarea className="full" rows={3} value={ctx.ms.recovery} onChange={(e) => ctx.setMs((s) => ({ ...s, recovery: e.target.value }))} />
        <p className="tiny muted">Regra desta aventura — não é regra oficial do livro.</p>
      </Collapse>
    </div>
  );
}

export function GuideModule(ctx: MasterCtx) {
  const { vault } = ctx;
  return (
    <div className="m-page">
      <h1 className="m-h1">Guia de condução</h1>
      {vault.guide.map((s) => (
        <Collapse key={s.id} title={s.title} open={ctx.focus === s.id || s.id === 'liberar'}>
          <Editable ctx={ctx} k={`guide:${s.id}`} original={s.body} />
        </Collapse>
      ))}
      <h2 className="m-h2">Narrações</h2>
      {vault.narrations.map((n) => (
        <section key={n.id} className="m-card block block-narracao">
          <div className="block-head">
            <span className="block-kind">NARRAÇÃO</span> <strong>{n.title}</strong>
            <button className="m-tbtn" onClick={() => ctx.read(n.title, ctx.txt(`narr:${n.id}`, n.body))}><BookOpenText size={14} /> Modo leitura</button>
          </div>
          <Editable ctx={ctx} k={`narr:${n.id}`} original={n.body} readTitle={n.title} />
        </section>
      ))}
    </div>
  );
}

export function ChecklistModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const groups = [...new Set(vault.checklist.map((c) => c.group))];
  const done = ms.checklist;
  return (
    <div className="m-page">
      <h1 className="m-h1">Checklist de preparação</h1>
      <p>{done.length} de {vault.checklist.length} concluídos.</p>
      {groups.map((g) => (
        <section key={g} className="m-card">
          <h2 className="m-h2">{g}</h2>
          {vault.checklist.filter((c) => c.group === g).map((c) => (
            <label key={c.id} className="check block-check">
              <input type="checkbox" checked={done.includes(c.id)} onChange={(e) => setMs((s) => ({ ...s, checklist: e.target.checked ? [...s.checklist, c.id] : s.checklist.filter((x) => x !== c.id) }))} />
              <span>{c.text}</span>
            </label>
          ))}
        </section>
      ))}
    </div>
  );
}

export function NotesModule(ctx: MasterCtx) {
  const { ms, setMs, vault } = ctx;
  const [sel, setSel] = useState<string | null>(ms.notes[0]?.id ?? null);
  const [confirmDel, setConfirmDel] = useState(false);
  const note = ms.notes.find((n) => n.id === sel);
  const upd = (patch: Partial<{ title: string; body: string }>) =>
    setMs((s) => ({ ...s, notes: s.notes.map((n) => (n.id === sel ? { ...n, ...patch, updatedAt: new Date().toISOString() } : n)) }));

  function exportMd() {
    const lines = [`# Sessão — A Última Noite do Ano`, '', `Ciclo: ${cycleLabel(ms.cycle)} · Horário: ${fmtTime(ms.time)}`, '', '## Registro', ...ms.log.slice().reverse().map((l) => `- [C${l.cycle} ${fmtTime(l.time)}] ${l.text}`), '', '## Anotações'];
    for (const n of ms.notes) lines.push('', `### ${n.title}`, '', n.body);
    lines.push('', '## Evidências', ...vault.evidence.map((e) => `- ${e.title}: ${ms.evidence[e.id] ?? 'nao'}`));
    lines.push('', '## Textos editados', ...Object.keys(ms.overrides).map((k) => `- ${k}`));
    downloadText('resumo-sessao.md', lines.join('\n'), 'text/markdown');
  }

  return (
    <div className="m-page">
      <h1 className="m-h1">Anotações</h1>
      <div className="row wrap">
        <button className="m-tbtn gold" onClick={() => { const n = { id: uid('nt'), title: 'Nova anotação', body: '', updatedAt: new Date().toISOString() }; setMs((s) => ({ ...s, notes: [n, ...s.notes] })); setSel(n.id); }}><Plus size={14} /> Nova</button>
        <button className="m-tbtn" onClick={exportMd}><Download size={14} /> Resumo em Markdown</button>
        <button className="m-tbtn" onClick={() => downloadText('anotacoes.json', JSON.stringify({ notes: ms.notes, log: ms.log }, null, 2))}><Download size={14} /> JSON</button>
        <label className="m-tbtn">
          <Upload size={14} /> Importar JSON
          <input type="file" accept="application/json" hidden onChange={async (e) => {
            const f = e.target.files?.[0];
            if (!f) return;
            try {
              const data = JSON.parse(await readFileText(f));
              setMs((s) => ({ ...s, notes: [...(data.notes ?? []), ...s.notes], log: [...(data.log ?? []), ...s.log] }));
              toast('Anotações importadas.', 'ok');
            } catch {
              toast('Arquivo inválido.', 'erro');
            }
          }} />
        </label>
      </div>
      <div className="notes-layout">
        <ul className="notes-list">
          {ms.notes.map((n) => (
            <li key={n.id}><button className={`m-nav ${sel === n.id ? 'active' : ''}`} onClick={() => setSel(n.id)}>{n.title || 'Sem título'}</button></li>
          ))}
          {ms.notes.length === 0 && <li className="muted">Nenhuma anotação.</li>}
        </ul>
        {note && (
          <div className="m-card notes-editor">
            <input className="note-title" value={note.title} onChange={(e) => upd({ title: e.target.value })} aria-label="Título" />
            <textarea rows={16} value={note.body} onChange={(e) => upd({ body: e.target.value })} aria-label="Texto da anotação" />
            <div className="row">
              <span className="tiny muted">Salvo automaticamente · {fmtRealTime(note.updatedAt)}</span>
              <button className="m-tbtn danger" onClick={() => setConfirmDel(true)}><Trash2 size={14} /> Excluir</button>
            </div>
          </div>
        )}
      </div>
      <section className="m-card">
        <h2 className="m-h2">Registro de acontecimentos e ações dos jogadores</h2>
        <QuickLog ctx={ctx} />
        <ul className="m-list small">
          {ms.log.map((l) => (
            <li key={l.id}><span className="muted">C{l.cycle} {fmtTime(l.time)}</span> {l.text}</li>
          ))}
        </ul>
      </section>
      <Confirm open={confirmDel} onClose={() => setConfirmDel(false)} title="Excluir anotação?" text="Esta anotação será removida." danger confirmLabel="Excluir" onConfirm={() => { setMs((s) => ({ ...s, notes: s.notes.filter((n) => n.id !== sel) })); setSel(null); }} />
    </div>
  );
}
