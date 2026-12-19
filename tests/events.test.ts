import { describe, expect, it } from 'vitest';
import { resolveEventCode } from '../src/services/vault';
import { applyEvent, changeCycle, createPlayerState } from '../src/features/player/state';
import { processCode } from '../src/features/player/actions';

const ALL_CODES = ['847291', '193704', '228461', '614820', '307184', '591326', '175940', '831572', '492016', '760328', '235959', '578231', '904167', '362805', '441892', '681307'];

describe('eventos', () => {
  it('resolve os 16 códigos', async () => {
    for (const c of ALL_CODES) expect(await resolveEventCode(c), c).not.toBeNull();
  });
  it('rejeita código inválido', async () => {
    expect(await resolveEventCode('000000')).toBeNull();
    const r = await processCode(createPlayerState('j1'), '123456');
    expect(r.ok).toBe(false);
    expect((await processCode(createPlayerState('j1'), 'abc')).ok).toBe(false);
  });
  it('aplica evento e libera módulo', async () => {
    const r = await processCode(createPlayerState('j1'), '847291');
    expect(r.ok && r.state.modules.includes('radio')).toBe(true);
  });
  it('é idempotente (código repetido não duplica nada)', async () => {
    const ev = (await resolveEventCode('193704'))!;
    const a = applyEvent(createPlayerState('j2'), ev);
    const b = applyEvent(a.state, ev);
    expect(b.status).toBe('duplicate');
    expect(b.state.tapes).toEqual(a.state.tapes);
    expect(b.state.appliedEvents.filter((x) => x === ev.id)).toHaveLength(1);
  });
  it('envia mensagens individuais diferentes por perfil', async () => {
    const ev = (await resolveEventCode('578231'))!;
    const bodies = (['j1', 'j2', 'j3', 'j4', 'j5', 'j6'] as const).map((p) => {
      const r = applyEvent(createPlayerState(p), ev);
      expect(r.state.messages).toHaveLength(1);
      return r.state.messages[0].body;
    });
    expect(new Set(bodies).size).toBe(6);
  });
  it('mudança de ciclo preserva evidências e fitas, reinicia o temporário', async () => {
    let s = createPlayerState('j3');
    s = applyEvent(s, (await resolveEventCode('193704'))!).state;
    s = applyEvent(s, (await resolveEventCode('441892'))!).state;
    s = { ...s, cycleState: { ...s.cycleState, orders: [{ id: 'x', items: [], note: '', at: '', narrativeTime: 0 }] } };
    const tapes = s.tapes;
    const next = changeCycle(s, 3);
    expect(next.cycle).toBe(3);
    expect(next.tapes).toEqual(tapes);
    expect(next.modules).toEqual(s.modules);
    expect(next.flags).toContain('registro-subsolo');
    expect(next.cycleState.orders).toHaveLength(0);
  });
  it('o código de ciclo muda o ciclo', async () => {
    const r = await processCode(createPlayerState('j5'), '175940');
    expect(r.ok && r.state.cycle).toBe(2);
  });
});
