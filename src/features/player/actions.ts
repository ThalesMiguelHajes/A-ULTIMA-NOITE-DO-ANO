// Processamento de códigos de evento, códigos curtos e links de sincronização.
import { resolveEventCode } from '../../services/vault';
import { decodeShortCode, decodeSyncToken, normalizeShortCode } from '../../services/sync';
import { moduleInfo } from '../../content/shared/modules';
import type { EventPayload } from '../../types';
import { applyEvent, applyShortSync, applySync, type PlayerState } from './state';

export type CodeOutcome =
  | { ok: true; state: PlayerState; title: string; body: string; redirect?: string; changed: boolean }
  | { ok: false; error: string };

function syncBody(added: string[], removed: string[]) {
  const parts: string[] = [];
  if (added.length) parts.push(`Disponível agora: ${added.map((m) => moduleInfo(m as never).label).join(', ')}.`);
  if (removed.length) parts.push(`Indisponível: ${removed.map((m) => moduleInfo(m as never).label).join(', ')}.`);
  return parts.join(' ') || 'Seu acesso foi atualizado.';
}

export async function processCode(state: PlayerState, input: string): Promise<CodeOutcome> {
  const raw = input.trim();
  const digits = raw.replace(/\s/g, '');
  if (/^\d{6}$/.test(digits)) {
    const ev = await resolveEventCode(digits);
    if (!ev) return { ok: false, error: 'Código inválido ou expirado.' };
    const r = applyEvent(state, ev);
    if (r.status === 'not-target') return { ok: false, error: 'Este código não está associado à sua reserva.' };
    if (r.status === 'duplicate')
      return { ok: true, state: r.state, title: r.notification.title, body: 'Este código já foi utilizado neste aparelho.', redirect: r.redirect, changed: false };
    return { ok: true, state: r.state, title: r.notification.title, body: r.notification.body, redirect: r.redirect, changed: true };
  }
  if (normalizeShortCode(raw)) {
    const c = await decodeShortCode(raw);
    if (!c) return { ok: false, error: 'Código inválido. Confira as letras e números.' };
    const r = applyShortSync(state, c);
    if (r.status === 'wrong-profile') return { ok: false, error: 'Este código pertence a outro hóspede.' };
    if (r.status === 'old') return { ok: true, state: r.state, title: 'Acesso já atualizado', body: 'Nenhuma alteração necessária.', changed: false };
    return { ok: true, state: r.state, title: 'Acesso atualizado', body: syncBody(r.added, r.removed), changed: true };
  }
  return { ok: false, error: 'Digite um código de 6 dígitos ou o código de acesso completo.' };
}

export async function processSyncToken(state: PlayerState, token: string): Promise<CodeOutcome> {
  const p = await decodeSyncToken(token);
  if (!p) return { ok: false, error: 'Link inválido ou corrompido.' };
  if (p.p !== state.profileId) return { ok: false, error: 'Este link pertence a outro hóspede.' };
  const events: EventPayload[] = [];
  for (const code of p.e ?? []) {
    const ev = await resolveEventCode(code);
    if (ev) events.push(ev);
  }
  const r = applySync(state, p, events);
  if (r.status === 'wrong-profile') return { ok: false, error: 'Este link pertence a outro hóspede.' };
  if (r.status === 'old') return { ok: true, state: r.state, title: 'Acesso já atualizado', body: 'Este link já foi aplicado ou é anterior ao último recebido.', changed: false };
  return { ok: true, state: r.state, title: 'Acesso atualizado', body: syncBody(r.added, r.removed), changed: true };
}
