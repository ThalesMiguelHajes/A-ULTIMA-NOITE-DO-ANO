// Conduzir ao vivo: uma tela para mestrar (mapa, acontecimentos, agentes, NPCs, registro rápido).
// Usa o mesmo estado e serviços das outras telas; nada aqui avança o relógio nem age sozinho.
import { useMemo, useState } from 'react';
import { ChevronDown, ChevronUp, Copy, Dice5, MessageSquare, Send, Undo2 } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { Campaign } from '../../../types/narrative';
import { PLAYER_IDS, type PlayerId } from '../../../types';
import { INACTIVE } from '../../../content/shared/participants';
import { profilesBundle } from '../../../services/vault';
import { usePersistent } from '../../../hooks/usePersistent';
import { fmtTime, parseTime } from '../../../utils/time';
import { uid } from '../../../utils/random';
import { roll } from '../../../features/dice/engine';
import { parseSheet, testExpr } from '../../../content/shared/pericias';
import { circuits } from '../../../content/shared/map';
import { autoSnapshot } from '../../../services/backup';
import { mesaEnabled } from '../../../services/mesa';
import { openConversation, sendMessage } from '../../../services/chat';
import { Modal, toast } from '../../../components/ui';
import { useNar } from '../narrative/useNar';
import { LiveMapModule } from './livemap';
import { CycleEvents } from './cycleEvents';
import { initCont, LoopTool, type ContState } from './continue';

export const ACTIVE: PlayerId[] = PLAYER_IDS.filter((p) => !INACTIVE.includes(p));
const pname = (p: string) => profilesBundle.profiles.find((x) => x.id === p)?.characterName ?? p;

export const KINDS = ['acontecimento', 'morte', 'localização', 'condição', 'descoberta', 'objeto', 'improvisação'] as const;
export type Kind = (typeof KINDS)[number];
export interface Entry { id: string; at: string; cycle: number; time: number; text: string; kind: Kind; who: string[]; important: boolean; author: string }
export const OBJ_STATES = ['nao-encontrado', 'encontrado', 'parcial', 'compreendido', 'danificado', 'destruido', 'perdido', 'recuperado', 'molhado', 'inacessivel', 'posse', 'restaurado'] as const;
const OBJ_LABEL: Record<string, string> = { 'nao-encontrado': 'Não encontrado', encontrado: 'Encontrado', parcial: 'Parcialmente investigado', compreendido: 'Compreendido', danificado: 'Danificado', destruido: 'Destruído', perdido: 'Perdido', recuperado: 'Recuperado', molhado: 'Molhado', inacessivel: 'Inacessível', posse: 'Em posse de alguém', restaurado: 'Restaurado pelo ciclo' };
export const NPC_STATES = ['Disponível', 'Acompanhando', 'Ferido', 'Inconsciente', 'Desaparecido', 'Morto', 'Contaminado', 'Preso temporalmente', 'Localização desconhecida'];
export const STAB = ['Normal', 'Sobrecarga', 'Investigado', 'Desligado', 'Danificado', 'Destruído', 'Reparado'];
export const MAURO = ['Rotina normal', 'Investigando', 'Acompanhado', 'Impedido de entrar', 'Tentando desligar', 'Destruindo o equipamento', 'Desaparecido', 'Preso em repetição', 'Resgatado'];
export const CIRCUIT = ['Ligado', 'Desligado', 'Sobrecarga', 'Danificado', 'Alimentação auxiliar', 'Interferência paranormal'];
const CIRCUIT_HINT: Record<string, string> = {
  recepcao: 'Recepção às escuras: Lívia/Beatriz reclamam; telefone fixo pode falhar.', iluminacao: 'Áreas externas escuras; ótimo para manifestações.',
  cameras: 'Necessário para ver os registros do CFTV (1.847 noites).', aquecimento: 'Chalés esfriam; NPCs procuram a lareira.',
  portao: 'Portão elétrico.', radio: 'Antena/rádio: transmissões mais nítidas.', subsolo: 'Consumo anormal a cada 43 s; alimenta a instalação.',
};
const CONDS = ['Contaminado por lodo', 'Fragmentos de memória', 'Trauma do ciclo anterior', 'Preso temporalmente', 'Ferido', 'Incapacitado', 'Desaparecido', 'Morto'];

export interface LiveState {
  log: Entry[];
  ini: { active: boolean; round: number; turn: number; order: { id: string; name: string; roll: number | null }[] };
  npcMem: Record<string, number>;
  npcState: Record<string, string>;
  follow: Record<string, string>; // token do NPC → jogador acompanhado
  objects: Record<string, { state: string; holder: string; note: string }>;
  stab: string;
  mauro: string;
  circuits: Record<string, string>;
  subsoloLoop: boolean;
  cond: Record<string, string[]>;
  c3At: string;
  closed: Record<string, boolean>;
}
export const initLive = (): LiveState => ({
  log: [], ini: { active: false, round: 1, turn: 0, order: [] }, npcMem: {}, npcState: {}, follow: {}, objects: {}, stab: 'Normal', mauro: 'Rotina normal',
  circuits: {}, subsoloLoop: true, cond: {}, c3At: '', closed: {},
});
export const migrateLive = (raw: unknown): LiveState => {
  const r = (raw ?? {}) as Partial<LiveState>;
  const b = initLive();
  return { ...b, ...r, ini: { ...b.ini, ...(r.ini ?? {}) } };
};
export function useLive() {
  return usePersistent<LiveState>('mestre', 'ao-vivo', initLive, migrateLive);
}

