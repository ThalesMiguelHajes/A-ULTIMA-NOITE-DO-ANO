// Migalhas agendadas: mensagens de NPC programadas para um horário REAL, entregues pelo servidor (pg_cron).
import { useEffect, useRef, useState } from 'react';
import type { MasterCtx } from '../MasterRoot';
import { PLAYER_IDS } from '../../../types';
import { profilesBundle } from '../../../services/vault';
import { INACTIVE } from '../../../content/shared/participants';
import { EFFECTS, type Effect } from '../../../services/chat';
import { mesaEnabled } from '../../../services/mesa';
import { getRole } from '../../../services/masterlive';
import {
  cancelCrumb, countdown, createCrumb, cronHealthy, deliverNow, deliverOverdue, isoToLocalInput, localInputToIso,
  subscribeCrumbs, updateCrumb, validateDraft, type Crumb, type CrumbDraft, type Heartbeat,
} from '../../../services/crumbs';
import { NPC_SENDERS } from './comms';
import { toast } from '../../../components/ui';

const ACTIVE = PLAYER_IDS.filter((p) => !INACTIVE.includes(p));
const nameOf = (id: string) => profilesBundle.profiles.find((x) => x.id === id)?.characterName ?? id;
const short = (id: string) => nameOf(id).split(' ')[0];
const fmt = (iso: string) => new Date(iso).toLocaleString('pt-BR', { weekday: 'short', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });

const empty = (): CrumbDraft => ({
  sender_name: NPC_SENDERS[0], members: [], as_group: false, group_title: '', allow_reply: true,
  body: '', effect: 'normal', fake_time: '', send_at: '', note: '',
});

