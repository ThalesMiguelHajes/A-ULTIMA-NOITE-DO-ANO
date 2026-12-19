import type { Evidence, ModuleId, OutcomeId, PlayerId, Scene } from '../../types';
import { PLAYER_IDS } from '../../types';
import { BASE_MODULES } from '../../content/shared/modules';
import { CYCLE_START } from '../../utils/time';
import type { DiceFavorite, DiceRecord } from '../../features/dice/engine';
import type { CycleNarrative, HappeningStatus, VariantKey } from '../../types/narrative';
import { emptyPatch, migratePatch, type ClueStatus, type CycleSnapshot, type NarrativePatch, type NpcManual, type ObjectiveStatus, type PartyGroup } from '../../features/narrative/engine';

export interface CharacterSheet {
  player: string; character: string; pronoun: string; age: string; klass: string; trail: string; nex: string; patente: string;
  appearance: string; object: string; happyMemory: string; forget: string; couldntLose: string; gift: string;
  pv: string; pvMax: string; pe: string; peMax: string; san: string; sanMax: string; defense: string;
  skills: string; equipment: string; location: string; group: string; clues: string; deaths: number; notes: string;
}

export function emptySheet(): CharacterSheet {
  return { player: '', character: '', pronoun: '', age: '', klass: '', trail: '', nex: '20%', patente: 'Operador', appearance: '', object: '', happyMemory: '', forget: '', couldntLose: '', gift: '', pv: '', pvMax: '', pe: '', peMax: '', san: '', sanMax: '', defense: '', skills: '', equipment: '', location: '', group: '', clues: '', deaths: 0, notes: '' };
}

export interface NarrativeState {
  status: Record<string, HappeningStatus>; // `${ciclo}:${id}`
  hNotes: Record<string, string>;
  visited: Record<number, string[]>;
  everVisited: string[];
  variant: Record<string, VariantKey>;
  envNotes: Record<string, string>;
  currentEnv: string;
  objects: Record<string, { investigated?: boolean; collected?: boolean; by?: string }>; // `${ciclo}:${obj}`
  blackout: 'auto' | 'on' | 'off';
  cycleStartedAt: string;
  npcManual: Record<string, NpcManual>;
  groups: PartyGroup[];
  focusGroup: string | null;
  clues: Record<string, { status: ClueStatus; by?: string; cycle?: number; outOfOrder?: boolean }>;
  procedure: Record<string, { status: ObjectiveStatus; who: string; notes: string }>;
  characters: Record<string, CharacterSheet>;
  snapshots: CycleSnapshot[];
  customCycles: CycleNarrative[];
  patch: NarrativePatch;
  quickNotes: string;
  endModalSeen: Record<number, boolean>;
}

export function createNarrativeState(): NarrativeState {
  return {
    status: {}, hNotes: {}, visited: {}, everVisited: [], variant: {}, envNotes: {}, currentEnv: 'estrada', objects: {}, blackout: 'auto', cycleStartedAt: new Date().toISOString(),
    npcManual: {}, groups: [], focusGroup: null, clues: {}, procedure: {},
    characters: Object.fromEntries(PLAYER_IDS.map((p) => [p, emptySheet()])),
    snapshots: [], customCycles: [], patch: emptyPatch(), quickNotes: '', endModalSeen: {},
  };
}

export type EvidenceStatus = 'nao' | 'disponivel' | 'descoberta' | 'entregue' | 'interpretada';
export type NpcStatus = 'vivo' | 'desaparecido' | 'morto';
export type TimelineStatus = 'previsto' | 'ocorrido' | 'antecipado' | 'atrasado' | 'cancelado';

export interface PlayerPlan {
  modules: ModuleId[];
  seq: number;
  tapes: string[];
  outcome: OutcomeId | null;
  events: string[]; // códigos a incluir no próximo link
  includeCycle: boolean;
  includeTime: boolean;
  mode: 'set' | 'add';
  lastSentAt?: string;
  notes: string;
}

export interface Combatant {
  id: string;
  name: string;
  init: number;
  pv: number;
  pvMax: number;
  defense: string;
  conditions: string[];
  distance: string;
  group: string;
  isEnemy: boolean;
  threatId?: string;
}

