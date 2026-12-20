// Central de comunicações do mestre: falar como NPC, acompanhar respostas, configurar o chat.
import { useMemo, useState } from 'react';
import { MessageSquarePlus } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import { PLAYER_IDS } from '../../../types';
import { profilesBundle } from '../../../services/vault';
import { INACTIVE } from '../../../content/shared/participants';
import { useChat } from '../../../features/chat/useChat';
import { ChatThread, type SendAs } from '../../../features/chat/ChatThread';
import { EFFECTS, convTitle, openConversation, saveSettings, sendMessage, unreadCount, type Conversation, type Effect } from '../../../services/chat';
import { mesaEnabled } from '../../../services/mesa';
import { toast } from '../../../components/ui';

export const NPC_SENDERS = ['Lívia Martins', 'Helena Duarte', 'Gustavo Nogueira', 'Mauro Becker', 'Osvaldo Ribeiro', 'Beatriz Ribeiro', 'Leroy Zuch', 'Recepção da pousada', 'Sistema da pousada', 'Número desconhecido'];
const ACTIVE = PLAYER_IDS.filter((p) => !INACTIVE.includes(p));
const nameOf = (id: string) => profilesBundle.profiles.find((x) => x.id === id)?.characterName ?? id;
const short = (id: string) => nameOf(id).split(' ')[0];

function senderFor(c: Conversation, fallback: SendAs): SendAs {
  if (c.kind === 'npc' && c.npc_name) return { ...fallback, kind: c.npc_name === 'Sistema da pousada' ? 'sistema' : 'npc', name: c.npc_name };
  return { ...fallback, kind: 'mestre', name: 'Mestre' };
}

