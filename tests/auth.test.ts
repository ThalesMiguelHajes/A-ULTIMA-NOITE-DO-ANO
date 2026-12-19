import { describe, expect, it } from 'vitest';
import { verifyPin, getProfile, profilesBundle } from '../src/services/vault';

const PINS: Record<string, string> = { mestre: '8317', j1: '4926', j2: '1758', j3: '6043', j4: '9271', j5: '3569', j6: '7482' };

describe('login por PIN', () => {
  it('reconhece os 7 perfis', async () => {
    for (const [id, pin] of Object.entries(PINS)) {
      const p = await verifyPin(pin);
      expect(p?.id).toBe(id);
    }
  });
  it('rejeita PIN inválido', async () => {
    expect(await verifyPin('0000')).toBeNull();
    expect(await verifyPin('12345')).toBeNull();
    expect(await verifyPin('')).toBeNull();
  });
  it('não guarda PINs em texto no pacote público', () => {
    const json = JSON.stringify(profilesBundle);
    for (const pin of Object.values(PINS)) expect(json).not.toContain(`"${pin}"`);
    expect(getProfile('j3')).toBeTruthy();
  });
});
