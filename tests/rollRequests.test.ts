import { describe, expect, it } from 'vitest';
import { answersOf, pendingFor, reqTitle, requestRollIdem, validateReq, type RollReq } from '../src/services/rollRequests';

const req = (o: Partial<RollReq> = {}): RollReq => ({ id: 'r1', kind: 'Percepção', expr: '', detail: 'ouvir', dt: null, dt_public: false, members: ['j1', 'j2'], status: 'aberto', created_at: '', ...o });

describe('pedidos de teste', () => {
  it('idem fixo por pedido e jogador', () => {
    expect(requestRollIdem('r1', 'j1')).toBe('rq:r1:j1');
    expect(requestRollIdem('00000000-0000-0000-0000-000000000000', 'j10').length).toBeLessThanOrEqual(80);
  });
  it('pendente só para quem foi chamado e ainda não rolou', () => {
    const rolls = [{ idem: 'rq:r1:j1' }];
    expect(pendingFor('j1', [req()], rolls)).toEqual([]);
    expect(pendingFor('j2', [req()], rolls)).toHaveLength(1);
    expect(pendingFor('j3', [req()], rolls)).toEqual([]);
    expect(pendingFor('j2', [req({ status: 'encerrado' })], rolls)).toEqual([]);
  });
  it('liga cada rolagem ao jogador', () => {
    const a = answersOf(req(), [{ idem: 'rq:r1:j2' }, { idem: 'rq:outro:j1' }]);
    expect(a.j1).toBeUndefined();
    expect(a.j2).toBeDefined();
  });
  it('valida o pedido', () => {
    const d = { kind: 'Percepção', expr: '', detail: '', dt: 15, dtPublic: false, members: ['j1'] };
    expect(validateReq(d)).toBeNull();
    expect(validateReq({ ...d, members: [] })).toMatch(/jogador/);
    expect(validateReq({ ...d, kind: 'livre' })).toMatch(/fórmula/);
    expect(validateReq({ ...d, dt: 0 })).toMatch(/DT/);
  });
  it('título não mostra DT oculta', () => {
    expect(reqTitle(req({ dt: null }))).toBe('Percepção — ouvir');
    expect(reqTitle(req({ dt: 15, dt_public: true }))).toBe('Percepção — ouvir (DT 15)');
    expect(reqTitle(req({ kind: 'attr:AGI', detail: '' }))).toBe('Atributo AGI');
  });
});
