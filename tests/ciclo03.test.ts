import { describe, expect, it } from 'vitest';
import { campaign } from '../content-src/master/narrative/campaign';
import { retomada } from '../content-src/master/narrative/retomada';
import { buildSummary, initLive, migrateLive } from '../src/pages/master/modules/aovivo';
import { initCont } from '../src/pages/master/modules/continue';
import { INACTIVE, NPC_PROFILES } from '../src/content/shared/participants';
import { NPC_SENDERS } from '../src/pages/master/modules/comms';
import { secretSanta } from '../src/content/shared/map';

describe('Ciclo 03 — continuidade', () => {
  it('Leroy é jogador ativo e não é remetente NPC', () => {
    expect(INACTIVE).not.toContain('j2');
    expect(NPC_PROFILES).not.toContain('j2');
    expect(NPC_SENDERS).not.toContain('Leroy Zuch');
  });
  it('gravador E08, gravações E13 e fita E20 são objetos distintos; E13 tem o áudio de 2024', () => {
    const ids = campaign.objects.map((o) => o.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect(ids).toEqual(expect.arrayContaining(['E08', 'E13', 'E20']));
    expect(campaign.objects.find((o) => o.id === 'E13')?.audio).toBe('grav-2024');
    expect(campaign.objects.find((o) => o.id === 'E20')?.history.join(' ')).toMatch(/não foi destruída/);
  });
  it('celular não começa gravando', () => {
    expect(initCont().phone.state).toBe('Sem celular no local');
    expect(campaign.history.find((h) => h.cycle === 2)!.sections.flatMap((s) => s.items).join(' ')).toMatch(/NÃO existe gravação de celular/);
  });
  it('filamentos nos pés de Agnes ficam marcados como nunca narrados', () => {
    const txt = campaign.history.flatMap((h) => h.sections.flatMap((s) => s.items)).join(' ');
    expect(txt).toMatch(/Nunca narrado: filamentos/);
  });
  it('repetição de Mauro segue o roteiro de 43 s', () => {
    expect(retomada.loop[0].s).toBe(0);
    expect(retomada.loop.at(-1)!.s).toBe(43);
    expect(retomada.loop.find((x) => x.s === 19)!.text).toMatch(/três vezes/);
  });
  it('amigo secreto mantém os sorteios', () => {
    expect(secretSanta.j2.target).toBe('j4');
    expect(secretSanta.j4.target).toBe('j5');
    expect(secretSanta.j5.target).toBe('j1');
    expect(secretSanta.j1.target).toBe('j2');
  });
  it('estado ao vivo migra de dados antigos sem perder campos', () => {
    const m = migrateLive({ log: [{ id: 'a', text: 'x' }], ini: { round: 3 } });
    expect(m.log).toHaveLength(1);
    expect(m.ini.round).toBe(3);
    expect(m.ini.order).toEqual([]);
    expect(m.stab).toBe('Normal');
    expect(migrateLive(null)).toEqual(initLive());
  });
  it('resumo para IA usa os registros e pode omitir segredos; nunca traz PIN', () => {
    const live = { ...initLive(), log: [{ id: '1', at: '', cycle: 3, time: 1063, text: 'Agnes encontrou Gustavo', kind: 'acontecimento' as const, who: [], important: false, author: 'mestre' }] };
    const full = buildSummary({ cycle: 3, time: 1063, live, camp: campaign, next: [], late: [], secrets: true, mode: 'completo' });
    expect(full).toMatch(/Agnes encontrou Gustavo/);
    expect(full).toMatch(/Ciclo 03, 17h43/);
    expect(full).toMatch(/SECRETO|Verdade do mestre/);
    const safe = buildSummary({ cycle: 3, time: 1063, live, camp: campaign, next: [], late: [], secrets: false, mode: 'completo' });
    expect(safe).not.toMatch(/SECRETO|Verdade do mestre/);
    expect(full).not.toMatch(/PIN|8317|sb_secret/i);
  });
});
