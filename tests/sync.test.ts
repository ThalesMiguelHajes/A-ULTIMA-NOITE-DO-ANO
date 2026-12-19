import { describe, expect, it } from 'vitest';
import { decodeShortCode, decodeSyncToken, encodeShortCode, encodeSyncToken } from '../src/services/sync';
import { applyShortSync, applySync, createPlayerState } from '../src/features/player/state';
import { createMasterState, migrateMasterState } from '../src/pages/master/masterState';

describe('liberação individual por jogador', () => {
  it('link de sincronização faz ida e volta', async () => {
    const tok = await encodeSyncToken({ v: 1, p: 'j2', s: 3, m: ['radio', 'mapa'], mode: 'set', c: 2 });
    const back = await decodeSyncToken(tok);
    expect(back).toMatchObject({ p: 'j2', s: 3, m: ['radio', 'mapa'], c: 2 });
    expect(await decodeSyncToken(tok.slice(0, -3) + 'AAA')).toBeNull();
  });
  it('libera só para o jogador certo e ignora links antigos', async () => {
    const p = { v: 1 as const, p: 'j2' as const, s: 1, m: ['radio' as const], mode: 'add' as const };
    expect(applySync(createPlayerState('j1'), p, []).status).toBe('wrong-profile');
    const r = applySync(createPlayerState('j2'), p, []);
    expect(r.status).toBe('applied');
    expect(r.state.modules).toContain('radio');
    expect(applySync(r.state, p, []).status).toBe('old');
  });
  it('modo "set" remove ferramentas não marcadas', () => {
    const s = { ...createPlayerState('j1'), modules: ['radio', 'gravador'] as never[] };
    const r = applySync(s, { v: 1, p: 'j1', s: 1, m: ['radio'], mode: 'set' }, []);
    expect(r.state.modules).toEqual(['radio']);
  });
  it('código curto faz ida e volta e detecta erro de digitação', async () => {
    const code = await encodeShortCode({ p: 'j4', seq8: 7, cycle: 3, mode: 'add', modules: ['cameras', 'radio'] });
    expect(code).toMatch(/^[0-9A-Z]{4}-[0-9A-Z]{4}-[0-9A-Z]{4}$/);
    const back = await decodeShortCode(code.toLowerCase());
    expect(back).toMatchObject({ p: 'j4', seq8: 7, cycle: 3, mode: 'add' });
    expect(back!.modules.sort()).toEqual(['cameras', 'radio']);
    const typo = code.slice(0, 5) + (code[5] === '0' ? '1' : '0') + code.slice(6);
    expect(await decodeShortCode(typo)).toBeNull();
    expect(applyShortSync(createPlayerState('j1'), back!).status).toBe('wrong-profile');
    const r = applyShortSync(createPlayerState('j4'), back!);
    expect(r.status).toBe('applied');
    expect(applyShortSync(r.state, back!).status).toBe('old');
  });
  it('exportação/importação do mestre preserva e migra dados', () => {
    const m = createMasterState();
    const back = migrateMasterState(JSON.parse(JSON.stringify(m)));
    expect(back).toEqual(m);
    expect(migrateMasterState({ cycle: 3 }).cycle).toBe(3);
    expect(migrateMasterState('lixo')).toEqual(createMasterState());
  });
});
