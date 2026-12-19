// Motor narrativo do mestre: funções puras (testáveis) sobre o conteúdo
// do cofre + as edições locais do mestre.
import type {
  ClueDef, CycleNarrative, EnvObject, Environment, Happening, HappeningOverride, HappeningStatus, NarrativeVault, NpcRoutine, ResolvedHappening, VariantKey,
} from '../../types/narrative';
import type { PlayerId } from '../../types';

export const CYCLE_BEGIN = 17 * 60 + 40; // 17h40
export const CYCLE_FINISH = 23 * 60 + 59; // 23h59
export const NIGHTFALL = 19 * 60 + 30;
export const MAIN_CYCLES = 5;

/* ------------------------------------------------------------------ */
/* Edições do mestre                                                   */
/* ------------------------------------------------------------------ */
export interface NewNpc {
  id: string;
  name: string;
  occupation: string;
  notes: string;
}

export interface NarrativePatch {
  happenings: Record<string, Partial<Happening>>;
  newHappenings: Happening[];
  cycleExtra: Record<number, Happening[]>;
  overrides: Record<string, Partial<HappeningOverride>>; // `${ciclo}:${id}`
  cycleMeta: Record<number, Partial<CycleNarrative>>;
  envs: Record<string, Partial<Environment>>;
  newEnvs: Environment[];
  objects: Record<string, Partial<EnvObject>>;
  newObjects: Record<string, EnvObject[]>;
  routines: Record<string, NpcRoutine['stops']>;
  newNpcs: NewNpc[];
  clues: Record<string, Partial<ClueDef>>;
  newClues: ClueDef[];
}

export function emptyPatch(): NarrativePatch {
  return { happenings: {}, newHappenings: [], cycleExtra: {}, overrides: {}, cycleMeta: {}, envs: {}, newEnvs: [], objects: {}, newObjects: {}, routines: {}, newNpcs: [], clues: {}, newClues: [] };
}

export function migratePatch(raw: unknown): NarrativePatch {
  const base = emptyPatch();
  if (!raw || typeof raw !== 'object') return base;
  return { ...base, ...(raw as Partial<NarrativePatch>) };
}

/** Aplica as edições do mestre sobre o conteúdo original. */
export function applyPatch(n: NarrativeVault, p: NarrativePatch, customCycles: CycleNarrative[] = []): NarrativeVault {
  const baseTimeline = [...n.baseTimeline.map((h) => ({ ...h, ...(p.happenings[h.id] ?? {}) })), ...p.newHappenings.map((h) => ({ ...h, ...(p.happenings[h.id] ?? {}) }))];
  const allCycles = [...n.cycles, ...customCycles.filter((c) => c.cycle > MAIN_CYCLES)];
  const cycles = allCycles.map((c) => {
    const meta = p.cycleMeta[c.cycle] ?? {};
    const overrides: Record<string, HappeningOverride> = { ...c.overrides };
    for (const [k, v] of Object.entries(p.overrides)) {
      const [cy, id] = k.split(':');
      if (Number(cy) !== c.cycle) continue;
      overrides[id] = { ...(overrides[id] ?? { change: '' }), ...v } as HappeningOverride;
    }
    return { ...c, ...meta, overrides, extra: [...c.extra, ...(p.cycleExtra[c.cycle] ?? [])].map((h) => ({ ...h, ...(p.happenings[h.id] ?? {}) })) };
  });
  const environments = [...n.environments, ...p.newEnvs].map((e) => {
    const ep = p.envs[e.id] ?? {};
    const objects = [...e.objects, ...(p.newObjects[e.id] ?? [])].map((o) => ({ ...o, ...(p.objects[o.id] ?? {}) }));
    return { ...e, ...ep, narration: { ...e.narration, ...(ep.narration ?? {}) }, objects };
  });
  const routineIds = new Set(n.routines.map((r) => r.npc));
  const routines = [
    ...n.routines.map((r) => ({ npc: r.npc, stops: p.routines[r.npc] ?? r.stops })),
    ...Object.entries(p.routines).filter(([id]) => !routineIds.has(id)).map(([npc, stops]) => ({ npc, stops })),
  ];
  const clues = [...n.clues, ...p.newClues].map((c) => ({ ...c, ...(p.clues[c.id] ?? {}) }));
  return { ...n, baseTimeline, cycles, environments, routines, clues };
}