const NPC_TOKEN: Record<string, string> = { livia: 'npc:Lívia Martins', helena: 'npc:Helena Duarte', gustavo: 'npc:Gustavo Nogueira', mauro: 'npc:Mauro Becker', osvaldo: 'npc:Osvaldo Ribeiro', beatriz: 'npc:Beatriz Ribeiro' };

/** Monta o resumo da sessão (para colar num assistente de IA). Nunca inclui PINs, tokens ou chaves. */
export function buildSummary(o: { cycle: number; time: number; live: LiveState; camp?: Campaign; next: string[]; late: string[]; secrets: boolean; mode: 'curto' | 'completo' | 'ultimos' | 'estado' }) {
  const { live, camp } = o;
  const L: string[] = [];
  const head = `Campanha "A Última Noite do Ano" (Ordem Paranormal 1.3). Ciclo ${String(o.cycle).padStart(2, '0')}, ${fmtTime(o.time)} (horário narrativo).`;
  L.push(head);
  const last = live.log.slice(0, o.mode === 'curto' ? 5 : 15).map((e) => `- [C${String(e.cycle).padStart(2, '0')} ${fmtTime(e.time)}] (${e.kind}) ${e.text}`);
  if (o.mode === 'ultimos') return [head, 'Últimos acontecimentos:', ...last].join('\n');
  const agents = ACTIVE.map((p) => `- ${pname(p)}${live.cond[p]?.length ? ` — ${live.cond[p].join(', ')}` : ''}`);
  const npcs = (camp?.npcs ?? []).map((n) => `- ${n.name}: ${live.npcState[n.id] ?? 'Disponível'}${live.follow[NPC_TOKEN[n.id]] ? ` (acompanha ${pname(live.follow[NPC_TOKEN[n.id]])})` : ''} · memória ${live.npcMem[n.id] ?? n.level}/5`);
  const objs = (camp?.objects ?? []).map((x) => { const s = live.objects[x.id]; return `- ${x.id} ${x.name}: ${OBJ_LABEL[s?.state ?? x.initial] ?? s?.state}${s?.holder ? ` (com ${s.holder})` : ''}${s?.note ? ` — ${s.note}` : ''}`; });
  L.push('', 'Agentes:', ...agents, '', 'NPCs:', ...npcs, '', `Estabilizador: ${live.stab}. Mauro: ${live.mauro}.`, `Circuitos: ${circuits.map((c) => `${c.name} ${live.circuits[c.id] ?? (c.initial ? 'Ligado' : 'Desligado')}`).join(', ')}.`, '', 'Objetos e evidências:', ...objs);
  if (o.next.length) L.push('', 'Próximos acontecimentos obrigatórios:', ...o.next.map((x) => `- ${x}`));
  if (o.late.length) L.push('', 'Pendentes/vencidos:', ...o.late.map((x) => `- ${x}`));
  if (o.mode !== 'estado') L.push('', 'Últimos acontecimentos:', ...last);
  if (o.mode === 'completo' && camp) {
    for (const h of camp.history) L.push('', `Histórico narrado — Ciclo ${String(h.cycle).padStart(2, '0')} (${h.name}):`, ...h.sections.flatMap((s) => s.items.map((i) => `- ${i}`)));
    L.push('', 'Vínculos:', ...camp.bonds.map((b) => `- ${b.title}: ${b.text}`));
  }
  if (!o.secrets) return L.filter((x) => !/SECRETO|Verdade do mestre/i.test(x)).join('\n') + '\n(Resumo sem segredos do mestre.)';
  return L.join('\n');
}

function Panel({ id, title, live, setLive, children, extra }: { id: string; title: string; live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; children: React.ReactNode; extra?: React.ReactNode }) {
  const closed = !!live.closed[id];
  return (
    <section className={`m-card av-panel${closed ? ' closed' : ''}`}>
      <header className="av-ph">
        <button className="av-toggle" onClick={() => setLive((s) => ({ ...s, closed: { ...s.closed, [id]: !closed } }))} aria-expanded={!closed}>
          {closed ? <ChevronDown size={14} /> : <ChevronUp size={14} />} {title}
        </button>
        {extra}
      </header>
      {!closed && <div className="av-pb">{children}</div>}
    </section>
  );
}

