// Controle do tempo narrativo: barra superior, revisão de intervalo,
// fim do intervalo (23h59) e avanço/reinício de ciclo.
import { useEffect, useState } from 'react';
import { AlertTriangle, ChevronsRight, FastForward, Hourglass, NotebookPen, RotateCcw, SkipForward } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { HappeningStatus, ResolvedHappening } from '../../../types/narrative';
import { Modal } from '../../../components/ui';
import { fmtTime, parseTime } from '../../../utils/time';
import { CYCLE_BEGIN, CYCLE_FINISH, happeningsBetween, nextHappening } from '../../../features/narrative/engine';
import { STATUS_LABEL, type Nar } from './useNar';
import { createNarrativeState } from '../masterState';

export interface PendingTime {
  from: number;
  to: number;
  reason?: string;
}

/** Barra superior narrativa: ciclo, nome, horário, controles e próximo acontecimento. */
export function NarrativeBar({ ctx, nar, onCycle }: { ctx: MasterCtx; nar: Nar; onCycle: (kind: 'advance' | 'restart') => void }) {
  const { ms } = ctx;
  const [input, setInput] = useState('');
  const [notes, setNotes] = useState(false);
  const next = nextHappening(nar.list, ms.time + 1, (h) => nar.status(h));
  const req = (to: number) => ctx.requestTime(Math.max(0, Math.min(CYCLE_FINISH, to)));
  return (
    <div className="nb">
      <button className="m-pill nb-cycle" onClick={() => ctx.go('linha')} title="Ciclo atual">
        <Hourglass size={14} /> <strong>Ciclo {String(ms.cycle).padStart(2, '0')}</strong> <span>{nar.def.name}</span>
      </button>
      <div className="m-time">
        <button className="m-tbtn" onClick={() => req(ms.time - 5)} aria-label="Voltar 5 minutos">−5</button>
        <input
          className="m-time-input"
          value={input || fmtTime(ms.time)}
          onFocus={() => setInput(fmtTime(ms.time))}
          onChange={(e) => setInput(e.target.value)}
          onBlur={() => {
            const t = parseTime(input);
            if (t != null && t !== ms.time) req(t);
            setInput('');
          }}
          onKeyDown={(e) => e.key === 'Enter' && (e.target as HTMLInputElement).blur()}
          aria-label="Definir horário manualmente"
        />
        {[5, 10, 15, 30, 60].map((d) => (
          <button key={d} className="m-tbtn" onClick={() => req(ms.time + d)} aria-label={`Avançar ${d} minutos`}>{d === 60 ? '+1h' : `+${d}`}</button>
        ))}
        <button className="m-tbtn" onClick={() => next && req(next.time)} disabled={!next} title="Ir para o próximo acontecimento"><SkipForward size={14} /></button>
        <button className="m-tbtn" onClick={() => onCycle('restart')} title="Reiniciar ciclo"><RotateCcw size={14} /></button>
        <button className="m-tbtn gold" onClick={() => onCycle('advance')} title="Avançar ciclo"><FastForward size={14} /></button>
      </div>
      {next && (
        <button className="m-pill nb-next" onClick={() => ctx.go('linha', next.id)} title="Próximo acontecimento">
          <ChevronsRight size={14} /> <strong>{fmtTime(next.time)}</strong> {next.title}
        </button>
      )}
      <button className="m-tbtn" onClick={() => setNotes(true)} title="Anotações rápidas"><NotebookPen size={16} /></button>
      <Modal open={notes} onClose={() => setNotes(false)} title="Anotações rápidas">
        <textarea className="nb-notes" rows={12} value={nar.n.quickNotes} onChange={(e) => nar.setNar((x) => ({ ...x, quickNotes: e.target.value }))} placeholder="Anote decisões, nomes, consequências…" autoFocus />
        <p className="tiny muted">Salvas automaticamente; entram no histórico ao encerrar o ciclo.</p>
      </Modal>
    </div>
  );
}

const CHOICES: { st: HappeningStatus; label: string }[] = [
  { st: 'concluido', label: 'Confirmar' },
  { st: 'alterado', label: 'Alterado' },
  { st: 'impedido', label: 'Impedido' },
  { st: 'adiado', label: 'Adiar' },
  { st: 'ignorado', label: 'Ignorar' },
];

