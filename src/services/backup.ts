// Backup completo dos dados locais (localStorage com prefixo "vdc:").
// Nunca inclui a sessão (que guarda a chave do cofre do mestre) nem o login da mesa.
export interface BackupFile {
  format: 'vdc-backup';
  version: 1;
  createdAt: string;
  scope: string; // "mestre", "j1"… ou "aparelho"
  keys: Record<string, string>;
}

const EXCLUDE = /^vdc:v1:(session|mesa:)|^vdc-backups:/;
const HISTORY = 'vdc-backups:history';

export function collectLocal(): Record<string, string> {
  const out: Record<string, string> = {};
  for (let i = 0; i < localStorage.length; i++) {
    const k = localStorage.key(i)!;
    if (k.startsWith('vdc:') && !EXCLUDE.test(k)) out[k] = localStorage.getItem(k) ?? '';
  }
  return out;
}

export function makeBackup(scope: string): BackupFile {
  return { format: 'vdc-backup', version: 1, createdAt: new Date().toISOString(), scope, keys: collectLocal() };
}

export function parseBackup(text: string): BackupFile | null {
  try {
    const b = JSON.parse(text) as BackupFile;
    if (b?.format !== 'vdc-backup' || b.version !== 1 || typeof b.keys !== 'object') return null;
    for (const [k, v] of Object.entries(b.keys)) {
      if (!k.startsWith('vdc:') || EXCLUDE.test(k) || typeof v !== 'string') return null;
      JSON.parse(v); // integridade: todo valor precisa ser JSON válido
    }
    return b;
  } catch {
    return null;
  }
}

export interface BackupDiff { added: string[]; changed: string[]; same: string[]; onlyLocal: string[] }
export function diffBackup(b: BackupFile): BackupDiff {
  const local = collectLocal();
  const d: BackupDiff = { added: [], changed: [], same: [], onlyLocal: [] };
  for (const [k, v] of Object.entries(b.keys)) {
    if (!(k in local)) d.added.push(k);
    else if (local[k] !== v) d.changed.push(k);
    else d.same.push(k);
  }
  for (const k of Object.keys(local)) if (!(k in b.keys)) d.onlyLocal.push(k);
  return d;
}

/** Resumo legível de um backup (ciclo, horário, jogadores…). */
export function summarize(keys: Record<string, string>) {
  const get = (k: string) => { try { return JSON.parse(keys[k] ?? 'null'); } catch { return null; } };
  const ms = get('vdc:v1:mestre:state') as { cycle?: number; time?: number; nar?: { clues?: object; characters?: object }; log?: unknown[] } | null;
  const players = Object.keys(keys).filter((k) => /^vdc:v1:j\d:state$/.test(k)).map((k) => k.split(':')[2]);
  return {
    hasMaster: !!ms,
    cycle: ms?.cycle,
    time: ms?.time,
    clues: ms?.nar?.clues ? Object.keys(ms.nar.clues).length : 0,
    players,
    keyCount: Object.keys(keys).length,
  };
}

/** Guarda cópias automáticas (as 3 mais recentes) antes de qualquer restauração. */
export function autoSnapshot(reason: string) {
  const snap = { ...makeBackup('automático'), reason };
  const list = listSnapshots();
  list.unshift(snap);
  try {
    localStorage.setItem(HISTORY, JSON.stringify(list.slice(0, 3)));
  } catch {
    localStorage.setItem(HISTORY, JSON.stringify(list.slice(0, 1)));
  }
}
export function listSnapshots(): (BackupFile & { reason?: string })[] {
  try { return JSON.parse(localStorage.getItem(HISTORY) ?? '[]'); } catch { return []; }
}

/** Restaura: faz cópia automática do estado atual e grava as chaves escolhidas. */
export function restoreBackup(b: BackupFile, onlyKeys?: string[]) {
  autoSnapshot(`antes de restaurar backup de ${b.createdAt}`);
  for (const [k, v] of Object.entries(b.keys)) {
    if (onlyKeys && !onlyKeys.includes(k)) continue;
    localStorage.setItem(k, v);
  }
}