export function AoVivoModule(ctx: MasterCtx) {
  const { ms, setMs, vault } = ctx;
  const camp = vault.narrative.campaign;
  const nar = useNar(ctx);
  const [live, setLive] = useLive();
  const [cont, setCont] = usePersistent<ContState>('mestre', 'retomada', initCont, (raw) => ({ ...initCont(), ...(raw as Partial<ContState>) }));
  const [tab, setTab] = useState<'agora' | 'npcs' | 'objetos' | 'mauro' | 'energia' | 'iniciativa' | 'historia' | 'contexto'>('agora');
  const [prep, setPrep] = useState(false);

  // Próximo acontecimento pendente
  const pending = nar.list.filter((h) => ['pendente', 'acontecendo', 'adiado'].includes(nar.status(h)));
  const next = pending.find((h) => h.time >= ms.time);
  const late = pending.filter((h) => h.time < ms.time);

  const log = (text: string, kind: Kind = 'acontecimento', who: string[] = [], important = false) => {
    const e: Entry = { id: uid('ev'), at: new Date().toISOString(), cycle: ms.cycle, time: ms.time, text, kind, who, important, author: 'mestre' };
    setLive((s) => ({ ...s, log: [e, ...s.log].slice(0, 1000) }));
    ctx.log(`[${kind}] ${text}`);
  };

  return (
    <div className="m-page av">
      <header className="av-top">
        <strong>CICLO {String(ms.cycle).padStart(2, '0')}</strong>
        <span className="av-clock">{fmtTime(ms.time)}</span>
        <span className="av-next">{next ? <>Próximo: <b>{fmtTime(next.time)}</b> {next.title} <span className="muted">(em {next.time - ms.time} min)</span></> : 'Sem acontecimentos pendentes à frente.'}</span>
        {late.length > 0 && <span className="tag warn">{late.length} vencido(s)</span>}
        <span className="av-actions">
          <button className="m-tbtn" onClick={() => ctx.go('mesa')}><Dice5 size={14} /> Dados</button>
          <button className="m-tbtn" onClick={() => ctx.go('comms')}><MessageSquare size={14} /> Chat</button>
          <button className="m-tbtn gold" onClick={() => setPrep(true)}>Preparar início do Ciclo 03</button>
        </span>
      </header>

      <QuickLog live={live} setLive={setLive} log={log} camp={camp} />

      <div className="av-grid">
        <Panel id="mapa" title="Mapa" live={live} setLive={setLive}>
          <LiveMapModule {...ctx} embedded follow={live.follow} />
        </Panel>

        <Panel id="lado" title="Agora" live={live} setLive={setLive} extra={
          <nav className="av-tabs">
            {([['agora', 'Acontecimentos'], ['iniciativa', 'Iniciativa'], ['npcs', 'NPCs'], ['objetos', 'Objetos'], ['mauro', 'Mauro'], ['energia', 'Energia'], ['historia', 'Histórico'], ['contexto', 'Contexto']] as const).map(([k, l]) => (
              <button key={k} className={tab === k ? 'm-tbtn gold' : 'm-tbtn'} onClick={() => setTab(k)}>{l}</button>
            ))}
          </nav>
        }>
          {tab === 'agora' && <CycleEvents ctx={ctx} st={cont} setSt={(f) => setCont((s) => { const r = f(s); return { ...s, mauroEv: r.mauroEv, phoneLog: r.phoneLog }; })} />}
          {tab === 'iniciativa' && <Initiative ctx={ctx} live={live} setLive={setLive} log={log} />}
          {tab === 'npcs' && <Npcs ctx={ctx} camp={camp} live={live} setLive={setLive} log={log} />}
          {tab === 'objetos' && <Objects camp={camp} live={live} setLive={setLive} log={log} ctx={ctx} />}
          {tab === 'mauro' && <MauroCard ctx={ctx} live={live} setLive={setLive} log={log} cont={cont} setCont={setCont} />}
          {tab === 'energia' && <Power live={live} setLive={setLive} log={log} />}
          {tab === 'historia' && <History camp={camp} />}
          {tab === 'contexto' && <Context ctx={ctx} camp={camp} live={live} next={pending.filter((h) => h.time >= ms.time).slice(0, 6).map((h) => `${fmtTime(h.time)} ${h.title}`)} late={late.map((h) => `${fmtTime(h.time)} ${h.title}`)} />}
        </Panel>

        <Panel id="agentes" title="Agentes" live={live} setLive={setLive}>
          <Agents ctx={ctx} live={live} setLive={setLive} log={log} camp={camp} />
        </Panel>
      </div>

      {prep && <PrepareC3 ctx={ctx} live={live} setLive={setLive} setCont={setCont} log={log} onClose={() => setPrep(false)} setMs={setMs} />}
    </div>
  );
}

/* ---------- Registro rápido ---------- */
function QuickLog({ live, setLive, log, camp }: { live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; log: (t: string, k?: Kind, w?: string[], i?: boolean) => void; camp?: Campaign }) {
  const [text, setText] = useState('');
  const [kind, setKind] = useState<Kind>('acontecimento');
  const [who, setWho] = useState<string[]>([]);
  const [imp, setImp] = useState(false);
  const [more, setMore] = useState(false);
  const people = [...ACTIVE.map((p) => ({ id: p, name: pname(p).split(' ')[0] })), ...(camp?.npcs ?? []).map((n) => ({ id: n.id, name: n.name.split(' ')[0] }))];
  const submit = () => {
    if (!text.trim()) return;
    log(text.trim(), kind, who, imp);
    setText(''); setWho([]); setImp(false); setKind('acontecimento');
  };
  return (
    <section className="m-card av-quick">
      <form className="row wrap" onSubmit={(e) => { e.preventDefault(); submit(); }}>
        <input className="quick-input" placeholder="O que acabou de acontecer? (Enter)" aria-label="O que acabou de acontecer?" value={text} onChange={(e) => setText(e.target.value)} />
        <select value={kind} onChange={(e) => setKind(e.target.value as Kind)} aria-label="Tipo">{KINDS.map((k) => <option key={k}>{k}</option>)}</select>
        <button className="m-tbtn gold" disabled={!text.trim()}>Registrar</button>
        <button type="button" className="m-tbtn" onClick={() => setMore((x) => !x)}>{more ? 'menos' : 'quem?'}</button>
        <button type="button" className="m-tbtn" disabled={!live.log.length} title="Desfazer o último registro" onClick={() => setLive((s) => ({ ...s, log: s.log.slice(1) }))}><Undo2 size={14} /></button>
      </form>
      {more && (
        <div className="row wrap av-chips">
          {people.map((p) => <button key={p.id} type="button" className={who.includes(p.id) ? 'chip on' : 'chip'} onClick={() => setWho((w) => w.includes(p.id) ? w.filter((x) => x !== p.id) : [...w, p.id])}>{p.name}</button>)}
          <label className="tiny"><input type="checkbox" checked={imp} onChange={(e) => setImp(e.target.checked)} /> importante</label>
        </div>
      )}
      {live.log.length > 0 && (
        <ul className="av-last">
          {live.log.slice(0, 3).map((e) => <li key={e.id} className={e.important ? 'imp' : ''}><span className="tiny muted">C{String(e.cycle).padStart(2, '0')} {fmtTime(e.time)} · {e.kind}</span> {e.text}</li>)}
        </ul>
      )}
    </section>
  );
}

