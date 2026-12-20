// Espelho ao vivo do painel do mestre entre aparelhos.
// Principal: publica as chaves "vdc:v1:mestre:*" (debounce). Auxiliar: recebe e aplica; nunca publica.
import { mesaClient, mesaEnabled, resumeMesa, watchTable } from './mesa';

export type DeviceRole = 'principal' | 'auxiliar';
const ROLE_KEY = 'vdc-device-role'; // fora do prefixo "vdc:" → não entra em backups nem no espelho
const DEV_KEY = 'vdc-device-id';
const PREFIX = 'vdc:v1:mestre:';
export const REMOTE_EVENT = 'vdc-remote-storage';

export function getRole(): DeviceRole | null {
  const r = localStorage.getItem(ROLE_KEY);
  return r === 'principal' || r === 'auxiliar' ? r : null;
}
export function setRole(r: DeviceRole) { localStorage.setItem(ROLE_KEY, r); }
function deviceId() {
  let id = localStorage.getItem(DEV_KEY);
  if (!id) { id = crypto.randomUUID(); localStorage.setItem(DEV_KEY, id); }
  return id;
}

function collect(): Record<string, string> {
  const out: Record<string, string> = {};
  for (let i = 0; i < localStorage.length; i++) {
    const k = localStorage.key(i)!;
    if (k.startsWith(PREFIX)) out[k] = localStorage.getItem(k) ?? '';
  }
  return out;
}

let lastSent = '';
let rev = 0;
export async function publishLive(): Promise<void> {
  if (!mesaEnabled || getRole() !== 'principal') return;
  const keys = collect();
  if (!keys[PREFIX + 'state']) return;
  const json = JSON.stringify(keys);
  if (json === lastSent) return;
  if (!(await resumeMesa('mestre'))) return;
  const sb = await mesaClient();
  const { error } = await sb.from('master_live').upsert({ id: 1, keys, device: deviceId(), rev: ++rev, updated_at: new Date().toISOString() });
  if (!error) lastSent = json;
}

export interface LiveInfo { at: string | null; device: string | null; error: string }

/** Auxiliar: aplica no armazenamento local o que o Principal publicou e avisa os hooks. */
export function followLive(onInfo: (i: LiveInfo) => void): () => void {
  if (!mesaEnabled) { onInfo({ at: null, device: null, error: 'Mesa ao vivo desligada.' }); return () => {}; }
  let lastAt = '';
  const load = async () => {
    if (!(await resumeMesa('mestre'))) return onInfo({ at: null, device: null, error: 'Sem conexão com a mesa.' });
    const sb = await mesaClient();
    const { data, error } = await sb.from('master_live').select('keys, device, updated_at').eq('id', 1).maybeSingle();
    if (error) return onInfo({ at: null, device: null, error: /master_live/.test(error.message) ? 'falta rodar a migração master_live no Supabase' : error.message });
    if (!data) return onInfo({ at: null, device: null, error: 'O aparelho principal ainda não publicou nada.' });
    if (data.updated_at === lastAt) return;
    lastAt = data.updated_at as string;
    const keys = data.keys as Record<string, string>;
    for (const [k, v] of Object.entries(keys)) {
      if (!k.startsWith(PREFIX) || typeof v !== 'string') continue;
      if (localStorage.getItem(k) !== v) {
        localStorage.setItem(k, v);
        window.dispatchEvent(new CustomEvent(REMOTE_EVENT, { detail: k }));
      }
    }
    onInfo({ at: lastAt, device: data.device as string, error: '' });
  };
  const stop = watchTable('master_live', undefined, () => void load());
  const poll = setInterval(() => void load(), 30_000);
  return () => { stop(); clearInterval(poll); };
}
