import { describe, expect, it } from 'vitest';
import { narrative } from '../content-src/master/narrative/index';
import {
  applyPatch, autoVariant, emptyPatch, finalAvailability, happeningsBetween, mysteryProgress, nextHappening, npcAlerts, npcLocation, resolveCycle, suggestedAdvance,
  compareSnapshots, type CycleSnapshot,
} from '../src/features/narrative/engine';
import { secretSanta } from '../src/content/shared/map';
import { PLAYER_IDS } from '../src/types';
import { decodeShortCode, decodeSyncToken, encodeShortCode, encodeSyncToken } from '../src/services/sync';
import { applySync, createPlayerState } from '../src/features/player/state';
import { createMasterState, migrateMasterState } from '../src/pages/master/masterState';

const t = (s: string) => Number(s.slice(0, 2)) * 60 + Number(s.slice(3, 5));
const pending = () => 'pendente' as const;

describe('conteúdo narrativo', () => {
  it('tem os 25 ambientes numerados e as áreas de passagem', () => {
    const nums = narrative.environments.map((e) => e.number);
    for (let i = 1; i <= 25; i++) expect(nums, `ambiente ${i}`).toContain(i);
    for (const e of narrative.environments) expect(e.narration.first, e.id).toBeTruthy();
  });
  it('tem 5 ciclos, pistas E01–E22, 6 objetivos e finais A–D', () => {
    expect(narrative.cycles.map((c) => c.cycle)).toEqual([1, 2, 3, 4, 5]);
    expect(narrative.clues.map((c) => c.id)).toEqual(Array.from({ length: 22 }, (_, i) => `E${String(i + 1).padStart(2, '0')}`));
    expect(narrative.procedure).toHaveLength(6);
    expect(narrative.finals.map((f) => f.id)).toEqual(['A', 'B', 'C', 'D']);
  });
  it('rotinas cobrem os seis NPCs a partir de 17h40', () => {
    expect(narrative.routines.map((r) => r.npc).sort()).toEqual(['beatriz', 'gustavo', 'helena', 'livia', 'mauro', 'osvaldo']);
    for (const r of narrative.routines) expect(r.stops[0].time).toBe(t('17h40'));
  });
});

describe('linha do tempo por ciclo', () => {
  it('ciclo 01 é a base ordenada, sem mudanças', () => {
    const c1 = resolveCycle(narrative, 1);
    expect(c1.length).toBe(narrative.baseTimeline.length + narrative.cycles[0].extra.length);
    expect(c1.every((h, i) => i === 0 || c1[i - 1].time <= h.time)).toBe(true);
    expect(c1.filter((h) => !h.isExtra).every((h) => h.changes.length === 0)).toBe(true);
  });
  it('ciclos 02–05 aplicam substituições e mostram o que muda', () => {
    for (const c of [2, 3, 4, 5]) {
      const list = resolveCycle(narrative, c);
      const changed = list.filter((h) => h.changes.length > 0);
      expect(changed.length, `ciclo ${c}`).toBeGreaterThan(0);
      for (const id of Object.keys(narrative.cycles[c - 1].overrides)) {
        const ov = narrative.cycles[c - 1].overrides[id];
        if (ov.removed) expect(list.find((h) => h.id === id)).toBeUndefined();
        else if (ov.change) expect(list.find((h) => h.id === id)?.changes).toContain(ov.change);
      }
    }
  });
  it('ciclo extra (06+) herda do ciclo 05', () => {
    const c6 = resolveCycle(narrative, 6);
    const c5 = resolveCycle(narrative, 5);
    expect(c6.map((h) => h.id)).toEqual(c5.map((h) => h.id));
  });
  it('detecta acontecimentos no intervalo e o próximo', () => {
    const list = resolveCycle(narrative, 1);
    const between = happeningsBetween(list, t('20h00'), t('20h40'), pending);
    expect(between.map((h) => h.id)).toEqual(expect.arrayContaining(['h-oscilacao', 'h-amigo']));
    expect(between.every((h) => h.time > t('20h00') && h.time <= t('20h40'))).toBe(true);
    expect(happeningsBetween(list, t('20h00'), t('20h40'), () => 'concluido')).toHaveLength(0);
    expect(nextHappening(list, t('22h00'), pending)?.id).toBe('h-mauro-desce');
  });
  it('acontecimento adiado volta a aparecer no próximo avanço', () => {
    const list = resolveCycle(narrative, 1);
    const st = (h: { id: string }) => (h.id === 'h-tacas' ? ('adiado' as const) : ('pendente' as const));
    expect(happeningsBetween(list, t('19h00'), t('19h05'), st).map((h) => h.id)).toContain('h-tacas');
  });
  it('apagão e árvore são irreversíveis (nunca executados automaticamente)', () => {
    const list = resolveCycle(narrative, 1);
    expect(list.find((h) => h.id === 'h-apagao')?.irreversible).toBe(true);
    expect(list.find((h) => h.id === 'h-arvore')?.irreversible).toBe(true);
  });
});

