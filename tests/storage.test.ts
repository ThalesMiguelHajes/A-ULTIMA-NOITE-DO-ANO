import { beforeEach, describe, expect, it } from 'vitest';
import { storage } from '../src/services/storage';
import { createPlayerState, migratePlayerState } from '../src/features/player/state';

describe('armazenamento por perfil', () => {
  beforeEach(() => localStorage.clear());
  it('separa os dados de cada perfil', () => {
    storage.set('j1', 'state', { a: 1 });
    storage.set('j2', 'state', { a: 2 });
    expect(storage.get('j1', 'state', null)).toEqual({ a: 1 });
    expect(storage.get('j2', 'state', null)).toEqual({ a: 2 });
    storage.clearScope('j1');
    expect(storage.get('j1', 'state', null)).toBeNull();
    expect(storage.get('j2', 'state', null)).toEqual({ a: 2 });
  });
  it('usa ID interno, nunca o PIN, na chave', () => {
    storage.set('j1', 'state', 1);
    const keys = Object.keys(localStorage);
    expect(keys.some((k) => k.includes('4926'))).toBe(false);
    expect(keys).toContain('vdc:v1:j1:state');
  });
  it('persiste e migra estado salvo', () => {
    const s = createPlayerState('j4');
    storage.set('j4', 'state', { ...s, tapes: ['fita-01'] });
    const back = migratePlayerState(storage.get('j4', 'state', null), 'j4');
    expect(back.tapes).toEqual(['fita-01']);
    expect(back.profileId).toBe('j4');
    expect(migratePlayerState({ profileId: 'j1', modules: ['radio'] }, 'j4').profileId).toBe('j4');
  });
});
