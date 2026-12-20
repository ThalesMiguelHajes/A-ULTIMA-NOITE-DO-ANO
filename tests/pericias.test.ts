import { describe, expect, it } from 'vitest';
import { parseSheet, testExpr } from '../src/content/shared/pericias';

describe('perícias', () => {
  it('monta a fórmula pelo atributo', () => {
    expect(testExpr(3, 5)).toBe('3d20kh1+5');
    expect(testExpr(1, 0)).toBe('1d20');
    expect(testExpr(0, 5)).toBe('2d20kl1+5');
    expect(testExpr(4, -2)).toBe('4d20kh1-2');
  });
  it('lê atributos e treinamento da ficha', () => {
    const s = parseSheet('Origem: Militar. AGI 3, FOR 3, INT 2, PRE 0, VIG 2.', 'Percepção +5, Luta (veterano), Ocultismo treinado');
    expect(s.attrs).toEqual({ AGI: 3, FOR: 3, INT: 2, PRE: 0, VIG: 2 });
    expect(s.bonus).toEqual({ Percepção: 5, Luta: 10, Ocultismo: 5 });
  });
});