/* ---------- Agentes ---------- */
function Agents({ ctx, live, setLive, log, camp }: { ctx: MasterCtx; live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; log: (t: string, k?: Kind, w?: string[]) => void; camp?: Campaign }) {
  const { ms, setMs } = ctx;
  const setSheet = (p: string, k: 'pv' | 'pe' | 'san', v: string) => setMs((s) => ({ ...s, nar: { ...s.nar, characters: { ...s.nar.characters, [p]: { ...s.nar.characters[p], [k]: v } } } }));
  return (
    <div className="av-agents">
      {ACTIVE.map((p) => {
        const c = ms.nar.characters[p];
        const conds = live.cond[p] ?? [];
        const mem = camp?.agents.find((a) => a.id === p)?.memory ?? [];
        return (
          <div key={p} className="av-agent">
            <strong>{pname(p)}</strong>
            <div className="av-res">
              {(['pv', 'pe', 'san'] as const).map((k) => (
                <label key={k}>{k.toUpperCase()} <input value={c?.[k] ?? ''} onChange={(e) => setSheet(p, k, e.target.value)} onBlur={(e) => e.target.value && log(`${pname(p)}: ${k.toUpperCase()} ${e.target.value}`, 'condição', [p])} />/{c?.[`${k}Max` as 'pvMax'] || '—'}</label>
              ))}
              {c?.defense && <span className="tiny">DEF {c.defense}</span>}
            </div>
            <div className="row wrap">
              {conds.map((x) => <button key={x} className="chip on" title="Remover condição" onClick={() => { setLive((s) => ({ ...s, cond: { ...s.cond, [p]: conds.filter((y) => y !== x) } })); log(`${pname(p)} deixou de estar: ${x}`, 'condição', [p]); }}>{x} ×</button>)}
              <select value="" onChange={(e) => { const v = e.target.value; if (!v) return; setLive((s) => ({ ...s, cond: { ...s.cond, [p]: [...new Set([...(s.cond[p] ?? []), v])] } })); log(`${pname(p)}: ${v}`, 'condição', [p]); }} aria-label="Adicionar condição">
                <option value="">+ condição</option>{CONDS.map((x) => <option key={x}>{x}</option>)}
              </select>
            </div>
            {mem.length > 0 && <details className="tiny"><summary>Memórias</summary><ul>{mem.map((m) => <li key={m}>{m}</li>)}</ul></details>}
          </div>
        );
      })}
    </div>
  );
}

