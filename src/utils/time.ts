/** Converte minutos desde 00h00 em "17h40". */
export function fmtTime(minutes: number): string {
  const m = ((Math.round(minutes) % 1440) + 1440) % 1440;
  const h = Math.floor(m / 60);
  return `${String(h).padStart(2, '0')}h${String(m % 60).padStart(2, '0')}`;
}

/** Converte "17h40", "17:40" ou "1740" em minutos. Retorna null se inválido. */
export function parseTime(text: string): number | null {
  const t = text.trim().replace(/\s/g, '');
  const m = /^(\d{1,2})[h:.]?(\d{2})$/i.exec(t);
  if (!m) return null;
  const h = Number(m[1]);
  const mi = Number(m[2]);
  if (h > 23 || mi > 59) return null;
  return h * 60 + mi;
}

export const CYCLE_START = 17 * 60 + 40;
export const CYCLE_END = 23 * 60 + 59;

export function fmtRealTime(iso: string): string {
  try {
    return new Date(iso).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'medium' });
  } catch {
    return iso;
  }
}

export function cycleLabel(cycle: number): string {
  return cycle >= 6 ? 'Final' : `Ciclo ${String(cycle).padStart(2, '0')}`;
}