export function CrumbsModule(ctx: MasterCtx) {
  const [rows, setRows] = useState<Crumb[]>([]);
  const [hb, setHb] = useState<Heartbeat | null>(null);
  const [err, setErr] = useState('');
  const [draft, setDraft] = useState<CrumbDraft>(empty);
  const [localWhen, setLocalWhen] = useState('');
  const [editing, setEditing] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [now, setNow] = useState(Date.now());
  const fallbackRan = useRef(false);

  useEffect(() => subscribeCrumbs((r, h, e) => { setRows(r); setHb(h); setErr(e ?? ''); }), []);
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 15_000); return () => clearInterval(t); }, []);

  // Reserva: no aparelho Principal, entrega o que venceu e o cron não pegou (uma vez por abertura e a cada atualização).
  useEffect(() => {
    if (!rows.length || fallbackRan.current && cronHealthy(hb, now)) return;
    fallbackRan.current = true;
    deliverOverdue(rows, getRole(), now)
      .then((n) => { if (n) { toast(`${n} migalha(s) vencida(s) entregue(s) pelo painel.`, 'ok'); ctx.log(`Migalhas vencidas entregues pelo painel: ${n}`); } })
      .catch((e) => toast(e instanceof Error ? e.message : 'Falha na entrega', 'erro'));
  }, [rows, hb, now, ctx]);

  if (!mesaEnabled) return <div className="m-page"><h1 className="m-h1">Migalhas agendadas</h1><p>Mesa ao vivo desligada.</p></div>;

  const set = <K extends keyof CrumbDraft>(k: K, v: CrumbDraft[K]) => setDraft((d) => ({ ...d, [k]: v }));
  const healthy = cronHealthy(hb, now);
  const role = getRole();

  async function save() {
    const d: CrumbDraft = { ...draft, send_at: localInputToIso(localWhen), fake_time: draft.fake_time?.trim() || null };
    const v = validateDraft(d, Date.now());
    if (v) return toast(v, 'erro');
    setBusy(true);
    try {
      if (editing) await updateCrumb(editing, d); else await createCrumb(d);
      ctx.log(`Migalha ${editing ? 'editada' : 'agendada'}: ${d.sender_name} → ${d.members.map(short).join(', ')} em ${fmt(d.send_at)}`);
      toast(editing ? 'Migalha atualizada.' : 'Migalha agendada.', 'ok');
      setDraft(empty()); setLocalWhen(''); setEditing(null);
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Falha ao salvar', 'erro');
    } finally { setBusy(false); }
  }

  function edit(c: Crumb) {
    setEditing(c.id);
    setDraft({ sender_name: c.sender_name, members: c.members, as_group: c.as_group, group_title: c.group_title, allow_reply: c.allow_reply,
      body: c.body, effect: c.effect, fake_time: c.fake_time ?? '', send_at: c.send_at, note: c.note });
    setLocalWhen(isoToLocalInput(c.send_at));
  }

  async function act(c: Crumb, kind: 'cancelar' | 'agora') {
    const who = c.members.map(short).join(', ');
    if (!confirm(kind === 'agora' ? `Enviar AGORA como ${c.sender_name} para ${who}?\n\n“${c.body}”` : `Cancelar a migalha de ${c.sender_name} para ${who}?`)) return;
    try {
      if (kind === 'agora') await deliverNow(c.id); else await cancelCrumb(c.id);
      ctx.log(`Migalha ${kind === 'agora' ? 'enviada agora' : 'cancelada'}: ${c.sender_name} → ${who}`);
      toast(kind === 'agora' ? 'Enviada.' : 'Cancelada.', 'ok');
    } catch (e) { toast(e instanceof Error ? e.message : 'Falha', 'erro'); }
  }

  const queue = rows.filter((c) => c.status === 'agendada' || c.status === 'erro');
  const done = rows.filter((c) => c.status === 'enviada' || c.status === 'cancelada').reverse();

  return (
    <div className="m-page">
      <h1 className="m-h1">Migalhas agendadas</h1>
      {err && <p className="m-card" role="alert">⚠ {err}</p>}
      <p className="tiny">
        {healthy
          ? <>✅ Entrega automática no servidor ativa (último ciclo {hb?.last_run ? new Date(hb.last_run).toLocaleTimeString('pt-BR') : '—'}). Pode fechar o navegador.</>
          : <>⚠ O servidor não está entregando sozinho (pg_cron inativo ou migração não rodada). Enquanto isso, as migalhas só saem quando este painel abrir no aparelho <strong>Principal</strong>{role === 'principal' ? ' (este aparelho)' : ` — este aparelho é ${role ?? 'sem papel definido'}`}.</>}
      </p>

      <section className="m-card">
        <p className="m-label">{editing ? 'Editar migalha' : 'Nova migalha'}</p>
        <div className="row wrap">
          <label className="field"><span>Remetente</span>
            <select value={NPC_SENDERS.includes(draft.sender_name) ? draft.sender_name : '__custom'} onChange={(e) => set('sender_name', e.target.value === '__custom' ? '' : e.target.value)}>
              {NPC_SENDERS.map((n) => <option key={n} value={n}>{n}</option>)}
              <option value="__custom">Personalizado…</option>
            </select>
          </label>
          {!NPC_SENDERS.includes(draft.sender_name) && <label className="field"><span>Nome exibido</span><input value={draft.sender_name} onChange={(e) => set('sender_name', e.target.value)} maxLength={80} /></label>}
          <label className="field"><span>Efeito</span>
            <select value={draft.effect} onChange={(e) => set('effect', e.target.value as Effect)}>{EFFECTS.map((x) => <option key={x.id} value={x.id}>{x.label}</option>)}</select>
          </label>
          <label className="field"><span>Horário falso (opcional)</span><input value={draft.fake_time ?? ''} onChange={(e) => set('fake_time', e.target.value)} placeholder="ex.: 23:47" maxLength={20} /></label>
          <label className="field"><span>Envio real (dia e hora)</span><input type="datetime-local" value={localWhen} onChange={(e) => setLocalWhen(e.target.value)} /></label>
        </div>
        <p className="m-label">Destinatários</p>
        <div className="row wrap">
          {ACTIVE.map((p) => <label key={p} className="tiny"><input type="checkbox" checked={draft.members.includes(p)} onChange={(e) => set('members', e.target.checked ? [...draft.members, p] : draft.members.filter((y) => y !== p))} /> {nameOf(p)}</label>)}
          <button className="m-tbtn" onClick={() => set('members', [...ACTIVE])}>Todos os ativos</button>
        </div>
        <div className="row wrap">
          <label className="tiny"><input type="checkbox" checked={draft.as_group} onChange={(e) => set('as_group', e.target.checked)} /> Uma conversa em grupo (senão, uma por jogador)</label>
          {draft.as_group && <input value={draft.group_title} onChange={(e) => set('group_title', e.target.value)} placeholder="Nome do grupo" maxLength={80} />}
          <label className="tiny"><input type="checkbox" checked={draft.allow_reply} onChange={(e) => set('allow_reply', e.target.checked)} /> Permitir resposta</label>
        </div>
        <textarea value={draft.body} onChange={(e) => set('body', e.target.value)} rows={3} maxLength={4000} placeholder="Texto que o jogador vai receber" style={{ width: '100%' }} />
        <input value={draft.note} onChange={(e) => set('note', e.target.value)} maxLength={400} placeholder="Anotação só sua (ex.: liga com E13)" style={{ width: '100%' }} />
        <div className="row wrap">
          <button className="m-tbtn gold" disabled={busy} onClick={save}>{editing ? 'Salvar alterações' : 'Agendar'}</button>
          {editing && <button className="m-tbtn" onClick={() => { setEditing(null); setDraft(empty()); setLocalWhen(''); }}>Cancelar edição</button>}
        </div>
      </section>

      <section className="m-card">
        <p className="m-label">Fila ({queue.length})</p>
        {queue.length === 0 && <p className="tiny muted">Nada agendado.</p>}
        {queue.map((c) => (
          <div key={c.id} className="m-card" data-testid="crumb-row">
            <p><strong>{fmt(c.send_at)}</strong> · {c.status === 'erro' ? <span role="alert">erro: {c.error}</span> : countdown(c.send_at, now)}</p>
            <p className="tiny">{c.sender_name}{c.fake_time ? ` [${c.fake_time}]` : ''} → {c.as_group ? `grupo “${c.group_title || c.sender_name}”: ` : ''}{c.members.map(short).join(', ')} · {EFFECTS.find((x) => x.id === c.effect)?.label}</p>
            <p>“{c.body}”</p>
            {c.note && <p className="tiny muted">Nota: {c.note}</p>}
            <div className="row wrap">
              <button className="m-tbtn" onClick={() => edit(c)}>Editar</button>
              {c.status === 'agendada' && <button className="m-tbtn" onClick={() => act(c, 'cancelar')}>Cancelar</button>}
              {c.status === 'agendada' && <button className="m-tbtn gold" onClick={() => act(c, 'agora')}>Enviar agora</button>}
            </div>
          </div>
        ))}
      </section>

      {done.length > 0 && (
        <section className="m-card">
          <p className="m-label">Histórico</p>
          {done.map((c) => (
            <p key={c.id} className="tiny">{c.status === 'enviada' ? `✓ ${c.sent_at ? fmt(c.sent_at) : ''} (${c.sent_by})` : '✗ cancelada'} · {c.sender_name} → {c.members.map(short).join(', ')}: “{c.body.slice(0, 80)}”</p>
          ))}
        </section>
      )}
    </div>
  );
}
