// Marcadores no mapa (Supabase). Mestre: lê e grava todos. Jogador: lê só o próprio.
import { mesaClient, mesaEnabled, resumeMesa, watchTable } from './mesa';
import type { ProfileId } from '../types';

export interface TokenRow { id: string; x: number; y: number; visible: boolean; updated_at: string }

export function subscribeTokens(me: ProfileId, cb: (rows: TokenRow[], err?: string) => void): () => void {
  if (!mesaEnabled) return () => {};
  const load = async () => {
    if (!(await resumeMesa(me))) return;
    const sb = await mesaClient();
    const { data, error } = await sb.from('map_tokens').select('id, x, y, visible, updated_at');
    if (error) return cb([], /map_tokens/.test(error.message) ? 'falta rodar a migração map_tokens no Supabase' : error.message);
    cb((data ?? []) as TokenRow[]);
  };
  const stop = watchTable('map_tokens', me === 'mestre' ? undefined : `id=eq.${me}`, () => void load());
  const poll = setInterval(() => void load(), 30_000);
  return () => { stop(); clearInterval(poll); };
}

export async function moveToken(id: string, x: number, y: number, visible = true): Promise<void> {
  if (!(await resumeMesa('mestre'))) throw new Error('Sem conexão com a mesa.');
  const sb = await mesaClient();
  const { error } = await sb.from('map_tokens').upsert({ id, x: Math.round(x), y: Math.round(y), visible, updated_at: new Date().toISOString() });
  if (error) throw error;
}

/** Apaga a posição manual (o NPC volta a seguir a rotina). */
export async function clearToken(id: string): Promise<void> {
  if (!(await resumeMesa('mestre'))) throw new Error('Sem conexão com a mesa.');
  const sb = await mesaClient();
  const { error } = await sb.from('map_tokens').delete().eq('id', id);
  if (error) throw error;
}
