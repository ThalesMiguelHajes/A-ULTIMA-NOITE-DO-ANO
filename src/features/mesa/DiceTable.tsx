// Mesa de dados: histórico público das rolagens oficiais (geradas no servidor).
import { useEffect, useMemo, useRef, useState } from 'react';
import { Dices } from 'lucide-react';
import { listRolls, onMesaStatus, rollOfficial, subscribeRolls, type MesaStatus, type RollRow } from '../../services/mesa';
import type { ProfileId } from '../../types';
import { ATTRS, GRAUS, PERICIAS, explain, testExpr, type Attr, type SheetDice } from '../../content/shared/pericias';
import { usePersistent } from '../../hooks/usePersistent';
import { pendingFor, reqTitle, requestRollIdem, subscribeRequests, type RollReq } from '../../services/rollRequests';

type Saved = Record<string, { attrs?: Partial<Record<Attr, number>>; bonus?: Record<string, number> }>;

export interface Actor { id: string; name: string; npc?: boolean }

const STATUS: Record<MesaStatus, string> = { desligado: 'Mesa desligada', conectando: 'Conectando…', online: 'Online', offline: 'Offline — reconectando', erro: 'Sem conexão com a mesa' };

function RollCard({ r, showDt }: { r: RollRow; showDt: boolean }) {
  const d20 = r.dice.find((g) => g.sides === 20);
  const nat = d20?.kept.length === 1 ? d20.kept[0] : null;
  const dtVisible = r.dt != null && (r.dt_public || showDt);
  const ok = r.dt != null ? r.total >= r.dt : null;
  return (
    <article className={`roll-card ${r.is_npc ? 'npc' : ''}`}>
      <header>
        <strong>{r.actor_name.toUpperCase()}</strong>{r.is_npc && <span className="tag tiny">NPC</span>}
        <span className="tiny muted">{new Date(r.created_at).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}</span>
      </header>
      {r.label && <p className="roll-label">{r.label}</p>}
      <p className="tiny muted"><code>{r.expression}</code></p>
      <p className="roll-dice">
        {r.dice.map((g, gi) => {
          const kept = [...g.kept];
          return g.rolls.map((v, i) => {
            const k = kept.indexOf(v);
            const isKept = k >= 0;
            if (isKept) kept.splice(k, 1);
            return <span key={`${gi}-${i}`} className={`die ${isKept ? 'kept' : 'dropped'}`} title={`d${g.sides}`}>{String(v).padStart(2, '0')}</span>;
          });
        })}
        {r.modifier !== 0 && <span className="die mod">{r.modifier > 0 ? '+' : ''}{r.modifier}</span>}
      </p>
      <p className="roll-total">= <strong>{r.total}</strong>
        {nat === 20 && <span className="tag tiny ok">20 natural</span>}
        {nat === 1 && <span className="tag tiny warn">1 natural</span>}
        {dtVisible && <span className={`tag tiny ${ok ? 'ok' : 'warn'}`}>DT {r.dt} — {ok ? 'SUCESSO' : 'FALHA'}{!r.dt_public ? ' (DT oculta)' : ''}</span>}
      </p>
      <p className="tiny muted">#{r.id.slice(0, 8)} · verificado pelo servidor</p>
    </article>
  );
}

