// Central de conversas do jogador.
import { useState } from 'react';
import { ArrowLeft, Plus } from 'lucide-react';
import { convTitle, openConversation, unreadCount, type ChatData } from '../../services/chat';
import { ChatThread } from './ChatThread';

export function ChatHome({ data, me, myName, nameOf, players, convId, openConv, extra }: {
  data: ChatData | null; me: string; myName: string; nameOf: (id: string) => string; players: string[];
  convId: string | null; openConv: (id: string | null) => void; extra?: React.ReactNode;
}) {
  const [picking, setPicking] = useState(false);
  const [err, setErr] = useState('');
  if (!data) return <p className="muted">Conectando às conversas… Se demorar, saia e entre de novo com seu código.</p>;
  const conv = convId ? data.conversations.find((c) => c.id === convId) : null;
  if (conv) {
    return (
      <div>
        <button className="btn btn-outline" onClick={() => openConv(null)}><ArrowLeft size={16} /> {convTitle(conv, me, nameOf)}</button>
        <ChatThread data={data} conv={conv} me={me} myName={myName} nameOf={nameOf} />
      </div>
    );
  }
  const s = data.settings;
  const canPrivate = !!s && s.chat_players && s.chat_private && !s.chat_locked;
  const list = data.conversations.filter((c) => c.kind !== 'geral' || (s?.chat_players ?? true));
  async function startWith(p: string) {
    setErr('');
    try { openConv(await openConversation('privada', [me, p])); setPicking(false); } catch (e) { setErr(e instanceof Error ? e.message : 'Não foi possível abrir.'); }
  }
  return (
    <div className="chat-home">
      {extra}
      <ul className="chat-list">
        {list.length === 0 && <li className="muted tiny">Nenhuma conversa ainda.</li>}
        {list.map((c) => {
          const last = [...data.messages].reverse().find((m) => m.conversation_id === c.id);
          const n = unreadCount(data, c.id, me);
          return (
            <li key={c.id}>
              <button className="chat-item" onClick={() => openConv(c.id)}>
                <span className="chat-avatar" aria-hidden>{convTitle(c, me, nameOf).slice(0, 1)}</span>
                <span className="chat-item-text">
                  <strong>{convTitle(c, me, nameOf)}</strong>
                  <span className="tiny muted">{last ? `${last.created_by === me ? 'Você: ' : ''}${last.body.slice(0, 60)}` : 'Sem mensagens'}</span>
                </span>
                {n > 0 && <span className="badge">{n}</span>}
              </button>
            </li>
          );
        })}
      </ul>
      {canPrivate && (picking ? (
        <div className="stack">
          <p className="tiny muted">Conversar com:</p>
          {players.filter((p) => p !== me).map((p) => <button key={p} className="btn btn-outline btn-block" onClick={() => startWith(p)}>{nameOf(p)}</button>)}
          <button className="btn btn-block" onClick={() => setPicking(false)}>Cancelar</button>
        </div>
      ) : <button className="btn btn-outline btn-block" onClick={() => setPicking(true)}><Plus size={16} /> Nova conversa com outro agente</button>)}
      {err && <p className="tiny danger-text" role="alert">{err}</p>}
    </div>
  );
}
