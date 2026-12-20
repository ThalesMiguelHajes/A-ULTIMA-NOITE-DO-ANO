// Mesa em tempo real (Supabase). Tudo aqui é opcional: se o Supabase falhar,
// o site continua funcionando com link, QR e código curto.
import type { SupabaseClient, RealtimeChannel } from '@supabase/supabase-js';
import { supabaseConfig } from '../content/shared/supabase';
import type { ProfileId } from '../types';

export const mesaEnabled = supabaseConfig != null;

export type MesaStatus = 'desligado' | 'conectando' | 'online' | 'offline' | 'erro';
export interface SyncRow { player_id: string; token: string; seq: number; updated_at: string; received_seq: number | null; received_at: string | null }
export interface DiceGroup { sides: number; sign: number; rolls: number[]; kept: number[]; keep: 'kh' | 'kl' | null }
export interface RollRow {
  id: string; idem: string; actor_id: string; actor_name: string; is_npc: boolean; label: string; expression: string;
  dice: DiceGroup[]; modifier: number; total: number; dt: number | null; dt_public: boolean; created_by: string; created_at: string;
}

let clientP: Promise<SupabaseClient> | null = null;
function client(): Promise<SupabaseClient> {
  if (!supabaseConfig) return Promise.reject(new Error('Supabase não configurado'));
  clientP ??= import('@supabase/supabase-js').then(({ createClient }) =>
    createClient(supabaseConfig!.url, supabaseConfig!.key, { auth: { persistSession: true, autoRefreshToken: true, storageKey: 'vdc-mesa-auth' } }),
  );
  return clientP;
}

/* ---------- status ---------- */
let status: MesaStatus = mesaEnabled ? 'conectando' : 'desligado';
let lastError = '';
const statusListeners = new Set<(s: MesaStatus, err: string) => void>();
function setStatus(s: MesaStatus, err = '') {
  status = s;
  lastError = err;
  statusListeners.forEach((l) => l(s, err));
}
export function onMesaStatus(cb: (s: MesaStatus, err: string) => void): () => void {
  statusListeners.add(cb);
  cb(status, lastError);
  return () => statusListeners.delete(cb);
}
if (typeof window !== 'undefined') {
  window.addEventListener('offline', () => mesaEnabled && setStatus('offline'));
  window.addEventListener('online', () => mesaEnabled && joined && setStatus('online'));
}

/* ---------- entrada na mesa ---------- */
let joined: ProfileId | null = null;
let joinP: Promise<ProfileId | null> | null = null;

/** Chamado no login: cria sessão anônima e confere o PIN no servidor. */
export function joinMesa(pid: ProfileId, pin: string): Promise<ProfileId | null> {
  if (!mesaEnabled) return Promise.resolve(null);
  setStatus('conectando');
  joinP = (async () => {
    try {
      const sb = await client();
      const { data: s } = await sb.auth.getSession();
      if (!s.session) {
        const { error } = await sb.auth.signInAnonymously();
        if (error) throw error;
      }
      const { error } = await sb.rpc('claim_role', { pid, pin });
      if (error) throw error;
      joined = pid;
      localStorage.setItem('vdc:v1:mesa:role', pid);
      setStatus('online');
      return pid;
    } catch (e) {
      const msg = e instanceof Error ? e.message : '';
      setStatus('erro', /anonymous sign-ins are disabled/i.test(msg) ? 'o login anônimo ainda não foi ativado no Supabase' : /claim_role|function|schema cache/i.test(msg) ? 'o banco ainda não foi configurado (SQL pendente)' : msg || 'falha ao entrar na mesa');
      return null;
    }
  })();
  return joinP;
}

/** Reabre a sessão já vinculada (ao recarregar a página). */
export function resumeMesa(pid: ProfileId): Promise<ProfileId | null> {
  if (!mesaEnabled) return Promise.resolve(null);
  if (joined === pid) return Promise.resolve(pid);
  if (joinP) return joinP;
  joinP = (async () => {
    try {
      const sb = await client();
      const { data: s } = await sb.auth.getSession();
      if (!s.session) { setStatus('erro', 'entre de novo com o PIN para conectar à mesa'); return null; }
      const { data, error } = await sb.rpc('my_role');
      if (error) throw error;
      if (data !== pid) { setStatus('erro', 'entre de novo com o PIN para conectar à mesa'); return null; }
      joined = pid;
      setStatus('online');
      return pid;
    } catch (e) {
      setStatus('erro', e instanceof Error ? e.message : 'falha ao conectar');
      return null;
    }
  })();
  return joinP;
}

export async function leaveMesa() {
  joined = null;
  joinP = null;
  if (!mesaEnabled) return;
  try { (await client()).auth.signOut(); } catch { /* ignora */ }
  setStatus('conectando');
}

