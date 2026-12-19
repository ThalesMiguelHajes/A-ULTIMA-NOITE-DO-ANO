// Parser e rolador de dados seguros (sem eval/Function).
import { rollDie } from '../../utils/random';

export type KeepMode = 'kh' | 'kl';

export interface DiceTerm {
  kind: 'dice';
  sign: 1 | -1;
  count: number;
  sides: number;
  keep: { mode: KeepMode; n: number } | null;
}
export interface ConstTerm {
  kind: 'const';
  sign: 1 | -1;
  value: number;
}
export type Term = DiceTerm | ConstTerm;

export const MAX_DICE = 100;
export const MAX_SIDES = 1000;

export class DiceError extends Error {}

/** Converte "4d20kh1+10" em termos. Lança DiceError para entradas inválidas. */
export function parseExpression(input: string): Term[] {
  const src = input.toLowerCase().replace(/\s+/g, '');
  if (!src) throw new DiceError('Digite uma expressão, como 1d20+5.');
  if (src.length > 120) throw new DiceError('Expressão muito longa.');
  const terms: Term[] = [];
  let i = 0;
  let first = true;
  while (i < src.length) {
    let sign: 1 | -1 = 1;
    if (src[i] === '+' || src[i] === '-') {
      sign = src[i] === '-' ? -1 : 1;
      i++;
    } else if (!first) {
      throw new DiceError(`Símbolo inesperado "${src[i]}".`);
    }
    first = false;
    const m = /^(\d*)d(\d+|%)(?:(kh|kl|k)(\d+))?|^(\d+)/.exec(src.slice(i));
    if (!m || m[0].length === 0) throw new DiceError(`Não entendi "${src.slice(i) || src}".`);
    i += m[0].length;
    if (m[5] !== undefined) {
      const value = Number(m[5]);
      if (value > 100000) throw new DiceError('Modificador muito grande.');
      terms.push({ kind: 'const', sign, value });
      continue;
    }
    const count = m[1] === '' ? 1 : Number(m[1]);
    const sides = m[2] === '%' ? 100 : Number(m[2]);
    if (count < 1 || count > MAX_DICE) throw new DiceError(`Quantidade de dados deve ser entre 1 e ${MAX_DICE}.`);
    if (sides < 2 || sides > MAX_SIDES) throw new DiceError(`Dado d${sides} inválido.`);
    let keep: DiceTerm['keep'] = null;
    if (m[3]) {
      const n = Number(m[4]);
      if (n < 1 || n > count) throw new DiceError(`Manter ${n} de ${count} dados não é possível.`);
      keep = { mode: m[3] === 'kl' ? 'kl' : 'kh', n };
    }
    terms.push({ kind: 'dice', sign, count, sides, keep });
  }
  if (!terms.length) throw new DiceError('Expressão vazia.');
  return terms;
}

export function termsToString(terms: Term[]): string {
  return terms
    .map((t, i) => {
      const s = t.sign < 0 ? '-' : i === 0 ? '' : '+';
      if (t.kind === 'const') return s + t.value;
      return `${s}${t.count}d${t.sides}${t.keep ? t.keep.mode + t.keep.n : ''}`;
    })
    .join('');
}

export interface RolledDie {
  value: number;
  kept: boolean;
}
export interface RolledTerm {
  term: Term;
  dice: RolledDie[];
  subtotal: number;
}
export interface RollResult {
  expression: string;
  terms: RolledTerm[];
  diceTotal: number;
  modifier: number;
  total: number;
  /** Para um único grupo de d20: valor considerado. */
  keptD20?: number;
  nat20: boolean;
  nat1: boolean;
}