describe('edições do mestre', () => {
  it('patch altera sem tocar no original e pode ser desfeito', () => {
    const p = emptyPatch();
    p.happenings['h-jantar'] = { title: 'Jantar adiantado', time: t('19h30') };
    p.envs['cozinha'] = { smell: 'Queimado', narration: { first: 'Outra entrada.' } };
    const n = applyPatch(narrative, p);
    expect(n.baseTimeline.find((h) => h.id === 'h-jantar')?.title).toBe('Jantar adiantado');
    expect(narrative.baseTimeline.find((h) => h.id === 'h-jantar')?.title).not.toBe('Jantar adiantado');
    const coz = n.environments.find((e) => e.id === 'cozinha')!;
    expect(coz.narration.first).toBe('Outra entrada.');
    expect(coz.narration.night).toBe(narrative.environments.find((e) => e.id === 'cozinha')!.narration.night);
    expect(applyPatch(narrative, emptyPatch()).baseTimeline).toEqual(narrative.baseTimeline);
  });
  it('variação editada de um ciclo aparece na linha resolvida', () => {
    const p = emptyPatch();
    p.overrides['3:h-jantar'] = { change: 'Os jogadores sabotaram o jantar.' };
    expect(resolveCycle(applyPatch(narrative, p), 3).find((h) => h.id === 'h-jantar')?.changes).toContain('Os jogadores sabotaram o jantar.');
  });
});

describe('NPCs, grupos e ambientes', () => {
  const helena = narrative.routines.find((r) => r.npc === 'helena')!;
  it('localização segue a rotina e o mestre pode mover ou bloquear', () => {
    expect(npcLocation(helena, t('19h45')).location).toBe('salao');
    expect(npcLocation(helena, t('19h45'), { location: 'lago', at: t('19h45') }).location).toBe('lago');
    expect(npcLocation(helena, t('20h40'), { location: 'lago', at: t('19h45') }).location).toBe('sala-estar'); // volta à rotina
    expect(npcLocation(helena, t('20h40'), { location: 'lago', at: t('19h45'), lock: 'ferido' }).location).toBe('lago');
  });
  it('alerta quando um NPC bloqueado não pode estar no acontecimento', () => {
    const list = resolveCycle(narrative, 1);
    const alerts = npcAlerts(list, t('19h30'), 30, (npc) => (npc === 'helena' ? { location: 'lago', lock: 'ferido' } : { location: null, lock: null }), pending, (x) => x, (x) => x);
    expect(alerts.some((a) => a.npc === 'helena')).toBe(true);
  });
  it('ações simultâneas avançam pela maior duração', () => {
    const g = (m: number) => ({ id: String(m), name: '', members: [], npcs: [], location: '', startTime: 0, actionMinutes: m, clues: [], notes: '' });
    expect(suggestedAdvance([g(10), g(15)])).toBe(15);
  });
  it('variação automática do ambiente', () => {
    const e = narrative.environments.find((x) => x.id === 'cozinha')!;
    expect(autoVariant(e, { cycle: 1, time: t('18h00'), blackout: false, visitedThisCycle: false })).toBe('first');
    expect(autoVariant(e, { cycle: 1, time: t('18h00'), blackout: false, visitedThisCycle: true })).toBe('return');
    expect(autoVariant(e, { cycle: 1, time: t('22h50'), blackout: true, visitedThisCycle: false })).toBe('blackout');
    expect(autoVariant(e, { cycle: 3, time: t('18h00'), blackout: false, visitedThisCycle: false })).toBe('c3');
    expect(autoVariant(e, { cycle: 7, time: t('18h00'), blackout: false, visitedThisCycle: false })).toBe(e.narration.collapse ? 'collapse' : 'c5');
  });
});

