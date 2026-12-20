import { useState } from 'react';
import { ArrowLeft, Image as ImageIcon, Mic, Paperclip } from 'lucide-react';
import type { CycleVisual, MessageDef } from '../../types';
import type { PlayerState } from '../../features/player/state';
import type { PlayerCtx } from './PlayerApp';
import { baseMessages } from '../../content/shared/hotel';
import { fmtTime } from '../../utils/time';
import { corrupt } from '../../utils/corrupt';
import { Empty } from '../../components/ui';

/** Caixa de entrada: mensagens da pousada + do ciclo + recebidas por eventos. */
export function inboxFor(state: PlayerState, cv: CycleVisual): MessageDef[] {
  const list: MessageDef[] = [...baseMessages];
  if (cv.duplicateMessages) list.push({ ...baseMessages[0], id: baseMessages[0].id + '-dup', time: (baseMessages[0].time ?? 0) + (cv.level >= 3 ? 0 : 1) });
  list.push(...(cv.futureMessages ?? []));
  list.push(...state.messages);
  return list.sort((a, b) => (b.time ?? 0) - (a.time ?? 0));
}

export function MessagesPage(ctx: PlayerCtx) {
  const { state, setState, cv } = ctx;
  const [open, setOpen] = useState<string | null>(null);
  const [filter, setFilter] = useState<'todas' | 'nao-lidas'>('todas');
  const all = inboxFor(state, cv);
  const list = filter === 'todas' ? all : all.filter((m) => !state.readMessages.includes(m.id));
  const msg = all.find((m) => m.id === open);
  const level = state.theme ?? cv.level;

  function openMsg(id: string) {
    setOpen(id);
    if (!state.readMessages.includes(id)) setState((s) => ({ ...s, readMessages: [...s.readMessages, id] }));
  }

  if (msg)
    return (
      <div className="page">
        <button className="link-btn back" onClick={() => setOpen(null)}>
          <ArrowLeft size={18} /> Mensagens
        </button>
        <article className={`message-full ${msg.corrupted ? 'corrupted' : ''}`}>
          <header>
            <p className="card-kicker">{msg.from}</p>
            {msg.subject && <h1 className="page-title">{msg.subject}</h1>}
            <p className="muted">{msg.time != null ? `${fmtTime(msg.time)} · ` : ''}19/12</p>
          </header>
          <p className="message-body">{msg.corrupted ? corrupt(msg.body, Math.max(2, level)) : msg.body}</p>
          {msg.attachments?.map((a, i) => (
            <div key={i} className="attachment">
              {a.kind === 'imagem' ? <ImageIcon size={18} /> : a.kind === 'audio' ? <Mic size={18} /> : <Paperclip size={18} />}
              {a.src && a.kind === 'imagem' ? <img src={a.src} alt={a.label} onError={(e) => ((e.target as HTMLImageElement).style.display = 'none')} /> : null}
              {a.src && a.kind === 'audio' ? <audio controls src={a.src} /> : null}
              <span>{a.label}</span>
            </div>
          ))}
        </article>
      </div>
    );

  return (
    <div className="page">
      <h1 className="page-title">Mensagens</h1>
      <div className="tabs" role="tablist">
        <button role="tab" aria-selected={filter === 'todas'} className={`tab ${filter === 'todas' ? 'active' : ''}`} onClick={() => setFilter('todas')}>
          Todas
        </button>
        <button role="tab" aria-selected={filter === 'nao-lidas'} className={`tab ${filter === 'nao-lidas' ? 'active' : ''}`} onClick={() => setFilter('nao-lidas')}>
          Não lidas
        </button>
      </div>
      {list.length === 0 && <Empty>Nenhuma mensagem.</Empty>}
      <ul className="inbox">
        {list.map((m) => {
          const unread = !state.readMessages.includes(m.id);
          return (
            <li key={m.id}>
              <button className={`inbox-item ${unread ? 'unread' : ''} ${m.corrupted ? 'corrupted' : ''}`} onClick={() => openMsg(m.id)}>
                <span className="inbox-dot" aria-label={unread ? 'Não lida' : undefined} />
                <span className="list-main">
                  <span className="list-title">
                    {m.from} <span className="muted tiny">{m.time != null ? fmtTime(m.time) : ''}</span>
                  </span>
                  <span className="list-sub">{m.subject ?? (m.corrupted ? corrupt(m.body, Math.max(2, level)) : m.body).slice(0, 70)}</span>
                </span>
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
