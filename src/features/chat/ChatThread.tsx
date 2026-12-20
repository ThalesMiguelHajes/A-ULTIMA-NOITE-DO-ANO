import { useEffect, useMemo, useRef, useState } from 'react';
import { CornerUpLeft, Send, X } from 'lucide-react';
import { displayBody, markRead, sendMessage, type ChatData, type Conversation, type Effect, type Message } from '../../services/chat';

export interface SendAs { kind: 'npc' | 'mestre' | 'sistema'; name: string; effect?: Effect; fakeTime?: string | null }

/** Uma conversa: balões, responder, enviar, "lida". O horário narrativo nunca aparece (só o fictício escolhido pelo mestre). */
export function ChatThread({ data, conv, me, myName, nameOf, sendAs, onSent }: {
  data: ChatData; conv: Conversation; me: string; myName: string; nameOf: (id: string) => string; sendAs?: SendAs; onSent?: (m: Message) => void;
}) {
  const msgs = useMemo(() => data.messages.filter((m) => m.conversation_id === conv.id), [data.messages, conv.id]);
  const [text, setText] = useState('');
  const [reply, setReply] = useState<Message | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const idem = useRef<string | null>(null);
  const end = useRef<HTMLDivElement>(null);
  const last = msgs[msgs.length - 1]?.id;

  useEffect(() => { void markRead(conv.id); end.current?.scrollIntoView({ block: 'end' }); }, [conv.id, last]);

  const otherReads = data.reads.filter((r) => r.conversation_id === conv.id && r.reader !== me).map((r) => r.last_read_at);
  const readAt = otherReads.sort().at(-1) ?? '';
  const isMine = (m: Message) => (me === 'mestre' ? m.created_by === 'mestre' : m.created_by === me);
  const canWrite = me === 'mestre' || conv.allow_reply;

  async function send() {
    const body = text.trim();
    if (!body) return;
    setBusy(true);
    setErr('');
    idem.current ??= crypto.randomUUID();
    try {
      const m = await sendMessage(conv.id, body, { idem: idem.current, asKind: sendAs?.kind, asName: sendAs ? sendAs.name : myName, effect: sendAs?.effect, fakeTime: sendAs?.fakeTime, replyTo: reply?.id ?? null });
      idem.current = null;
      setText('');
      setReply(null);
      onSent?.(m);
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Não foi possível enviar.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="chat-thread">
      {conv.kind === 'privada' && <p className="tiny muted chat-note">Conversa entre personagens. Faz parte do jogo: o mestre também pode ler.</p>}
      <div className="chat-msgs" role="log" aria-live="polite">
        {msgs.length === 0 && <p className="tiny muted">Nenhuma mensagem ainda.</p>}
        {msgs.map((m) => {
          const mine = isMine(m);
          const ref = m.reply_to ? msgs.find((x) => x.id === m.reply_to) : null;
          return (
            <div key={m.id} className={`bubble ${mine ? 'mine' : ''} fx-${m.effect}`}>
              {!mine && <span className="bubble-from">{m.effect === 'desconhecido' ? 'Número desconhecido' : m.sender_kind === 'jogador' ? nameOf(m.sender_id) : m.sender_name}{me === 'mestre' && m.sender_kind !== 'jogador' ? ' (você)' : ''}</span>}
              {mine && me === 'mestre' && <span className="bubble-from">como {m.sender_name}</span>}
              {ref && <span className="bubble-quote">{displayBody(ref).slice(0, 80)}</span>}
              <span className="bubble-body">{displayBody(m)}</span>
              <span className="bubble-meta">
                {m.fake_time ?? ''}
                {mine && <> {readAt >= m.created_at ? '✓✓ lida' : '✓ entregue'}</>}
                <button className="bubble-reply" onClick={() => setReply(m)} aria-label="Responder esta mensagem"><CornerUpLeft size={12} /></button>
              </span>
            </div>
          );
        })}
        <div ref={end} />
      </div>
      {canWrite ? (
        <div className="chat-compose">
          {reply && <p className="tiny chat-replying">Respondendo: “{displayBody(reply).slice(0, 60)}” <button className="icon-btn" onClick={() => setReply(null)} aria-label="Cancelar resposta"><X size={12} /></button></p>}
          <div className="row">
            <textarea value={text} onChange={(e) => { setText(e.target.value); idem.current = null; }} rows={2} maxLength={4000} placeholder={sendAs ? `Escrever como ${sendAs.name}…` : 'Escreva uma mensagem…'}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); void send(); } }} aria-label="Mensagem" />
            <button className="btn btn-primary" disabled={busy || !text.trim()} onClick={send} aria-label="Enviar"><Send size={18} /></button>
          </div>
          {err && <p className="tiny danger-text" role="alert">{err}</p>}
        </div>
      ) : <p className="tiny muted">Esta conversa não aceita respostas.</p>}
    </div>
  );
}