/* ---------- liberações ---------- */
export async function publishSync(pid: string, token: string, seq: number): Promise<void> {
  const sb = await client();
  const { error } = await sb.from('player_sync').upsert({ player_id: pid, token, seq, updated_at: new Date().toISOString(), received_seq: null, received_at: null });
  if (error) throw error;
}

export async function listSync(): Promise<SyncRow[]> {
  const sb = await client();
  const { data, error } = await sb.from('player_sync').select('*');
  if (error) throw error;
  return (data ?? []) as SyncRow[];
}

export async function ackSync(seq: number) {
  const sb = await client();
  await sb.rpc('ack_sync', { s: seq });
}

function channelStatus(st: string) {
  if (st === 'SUBSCRIBED') { if (joined) setStatus('online'); }
  else if (st === 'CHANNEL_ERROR' || st === 'TIMED_OUT') setStatus('offline', 'reconectando…');
}

/** Escuta mudanças numa tabela; também recarrega o estado ao (re)conectar. */
function watch(table: string, filter: string | undefined, onChange: () => void): () => void {
  let ch: RealtimeChannel | null = null;
  let stopped = false;
  client().then((sb) => {
    if (stopped) return;
    ch = sb
      .channel(`w-${table}-${filter ?? 'all'}-${Math.random().toString(36).slice(2)}`)
      .on('postgres_changes', { event: '*', schema: 'public', table, ...(filter ? { filter } : {}) }, () => onChange())
      .subscribe((st) => { channelStatus(st); if (st === 'SUBSCRIBED') onChange(); });
  }, () => {});
  const vis = () => document.visibilityState === 'visible' && onChange();
  document.addEventListener('visibilitychange', vis);
  window.addEventListener('online', vis);
  return () => {
    stopped = true;
    document.removeEventListener('visibilitychange', vis);
    window.removeEventListener('online', vis);
    if (ch) client().then((sb) => sb.removeChannel(ch!));
  };
}

/** Jogador: recebe a liberação mais recente do seu perfil (estado guardado no banco). */
export function subscribeMySync(pid: string, cb: (row: SyncRow) => void): () => void {
  if (!mesaEnabled) return () => {};
  const load = async () => {
    if (!(await resumeMesa(pid as ProfileId))) return;
    const sb = await client();
    const { data } = await sb.from('player_sync').select('*').eq('player_id', pid).maybeSingle();
    if (data) cb(data as SyncRow);
  };
  return watch('player_sync', `player_id=eq.${pid}`, () => void load());
}

export function subscribeAllSync(cb: (rows: SyncRow[]) => void): () => void {
  if (!mesaEnabled) return () => {};
  return watch('player_sync', undefined, () => void listSync().then(cb, () => {}));
}

/* ---------- presença (quem está conectado agora) ---------- */
export function trackPresence(pid: string, onlineCb?: (ids: string[]) => void): () => void {
  if (!mesaEnabled) return () => {};
  let ch: RealtimeChannel | null = null;
  let stopped = false;
  client().then((sb) => {
    if (stopped) return;
    ch = sb.channel('mesa-presenca', { config: { presence: { key: `${pid}-${Math.random().toString(36).slice(2, 7)}` } } });
    ch.on('presence', { event: 'sync' }, () => {
      const st = ch!.presenceState<{ pid: string }>();
      onlineCb?.([...new Set(Object.values(st).flat().map((x) => x.pid))]);
    }).subscribe(async (s) => {
      if (s === 'SUBSCRIBED') await ch!.track({ pid, at: Date.now() });
    });
  }, () => {});
  return () => { stopped = true; if (ch) client().then((sb) => sb.removeChannel(ch!)); };
}

/* ---------- rolagens ---------- */
export interface RollRequest { expr: string; label: string; actorId: string; actorName: string; isNpc?: boolean; dt?: number | null; dtPublic?: boolean }
export async function rollOfficial(r: RollRequest, idem: string = crypto.randomUUID()): Promise<RollRow> {
  const sb = await client();
  const { data, error } = await sb.rpc('roll_dice', {
    expr: r.expr, label: r.label, actor_id: r.actorId, actor_name: r.actorName, is_npc: !!r.isNpc,
    dt: r.dt ?? null, dt_public: r.dtPublic ?? true, idem,
  });
  if (error) throw error;
  return data as RollRow;
}

export async function listRolls(limit = 60): Promise<RollRow[]> {
  const sb = await client();
  const { data, error } = await sb.from('dice_rolls').select('*').order('created_at', { ascending: false }).limit(limit);
  if (error) throw error;
  return (data ?? []) as RollRow[];
}

export function subscribeRolls(pid: ProfileId, cb: (rows: RollRow[]) => void): () => void {
  if (!mesaEnabled) return () => {};
  return watch('dice_rolls', undefined, () => void resumeMesa(pid).then((ok) => ok && listRolls().then(cb, () => {})));
}

export const mesaClient = client;
export const watchTable = watch;