describe('investigação e finais', () => {
  it('mistérios e finais dependem das pistas e etapas', () => {
    const none = () => false;
    expect(mysteryProgress(narrative, none).every((m) => !m.solved)).toBe(true);
    const fin = finalAvailability(narrative, () => true, () => 'concluido');
    expect(fin.find((f) => f.id === 'B')?.ready).toBe(true);
    const finB = finalAvailability(narrative, (id) => id !== 'E20', () => 'concluido').find((f) => f.id === 'B')!;
    expect(finB.ready).toBe(false);
    expect(finB.missingClues).toEqual(['E20']);
  });
  it('compara dois registros de ciclo', () => {
    const s = (visited: string[]): CycleSnapshot => ({ id: '', cycle: 1, endedAt: 0, savedAt: '', reason: '', visited, clues: [], deaths: '', npcsAffected: '', decisions: '', anomalies: [], actions: '', notes: '', events: [], happenings: [] });
    const c = compareSnapshots(s(['a', 'b']), s(['b', 'c']));
    expect(c.visited).toEqual({ onlyA: ['a'], onlyB: ['c'], both: ['b'] });
  });
});

describe('seis jogadores', () => {
  it('amigo secreto: 5 participantes (j6 fora), sem duplicidade nem autossorteio', () => {
    expect(Object.keys(secretSanta).sort()).toEqual(PLAYER_IDS.filter((p) => p !== 'j6').sort());
    const targets = Object.values(secretSanta).map((s) => s.target);
    expect(new Set(targets).size).toBe(5);
    expect(targets).not.toContain('j6');
    // sorteio oficial da sessão real
    expect(secretSanta.j2.target).toBe('j4');
    expect(secretSanta.j4.target).toBe('j5');
    expect(secretSanta.j5.target).toBe('j1');
    expect(secretSanta.j1.target).toBe('j2');
    expect(secretSanta.j3.target).toBe('Helena Duarte');
    for (const [who, s] of Object.entries(secretSanta)) expect(s.target).not.toBe(who);
  });
  it('sincronização funciona para j6 e leva o chalé', async () => {
    const tok = await encodeSyncToken({ v: 1, p: 'j6', s: 1, m: ['radio'], mode: 'add', ch: 'Chalé 05' });
    const back = await decodeSyncToken(tok);
    expect(back?.p).toBe('j6');
    const r = applySync(createPlayerState('j6'), back!, []);
    expect(r.status).toBe('applied');
    expect(r.state.chaletOverride).toBe('Chalé 05');
    const code = await encodeShortCode({ p: 'j6', seq8: 2, cycle: 4, mode: 'set', modules: ['radio'] });
    expect((await decodeShortCode(code))?.p).toBe('j6');
  });
  it('estado do mestre tem 6 planos, 6 fichas e migra estados antigos', () => {
    const m = createMasterState();
    expect(Object.keys(m.players)).toHaveLength(6);
    expect(Object.keys(m.nar.characters)).toHaveLength(6);
    const old = { ...createMasterState() } as Record<string, unknown>;
    delete old.nar;
    delete old.chalets;
    const mig = migrateMasterState(old);
    expect(mig.nar.patch.happenings).toEqual({});
    expect(mig.chalets).toEqual({});
  });
});
