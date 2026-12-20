import { useEffect, useMemo, useState } from 'react';
import { mesaEnabled, onMesaStatus, publishSync, subscribeAllSync, trackPresence, type MesaStatus, type SyncRow } from '../../../services/mesa';
import { Check, Copy, Eye, Link2, QrCode, RotateCcw, Send, Share2, Smartphone } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { EventDef, ModuleId, OutcomeId, PlayerId } from '../../../types';
import { PLAYER_IDS } from '../../../types';
import { INACTIVE } from '../../../content/shared/participants';
import { MODULES, BASE_MODULES } from '../../../content/shared/modules';
import { profilesBundle } from '../../../services/vault';
import { encodeShortCode, encodeSyncToken } from '../../../services/sync';
import { applyEvent, applySync, createPlayerState, changeCycle, type PlayerState } from '../../../features/player/state';
import { PlayerApp } from '../../player/PlayerApp';
import { Modal, toast } from '../../../components/ui';
import { Qr } from '../../../components/Qr';
import { copy, EventCode, eventLink } from '../kit';
import { appBaseUrl, shareText } from '../../../utils/download';
import { cycleLabel, fmtRealTime, fmtTime } from '../../../utils/time';
import { defaultPlayerPlan, type PlayerPlan } from '../masterState';

const pname = (p: string) => profilesBundle.profiles.find((x) => x.id === p)?.characterName ?? p;

/** Módulos e fitas que um evento libera (para atualizar o planejamento). */
function eventGrants(ev: EventDef, p: PlayerId) {
  const actions = [...ev.actions, ...(ev.perProfile?.[p] ?? [])];
  return {
    modules: actions.flatMap((a) => (a.type === 'unlockModule' ? [a.module] : [])),
    tapes: actions.flatMap((a) => (a.type === 'unlockTape' ? [a.tapeId] : [])),
  };
}

