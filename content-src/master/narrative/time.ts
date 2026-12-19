/** Converte "17h40" / "17:40" em minutos desde 00h00. */
export function t(hhmm: string): number {
  const m = /^(\d{1,2})[h:](\d{2})$/.exec(hhmm.trim());
  if (!m) throw new Error(`Horário inválido: ${hhmm}`);
  return Number(m[1]) * 60 + Number(m[2]);
}