/** Lista os acontecimentos do intervalo e aguarda a decisão do mestre. */
export function IntervalReview({ ctx, nar, pending, onClose }: { ctx: MasterCtx; nar: Nar; pending: PendingTime | null; onClose: (reachedEnd: boolean) => void }) {
  const [choice, setChoice] = useState<Record<string, HappeningStatus | undefined>>({});
  const items: ResolvedHappening[] = pending ? happeningsBetween(nar.list, pending.from, pending.to, (h) => nar.status(h)) : [];
  useEffect(() => {
    if (!pending) return;
    const init: Record<string, HappeningStatus | undefined> = {};
    for (const h of happeningsBetween(nar.list, pending.from, pending.to, (x) => nar.status(x))) init[h.id] = h.irreversible ? undefined : 'concluido';
    setChoice(init);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pending?.from, pending?.to]);
  if (!pending) return null;
  const undecided = items.filter((h) => !choice[h.id]);
  const apply = (to: number) => {
    for (const h of items) {
      const st = choice[h.id];
      if (st && (h.time <= to || st === 'adiado')) nar.setStatus(h, st);
    }
    ctx.setMs((s) => ({ ...s, time: to }));
    onClose(to >= CYCLE_FINISH);
  };
  const going = pending.to > pending.from;
  return (
    <Modal open onClose={() => onClose(false)} title={`${going ? 'Avançar' : 'Voltar'} para ${fmtTime(pending.to)}`} wide>
      {items.length === 0 ? (
        <p className="muted">Nenhum acontecimento pendente entre {fmtTime(pending.from)} e {fmtTime(pending.to)}.</p>
      ) : (
        <>
          <p>Entre <strong>{fmtTime(pending.from)}</strong> e <strong>{fmtTime(pending.to)}</strong> estão previstos:</p>
          <ul className="iv-list">
            {items.map((h) => (
              <li key={h.id} className={`iv-item ${h.irreversible ? 'irrev' : ''}`}>
                <div className="iv-head">
                  <strong>{fmtTime(h.time)}</strong> {h.title} <span className="tiny muted">· {nar.envName(h.location)}</span>
                  {h.irreversible && <span className="tag tiny danger"><AlertTriangle size={12} /> irreversível — decida</span>}
                  {nar.status(h) === 'adiado' && <span className="tag tiny">adiado</span>}
                </div>
                {h.changes.length > 0 && <p className="iv-change">{h.changes[h.changes.length - 1]}</p>}
                {h.consequences && <p className="tiny muted">Consequência: {h.consequences}</p>}
                <div className="seg">
                  {CHOICES.map((c) => (
                    <button key={c.st} className={`seg-btn ${choice[h.id] === c.st ? 'on' : ''}`} onClick={() => setChoice((x) => ({ ...x, [h.id]: c.st }))}>{c.label}</button>
                  ))}
                </div>
              </li>
            ))}
          </ul>
          <p className="tiny muted">Acontecimentos irreversíveis nunca são executados automaticamente. Nada é enviado aos celulares.</p>
        </>
      )}
      <div className="row wrap">
        <button className="m-tbtn gold" disabled={undecided.length > 0} onClick={() => apply(pending.to)}>
          {undecided.length > 0 ? `Decida ${undecided.length} acontecimento(s)` : `Aplicar e ir para ${fmtTime(pending.to)}`}
        </button>
        {going && items.length > 0 && items[0].time > pending.from && items[0].time < pending.to && (
          <button className="m-tbtn" onClick={() => { ctx.setMs((s) => ({ ...s, time: items[0].time })); onClose(false); }}>Parar em {fmtTime(items[0].time)} (antes de decidir)</button>
        )}
        <button className="m-tbtn" onClick={() => onClose(false)}>Cancelar</button>
      </div>
    </Modal>
  );
}

/** Modal de fim do intervalo temporal (23h59). */
export function EndOfInterval({ ctx, nar, open, onClose, onCycle }: { ctx: MasterCtx; nar: Nar; open: boolean; onClose: () => void; onCycle: () => void }) {
  const [t, setT] = useState('');
  return (
    <Modal open={open} onClose={onClose} title="O intervalo temporal chegou ao fim.">
      <p className="muted">Ciclo {String(ctx.ms.cycle).padStart(2, '0')} — {nar.def.name}. Nada acontece automaticamente: escolha.</p>
      <div className="col end-opts">
        <button className="m-tbtn gold" onClick={() => { onClose(); onCycle(); }}>Executar encerramento do ciclo</button>
        <button className="m-tbtn" onClick={onClose}>Interromper encerramento</button>
        <button className="m-tbtn" onClick={() => { onClose(); ctx.go('combate'); }}>Iniciar confronto</button>
        <button className="m-tbtn" onClick={() => { onClose(); ctx.go('procedimento'); }}>Aplicar desfecho</button>
        <div className="row">
          <input className="tiny-input" value={t} onChange={(e) => setT(e.target.value)} placeholder="23h40" aria-label="Novo horário" />
          <button className="m-tbtn" onClick={() => { const v = parseTime(t); if (v != null) { ctx.setMs((s) => ({ ...s, time: v })); onClose(); } }}>Alterar horário</button>
        </div>
      </div>
    </Modal>
  );
}