/* ------------------------------------------------------------------ */
/* Ciclos                                                              */
/* ------------------------------------------------------------------ */
export function defaultExtraCycle(cycle: number): CycleNarrative {
  return {
    cycle,
    name: `Colapso ${String(cycle).padStart(2, '0')}`,
    objective: 'Manter a pressão sem eliminar pistas indispensáveis; oferecer nova chance de concluir o procedimento.',
    summary: 'Usa o ciclo 05 como referência e acrescenta anomalias progressivas.',
    deterioration: 5,
    npcMemory: 'Lívia conserva mais memória a cada colapso. Os demais NPCs envelhecem parcialmente.',
    environment: 'Áreas abandonadas, paredes consumidas por lodo, relógios parados.',
    duration: '30 a 50 minutos',
    openingNarration: 'Repita a abertura do ciclo 05 e acrescente uma das anomalias de colapso.',
    closingNarration: 'Se o procedimento foi realizado, abra a seleção de desfecho. Caso contrário, permita um novo ciclo.',
    codes: [{ code: '235959', when: 'Manifestação' }],
    clues: [],
    overrides: {},
    extra: [],
    baseCycle: MAIN_CYCLES,
    anomalies: [],
  };
}

export function cycleDef(n: NarrativeVault, cycle: number): CycleNarrative {
  return n.cycles.find((c) => c.cycle === cycle) ?? defaultExtraCycle(cycle);
}

function mergeHappening(h: Happening, ov: HappeningOverride | undefined, cycle: number, prevChanges: string[]): ResolvedHappening | null {
  if (ov?.removed) return null;
  const { change, removed: _r, ...rest } = ov ?? { change: '' };
  void _r;
  const clean = Object.fromEntries(Object.entries(rest).filter(([, v]) => v !== undefined && v !== '')) as Partial<Happening>;
  return { ...h, ...clean, cycle, changes: change ? [...prevChanges, change] : prevChanges, isExtra: false, edited: false };
}

/** Linha do tempo resultante de um ciclo (base + substituições), ordenada. */
export function resolveCycle(n: NarrativeVault, cycle: number): ResolvedHappening[] {
  const def = cycleDef(n, cycle);
  let list: ResolvedHappening[];
  if (cycle > MAIN_CYCLES) {
    const ref = resolveCycle(n, def.baseCycle && def.baseCycle < cycle ? def.baseCycle : MAIN_CYCLES);
    list = ref.map((h) => mergeHappening(h, def.overrides[h.id], cycle, h.changes)).filter((h): h is ResolvedHappening => !!h);
  } else {
    list = n.baseTimeline.map((h) => mergeHappening(h, def.overrides[h.id], cycle, [])).filter((h): h is ResolvedHappening => !!h);
  }
  const extras = def.extra.map((h) => ({ ...h, cycle, changes: [], isExtra: true, edited: false }));
  return [...list, ...extras].sort((a, b) => a.time - b.time || a.id.localeCompare(b.id));
}

export const statusKey = (cycle: number, id: string) => `${cycle}:${id}`;

export const OPEN_STATUSES: HappeningStatus[] = ['pendente', 'adiado', 'acontecendo'];

/** Acontecimentos previstos no intervalo (from, to], ainda não resolvidos. */
export function happeningsBetween(list: ResolvedHappening[], from: number, to: number, status: (h: ResolvedHappening) => HappeningStatus): ResolvedHappening[] {
  return list.filter((h) => {
    const st = status(h);
    if (!OPEN_STATUSES.includes(st)) return false;
    if (st === 'adiado') return h.time <= to;
    return h.time > from && h.time <= to;
  });
}