/* ---------- Iniciativa narrativa ---------- */
function Initiative({ ctx, live, setLive, log }: { ctx: MasterCtx; live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; log: (t: string, k?: Kind) => void }) {
  const ini = live.ini;
  const set = (f: (i: LiveState['ini']) => LiveState['ini']) => setLive((s) => ({ ...s, ini: f(s.ini) }));
  const seeds = ctx.vault.narrative.characters ?? {};
  const rollFor = (p: string) => {
    const sd = seeds[p] ?? {};
    const st = ctx.ms.nar.characters[p] as unknown as Record<string, string> | undefined;
    const sh = parseSheet(sd.notes, sd.skills, st?.notes, st?.skills);
    const expr = testExpr(sh.attrs.AGI ?? 1, sh.bonus['Iniciativa'] ?? 0);
    return { total: roll(expr).total, expr };
  };
  const start = () => {
    set(() => ({ active: true, round: 1, turn: 0, order: ACTIVE.map((p) => ({ id: p, name: pname(p), roll: null })) }));
    log('Iniciativa narrativa iniciada (o relógio não avança por turno).', 'acontecimento');
  };
  const sorted = (o: LiveState['ini']['order']) => [...o].sort((a, b) => (b.roll ?? -99) - (a.roll ?? -99));
  const cur = ini.order[ini.turn];
  return (
    <div>
      <p className="tiny muted">Organiza ações simultâneas; não é necessariamente combate. Valores podem vir das rolagens públicas dos jogadores (digite) ou de uma rolagem local pela ficha (Agilidade + Iniciativa).</p>
      {!ini.active ? <button className="m-tbtn gold" onClick={start}>Iniciar com os 5 agentes</button> : (
        <>
          <ol className="av-ini">
            {ini.order.map((o, i) => (
              <li key={o.id} className={i === ini.turn ? 'cur' : ''}>
                <span>{o.name}</span>
                <input type="number" value={o.roll ?? ''} placeholder="—" aria-label={`Iniciativa de ${o.name}`} onChange={(e) => set((x) => ({ ...x, order: x.order.map((y) => y.id === o.id ? { ...y, roll: e.target.value === '' ? null : Number(e.target.value) } : y) }))} />
                <button className="m-tbtn" title="Rolar pela ficha (local)" onClick={() => { const r = rollFor(o.id); set((x) => ({ ...x, order: x.order.map((y) => y.id === o.id ? { ...y, roll: r.total } : y) })); toast(`${o.name}: ${r.expr} = ${r.total}`, 'ok'); }}><Dice5 size={13} /></button>
                <button className="icon-btn" disabled={i === 0} onClick={() => set((x) => { const a = [...x.order]; [a[i - 1], a[i]] = [a[i], a[i - 1]]; return { ...x, order: a }; })} aria-label="Subir">↑</button>
                <button className="icon-btn" disabled={i === ini.order.length - 1} onClick={() => set((x) => { const a = [...x.order]; [a[i + 1], a[i]] = [a[i], a[i + 1]]; return { ...x, order: a }; })} aria-label="Descer">↓</button>
              </li>
            ))}
          </ol>
          <div className="row wrap">
            <button className="m-tbtn" onClick={() => set((x) => ({ ...x, order: sorted(x.order), turn: 0 }))}>Ordenar</button>
            <button className="m-tbtn" onClick={() => set((x) => (x.turn === 0 ? { ...x, round: Math.max(1, x.round - 1), turn: x.order.length - 1 } : { ...x, turn: x.turn - 1 }))}>Anterior</button>
            <button className="m-tbtn gold" onClick={() => set((x) => (x.turn + 1 >= x.order.length ? { ...x, round: x.round + 1, turn: 0 } : { ...x, turn: x.turn + 1 }))}>Próximo</button>
            <span className="tiny">Rodada {ini.round} · agindo: <strong>{cur?.name ?? '—'}</strong></span>
            <button className="m-tbtn" onClick={() => { const a = prompt(`Ação de ${cur?.name}:`); if (a) log(`${cur?.name}: ${a}`, 'acontecimento'); }}>Registrar ação</button>
            <button className="m-tbtn" onClick={() => { set((x) => ({ ...x, active: false })); log(`Iniciativa encerrada (ordem: ${sorted(ini.order).map((o) => `${o.name} ${o.roll ?? '—'}`).join(', ')})`); }}>Encerrar</button>
          </div>
        </>
      )}
    </div>
  );
}

/* ---------- NPCs: memória, estado, acompanhar, mensagem ---------- */
function Npcs({ ctx, camp, live, setLive, log }: { ctx: MasterCtx; camp?: Campaign; live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; log: (t: string, k?: Kind, w?: string[]) => void }) {
  const [open, setOpen] = useState<string | null>(null);
  const [msg, setMsg] = useState<{ npc: string; to: string; text: string } | null>(null);
  const nar = useNar(ctx);
  if (!camp) return <p className="muted">Sem dados de NPC no cofre.</p>;
  async function send() {
    if (!msg || !msg.text.trim()) return;
    if (!mesaEnabled) return toast('Mesa ao vivo desligada.', 'erro');
    try {
      const cid = await openConversation('npc', [msg.to], msg.npc, '', true);
      await sendMessage(cid, msg.text.trim(), { asKind: 'npc', asName: msg.npc });
      log(`${msg.npc} → ${pname(msg.to)}: “${msg.text.trim()}”`, 'acontecimento', [msg.to]);
      toast('Mensagem enviada.', 'ok'); setMsg(null);
    } catch (e) { toast(e instanceof Error ? e.message : 'Falha ao enviar', 'erro'); }
  }
  return (
    <div className="av-npcs">
      {camp.npcs.map((n) => {
        const lvl = live.npcMem[n.id] ?? n.level;
        const tok = NPC_TOKEN[n.id];
        const where = nar.locate(n.id);
        return (
          <div key={n.id} className="av-npc">
            <div className="row wrap" style={{ alignItems: 'center' }}>
              <button className="cyc-title" onClick={() => setOpen(open === n.id ? null : n.id)}><strong>{n.name}</strong></button>
              <span className="tiny muted">{where.location ? nar.envName(where.location) : ''}</span>
              <span className="tiny">memória</span>
              <button className="icon-btn" onClick={() => setLive((s) => ({ ...s, npcMem: { ...s.npcMem, [n.id]: Math.max(0, lvl - 1) } }))}>−</button>
              <b>{lvl}</b>
              <button className="icon-btn" onClick={() => setLive((s) => ({ ...s, npcMem: { ...s.npcMem, [n.id]: Math.min(5, lvl + 1) } }))}>+</button>
              <select value={live.npcState[n.id] ?? 'Disponível'} onChange={(e) => { const v = e.target.value; setLive((s) => ({ ...s, npcState: { ...s.npcState, [n.id]: v } })); log(`${n.name}: ${v}`, v === 'Morto' ? 'morte' : 'condição', [n.id]); }} aria-label={`Estado de ${n.name}`}>
                {NPC_STATES.map((x) => <option key={x}>{x}</option>)}
              </select>
              <select value={live.follow[tok] ?? ''} onChange={(e) => { const v = e.target.value; setLive((s) => ({ ...s, follow: { ...s.follow, [tok]: v }, npcState: { ...s.npcState, [n.id]: v ? 'Acompanhando' : 'Disponível' } })); if (v) log(`${n.name} acompanha ${pname(v)}`, 'localização', [n.id, v]); }} aria-label={`${n.name} acompanha`}>
                <option value="">não acompanha</option>{ACTIVE.map((p) => <option key={p} value={p}>acompanha {pname(p).split(' ')[0]}</option>)}
              </select>
              <button className="icon-btn" title={`Mensagem como ${n.name}`} onClick={() => setMsg({ npc: n.name, to: ACTIVE[0], text: '' })}><Send size={14} /></button>
            </div>
            {open === n.id && (
              <div className="tiny av-npc-body">
                <p><b>Sabe:</b> {n.knows}</p><p><b>Lembra:</b> {n.remembers}</p><p className="secret"><b>Esconde:</b> {n.hides}</p>
                <p><b>Deseja:</b> {n.wants} · <b>Teme:</b> {n.fears}</p><p><b>Vínculos:</b> {n.bonds}</p><p><b>Última interação:</b> {n.last}</p>
                <p><b>Se mencionarem um ciclo anterior:</b> {n.onPast}</p><p><b>Se anteciparem algo:</b> {n.onAnticipation}</p>
                <p><b>Frases:</b> {n.lines.join(' · ')}</p>
                <p className="muted">0 nenhuma · 1 familiaridade · 2 déjà-vu · 3 fragmentos · 4 memória parcial · 5 consciência completa</p>
              </div>
            )}
          </div>
        );
      })}
      <h3 className="m-h3">Vínculos</h3>
      {camp.bonds.map((b) => <p key={b.title} className="tiny"><b>{b.title}:</b> {b.text}</p>)}
      <Modal open={!!msg} onClose={() => setMsg(null)} title={`Mensagem como ${msg?.npc ?? ''}`}>
        {msg && (
          <form onSubmit={(e) => { e.preventDefault(); void send(); }}>
            <label className="field"><span>Para</span><select value={msg.to} onChange={(e) => setMsg({ ...msg, to: e.target.value })}>{ACTIVE.map((p) => <option key={p} value={p}>{pname(p)}</option>)}</select></label>
            <textarea rows={3} value={msg.text} onChange={(e) => setMsg({ ...msg, text: e.target.value })} placeholder="“Eu lembro de você.”" />
            <button className="m-tbtn gold" disabled={!msg.text.trim()}><Send size={14} /> Enviar</button>
          </form>
        )}
      </Modal>
    </div>
  );
}

