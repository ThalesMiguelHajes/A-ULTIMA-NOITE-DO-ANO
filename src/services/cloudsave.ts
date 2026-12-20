// Salvamento da campanha no Supabase (versões). O armazenamento local continua sendo o principal;
// a nuvem é cópia de segurança e permite abrir a campanha em outro computador.
import { mesaClient, mesaEnabled } from './mesa';
import { makeBackup, summarize, type BackupFile } from './backup';
import { fmtTime } from '../utils/time';

export interface Snapshot { id: number; created_at: string; summary: string; data?: BackupFile }

type SaveState = { at: string | null; error: string };
let saveState: SaveState = { at: null, error: '' };
const listeners = new Set<(s: SaveState) => void>();
function set(s: SaveState) { saveState = s; listeners.forEach((l) => l(s)); }
export function onCloudSave(cb: (s: SaveState) => void) { listeners.add(cb); cb(saveState); return () => { listeners.delete(cb); }; }

let lastJson = '';
export async function saveMasterSnapshot(force = false): Promise<void> {
  if (!mesaEnabled) return;
  const b = makeBackup('mestre');
  const json = JSON.stringify(b.keys);
  if (!force && json === lastJson) return;
  if (!b.keys['vdc:v1:mestre:state']) return; // nunca salva um estado vazio por cima
  try {
    const sb = await mesaClient();
    const s = summarize(b.keys);
    const summary = `Ciclo ${s.cycle ?? '?'} · ${s.time != null ? fmtTime(s.time) : '?'} · ${s.keyCount} itens`;
    const { data, error } = await sb.from('campaign_snapshots').insert({ data: b, summary }).select('id, created_at').single();
    if (error) throw error;
    lastJson = json;
    set({ at: data.created_at as string, error: '' });
    // mantém as 40 versões mais recentes
    const { data: old } = await sb.from('campaign_snapshots').select('id').order('id', { ascending: false }).range(40, 200);
    if (old?.length) await sb.from('campaign_snapshots').delete().in('id', old.map((x) => x.id));
  } catch (e) {
    set({ at: saveState.at, error: e instanceof Error ? e.message : 'falha ao salvar' });
  }
}

export async function listSnapshots(): Promise<Snapshot[]> {
  const sb = await mesaClient();
  const { data, error } = await sb.from('campaign_snapshots').select('id, created_at, summary').order('id', { ascending: false }).limit(40);
  if (error) throw error;
  return (data ?? []) as Snapshot[];
}

export async function getSnapshot(id: number): Promise<BackupFile | null> {
  const sb = await mesaClient();
  const { data, error } = await sb.from('campaign_snapshots').select('data').eq('id', id).single();
  if (error) throw error;
  return (data?.data ?? null) as BackupFile | null;
}

/* ---------- progresso do jogador ---------- */
let lastPlayerJson = '';
export async function savePlayer(pid: string, state: unknown) {
  if (!mesaEnabled) return;
  const json = JSON.stringify(state);
  if (json === lastPlayerJson) return;
  try {
    const sb = await mesaClient();
    const { error } = await sb.from('player_saves').upsert({ player_id: pid, data: state, updated_at: new Date().toISOString() });
    if (!error) lastPlayerJson = json;
  } catch { /* sem conexão: tenta na próxima mudança */ }
}

export async function loadPlayer(pid: string): Promise<{ data: unknown; updated_at: string } | null> {
  const sb = await mesaClient();
  const { data, error } = await sb.from('player_saves').select('data, updated_at').eq('player_id', pid).maybeSingle();
  if (error) throw error;
  return data as { data: unknown; updated_at: string } | null;
}
