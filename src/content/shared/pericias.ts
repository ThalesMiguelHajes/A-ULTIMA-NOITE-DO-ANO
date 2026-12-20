// Perícias do Ordem Paranormal RPG (1.3) e montagem da rolagem a partir da ficha.
// Regra: rola-se uma quantidade de d20 igual ao atributo e fica o MAIOR; com atributo 0,
// rolam-se 2d20 e fica o MENOR. Some o bônus de treinamento (+5 treinado, +10 veterano, +15 expert).
export type Attr = 'AGI' | 'FOR' | 'INT' | 'PRE' | 'VIG';
export const ATTRS: { id: Attr; name: string }[] = [
  { id: 'AGI', name: 'Agilidade' }, { id: 'FOR', name: 'Força' }, { id: 'INT', name: 'Intelecto' }, { id: 'PRE', name: 'Presença' }, { id: 'VIG', name: 'Vigor' },
];
export const PERICIAS: { name: string; attr: Attr }[] = [
  { name: 'Acrobacia', attr: 'AGI' }, { name: 'Adestramento', attr: 'PRE' }, { name: 'Artes', attr: 'PRE' }, { name: 'Atletismo', attr: 'FOR' },
  { name: 'Atualidades', attr: 'INT' }, { name: 'Ciências', attr: 'INT' }, { name: 'Crime', attr: 'AGI' }, { name: 'Diplomacia', attr: 'PRE' },
  { name: 'Enganação', attr: 'PRE' }, { name: 'Fortitude', attr: 'VIG' }, { name: 'Furtividade', attr: 'AGI' }, { name: 'Iniciativa', attr: 'AGI' },
  { name: 'Intimidação', attr: 'PRE' }, { name: 'Intuição', attr: 'PRE' }, { name: 'Investigação', attr: 'INT' }, { name: 'Luta', attr: 'FOR' },
  { name: 'Medicina', attr: 'INT' }, { name: 'Ocultismo', attr: 'INT' }, { name: 'Percepção', attr: 'PRE' }, { name: 'Pilotagem', attr: 'AGI' },
  { name: 'Pontaria', attr: 'AGI' }, { name: 'Profissão', attr: 'INT' }, { name: 'Reflexos', attr: 'AGI' }, { name: 'Religião', attr: 'PRE' },
  { name: 'Sobrevivência', attr: 'INT' }, { name: 'Tática', attr: 'INT' }, { name: 'Tecnologia', attr: 'INT' }, { name: 'Vontade', attr: 'PRE' },
];
export const GRAUS = [
  { v: 0, name: 'Destreinado' }, { v: 5, name: 'Treinado (+5)' }, { v: 10, name: 'Veterano (+10)' }, { v: 15, name: 'Expert (+15)' },
];
/** Fórmula do teste. attr: valor do atributo; bonus: treinamento + outros modificadores. */
export function testExpr(attr: number, bonus: number): string {
  const n = Math.max(0, Math.min(10, Math.floor(attr)));
  const dice = n === 0 ? '2d20kl1' : n === 1 ? '1d20' : `${n}d20kh1`;
  return bonus ? `${dice}${bonus > 0 ? '+' : ''}${bonus}` : dice;
}
export function explain(attr: number, bonus: number): string {
  const d = attr <= 0 ? '2 dados, fica o menor' : attr === 1 ? '1 dado' : `${attr} dados, fica o maior`;
  return `${d}${bonus ? ` ${bonus > 0 ? '+' : '−'} ${Math.abs(bonus)}` : ''}`;
}

export interface SheetDice { attrs: Partial<Record<Attr, number>>; bonus: Record<string, number> }
const norm = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
/** Lê "AGI 3, FOR 1…" e "Percepção +5" / "Percepção (treinado)" de textos livres da ficha. */
export function parseSheet(...texts: (string | undefined)[]): SheetDice {
  const t = texts.filter(Boolean).join(' \n ');
  const attrs: SheetDice['attrs'] = {};
  for (const a of ATTRS) {
    const m = t.match(new RegExp(`\\b${a.id}\\s*[:=]?\\s*(-?\\d+)`, 'i')) ?? norm(t).match(new RegExp(`\\b${norm(a.name)}\\s*[:=]?\\s*(-?\\d+)`));
    if (m) attrs[a.id] = Number(m[1]);
  }
  const bonus: Record<string, number> = {};
  const nt = norm(t);
  for (const p of PERICIAS) {
    const k = norm(p.name);
    const m = nt.match(new RegExp(`${k}\\s*\\(?\\s*([+-]\\s*\\d+|treinad[oa]|veteran[oa]|expert)`));
    if (!m) continue;
    const g = m[1].replace(/\s/g, '');
    bonus[p.name] = /^[+-]/.test(g) ? Number(g) : g.startsWith('trein') ? 5 : g.startsWith('veter') ? 10 : 15;
  }
  return { attrs, bonus };
}