export function DiceTable({ me, actors, master = false, sheets = {} }: { me: ProfileId; actors: Actor[]; master?: boolean; sheets?: Record<string, SheetDice> }) {
  const [rows, setRows] = useState<RollRow[]>([]);
  const [st, setSt] = useState<{ s: MesaStatus; e: string }>({ s: 'conectando', e: '' });
  const [actor, setActor] = useState(actors[0]?.id ?? '');
  const [customName, setCustomName] = useState('');
  const [expr, setExpr] = useState('1d20');
  const [label, setLabel] = useState('');
  const [dt, setDt] = useState('');
  const [dtPublic, setDtPublic] = useState(true);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [filter, setFilter] = useState<'todos' | 'meu' | 'npc'>('todos');
  const idem = useRef<string | null>(null);
  const [kind, setKind] = useState('Percepção'); // perícia, "attr:AGI" ou "livre"
  const [extra, setExtra] = useState('');
  const [saved, setSaved] = usePersistent<Saved>(me, 'pericias', () => ({}));
  const [reqs, setReqs] = useState<RollReq[]>([]);
  const [reqId, setReqId] = useState<string | null>(null);
  useEffect(() => (master ? undefined : subscribeRequests(me, (r) => setReqs(r))), [me, master]);
  const pending = master ? [] : pendingFor(me, reqs, rows);
  function prepare(q: RollReq) {
    setKind(q.kind);
    if (q.kind === 'livre') setExpr(q.expr);
    setLabel(q.detail);
    setDt(q.dt_public && q.dt != null ? String(q.dt) : '');
    setDtPublic(q.dt_public);
    setReqId(q.id);
    idem.current = requestRollIdem(q.id, me);
  }

  useEffect(() => onMesaStatus((s, e) => setSt({ s, e })), []);
  useEffect(() => subscribeRolls(me, setRows), [me]);

  const a = actors.find((x) => x.id === actor);
  const sheet = sheets[actor];
  const mine = saved[actor] ?? {};
  const per = PERICIAS.find((x) => x.name === kind);
  const attrId: Attr | null = per ? per.attr : kind.startsWith('attr:') ? (kind.slice(5) as Attr) : null;
  const attrVal = attrId ? (mine.attrs?.[attrId] ?? sheet?.attrs[attrId]) : undefined;
  const grade = per ? (mine.bonus?.[per.name] ?? sheet?.bonus[per.name] ?? 0) : 0;
  const extraN = Number(extra.replace(',', '.')) || 0;
  const built = attrId && attrVal != null ? testExpr(attrVal, grade + extraN) : null;
  const finalExpr = kind === 'livre' ? expr : built ?? '';
  const finalLabel = kind === 'livre' ? label : `${per ? per.name : ATTRS.find((x) => x.id === attrId)?.name ?? ''}${attrId ? ` (${attrId})` : ''}${label ? ` — ${label}` : ''}`;
  const setAttr = (v: string) => { if (!attrId) return; const n = v === '' ? undefined : Number(v); setSaved((x) => ({ ...x, [actor]: { ...x[actor], attrs: { ...x[actor]?.attrs, [attrId]: n } } })); idem.current = null; };
  const setGrade = (v: number) => { if (!per) return; setSaved((x) => ({ ...x, [actor]: { ...x[actor], bonus: { ...x[actor]?.bonus, [per.name]: v } } })); idem.current = null; };
  async function roll() {
    if (!a || !finalExpr) return;
    setBusy(true);
    setErr('');
    idem.current ??= reqId ? requestRollIdem(reqId, me) : crypto.randomUUID(); // reenvio após falha não duplica
    try {
      const name = a.id === 'npc-livre' ? customName.trim() || 'Ameaça desconhecida' : a.name;
      const r = await rollOfficial({ expr: finalExpr, label: finalLabel, actorId: a.npc ? `npc:${name}` : a.id, actorName: name, isNpc: !!a.npc, dt: dt ? Number(dt) : null, dtPublic }, idem.current);
      idem.current = null;
      if (reqId) { setReqId(null); setLabel(''); setDt(''); setDtPublic(true); }
      setRows((x) => [r, ...x.filter((y) => y.id !== r.id)]);
      void listRolls().then(setRows, () => {});
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Falha na rolagem');
    } finally {
      setBusy(false);
    }
  }
  const shown = useMemo(() => rows.filter((r) => filter === 'todos' || (filter === 'npc' ? r.is_npc : r.actor_id === me)), [rows, filter, me]);
  const online = st.s === 'online';
  return (
    <div className="dice-table">
      <p className="tiny"><span className={`tag tiny ${online ? 'ok' : 'warn'}`}>{STATUS[st.s]}</span> {st.e && <span className="muted">{st.e}</span>}</p>
      {pending.length > 0 && (
        <div className="roll-requests" role="status">
          {pending.map((q) => (
            <div key={q.id} className={`roll-request ${reqId === q.id ? 'on' : ''}`}>
              <span><strong>O mestre pediu um teste:</strong> {reqTitle(q)}</span>
              <button className="btn btn-primary" onClick={() => prepare(q)}>{reqId === q.id ? 'Pronto — role abaixo' : 'Preparar este teste'}</button>
            </div>
          ))}
        </div>
      )}
      <div className="roll-form">
        {actors.length > 1 && (
          <select value={actor} onChange={(e) => setActor(e.target.value)} aria-label="Quem rola">
            {actors.map((x) => <option key={x.id} value={x.id}>{x.name}{x.npc ? ' (NPC)' : ''}</option>)}
          </select>
        )}
        {actor === 'npc-livre' && <input value={customName} onChange={(e) => setCustomName(e.target.value)} placeholder="Nome público (ex.: Ameaça desconhecida)" />}
        <select value={kind} onChange={(e) => { setKind(e.target.value); setReqId(null); idem.current = null; }} aria-label="O que rolar">
          <optgroup label="Perícias">{PERICIAS.map((x) => <option key={x.name} value={x.name}>{x.name} ({x.attr})</option>)}</optgroup>
          <optgroup label="Atributo puro">{ATTRS.map((x) => <option key={x.id} value={`attr:${x.id}`}>{x.name}</option>)}</optgroup>
          <option value="livre">Outra rolagem (dano, fórmula livre)…</option>
        </select>
        {kind !== 'livre' ? (
          <>
            <div className="row wrap">
              <label className="tiny">{ATTRS.find((x) => x.id === attrId)?.name}
                <input type="number" min={0} max={10} value={attrVal ?? ''} onChange={(e) => setAttr(e.target.value)} placeholder="?" style={{ width: 64 }} aria-label="Valor do atributo" />
              </label>
              {per && (
                <label className="tiny">Treino
                  <select value={grade} onChange={(e) => setGrade(Number(e.target.value))}>
                    {[...new Set([...GRAUS.map((g) => g.v), grade])].map((v) => <option key={v} value={v}>{GRAUS.find((g) => g.v === v)?.name ?? `${v > 0 ? '+' : ''}${v}`}</option>)}
                  </select>
                </label>
              )}
              <label className="tiny">Outros
                <input value={extra} onChange={(e) => { setExtra(e.target.value.replace(/[^\d+-]/g, '')); idem.current = null; }} placeholder="+0" style={{ width: 56 }} inputMode="numeric" aria-label="Outros modificadores" />
              </label>
            </div>
            <p className="roll-preview">{built ? <><strong>{explain(attrVal!, grade + extraN)}</strong> <code>{built}</code></> : <span className="warn-text">Informe o valor de {ATTRS.find((x) => x.id === attrId)?.name} deste personagem (fica salvo).</span>}</p>
            <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder="Detalhe (opcional, ex.: procurar Mauro)" maxLength={80} />
          </>
        ) : (
          <>
            <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder="O que é (ex.: Dano do fuzil)" maxLength={120} />
            <input value={expr} onChange={(e) => { setExpr(e.target.value); idem.current = null; }} placeholder="2d8+3" aria-label="Expressão" inputMode="text" />
            <div className="row wrap">
              {['1d20', '1d4', '1d6', '1d8', '2d8', '1d10', '1d12', '1d100'].map((q) => <button key={q} type="button" className="chip" onClick={() => setExpr(q)}>{q}</button>)}
            </div>
          </>
        )}
        {master && (
          <div className="row wrap">
            <input value={dt} onChange={(e) => setDt(e.target.value.replace(/\D/g, ''))} placeholder="DT (opcional)" inputMode="numeric" style={{ maxWidth: 140 }} />
            <label className="tiny"><input type="checkbox" checked={dtPublic} onChange={(e) => setDtPublic(e.target.checked)} /> DT pública</label>
          </div>
        )}
        <button className="btn btn-primary btn-block" disabled={busy || !online || !finalExpr} onClick={roll}><Dices size={18} /> {busy ? 'Rolando…' : kind === 'livre' ? 'Rolar na mesa' : `Rolar ${per?.name ?? ATTRS.find((x) => x.id === attrId)?.name}`}</button>
        {err && <p className="tiny danger-text" role="alert">{err}</p>}
        <p className="tiny muted">Os números são gerados no servidor e aparecem para toda a mesa. Teste = dados de d20 iguais ao atributo (fica o maior; com 0, rola 2 e fica o menor) + treino.</p>
      </div>
      <div className="row wrap" role="group" aria-label="Filtro">
        {(['todos', 'meu', 'npc'] as const).map((f) => <button key={f} className={`chip ${filter === f ? 'active' : ''}`} onClick={() => setFilter(f)}>{f === 'todos' ? 'Todos' : f === 'meu' ? (master ? 'Do mestre' : 'Meu personagem') : 'NPCs'}</button>)}
      </div>
      <div className="roll-list">
        {shown.length === 0 && <p className="muted tiny">Nenhuma rolagem ainda.</p>}
        {shown.map((r) => <RollCard key={r.id} r={r} showDt={master} />)}
      </div>
    </div>
  );
}