export function nextHappening(list: ResolvedHappening[], time: number, status: (h: ResolvedHappening) => HappeningStatus): ResolvedHappening | undefined {
  return list.find((h) => h.time >= time && OPEN_STATUSES.includes(status(h))) ?? list.find((h) => h.time > time);
}

/* ------------------------------------------------------------------ */
/* NPCs                                                                */
/* ------------------------------------------------------------------ */
export type NpcLock = 'acompanhando' | 'ferido' | 'morto' | 'impedido';
export interface NpcManual {
  location?: string;
  at?: number; // horário em que foi movido
  lock?: NpcLock | null;
}

export function routineLocation(r: NpcRoutine | undefined, time: number): { location: string; note?: string; next?: { time: number; location: string } } | null {
  if (!r || r.stops.length === 0) return null;
  const stops = [...r.stops].sort((a, b) => a.time - b.time);
  let cur = stops[0];
  for (const s of stops) if (s.time <= time) cur = s;
  const next = stops.find((s) => s.time > time);
  return { location: cur.location, note: cur.note, next: next ? { time: next.time, location: next.location } : undefined };
}

/** Localização efetiva: manual (bloqueada ou até a próxima parada da rotina) ou prevista. */
export function npcLocation(r: NpcRoutine | undefined, time: number, manual?: NpcManual): { location: string | null; source: 'rotina' | 'manual'; lock: NpcLock | null; note?: string } {
  const planned = routineLocation(r, time);
  if (manual?.location) {
    if (manual.lock) return { location: manual.location, source: 'manual', lock: manual.lock };
    const resumed = r?.stops.some((s) => s.time > (manual.at ?? -1) && s.time <= time);
    if (!resumed) return { location: manual.location, source: 'manual', lock: null };
  }
  return { location: planned?.location ?? null, source: 'rotina', lock: manual?.lock ?? null, note: planned?.note };
}

export interface NpcAlert {
  npc: string;
  happening: string;
  text: string;
}

/** Alertas de incompatibilidade: NPC esperado em um acontecimento próximo, mas em outro lugar / impedido. */
export function npcAlerts(
  list: ResolvedHappening[],
  time: number,
  window: number,
  locate: (npc: string) => { location: string | null; lock: NpcLock | null },
  status: (h: ResolvedHappening) => HappeningStatus,
  envName: (id: string) => string,
  npcName: (id: string) => string,
): NpcAlert[] {
  const out: NpcAlert[] = [];
  for (const h of list) {
    if (h.time < time || h.time > time + window || !OPEN_STATUSES.includes(status(h))) continue;
    for (const npc of h.npcs) {
      const l = locate(npc);
      if (l.lock === 'morto') out.push({ npc, happening: h.id, text: `${npcName(npc)} está morto, mas participa de "${h.title}" (${fmt(h.time)}).` });
      else if (l.lock && l.location && l.location !== h.location) out.push({ npc, happening: h.id, text: `${npcName(npc)} (${l.lock}) está em ${envName(l.location)}, mas "${h.title}" (${fmt(h.time)}) acontece em ${envName(h.location)}.` });
    }
  }
  return out;
}

function fmt(m: number) {
  return `${String(Math.floor(m / 60)).padStart(2, '0')}h${String(m % 60).padStart(2, '0')}`;
}

/* ------------------------------------------------------------------ */
/* Ambientes                                                           */
/* ------------------------------------------------------------------ */
export const VARIANT_LABEL: Record<VariantKey, string> = {
  first: 'Primeira visita',
  return: 'Retorno',
  night: 'Após anoitecer',
  blackout: 'Após queda de energia',
  c2: 'Ciclo 02',
  c3: 'Ciclo 03',
  c4: 'Ciclo 04',
  c5: 'Ciclo 05',
  collapse: 'Colapso',
};

