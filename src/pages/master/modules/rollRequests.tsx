// Pedir o mesmo teste a um, vários ou todos os jogadores e ver quem já rolou.
import { useEffect, useState } from 'react';
import { subscribeRolls, type RollRow } from '../../../services/mesa';
import { answersOf, closeRequest, createRequest, reqTitle, subscribeRequests, validateReq, type RollReq } from '../../../services/rollRequests';
import { ATTRS, PERICIAS } from '../../../content/shared/pericias';

export interface Who { id: string; name: string }

export function RollRequestPanel({ players, log }: { players: Who[]; log: (t: string) => void }) {
  const [reqs, setReqs] = useState<RollReq[]>([]);
  const [hidden, setHidden] = useState<Record<string, number>>({});
  const [rolls, setRolls] = useState<RollRow[]>([]);
  const [err, setErr] = useState('');
  const [kind, setKind] = useState('Percepção');
  const [expr, setExpr] = useState('1d20');
  const [detail, setDetail] = useState('');
  const [dt, setDt] = useState('');
  const [dtPublic, setDtPublic] = useState(false);
  const [members, setMembers] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);

  useEffect(() => subscribeRequests('mestre', (r, h, e) => { setReqs(r); setHidden(h); setErr(e ?? ''); }), []);
  useEffect(() => subscribeRolls('mestre', setRolls), []);

  const nameOf = (id: string) => players.find((p) => p.id === id)?.name ?? id;
  const all = players.length > 0 && members.length === players.length;
  const toggle = (id: string) => setMembers((m) => (m.includes(id) ? m.filter((x) => x !== id) : [...m, id]));

  async function send() {
    const draft = { kind, expr, detail, dt: dt ? Number(dt) : null, dtPublic, members };
    const v = validateReq(draft);
    if (v) return setErr(v);
    const title = reqTitle({ kind, detail, dt: draft.dt, dt_public: true });
    if (!confirm(`Pedir "${title}" para ${members.map(nameOf).join(', ')}?${!dtPublic && draft.dt != null ? ' (DT oculta para os jogadores)' : ''}`)) return;
    setBusy(true);
    setErr('');
    try {
      await createRequest(draft);
      log(`Teste pedido: ${title} → ${members.map(nameOf).join(', ')}`);
      setDetail('');
      setMembers([]);
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Falha ao pedir o teste');
    } finally {
      setBusy(false);
    }
  }

  const open = reqs.filter((q) => q.status === 'aberto');
  return (
    <section className="m-card rq-panel">
      <h2 className="m-h2">Pedir teste aos jogadores</h2>
      <div className="row wrap">
        <select value={kind} onChange={(e) => setKind(e.target.value)} aria-label="Teste pedido">
          <optgroup label="Perícias">{PERICIAS.map((x) => <option key={x.name} value={x.name}>{x.name} ({x.attr})</option>)}</optgroup>
          <optgroup label="Atributo puro">{ATTRS.map((x) => <option key={x.id} value={`attr:${x.id}`}>{x.name}</option>)}</optgroup>
          <option value="livre">Fórmula livre…</option>
        </select>
        {kind === 'livre' && <input value={expr} onChange={(e) => setExpr(e.target.value)} placeholder="2d8+3" style={{ maxWidth: 120 }} aria-label="Fórmula" />}
        <input value={detail} onChange={(e) => setDetail(e.target.value)} placeholder="Detalhe (ex.: ouvir o corredor)" maxLength={80} />
        <input value={dt} onChange={(e) => setDt(e.target.value.replace(/\D/g, '').slice(0, 2))} placeholder="DT" inputMode="numeric" style={{ maxWidth: 70 }} aria-label="DT" />
        <label className="tiny"><input type="checkbox" checked={dtPublic} onChange={(e) => setDtPublic(e.target.checked)} /> DT pública</label>
      </div>
      <div className="row wrap" role="group" aria-label="Jogadores">
        <label className="check"><input type="checkbox" checked={all} onChange={() => setMembers(all ? [] : players.map((p) => p.id))} /> <strong>Todos</strong></label>
        {players.map((p) => <label key={p.id} className="check"><input type="checkbox" checked={members.includes(p.id)} onChange={() => toggle(p.id)} /> {p.name}</label>)}
      </div>
      <div className="row wrap">
        <button className="m-tbtn gold" disabled={busy || members.length === 0} onClick={send}>{busy ? 'Enviando…' : `Pedir teste (${members.length})`}</button>
        {err && <span className="tiny danger-text" role="alert">{err}</span>}
      </div>
      {open.map((q) => {
        const ans = answersOf(q, rolls);
        const dtv = q.dt ?? hidden[q.id] ?? null;
        const done = q.members.filter((m) => ans[m]).length;
        return (
          <div key={q.id} className="rq-item" data-testid="rq-item">
            <div className="row wrap" style={{ justifyContent: 'space-between' }}>
              <span><strong>{reqTitle({ ...q, dt: dtv, dt_public: true })}</strong>{!q.dt_public && dtv != null && <span className="tiny muted"> · DT oculta</span>} <span className="tiny muted">{done}/{q.members.length} rolaram</span></span>
              <button className="m-tbtn" onClick={() => void closeRequest(q.id).then(() => log(`Pedido encerrado: ${reqTitle(q)}`), (e) => setErr(String(e?.message ?? e)))}>Encerrar</button>
            </div>
            <div className="rq-who">
              {q.members.map((m) => {
                const r = ans[m];
                if (!r) return <span key={m} className="wait">{nameOf(m)}: aguardando</span>;
                const cls = dtv == null ? '' : r.total >= dtv ? 'ok' : 'warn';
                return <span key={m} className={cls}>{nameOf(m)}: {r.total}{dtv != null ? (r.total >= dtv ? ' ✔' : ' ✘') : ''}</span>;
              })}
            </div>
          </div>
        );
      })}
    </section>
  );
}