/** Encerramento / reinício de ciclo com registro no histórico. */
export function CycleChange({ ctx, nar, kind, onClose }: { ctx: MasterCtx; nar: Nar; kind: 'advance' | 'restart' | null; onClose: () => void }) {
  const [reason, setReason] = useState('');
  const [decisions, setDecisions] = useState('');
  if (!kind) return null;
  const nextCycle = kind === 'advance' ? ctx.ms.cycle + 1 : ctx.ms.cycle;
  const nextDef = nar.nv.cycles.find((c) => c.cycle === nextCycle);
  const confirm = () => {
    const snap = { ...nar.snapshot(reason || (kind === 'advance' ? 'Encerramento do ciclo' : 'Reinício do ciclo')), decisions };
    const cyc = ctx.ms.cycle;
    ctx.setMs((s) => {
      const status = kind === 'restart' ? Object.fromEntries(Object.entries(s.nar.status).filter(([k]) => !k.startsWith(`${cyc}:`))) : s.nar.status;
      const objects = kind === 'restart' ? Object.fromEntries(Object.entries(s.nar.objects).filter(([k]) => !k.startsWith(`${cyc}:`))) : s.nar.objects;
      const visited = { ...s.nar.visited };
      if (kind === 'restart') delete visited[cyc];
      return {
        ...s,
        cycle: nextCycle,
        time: CYCLE_BEGIN,
        nar: { ...s.nar, status, objects, visited, snapshots: [snap, ...s.nar.snapshots], npcManual: {}, blackout: 'auto', variant: {}, currentEnv: createNarrativeState().currentEnv, cycleStartedAt: new Date().toISOString(), endModalSeen: {} },
      };
    });
    ctx.log(kind === 'advance' ? `Ciclo ${cyc} encerrado → ciclo ${nextCycle}` : `Ciclo ${cyc} reiniciado`);
    setReason('');
    setDecisions('');
    onClose();
  };
  return (
    <Modal open onClose={onClose} title={kind === 'advance' ? `Encerrar ciclo ${String(ctx.ms.cycle).padStart(2, '0')} e iniciar o ${String(nextCycle).padStart(2, '0')}` : `Reiniciar o ciclo ${String(ctx.ms.cycle).padStart(2, '0')}`} wide>
      {kind === 'advance' && (
        <section className="block block-narracao">
          <span className="block-kind">NARRAÇÃO DE ENCERRAMENTO</span>
          {nar.def.closingNarration.split('\n\n').map((p, i) => <p key={i}>{p}</p>)}
          <button className="m-tbtn" onClick={() => ctx.read('Encerramento', nar.def.closingNarration)}>Ler em tela cheia</button>
        </section>
      )}
      <p className="tiny muted">Um registro do ciclo (locais, pistas, mortes, decisões, eventos, acontecimentos) é salvo no histórico. O histórico nunca é apagado ao reiniciar.</p>
      <label className="m-label">Motivo<input value={reason} onChange={(e) => setReason(e.target.value)} placeholder={kind === 'advance' ? 'Morte às 23h59, explosão, decisão…' : 'Reinício antecipado…'} /></label>
      <label className="m-label">Decisões importantes<textarea rows={3} value={decisions} onChange={(e) => setDecisions(e.target.value)} /></label>
      {kind === 'advance' && nextDef && <p>Próximo: <strong>Ciclo {String(nextCycle).padStart(2, '0')} — {nextDef.name}</strong>. {nextDef.objective}</p>}
      {kind === 'advance' && !nextDef && <p>Próximo: <strong>ciclo extra {String(nextCycle).padStart(2, '0')}</strong> (baseado no ciclo 05, personalizável em Histórico de ciclos).</p>}
      <div className="row">
        <button className="m-tbtn gold" onClick={confirm}>{kind === 'advance' ? 'Encerrar e avançar' : 'Reiniciar'}</button>
        <button className="m-tbtn" onClick={onClose}>Cancelar</button>
      </div>
    </Modal>
  );
}

export { STATUS_LABEL };