export interface MasterState {
  v: 1;
  cycle: number;
  time: number;
  sceneId: string;
  completedScenes: string[];
  evidence: Record<string, EvidenceStatus>;
  npcStatus: Record<string, NpcStatus>;
  npcNotes: Record<string, string>;
  liviaMemory: number;
  timeline: Record<string, { status: TimelineStatus; time?: string }>;
  log: { id: string; at: string; cycle: number; time: number; text: string }[];
  notes: { id: string; title: string; body: string; updatedAt: string }[];
  favorites: string[];
  overrides: Record<string, string>;
  customScenes: Scene[];
  customEvidence: Evidence[];
  sentEvents: Record<string, { at: string; players: PlayerId[] }>;
  players: Record<PlayerId, PlayerPlan>;
  anomalyHistory: { n: number; at: string; cycle: number }[];
  anomalyNoRepeat: boolean;
  combat: { round: number; turn: number; combatants: Combatant[]; log: string[] };
  threatEdits: Record<string, Record<string, string>>;
  objectives: Record<number, boolean>;
  chosenOutcome: OutcomeId | null;
  checklist: string[];
  sound: { favorites: string[]; volumes: Record<string, number>; master: number; shortcuts: Record<string, string>; fade: number };
  importedRolls: DiceRecord[];
  dice: { history: DiceRecord[]; favorites: DiceFavorite[] };
  cycleLog: { cycle: number; at: string; note: string }[];
  fontScale: number;
  recovery: string;
  tapeMarks: Record<string, number[]>;
  chalets: Partial<Record<PlayerId, string>>;
  nar: NarrativeState;
}

export function defaultPlayerPlan(): PlayerPlan {
  return { modules: [...BASE_MODULES], seq: 0, tapes: [], outcome: null, events: [], includeCycle: true, includeTime: true, mode: 'set', notes: '' };
}

export function createMasterState(): MasterState {
  return {
    v: 1,
    cycle: 1,
    time: CYCLE_START,
    sceneId: 'cena-01',
    completedScenes: [],
    evidence: {},
    npcStatus: {},
    npcNotes: {},
    liviaMemory: 0,
    timeline: {},
    log: [],
    notes: [],
    favorites: [],
    overrides: {},
    customScenes: [],
    customEvidence: [],
    sentEvents: {},
    players: Object.fromEntries(PLAYER_IDS.map((p) => [p, defaultPlayerPlan()])) as Record<PlayerId, PlayerPlan>,
    anomalyHistory: [],
    anomalyNoRepeat: true,
    combat: { round: 1, turn: 0, combatants: [], log: [] },
    threatEdits: {},
    objectives: {},
    chosenOutcome: null,
    checklist: [],
    sound: { favorites: [], volumes: {}, master: 0.8, shortcuts: {}, fade: 1.5 },
    importedRolls: [],
    dice: { history: [], favorites: [] },
    cycleLog: [],
    fontScale: 1,
    tapeMarks: {},
    chalets: {},
    nar: createNarrativeState(),
    recovery: 'PV recuperados no reinício. PE recuperados no reinício. Sanidade preservada entre os ciclos, com perdas moderadas (ajuste do mestre).',
  };
}

export function migrateMasterState(raw: unknown): MasterState {
  const base = createMasterState();
  if (!raw || typeof raw !== 'object') return base;
  const r = raw as Partial<MasterState>;
  const players = { ...base.players };
  for (const p of PLAYER_IDS) players[p] = { ...defaultPlayerPlan(), ...(r.players?.[p] ?? {}) };
  const nb = base.nar;
  const rn = (r.nar ?? {}) as Partial<NarrativeState>;
  const characters = { ...nb.characters };
  for (const p of PLAYER_IDS) characters[p] = { ...emptySheet(), ...(rn.characters?.[p] ?? {}) };
  const nar: NarrativeState = { ...nb, ...rn, characters, patch: migratePatch(rn.patch) };
  return { ...base, ...r, players, nar, chalets: r.chalets ?? {}, sound: { ...base.sound, ...(r.sound ?? {}) }, combat: { ...base.combat, ...(r.combat ?? {}) }, dice: { ...base.dice, ...(r.dice ?? {}) } };
}