export function rollTerms(terms: Term[], rng: (sides: number) => number = rollDie): RollResult {
  const rolled: RolledTerm[] = [];
  let diceTotal = 0;
  let modifier = 0;
  for (const term of terms) {
    if (term.kind === 'const') {
      modifier += term.sign * term.value;
      rolled.push({ term, dice: [], subtotal: term.sign * term.value });
      continue;
    }
    const values = Array.from({ length: term.count }, () => rng(term.sides));
    const kept = new Array(values.length).fill(true);
    if (term.keep) {
      const order = values.map((v, idx) => ({ v, idx })).sort((a, b) => (term.keep!.mode === 'kh' ? b.v - a.v : a.v - b.v) || a.idx - b.idx);
      kept.fill(false);
      order.slice(0, term.keep.n).forEach((o) => (kept[o.idx] = true));
    }
    const dice = values.map((value, idx) => ({ value, kept: kept[idx] }));
    const subtotal = term.sign * dice.filter((d) => d.kept).reduce((a, d) => a + d.value, 0);
    diceTotal += subtotal;
    rolled.push({ term, dice, subtotal });
  }
  const d20Groups = rolled.filter((r) => r.term.kind === 'dice' && r.term.sides === 20);
  let keptD20: number | undefined;
  let nat20 = false;
  let nat1 = false;
  if (d20Groups.length) {
    const keptVals = d20Groups.flatMap((g) => g.dice.filter((d) => d.kept).map((d) => d.value));
    if (d20Groups.length === 1 && keptVals.length === 1) keptD20 = keptVals[0];
    nat20 = keptVals.includes(20);
    nat1 = keptVals.includes(1);
  }
  return { expression: termsToString(terms), terms: rolled, diceTotal, modifier, total: diceTotal + modifier, keptD20, nat20, nat1 };
}

export function roll(expression: string, rng?: (sides: number) => number): RollResult {
  return rollTerms(parseExpression(expression), rng);
}

/** Multiplica apenas os dados (não os bônus fixos) — crítico de dano. */
export function multiplyDice(terms: Term[], mult: number): Term[] {
  return terms.map((t) => (t.kind === 'dice' ? { ...t, count: Math.min(MAX_DICE, t.count * mult), keep: t.keep ? { ...t.keep, n: t.keep.n * mult } : null } : t));
}

/* ---------- Modo Ordem Paranormal ---------- */
export const ATTRIBUTES = ['Agilidade', 'Força', 'Intelecto', 'Presença', 'Vigor'] as const;
export const TRAINING = [
  { label: 'Não treinado', bonus: 0 },
  { label: 'Treinado', bonus: 5 },
  { label: 'Veterano', bonus: 10 },
  { label: 'Expert', bonus: 15 },
];

export interface OpTestInput {
  attributeValue: number;
  training: number;
  bonus: number;
  penalty: number;
  extraDice: number;
  removedDice: number;
}

/**
 * Teste de Ordem Paranormal: Nd20 (N = atributo + dados extras − removidos),
 * mantendo o maior. Com 0 dados ou menos, rola (2 + |N|)d20 mantendo o menor.
 */
export function opTestExpression(i: OpTestInput): string {
  const n = i.attributeValue + i.extraDice - i.removedDice;
  const dice = n >= 1 ? `${Math.min(n, MAX_DICE)}d20kh1` : `${Math.min(2 + Math.abs(n), MAX_DICE)}d20kl1`;
  const mod = i.training + i.bonus - i.penalty;
  return mod === 0 ? dice : `${dice}${mod > 0 ? '+' : ''}${mod}`;
}

export interface DiceRecord {
  id: string;
  profileId: string;
  characterName: string;
  at: string;
  narrativeTime: string;
  cycle: number;
  label: string;
  expression: string;
  dice: { sides: number; values: number[]; kept: boolean[]; sign: number }[];
  modifier: number;
  total: number;
  dt?: number;
  note?: string;
}

export interface DiceFavorite {
  id: string;
  label: string;
  expression: string;
}

export function resultToRecord(r: RollResult, meta: Omit<DiceRecord, 'expression' | 'dice' | 'modifier' | 'total'>): DiceRecord {
  return {
    ...meta,
    expression: r.expression,
    dice: r.terms.filter((t) => t.term.kind === 'dice').map((t) => ({ sides: (t.term as DiceTerm).sides, values: t.dice.map((d) => d.value), kept: t.dice.map((d) => d.kept), sign: t.term.sign })),
    modifier: r.modifier,
    total: r.total,
  };
}

export function recordToText(r: DiceRecord): string {
  const dice = r.dice.map((g) => g.values.map((v, i) => (g.kept[i] ? `[${v}]` : `(${v})`)).join(' ')).join(' | ');
  const dt = r.dt != null ? ` · DT ${r.dt}: ${r.total >= r.dt ? 'SUCESSO' : 'FALHA'}` : '';
  return `${r.characterName} — ${r.label || 'Rolagem'}\n${r.expression}\n${dice}\nModificador: ${r.modifier >= 0 ? '+' : ''}${r.modifier}\nTOTAL: ${r.total}${dt}\n(${r.narrativeTime} · ciclo ${r.cycle})`;
}
