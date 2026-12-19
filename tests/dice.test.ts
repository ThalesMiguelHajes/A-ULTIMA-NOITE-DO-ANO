import { describe, expect, it } from 'vitest';
import { termsToString, DiceError, multiplyDice, opTestExpression, parseExpression, roll, resultToRecord, recordToText } from '../src/features/dice/engine';
import { rollDie } from '../src/utils/random';

const fixed = (vals: number[]) => {
  let i = 0;
  return () => vals[i++ % vals.length];
};

describe('dados', () => {
  it('interpreta expressões', () => {
    expect(parseExpression('2d20kh1+5')).toHaveLength(2);
    expect(parseExpression('1d6 - 2')).toHaveLength(2);
    expect(parseExpression('d8')).toHaveLength(1);
  });
  it('mantém o maior e o menor', () => {
    expect(roll('3d20kh1', fixed([4, 17, 9])).total).toBe(17);
    expect(roll('3d20kl1', fixed([4, 17, 9])).total).toBe(4);
  });
  it('aplica modificador negativo', () => {
    expect(roll('2d6-3', fixed([1, 1])).total).toBe(-1);
    expect(roll('1d4+2-5', fixed([4])).total).toBe(1);
  });
  it('rejeita entradas perigosas ou absurdas', () => {
    for (const bad of ['', '2d', 'alert(1)', '1d0', '1000d6', '1d100000', '2d6+', 'Math.random()']) {
      expect(() => parseExpression(bad), bad).toThrow(DiceError);
    }
  });
  it('rolagem segura fica dentro do intervalo', () => {
    for (let i = 0; i < 2000; i++) {
      const v = rollDie(20);
      expect(v).toBeGreaterThanOrEqual(1);
      expect(v).toBeLessThanOrEqual(20);
    }
  });
  it('teste de Ordem Paranormal com atributo 0 rola 2 e pega o menor', () => {
    expect(opTestExpression({ attributeValue: 0, training: 5, bonus: 0, penalty: 0, extraDice: 0, removedDice: 0 })).toBe('2d20kl1+5');
    expect(opTestExpression({ attributeValue: 3, training: 0, bonus: 0, penalty: 2, extraDice: 0, removedDice: 0 })).toBe('3d20kh1-2');
  });
  it('multiplica dados em crítico', () => {
    const t = multiplyDice(parseExpression('1d8+2'), 2);
    expect(roll(termsString(t), fixed([3, 3])).total).toBe(8);
  });
  it('gera registro de histórico em texto', () => {
    const r = roll('1d20+2', fixed([20]));
    const rec = resultToRecord(r, { id: '1', profileId: 'j1', characterName: 'J1', at: new Date().toISOString(), narrativeTime: '17:40', cycle: 1, label: 'Teste' });
    expect(rec.total).toBe(22);
    expect(recordToText(rec)).toContain('22');
  });
});

function termsString(t: ReturnType<typeof parseExpression>) {
  return termsToString(t);
}
