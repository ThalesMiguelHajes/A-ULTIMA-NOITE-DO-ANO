import { useState, type ReactNode } from 'react';
import { BookOpenText, ChevronDown, Copy, Link2, Pencil, QrCode, RotateCcw, Share2, Star } from 'lucide-react';
import { Modal, toast } from '../../components/ui';
import { Qr } from '../../components/Qr';
import { appBaseUrl, copyText, shareText } from '../../utils/download';
import type { MasterCtx } from './MasterRoot';

export const eventLink = (code: string) => `${appBaseUrl()}#/evento/${code}`;

export async function copy(text: string, what = 'Copiado') {
  const ok = await copyText(text);
  toast(ok ? `${what}.` : 'Não foi possível copiar.', ok ? 'ok' : 'erro');
}

/** Texto editável localmente pelo mestre (substituição separada do original). */
export function Editable({ ctx, k, original, multiline = true, className = '', readTitle }: { ctx: MasterCtx; k: string; original: string; multiline?: boolean; className?: string; readTitle?: string }) {
  const value = ctx.txt(k, original);
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(value);
  const changed = value !== original;
  if (editing)
    return (
      <div className="editable editing">
        {multiline ? <textarea value={draft} onChange={(e) => setDraft(e.target.value)} rows={Math.min(20, Math.max(3, draft.split('\n').length + 1))} /> : <input value={draft} onChange={(e) => setDraft(e.target.value)} />}
        <div className="row">
          <button className="m-tbtn gold" onClick={() => { ctx.setOverride(k, draft === original ? null : draft); setEditing(false); }}>Salvar</button>
          <button className="m-tbtn" onClick={() => setEditing(false)}>Cancelar</button>
        </div>
      </div>
    );
  return (
    <div className={`editable ${className} ${changed ? 'changed' : ''}`}>
      <div className="editable-text">{value.split('\n\n').map((p, i) => <p key={i}>{p}</p>)}</div>
      <div className="editable-tools">
        {readTitle && <button className="icon-btn" title="Modo leitura" onClick={() => ctx.read(readTitle, value)}><BookOpenText size={15} /></button>}
        <button className="icon-btn" title="Copiar" onClick={() => copy(value)}><Copy size={15} /></button>
        <button className="icon-btn" title="Editar localmente" onClick={() => { setDraft(value); setEditing(true); }}><Pencil size={15} /></button>
        {changed && <button className="icon-btn" title="Restaurar original" onClick={() => ctx.setOverride(k, null)}><RotateCcw size={15} /></button>}
        {changed && <span className="tag tiny">editado</span>}
      </div>
    </div>
  );
}

export function Collapse({ title, children, open: initial = false, right, id }: { title: ReactNode; children: ReactNode; open?: boolean; right?: ReactNode; id?: string }) {
  const [open, setOpen] = useState(initial);
  return (
    <section className={`m-card collapse ${open ? 'open' : ''}`} id={id}>
      <div className="collapse-head">
        <button className="collapse-btn" onClick={() => setOpen((o) => !o)} aria-expanded={open}>
          <ChevronDown size={16} className="chev" /> {title}
        </button>
        {right}
      </div>
      {open && <div className="collapse-body">{children}</div>}
    </section>
  );
}

export function FavButton({ ctx, k }: { ctx: MasterCtx; k: string }) {
  const on = ctx.ms.favorites.includes(k);
  return (
    <button className={`icon-btn fav ${on ? 'on' : ''}`} title={on ? 'Remover dos favoritos' : 'Favoritar'} aria-pressed={on} onClick={() => ctx.setMs((s) => ({ ...s, favorites: on ? s.favorites.filter((f) => f !== k) : [...s.favorites, k] }))}>
      <Star size={15} />
    </button>
  );
}

/** Botões de código de evento: copiar código/link, QR, compartilhar. */
export function EventCode({ code, name, compact }: { code: string; name?: string; compact?: boolean }) {
  const [qr, setQr] = useState(false);
  const link = eventLink(code);
  return (
    <span className={`evcode ${compact ? 'compact' : ''}`}>
      <code>{code}</code>
      <button className="icon-btn" title="Copiar código" onClick={() => copy(code, 'Código copiado')}><Copy size={14} /></button>
      <button className="icon-btn" title="Copiar link" onClick={() => copy(link, 'Link copiado')}><Link2 size={14} /></button>
      <button className="icon-btn" title="QR Code" onClick={() => setQr(true)}><QrCode size={14} /></button>
      {!compact && <button className="icon-btn" title="Compartilhar" onClick={() => shareText(name ?? 'Evento', `Código: ${code}`, link)}><Share2 size={14} /></button>}
      <Modal open={qr} onClose={() => setQr(false)} title={name ?? `Evento ${code}`}>
        <div className="qr-modal">
          <Qr text={link} size={300} />
          <p className="qr-code-big">{code}</p>
          <p className="tiny muted break">{link}</p>
        </div>
      </Modal>
    </span>
  );
}