/* ---------- Objetos e evidências ---------- */
function Objects({ ctx, camp, live, setLive, log }: { ctx: MasterCtx; camp?: Campaign; live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; log: (t: string, k?: Kind) => void }) {
  const setObj = (id: string, patch: Partial<LiveState['objects'][string]>, base: string) => setLive((s) => ({ ...s, objects: { ...s.objects, [id]: { ...{ state: base, holder: '', note: '' }, ...s.objects[id], ...patch } } }));
  return (
    <div className="av-objs">
      <p className="tiny muted">Descoberta, integridade, local e posse são independentes. Conhecer não é possuir.</p>
      {(camp?.objects ?? []).map((o) => {
        const s = live.objects[o.id] ?? { state: o.initial, holder: '', note: '' };
        return (
          <div key={o.id} className="av-obj">
            <div className="row wrap" style={{ alignItems: 'center' }}>
              <strong>{o.id.startsWith('E') ? `${o.id} — ` : ''}{o.name}</strong>
              <select value={s.state} onChange={(e) => { setObj(o.id, { state: e.target.value }, o.initial); log(`${o.name}: ${OBJ_LABEL[e.target.value]}`, 'objeto'); }} aria-label={`Estado de ${o.name}`}>
                {OBJ_STATES.map((x) => <option key={x} value={x}>{OBJ_LABEL[x]}</option>)}
              </select>
              <input placeholder="com quem / onde" value={s.holder} onChange={(e) => setObj(o.id, { holder: e.target.value }, o.initial)} />
              {o.audio && <button className="m-tbtn" onClick={() => ctx.go('efeitos', o.audio)}>Ouvir gravação de dezembro de 2024</button>}
            </div>
            <p className="tiny"><b>Ciclo 03:</b> {o.c3}</p>
            <p className="tiny muted">{o.history.join(' · ')}</p>
            <input className="tiny" placeholder="observação…" value={s.note} onChange={(e) => setObj(o.id, { note: e.target.value }, o.initial)} />
          </div>
        );
      })}
    </div>
  );
}