/* ---------------- Controle de eventos ---------------- */
export function EventsModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const [q, setQ] = useState(ctx.focus ?? '');
  const [preview, setPreview] = useState<EventDef | null>(null);
  const [sending, setSending] = useState<EventDef | null>(null);
  const list = vault.events.filter((e) => !q || `${e.code} ${e.name} ${e.description} ${e.masterEffect}`.toLowerCase().includes(q.toLowerCase()));
  return (
    <div className="m-page">
      <h1 className="m-h1">Controle de eventos</h1>
      <p className="muted">Códigos de 6 dígitos valem para qualquer jogador que os digitar ou abrir o link. Para liberar algo para UM jogador, use a aba <button className="link-btn" onClick={() => ctx.go('jogadores')}>Jogadores</button>. “Marcar como enviado” é apenas o seu controle manual — não há confirmação automática de entrega.</p>
      <input className="m-filter" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Filtrar eventos…" aria-label="Filtrar eventos" />
      <table className="m-table events-table">
        <thead><tr><th>Evento</th><th>Código</th><th>Ciclo</th><th>Afeta</th><th>Efeito esperado</th><th>Ações</th></tr></thead>
        <tbody>
          {list.map((e) => {
            const sent = ms.sentEvents[e.code];
            return (
              <tr key={e.code} className={sent ? 'sent' : ''}>
                <td><strong>{e.name}</strong><div className="tiny muted">{e.description}</div></td>
                <td><EventCode code={e.code} name={e.name} /></td>
                <td>{e.suggestedCycle}</td>
                <td className="tiny">{e.targets === 'all' ? 'Todos' : e.targets.map(pname).join(', ')}{e.perProfile ? ' · conteúdo individual' : ''}</td>
                <td className="tiny">{e.masterEffect}</td>
                <td>
                  <div className="row wrap">
                    <button className="m-tbtn" onClick={() => setPreview(e)}><Eye size={14} /> Ver resultado</button>
                    <button className={`m-tbtn ${sent ? 'ok' : ''}`} onClick={() => setSending(e)}><Check size={14} /> {sent ? `Enviado (${sent.players.length})` : 'Marcar enviado'}</button>
                  </div>
                  {sent && <div className="tiny muted">{fmtRealTime(sent.at)}</div>}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <EventPreviewModal ev={preview} onClose={() => setPreview(null)} ctx={ctx} />
      <MarkSentModal ev={sending} onClose={() => setSending(null)} onConfirm={(players, updatePlan) => {
        const ev = sending!;
        setMs((s) => {
          const plans = { ...s.players };
          if (updatePlan)
            for (const p of players) {
              const g = eventGrants(ev, p);
              plans[p] = { ...plans[p], modules: [...new Set([...plans[p].modules, ...g.modules])], tapes: [...new Set([...plans[p].tapes, ...g.tapes])] };
            }
          const sentEvents = { ...s.sentEvents };
          if (players.length) sentEvents[ev.code] = { at: new Date().toISOString(), players };
          else delete sentEvents[ev.code];
          return { ...s, players: plans, sentEvents };
        });
        ctx.log(`Evento ${ev.code} (${ev.name}) marcado como enviado para ${players.map(pname).join(', ') || 'ninguém'}`);
      }} />
    </div>
  );
}

function MarkSentModal({ ev, onClose, onConfirm }: { ev: EventDef | null; onClose: () => void; onConfirm: (p: PlayerId[], updatePlan: boolean) => void }) {
  const [sel, setSel] = useState<PlayerId[]>([...PLAYER_IDS]);
  const [upd, setUpd] = useState(true);
  return (
    <Modal open={!!ev} onClose={onClose} title={`Marcar “${ev?.name}” como enviado`}>
      <p className="muted">Para quais jogadores você entregou este código?</p>
      {PLAYER_IDS.map((p) => (
        <label key={p} className="check block-check"><input type="checkbox" checked={sel.includes(p)} onChange={(e) => setSel((s) => (e.target.checked ? [...s, p] : s.filter((x) => x !== p)))} /> {pname(p)}</label>
      ))}
      <label className="check block-check"><input type="checkbox" checked={upd} onChange={(e) => setUpd(e.target.checked)} /> Atualizar o planejamento desses jogadores (ferramentas/fitas liberadas pelo evento)</label>
      <div className="row-end"><button className="m-tbtn gold" onClick={() => { onConfirm(sel, upd); onClose(); }}>Salvar</button></div>
    </Modal>
  );
}

/** Pré-visualização isolada: aplica o evento num estado simulado (não altera nada real). */
function EventPreviewModal({ ev, onClose, ctx }: { ev: EventDef | null; onClose: () => void; ctx: MasterCtx }) {
  const [p, setP] = useState<PlayerId>('j1');
  if (!ev) return null;
  const base = changeCycle(createPlayerState(p), ctx.ms.cycle);
  const r = applyEvent(base, ev);
  const after = r.state;
  const newMods = after.modules.filter((m) => !base.modules.includes(m));
  const newMsgs = after.messages.filter((m) => !base.messages.some((x) => x.id === m.id));
  const newTapes = after.tapes.filter((t) => !base.tapes.includes(t));
  return (
    <Modal open onClose={onClose} title={`Pré-visualização — ${ev.code}`} wide>
      <div className="tabs">{PLAYER_IDS.map((x) => <button key={x} className={`tab ${x === p ? 'active' : ''}`} onClick={() => setP(x)}>{pname(x)}</button>)}</div>
      {r.status === 'not-target' ? (
        <p>Este jogador não é alvo do evento — verá “Este código não está associado à sua reserva”.</p>
      ) : (
        <div className="preview-result">
          <div className="phone-notice">
            <p className="card-kicker">Notificação no celular</p>
            <h3>{r.notification.title}</h3>
            <p>{r.notification.body}</p>
          </div>
          {newMods.length > 0 && <p><strong>Libera:</strong> {newMods.map((m) => MODULES.find((x) => x.id === m)?.label).join(', ')}</p>}
          {after.cycle !== base.cycle && <p><strong>Ciclo:</strong> {cycleLabel(after.cycle)}</p>}
          {newTapes.length > 0 && <p><strong>Fitas:</strong> {newTapes.join(', ')}</p>}
          {newMsgs.map((m) => <blockquote key={m.id} className="quote">{m.from}: “{m.body}”</blockquote>)}
          {after.flags.length > 0 && <p className="tiny muted">Marcadores internos: {after.flags.join(', ')}</p>}
          {ev.redirect && <p className="tiny muted">Abre: {ev.redirect}</p>}
          <p className="tiny muted">Simulação isolada — nenhum progresso real foi alterado.</p>
        </div>
      )}
    </Modal>
  );
}

/* ---------------- Mensagens individuais ---------------- */
export function MessagesModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const msgEvents = vault.events.filter((e) => e.perProfile && Object.values(e.perProfile).some((a) => a?.some((x) => x.type === 'message')));
  return (
    <div className="m-page">
      <h1 className="m-h1">Mensagens individuais</h1>
      <p className="muted">O mesmo código entrega uma mensagem diferente para cada personagem. Para entregar a apenas um jogador, use “Incluir no link de”: o código entra no próximo link de sincronização daquele jogador.</p>
      {msgEvents.map((e) => (
        <section key={e.code} className="m-card">
          <div className="row wrap">
            <h2 className="m-h2">{e.name}</h2>
            <EventCode code={e.code} name={e.name} />
            {ms.sentEvents[e.code] && <span className="tag ok">enviado · {ms.sentEvents[e.code].players.map(pname).join(', ')}</span>}
          </div>
          <table className="m-table">
            <tbody>
              {PLAYER_IDS.map((p) => {
                const text = e.perProfile?.[p]?.flatMap((a) => (a.type === 'message' ? [a.message.body] : [])).join(' ') ?? '';
                const inPlan = ms.players[p].events.includes(e.code);
                return (
                  <tr key={p}>
                    <td className="nowrap"><strong>{pname(p)}</strong></td>
                    <td>“{ctx.txt(`msg:${e.code}:${p}`, text)}”</td>
                    <td>
                      <button className={`m-tbtn ${inPlan ? 'gold' : ''}`} onClick={() => setMs((s) => ({ ...s, players: { ...s.players, [p]: { ...s.players[p], events: inPlan ? s.players[p].events.filter((x) => x !== e.code) : [...s.players[p].events, e.code] } } }))}>
                        {inPlan ? 'No link de ' : 'Incluir no link de '}{pname(p)}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <p className="tiny muted">O texto acima é o conteúdo publicado. Edições locais não chegam aos celulares — altere content-src/events.ts e publique uma nova versão.</p>
        </section>
      ))}
    </div>
  );
}

/* ---------------- Jogadores: liberação individual ---------------- */
export function PlayersModule(ctx: MasterCtx) {
  const { ms, setMs, vault } = ctx;
  const [sync, setSync] = useState<PlayerId | null>(null);
  const plan = (p: PlayerId) => ms.players[p];
  const setPlan = (p: PlayerId, fn: (x: PlayerPlan) => PlayerPlan) => setMs((s) => ({ ...s, players: { ...s.players, [p]: fn(s.players[p]) } }));
  const toggle = (p: PlayerId, m: ModuleId) => setPlan(p, (x) => ({ ...x, modules: x.modules.includes(m) ? x.modules.filter((y) => y !== m) : [...x.modules, m] }));
  const rowAll = (m: ModuleId) => PLAYER_IDS.every((p) => plan(p).modules.includes(m));
  const setRow = (m: ModuleId, on: boolean) => setMs((s) => ({ ...s, players: Object.fromEntries(PLAYER_IDS.map((p) => [p, { ...s.players[p], modules: on ? [...new Set([...s.players[p].modules, m])] : s.players[p].modules.filter((y) => y !== m) }])) as typeof s.players }));

  return (
    <div className="m-page">
      <h1 className="m-h1">Jogadores — liberação individual</h1>
      <div className="m-card info-card">
        <p><strong>Como funciona:</strong> marque o que cada jogador deve ter e clique em <em>Sincronizar</em> na coluna dele. Mostre o QR Code na tela (o jogador aponta a câmera do celular), envie o link ou dite o código curto em “Inserir código”. O link/código só funciona no perfil daquele jogador.</p>
        <p className="tiny muted">Sem servidor, esta tabela mostra o estado PLANEJADO e ENVIADO — não o que está confirmado no aparelho. Ferramentas desmarcadas são bloqueadas no celular (modo “definir”). Use o modo “somente adicionar” para não remover nada.</p>
      </div>
      <LivePanel ctx={ctx} players={PLAYER_IDS.filter((p) => !INACTIVE.includes(p))} />
      <div className="matrix-wrap">
        <table className="m-table matrix">
          <thead>
            <tr>
              <th>Ferramenta</th>
              <th>Todos</th>
              {PLAYER_IDS.map((p) => (
                <th key={p}>
                  <div className="mx-head">
                    <strong>{pname(p)}</strong>
                    <select className="tiny-input" value={ms.chalets[p] ?? ''} onChange={(e) => setMs((s) => ({ ...s, chalets: { ...s.chalets, [p]: e.target.value || undefined } }))} aria-label={`Chalé de ${pname(p)}`} title="Chalé (vai no próximo link de sincronização)">
                      <option value="">{profilesBundle.profiles.find((x) => x.id === p)?.chalet ?? '—'} (padrão)</option>
                      {['Chalé 01', 'Chalé 02', 'Chalé 03', 'Chalé 04', 'Chalé 05', 'Chalé 06'].map((c) => <option key={c} value={c}>{c}</option>)}
                    </select>
                    <span className="tiny muted">{plan(p).lastSentAt ? `seq ${plan(p).seq} · ${fmtRealTime(plan(p).lastSentAt!)}` : 'não enviado'}</span>
                    <button className="m-tbtn gold" onClick={() => setSync(p)}><Send size={14} /> Sincronizar</button>
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {MODULES.map((m) => (
              <tr key={m.id} className={m.base ? 'base-row' : 'special-row'}>
                <td>{m.label}{!m.base && <span className="tag tiny">narrativo</span>}</td>
                <td><input type="checkbox" checked={rowAll(m.id)} onChange={(e) => setRow(m.id, e.target.checked)} aria-label={`${m.label} para todos`} /></td>
                {PLAYER_IDS.map((p) => (
                  <td key={p}><input type="checkbox" checked={plan(p).modules.includes(m.id)} onChange={() => toggle(p, m.id)} aria-label={`${m.label} para ${pname(p)}`} /></td>
                ))}
              </tr>
            ))}
            <tr className="sub-row"><td colSpan={2}><strong>Fitas do gravador</strong></td>{PLAYER_IDS.map((p) => <td key={p} />)}</tr>
            {vault.tapes.map((t) => (
              <tr key={t.id}>
                <td>{t.label} — {t.title}</td>
                <td><input type="checkbox" checked={PLAYER_IDS.every((p) => plan(p).tapes.includes(t.id))} onChange={(e) => setMs((s) => ({ ...s, players: Object.fromEntries(PLAYER_IDS.map((p) => [p, { ...s.players[p], tapes: e.target.checked ? [...new Set([...s.players[p].tapes, t.id])] : s.players[p].tapes.filter((x) => x !== t.id) }])) as typeof s.players }))} aria-label={`${t.label} para todos`} /></td>
                {PLAYER_IDS.map((p) => (
                  <td key={p}><input type="checkbox" checked={plan(p).tapes.includes(t.id)} onChange={() => setPlan(p, (x) => ({ ...x, tapes: x.tapes.includes(t.id) ? x.tapes.filter((y) => y !== t.id) : [...x.tapes, t.id] }))} aria-label={`${t.label} para ${pname(p)}`} /></td>
                ))}
              </tr>
            ))}
            <tr className="sub-row"><td colSpan={2}><strong>Opções do link</strong></td>{PLAYER_IDS.map((p) => <td key={p} />)}</tr>
            <tr>
              <td>Enviar ciclo atual ({cycleLabel(ms.cycle)})</td><td />
              {PLAYER_IDS.map((p) => <td key={p}><input type="checkbox" checked={plan(p).includeCycle} onChange={(e) => setPlan(p, (x) => ({ ...x, includeCycle: e.target.checked }))} /></td>)}
            </tr>
            <tr>
              <td>Enviar horário ({fmtTime(ms.time)})</td><td />
              {PLAYER_IDS.map((p) => <td key={p}><input type="checkbox" checked={plan(p).includeTime} onChange={(e) => setPlan(p, (x) => ({ ...x, includeTime: e.target.checked }))} /></td>)}
            </tr>
            <tr>
              <td>Modo</td><td />
              {PLAYER_IDS.map((p) => (
                <td key={p}>
                  <select value={plan(p).mode} onChange={(e) => setPlan(p, (x) => ({ ...x, mode: e.target.value as 'set' | 'add' }))} aria-label={`Modo de ${pname(p)}`}>
                    <option value="set">Definir</option>
                    <option value="add">Somente adicionar</option>
                  </select>
                </td>
              ))}
            </tr>
            <tr>
              <td>Desfecho exibido</td><td />
              {PLAYER_IDS.map((p) => (
                <td key={p}>
                  <select value={plan(p).outcome ?? ''} onChange={(e) => setPlan(p, (x) => ({ ...x, outcome: (e.target.value || null) as OutcomeId | null }))} aria-label={`Desfecho de ${pname(p)}`}>
                    <option value="">—</option>
                    {(['A', 'B', 'C', 'D'] as OutcomeId[]).map((o) => <option key={o} value={o}>{o}</option>)}
                  </select>
                </td>
              ))}
            </tr>
            <tr>
              <td>Eventos no próximo link</td><td />
              {PLAYER_IDS.map((p) => <td key={p} className="tiny">{plan(p).events.join(', ') || '—'}</td>)}
            </tr>
          </tbody>
        </table>
      </div>
      <div className="row wrap">
        <button className="m-tbtn" onClick={() => setMs((s) => ({ ...s, players: Object.fromEntries(PLAYER_IDS.map((p) => [p, { ...s.players[p], modules: [...BASE_MODULES] }])) as typeof s.players }))}>Voltar todos ao padrão da pousada</button>
        <button className="m-tbtn" onClick={() => setMs((s) => ({ ...s, players: Object.fromEntries(PLAYER_IDS.map((p) => [p, { ...defaultPlayerPlan(), seq: s.players[p].seq + 10 }])) as typeof s.players }))}><RotateCcw size={14} /> Redefinir planejamento</button>
      </div>
      <SyncModal ctx={ctx} p={sync} onClose={() => setSync(null)} />
    </div>
  );
}

async function buildSync(ms: MasterCtx['ms'], pl: PlayerId) {
  const plan = ms.players[pl];
  const seq = plan.seq + 1;
  const token = await encodeSyncToken({
    v: 1, p: pl, s: seq, m: plan.modules, mode: plan.mode,
    c: plan.includeCycle ? ms.cycle : undefined,
    t: plan.includeTime ? ms.time : undefined,
    e: plan.events.length ? plan.events : undefined,
    g: plan.tapes.length ? plan.tapes : undefined,
    o: plan.outcome,
    ch: ms.chalets[pl] || undefined,
  });
  return { seq, token };
}

const STATUS_LABEL: Record<MesaStatus, string> = { desligado: 'Mesa ao vivo desligada', conectando: 'Conectando…', online: 'Online', offline: 'Offline — reconectando', erro: 'Erro' };

function LivePanel({ ctx, players }: { ctx: MasterCtx; players: PlayerId[] }) {
  const { ms, setMs } = ctx;
  const [st, setSt] = useState<{ s: MesaStatus; e: string }>({ s: 'conectando', e: '' });
  const [rows, setRows] = useState<SyncRow[]>([]);
  const [online, setOnline] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  useEffect(() => onMesaStatus((s, e) => setSt({ s, e })), []);
  useEffect(() => subscribeAllSync(setRows), []);
  useEffect(() => trackPresence('mestre', setOnline), []);
  if (!mesaEnabled) return null;
  async function sendAll() {
    setBusy(true);
    let ok = 0;
    for (const pl of players) {
      try {
        const { seq, token } = await buildSync(ms, pl);
        await publishSync(pl, token, seq);
        setMs((s) => ({ ...s, players: { ...s.players, [pl]: { ...s.players[pl], seq, lastSentAt: new Date().toISOString(), events: [] } } }));
        ok++;
      } catch (e) {
        toast(`Falha ao enviar para ${pname(pl)}: ${e instanceof Error ? e.message : 'erro'}`, 'erro');
      }
    }
    ctx.log(`Liberações enviadas ao vivo (${ok}/${players.length})`);
    if (ok) toast(`Enviado ao vivo para ${ok} jogador(es).`, 'ok');
    setBusy(false);
  }
  return (
    <div className="m-card info-card">
      <p><strong>Mesa ao vivo:</strong> <span className={`tag tiny ${st.s === 'online' ? 'ok' : 'warn'}`}>{STATUS_LABEL[st.s]}</span> {st.e && <span className="tiny muted">{st.e}</span>}</p>
      <div className="row wrap">
        {players.map((p) => {
          const r = rows.find((x) => x.player_id === p);
          const delivered = r && r.received_seq != null && r.received_seq >= r.seq;
          return (
            <span key={p} className="tag tiny">
              {online.includes(p) ? '● ' : '○ '}{pname(p)} — {!r ? 'nada enviado' : delivered ? `recebido (seq ${r.seq})` : `aguardando (seq ${r.seq})`}
            </span>
          );
        })}
      </div>
      <button className="m-tbtn gold" disabled={busy || st.s !== 'online'} onClick={sendAll}><Send size={14} /> Enviar planejamento ao vivo para todos</button>
      <p className="tiny muted">● = celular com o portal aberto agora. “Recebido” só aparece quando o celular confirma que aplicou. O botão “Sincronizar” de cada coluna também envia ao vivo, além de gerar QR e código.</p>
    </div>
  );
}

function SyncModal({ ctx, p, onClose }: { ctx: MasterCtx; p: PlayerId | null; onClose: () => void }) {
  const [data, setData] = useState<{ link: string; short: string; seq: number } | null>(null);
  const [busy, setBusy] = useState(false);
  const { ms, setMs } = ctx;

  async function generate(pl: PlayerId) {
    setBusy(true);
    const plan = ms.players[pl];
    const { seq, token } = await buildSync(ms, pl);
    if (mesaEnabled) publishSync(pl, token, seq).then(() => toast('Enviado ao vivo também.', 'ok'), () => toast('Não foi possível enviar ao vivo; use o QR ou o código.', 'erro'));
    const short = await encodeShortCode({ p: pl, seq8: seq & 0xff, cycle: plan.includeCycle ? ms.cycle : 0, mode: plan.mode, modules: plan.modules });
    const link = `${appBaseUrl()}#/sync/${token}`;
    setMs((s) => ({ ...s, players: { ...s.players, [pl]: { ...s.players[pl], seq, lastSentAt: new Date().toISOString(), events: [] } } }));
    ctx.log(`Sincronização gerada para ${pname(pl)} (seq ${seq})`);
    setData({ link, short, seq });
    setBusy(false);
  }

  const open = !!p;
  const plan = p ? ms.players[p] : null;
  return (
    <Modal open={open} onClose={() => { setData(null); onClose(); }} title={p ? `Sincronizar — ${pname(p)}` : ''} wide>
      {p && plan && !data && (
        <div>
          <p>Ferramentas: <strong>{plan.modules.map((m) => MODULES.find((x) => x.id === m)?.label).join(', ')}</strong></p>
          <p className="tiny muted">Modo: {plan.mode === 'set' ? 'definir (bloqueia o que não estiver marcado)' : 'somente adicionar'} · {plan.includeCycle ? cycleLabel(ms.cycle) : 'mantém ciclo'} · {plan.includeTime ? fmtTime(ms.time) : 'mantém horário'} · fitas: {plan.tapes.join(', ') || '—'} · eventos: {plan.events.join(', ') || '—'} · desfecho: {plan.outcome ?? '—'}</p>
          <button className="m-tbtn gold big-btn" disabled={busy} onClick={() => generate(p)}><QrCode size={16} /> Gerar QR, link e código</button>
        </div>
      )}
      {p && data && (
        <div className="sync-out">
          <div className="sync-qr"><Qr text={data.link} size={320} /></div>
          <div className="sync-info">
            <p className="m-label">Código curto (Inserir código)</p>
            <p className="short-code">{data.short}</p>
            <p className="tiny muted">O código curto leva ferramentas e ciclo. O QR/link também leva horário, fitas, eventos e desfecho.</p>
            <div className="row wrap">
              <button className="m-tbtn" onClick={() => copy(data.short, 'Código copiado')}><Copy size={14} /> Copiar código</button>
              <button className="m-tbtn" onClick={() => copy(data.link, 'Link copiado')}><Link2 size={14} /> Copiar link</button>
              <button className="m-tbtn" onClick={() => shareText(`Acesso — ${pname(p)}`, 'Abra este link no seu celular:', data.link)}><Share2 size={14} /> Compartilhar</button>
            </div>
            <p className="tiny muted">Sequência {data.seq}. Links antigos deste jogador deixam de ter efeito após este ser aplicado.</p>
          </div>
        </div>
      )}
    </Modal>
  );
}

/* ---------------- Visualizar como jogador ---------------- */
export function PreviewModule(ctx: MasterCtx) {
  const { ms, vault } = ctx;
  const [p, setP] = useState<PlayerId>('j1');
  const [route, setRoute] = useState('/');
  const [sims, setSims] = useState<Record<string, PlayerState>>({});
  const sim = sims[p] ?? createPlayerState(p);
  const profile = profilesBundle.profiles.find((x) => x.id === p)!;
  const setSim = (fn: PlayerState | ((s: PlayerState) => PlayerState)) => setSims((all) => ({ ...all, [p]: typeof fn === 'function' ? fn(all[p] ?? createPlayerState(p)) : fn }));

  const resolved = useMemo(() => vault.events, [vault]);
  function applyPlan() {
    const plan = ms.players[p];
    const evs = resolved.filter((e) => plan.events.includes(e.code));
    const r = applySync(createPlayerState(p), { v: 1, p, s: 1, m: plan.modules, mode: plan.mode, c: plan.includeCycle ? ms.cycle : undefined, t: plan.includeTime ? ms.time : undefined, g: plan.tapes, o: plan.outcome, e: plan.events }, evs);
    setSim(r.state);
    toast('Simulação atualizada com o planejamento.', 'ok');
  }

  return (
    <div className="m-page">
      <h1 className="m-h1">Visualizar como jogador</h1>
      <p className="muted">Simulação isolada em memória: nada aqui altera o progresso real dos jogadores nem é salvo. Use a página “Inserir código” do celular simulado para testar códigos.</p>
      <div className="row wrap">
        <div className="tabs">{PLAYER_IDS.map((x) => <button key={x} className={`tab ${x === p ? 'active' : ''}`} onClick={() => { setP(x); setRoute('/'); }}>{pname(x)}</button>)}</div>
        <button className="m-tbtn" onClick={applyPlan}>Aplicar planejamento da aba Jogadores</button>
        <label className="field inline"><span>Ciclo</span>
          <select value={sim.cycle} onChange={(e) => setSim((s) => changeCycle(s, Number(e.target.value)))}>{[1, 2, 3, 4, 5, 6].map((c) => <option key={c} value={c}>{cycleLabel(c)}</option>)}</select>
        </label>
        <button className="m-tbtn" onClick={() => { setSims((all) => ({ ...all, [p]: createPlayerState(p) })); setRoute('/'); }}><RotateCcw size={14} /> Reiniciar simulação</button>
      </div>
      <div className="phone-frame" aria-label="Celular simulado">
        <div className="phone-notch"><Smartphone size={12} /> simulação</div>
        <div className="phone-screen">
          <PlayerApp profile={profile} state={sim} setState={setSim} hidden={vault.hidden} route={route} navigate={setRoute} preview />
        </div>
      </div>
      <p className="tiny muted">Link de evento de exemplo: {eventLink('847291')}</p>
    </div>
  );
}