export function CommsModule(ctx: MasterCtx) {
  const chat = useChat('mestre', mesaEnabled);
  const [open, setOpen] = useState<string | null>(null);
  const [composing, setComposing] = useState(false);
  // formulário de nova mensagem
  const [from, setFrom] = useState(NPC_SENDERS[0]);
  const [custom, setCustom] = useState('');
  const [to, setTo] = useState<string[]>([]);
  const [asGroup, setAsGroup] = useState(false);
  const [groupTitle, setGroupTitle] = useState('');
  const [body, setBody] = useState('');
  const [effect, setEffect] = useState<Effect>('normal');
  const [fakeTime, setFakeTime] = useState('');
  const [allowReply, setAllowReply] = useState(true);
  const [busy, setBusy] = useState(false);

  const groups = useMemo(() => {
    if (!chat) return [];
    const by = new Map<string, Conversation[]>();
    for (const c of chat.conversations) {
      const k = c.kind === 'npc' ? c.npc_name ?? 'NPC' : c.kind === 'geral' ? 'Chat geral' : c.kind === 'privada' ? 'Entre jogadores' : 'Grupos';
      by.set(k, [...(by.get(k) ?? []), c]);
    }
    return [...by.entries()];
  }, [chat]);

  if (!mesaEnabled) return <div className="m-page"><h1 className="m-h1">Central de comunicações</h1><p>Mesa ao vivo desligada.</p></div>;
  if (!chat) return <div className="m-page"><h1 className="m-h1">Central de comunicações</h1><p className="muted">Conectando… Se não carregar, saia e entre de novo com o PIN do mestre.</p></div>;

  const senderName = from === '__custom' ? custom.trim() || 'Remetente desconhecido' : from;
  const replyPending = (c: Conversation) => {
    const last = [...chat.messages].reverse().find((m) => m.conversation_id === c.id);
    return last && last.created_by !== 'mestre';
  };

  async function sendNew() {
    if (!to.length || !body.trim()) return toast('Escolha destinatários e escreva a mensagem.', 'erro');
    setBusy(true);
    const kind: 'npc' | 'mestre' | 'sistema' = from === 'Mestre' ? 'mestre' : from === 'Sistema da pousada' ? 'sistema' : 'npc';
    const npc = kind === 'mestre' ? null : senderName;
    try {
      const targets = asGroup ? [to] : to.map((p) => [p]);
      for (const members of targets) {
        const cid = await openConversation(asGroup ? 'grupo' : kind === 'mestre' ? 'grupo' : 'npc', members, asGroup ? null : npc, asGroup ? groupTitle || senderName : kind === 'mestre' ? 'Mestre' : '', allowReply);
        await sendMessage(cid, body.trim(), { asKind: kind, asName: senderName, effect, fakeTime: fakeTime || null });
      }
      ctx.log(`Mensagem como ${senderName} para ${to.map(short).join(', ')}`);
      toast(`Enviada como ${senderName}.`, 'ok');
      setBody('');
      setComposing(false);
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Falha ao enviar', 'erro');
    } finally {
      setBusy(false);
    }
  }

  const conv = open ? chat.conversations.find((c) => c.id === open) : null;
  const s = chat.settings;
  return (
    <div className="m-page">
      <h1 className="m-h1">Central de comunicações</h1>
      <div className="row wrap">
        <button className="m-tbtn gold" onClick={() => setComposing((x) => !x)}><MessageSquarePlus size={14} /> Nova mensagem</button>
        {s && (
          <>
            <label className="tiny"><input type="checkbox" checked={s.chat_players} onChange={(e) => saveSettings({ chat_players: e.target.checked }).catch(() => toast('Falha ao salvar', 'erro'))} /> Chat entre jogadores</label>
            <label className="tiny"><input type="checkbox" checked={s.chat_private} onChange={(e) => saveSettings({ chat_private: e.target.checked }).catch(() => toast('Falha ao salvar', 'erro'))} /> Conversas privadas</label>
            <label className="tiny"><input type="checkbox" checked={s.chat_locked} onChange={(e) => saveSettings({ chat_locked: e.target.checked }).catch(() => toast('Falha ao salvar', 'erro'))} /> Bloquear comunicação agora</label>
          </>
        )}
      </div>

      {composing && (
        <section className="m-card">
          <div className="row wrap">
            <label className="field"><span>Remetente</span>
              <select value={from} onChange={(e) => setFrom(e.target.value)}>
                <option value="Mestre">Mestre</option>
                {NPC_SENDERS.map((n) => <option key={n} value={n}>{n}</option>)}
                <option value="__custom">Personalizado…</option>
              </select>
            </label>
            {from === '__custom' && <label className="field"><span>Nome exibido</span><input value={custom} onChange={(e) => setCustom(e.target.value)} maxLength={80} /></label>}
            <label className="field"><span>Efeito</span>
              <select value={effect} onChange={(e) => setEffect(e.target.value as Effect)}>{EFFECTS.map((x) => <option key={x.id} value={x.id}>{x.label}</option>)}</select>
            </label>
            <label className="field"><span>Horário fictício (opcional)</span><input value={fakeTime} onChange={(e) => setFakeTime(e.target.value)} placeholder="ex.: 23:59" maxLength={20} /></label>
          </div>
          <p className="m-label">Destinatários</p>
          <div className="row wrap">
            {ACTIVE.map((p) => <label key={p} className="tiny"><input type="checkbox" checked={to.includes(p)} onChange={(e) => setTo((x) => (e.target.checked ? [...x, p] : x.filter((y) => y !== p)))} /> {nameOf(p)}</label>)}
            <button className="m-tbtn" onClick={() => setTo([...ACTIVE])}>Todos os ativos</button>
          </div>
          <div className="row wrap">
            <label className="tiny"><input type="checkbox" checked={asGroup} onChange={(e) => setAsGroup(e.target.checked)} /> Uma conversa em grupo (senão, uma conversa por jogador)</label>
            {asGroup && <input value={groupTitle} onChange={(e) => setGroupTitle(e.target.value)} placeholder="Nome do grupo" maxLength={80} />}
            <label className="tiny"><input type="checkbox" checked={allowReply} onChange={(e) => setAllowReply(e.target.checked)} /> Permitir resposta</label>
          </div>
          <textarea value={body} onChange={(e) => setBody(e.target.value)} rows={3} maxLength={4000} placeholder="Você também está lembrando das coisas que aconteceram ontem?" style={{ width: '100%' }} />
          <button className="m-tbtn gold" disabled={busy} onClick={sendNew}>Enviar como {senderName}</button>
          <p className="tiny muted">O jogador vê só o nome do remetente. O banco registra que foi o mestre quem escreveu.</p>
        </section>
      )}

      <div className="comms-grid">
        <aside className="m-card">
          {groups.length === 0 && <p className="tiny muted">Nenhuma conversa ainda.</p>}
          {groups.map(([k, list]) => (
            <div key={k}>
              <p className="m-label">{k}</p>
              {list.map((c) => {
                const n = unreadCount(chat, c.id, 'mestre');
                return (
                  <button key={c.id} className={`m-tbtn block ${open === c.id ? 'gold' : ''}`} onClick={() => setOpen(c.id)}>
                    {c.kind === 'npc' ? c.members.map(short).join(', ') : convTitle(c, 'mestre', short)}
                    {n > 0 ? ` — ${n} não lida(s)` : replyPending(c) ? ' — aguardando você' : ''}
                  </button>
                );
              })}
            </div>
          ))}
        </aside>
        <section className="m-card">
          {conv ? (
            <>
              <p><strong>{conv.kind === 'npc' ? `${conv.npc_name} ↔ ${conv.members.map(nameOf).join(', ')}` : convTitle(conv, 'mestre', nameOf)}</strong></p>
              <ChatThread data={chat} conv={conv} me="mestre" myName="Mestre" nameOf={nameOf} sendAs={senderFor(conv, { kind: 'mestre', name: 'Mestre' })} />
            </>
          ) : <p className="muted">Escolha uma conversa. Ao responder numa conversa de NPC, você fala automaticamente como esse NPC.</p>}
        </section>
      </div>
    </div>
  );
}