/* ---------- Mauro e estabilizador ---------- */
function MauroCard({ ctx, live, setLive, log, cont, setCont }: { ctx: MasterCtx; live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; log: (t: string, k?: Kind) => void; cont: ContState; setCont: (f: (s: ContState) => ContState) => void }) {
  const r = ctx.vault.narrative.retomada;
  const follows = live.follow['npc:Mauro Becker'];
  return (
    <div>
      <div className="row wrap">
        <label className="field"><span>Estabilizador</span><select value={live.stab} onChange={(e) => { const v = e.target.value; if (['Destruído', 'Danificado'].includes(v) && !confirm(`Marcar o estabilizador como ${v}?`)) return; setLive((s) => ({ ...s, stab: v })); log(`Estabilizador: ${v}`, 'objeto'); }}>{STAB.map((x) => <option key={x}>{x}</option>)}</select></label>
        <label className="field"><span>Mauro</span><select value={live.mauro} onChange={(e) => { const v = e.target.value; if (['Desaparecido', 'Preso em repetição'].includes(v) && !confirm(`Confirmar: Mauro ${v.toLowerCase()}?`)) return; setLive((s) => ({ ...s, mauro: v })); log(`Mauro: ${v}`, 'acontecimento'); }}>{MAURO.map((x) => <option key={x}>{x}</option>)}</select></label>
      </div>
      {follows && <p className="cyc-overdue">Mauro acompanha {pname(follows)}: ele NÃO vai sozinho à casa de máquinas enquanto isso valer.</p>}
      {live.stab !== 'Destruído' && <p className="tiny">Com o estabilizador {live.stab.toLowerCase()}, o deslocamento das 22h44 não acontece. Nada muda sozinho.</p>}
      {r && <LoopTool st={cont} setSt={setCont} steps={r.loop} actions={r.loopActions} />}
      <button className="m-tbtn" onClick={() => { const a = prompt('Intervenção na repetição:'); if (a) log(`Repetição de Mauro — intervenção: ${a}`, 'acontecimento'); }}>Registrar intervenção</button>
      <button className="m-tbtn" onClick={() => { if (confirm('Encerrar a repetição (Mauro resgatado/liberado)?')) { setCont((s) => ({ ...s, loop: { ...s.loop, active: false } })); setLive((s) => ({ ...s, mauro: 'Resgatado' })); log('Repetição de Mauro encerrada', 'acontecimento'); } }}>Encerrar repetição</button>
    </div>
  );
}

/* ---------- Quadro elétrico (estado real da pousada, do mestre) ---------- */
function Power({ live, setLive, log }: { live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; log: (t: string, k?: Kind) => void }) {
  return (
    <div>
      <p className="tiny muted">Estado físico dos circuitos da pousada (o painel dos celulares dos jogadores é outro: veja “Quadro de energia”).</p>
      <ul className="av-circ">
        {circuits.map((c) => {
          const v = live.circuits[c.id] ?? (c.initial ? 'Ligado' : 'Desligado');
          return (
            <li key={c.id}>
              <span><b>{c.name}</b> <span className="tiny muted">{c.watts} W</span><br /><span className="tiny">{CIRCUIT_HINT[c.id]}</span></span>
              <select value={v} onChange={(e) => { const nv = e.target.value; setLive((s) => ({ ...s, circuits: { ...s.circuits, [c.id]: nv } })); log(`Circuito ${c.name}: ${nv}`, 'objeto'); }} aria-label={c.name}>{CIRCUIT.map((x) => <option key={x}>{x}</option>)}</select>
            </li>
          );
        })}
      </ul>
      <label className="tiny"><input type="checkbox" checked={live.subsoloLoop} onChange={(e) => setLive((s) => ({ ...s, subsoloLoop: e.target.checked }))} /> Anomalia: o subsolo puxa carga a cada 43 s (lembrete para narrar)</label>
    </div>
  );
}

function History({ camp }: { camp?: Campaign }) {
  if (!camp) return null;
  return (
    <div className="av-hist">
      {camp.history.map((h) => (
        <details key={h.cycle} open={h.cycle === 3}>
          <summary><b>Ciclo {String(h.cycle).padStart(2, '0')} — {h.name}</b> <span className="tiny muted">(narrado)</span></summary>
          {h.sections.map((s) => <div key={s.title}><p className="cont-tag">{s.title}</p><ul>{s.items.map((i) => <li key={i}>{i}</li>)}</ul></div>)}
        </details>
      ))}
      <details><summary><b>Cronologia base do Ciclo 03</b></summary><ul>{camp.chrono3.map((c) => <li key={c.time}><b>{c.time}</b> {c.text}</li>)}</ul></details>
      <details><summary><b>Sugestões de improvisação</b> <span className="tiny muted">(não aconteceram)</span></summary><ul>{camp.suggestions.map((s) => <li key={s}>{s}</li>)}</ul></details>
    </div>
  );
}

function Context({ ctx, camp, live, next, late }: { ctx: MasterCtx; camp?: Campaign; live: LiveState; next: string[]; late: string[] }) {
  const [mode, setMode] = useState<'curto' | 'completo' | 'ultimos' | 'estado'>('curto');
  const [secrets, setSecrets] = useState(true);
  const text = useMemo(() => buildSummary({ cycle: ctx.ms.cycle, time: ctx.ms.time, live, camp, next, late, secrets, mode }), [ctx.ms.cycle, ctx.ms.time, live, camp, next, late, secrets, mode]);
  return (
    <div>
      <div className="row wrap">
        {(['curto', 'completo', 'ultimos', 'estado'] as const).map((m) => <button key={m} className={mode === m ? 'm-tbtn gold' : 'm-tbtn'} onClick={() => setMode(m)}>{{ curto: 'Curto', completo: 'Completo', ultimos: 'Últimos acontecimentos', estado: 'Estado atual' }[m]}</button>)}
        <label className="tiny"><input type="checkbox" checked={!secrets} onChange={(e) => setSecrets(!e.target.checked)} /> sem segredos do mestre</label>
        <button className="m-tbtn gold" onClick={() => void navigator.clipboard.writeText(text).then(() => toast('Resumo copiado.', 'ok'), () => toast('Não foi possível copiar.', 'erro'))}><Copy size={14} /> Copiar resumo para assistência de IA</button>
      </div>
      <pre className="av-summary">{text}</pre>
    </div>
  );
}

