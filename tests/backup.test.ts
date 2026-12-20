import { beforeEach, describe, expect, it } from 'vitest';
import { diffBackup, listSnapshots, makeBackup, parseBackup, restoreBackup, summarize } from '../src/services/backup';

describe('backup local', () => {
  beforeEach(() => localStorage.clear());
  it('exporta tudo menos a sessão e restaura com cópia automática', () => {
    localStorage.setItem('vdc:v1:mestre:state', JSON.stringify({ cycle: 2, time: 1234 }));
    localStorage.setItem('vdc:v1:j1:state', JSON.stringify({ x: 1 }));
    localStorage.setItem('vdc:v1:session', JSON.stringify({ masterKey: 'segredo' }));
    const b = makeBackup('mestre');
    expect(Object.keys(b.keys).sort()).toEqual(['vdc:v1:j1:state', 'vdc:v1:mestre:state']);
    expect(summarize(b.keys)).toMatchObject({ cycle: 2, time: 1234, players: ['j1'] });
    const parsed = parseBackup(JSON.stringify(b))!;
    localStorage.setItem('vdc:v1:mestre:state', JSON.stringify({ cycle: 3, time: 0 }));
    expect(diffBackup(parsed).changed).toEqual(['vdc:v1:mestre:state']);
    restoreBackup(parsed);
    expect(JSON.parse(localStorage.getItem('vdc:v1:mestre:state')!).cycle).toBe(2);
    const snap = listSnapshots()[0];
    expect(JSON.parse(snap.keys['vdc:v1:mestre:state']).cycle).toBe(3); // estado anterior guardado
  });
  it('recusa arquivos corrompidos ou com chaves estranhas', () => {
    expect(parseBackup('lixo')).toBeNull();
    expect(parseBackup(JSON.stringify({ format: 'vdc-backup', version: 1, keys: { 'outra:chave': '1' } }))).toBeNull();
    expect(parseBackup(JSON.stringify({ format: 'vdc-backup', version: 1, keys: { 'vdc:v1:j1:state': '{quebrado' } }))).toBeNull();
    expect(parseBackup(JSON.stringify({ format: 'vdc-backup', version: 1, keys: { 'vdc:v1:session': '{}' } }))).toBeNull();
  });
});