export function autoVariant(env: Environment, o: { cycle: number; time: number; blackout: boolean; visitedThisCycle: boolean }): VariantKey {
  const has = (k: VariantKey) => !!env.narration[k];
  if (o.blackout && has('blackout')) return 'blackout';
  if (o.cycle > MAIN_CYCLES && has('collapse')) return 'collapse';
  if (o.cycle >= 2) {
    const k = `c${Math.min(o.cycle, MAIN_CYCLES)}` as VariantKey;
    if (has(k) && !o.visitedThisCycle) return k;
  }
  if (o.visitedThisCycle && has('return')) return 'return';
  if (o.time >= NIGHTFALL && has('night')) return 'night';
  return 'first';
}

/** Objetos visíveis no ciclo, com a nota específica do ciclo. */
export function objectsForCycle(env: Environment, cycle: number): (EnvObject & { cycleNote?: string })[] {
  return env.objects
    .filter((o) => !o.minCycle || cycle >= o.minCycle)
    .map((o) => {
      const keys = Object.keys(o.cycleNotes ?? {}).map(Number).filter((k) => k <= cycle).sort((a, b) => b - a);
      return { ...o, cycleNote: keys.length ? o.cycleNotes![keys[0]] : undefined };
    });
}

export function envHasCycleChanges(env: Environment, cycle: number, list: ResolvedHappening[]): boolean {
  if (cycle >= 2 && env.narration[`c${Math.min(cycle, MAIN_CYCLES)}` as VariantKey]) return true;
  if (env.objects.some((o) => o.minCycle === cycle || o.cycleNotes?.[cycle])) return true;
  return list.some((h) => h.location === env.id && h.changes.length > 0);
}

/* ------------------------------------------------------------------ */
/* Grupos, pistas, procedimento, finais                                */
/* ------------------------------------------------------------------ */
export interface PartyGroup {
  id: string;
  name: string;
  members: PlayerId[];
  npcs: string[];
  location: string;
  startTime: number;
  actionMinutes: number;
  clues: string[];
  notes: string;
}

/** Ações simultâneas: o avanço global sugerido é a maior duração, não a soma. */
export function suggestedAdvance(groups: PartyGroup[]): number {
  return groups.reduce((m, g) => Math.max(m, g.actionMinutes || 0), 0);
}

export type ClueStatus = 'nao' | 'descoberta' | 'interpretada';

export function mysteryProgress(n: NarrativeVault, found: (id: string) => boolean) {
  return n.mysteries.map((m) => {
    const related = n.clues.filter((c) => c.mysteries.includes(m.id));
    const got = related.filter((c) => found(c.id));
    return { ...m, related, got, solved: got.length >= m.needed };
  });
}

export type ObjectiveStatus = 'pendente' | 'andamento' | 'concluido' | 'falha';

export function finalAvailability(n: NarrativeVault, found: (id: string) => boolean, objective: (id: string) => ObjectiveStatus) {
  return n.finals.map((f) => {
    const missingClues = f.clues.filter((c) => !found(c));
    const missingObjectives = f.objectives.filter((o) => objective(o) !== 'concluido');
    return { ...f, missingClues, missingObjectives, ready: missingClues.length === 0 && missingObjectives.length === 0 };
  });
}

/* ------------------------------------------------------------------ */
/* Histórico de ciclos                                                 */
/* ------------------------------------------------------------------ */
export interface CycleSnapshot {
  id: string;
  cycle: number;
  endedAt: number; // horário narrativo
  savedAt: string;
  reason: string;
  visited: string[];
  clues: string[];
  deaths: string;
  npcsAffected: string;
  decisions: string;
  anomalies: string[];
  actions: string;
  notes: string;
  events: string[];
  happenings: { id: string; title: string; status: HappeningStatus }[];
}

export function compareSnapshots(a: CycleSnapshot, b: CycleSnapshot) {
  const diff = (x: string[], y: string[]) => ({ onlyA: x.filter((v) => !y.includes(v)), onlyB: y.filter((v) => !x.includes(v)), both: x.filter((v) => y.includes(v)) });
  return { visited: diff(a.visited, b.visited), clues: diff(a.clues, b.clues), events: diff(a.events, b.events) };
}