/* ---------- Preparar início do Ciclo 03 ---------- */
function PrepareC3({ ctx, live, setLive, setCont, log, onClose, setMs }: { ctx: MasterCtx; live: LiveState; setLive: (f: (s: LiveState) => LiveState) => void; setCont: (f: (s: ContState) => ContState) => void; log: (t: string, k?: Kind) => void; onClose: () => void; setMs: MasterCtx['setMs'] }) {
  const { ms, vault } = ctx;
  const nar = useNar(ctx);
  const camp = vault.narrative.campaign;
  const t1743 = parseTime('17h43') as number;
  const [setTime, setSetTime] = useState(ms.time < t1743);
  const [resetPhys, setResetPhys] = useState(true);
  const cycleOk = ms.cycle === 3;
  const preview = [
    cycleOk ? 'Ciclo atual: 03 (mantido).' : `O site está no Ciclo ${String(ms.cycle).padStart(2, '0')}. Avance o ciclo pelo botão de ciclo antes (ele guarda o histórico); esta preparação não muda o número do ciclo.`,
    setTime ? 'Horário passa a 17h43.' : `Horário mantido em ${fmtTime(ms.time)} (não retrocede).`,
    'Chegada (17h40) marcada como concluída; taças (17h43) marcadas como alteradas.',
    ...(resetPhys ? ['Objetos voltam ao estado inicial do ciclo (memórias ficam).', 'Estabilizador Normal · Mauro em rotina · NPCs disponíveis e sem acompanhar · circuitos padrão.', 'Celular de Kaio: sem gravação · repetição de Mauro desativada.', 'Condições físicas (lodo, preso, morto, desaparecido, ferido, incapacitado) removidas; traumas e fragmentos ficam.', 'Memória dos NPCs nos níveis sugeridos (Lívia 4, Helena 2, Gustavo 1, Mauro 1, Osvaldo 0, Beatriz 3).'] : []),
    'Fichas (PV/PE/SAN) NÃO mudam: revise no painel Agentes.',
    'Um backup completo é guardado antes.',
  ];
  const apply = () => {
    autoSnapshot('antes de preparar o Ciclo 03');
    if (setTime) setMs((s) => ({ ...s, time: t1743 }));
    const chegada = nar.list.find((h) => h.id === 'h-chegada');
    const tacas = nar.list.find((h) => h.id === 'h-tacas');
    if (chegada) nar.setStatus(chegada, 'concluido');
    if (tacas) nar.setStatus(tacas, 'alterado');
    if (resetPhys) {
      const physical = ['Contaminado por lodo', 'Preso temporalmente', 'Ferido', 'Incapacitado', 'Desaparecido', 'Morto'];
      setLive((s) => ({
        ...s, stab: 'Normal', mauro: 'Rotina normal', follow: {}, npcState: {}, circuits: {},
        objects: Object.fromEntries((camp?.objects ?? []).map((o) => [o.id, { state: o.initial, holder: o.id === 'celular' ? 'Kaio' : '', note: '' }])),
        cond: Object.fromEntries(Object.entries(s.cond).map(([k, v]) => [k, v.filter((x) => !physical.includes(x))])),
        npcMem: Object.fromEntries((camp?.npcs ?? []).map((n) => [n.id, n.level])),
        c3At: new Date().toISOString(),
      }));
      setCont((s) => ({ ...s, phone: { ...s.phone, state: 'Sem celular no local', position: '', startedAt: '' }, loop: { ...s.loop, active: false }, branch: '' }));
    } else setLive((s) => ({ ...s, c3At: new Date().toISOString() }));
    log('Início do Ciclo 03 preparado (Memórias Residuais): 17h43, Lívia segurou as taças e disse a Kim “Você voltou”.', 'acontecimento');
    toast('Ciclo 03 preparado. Backup guardado em Backup.', 'ok');
    onClose();
  };
  return (
    <Modal open onClose={onClose} title="Preparar início do Ciclo 03" wide>
      {live.c3At && <p className="warn-text">Já preparado em {new Date(live.c3At).toLocaleString('pt-BR')}. Repetir só se tiver certeza.</p>}
      <ul>{preview.map((p) => <li key={p}>{p}</li>)}</ul>
      <label className="tiny"><input type="checkbox" checked={setTime} onChange={(e) => setSetTime(e.target.checked)} disabled={ms.time >= t1743 && !setTime ? false : false} /> Ajustar horário para 17h43 {ms.time > t1743 && <b>(vai voltar o relógio!)</b>}</label><br />
      <label className="tiny"><input type="checkbox" checked={resetPhys} onChange={(e) => setResetPhys(e.target.checked)} /> Restaurar o estado físico do ciclo</label>
      <div className="row wrap" style={{ marginTop: 10 }}>
        <button className="m-tbtn gold" disabled={!cycleOk} onClick={() => { if (confirm('Confirmar a preparação do Ciclo 03? Um backup será guardado antes.')) apply(); }}>Confirmar</button>
        <button className="m-tbtn" onClick={onClose}>Cancelar</button>
      </div>
    </Modal>
  );
}
