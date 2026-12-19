import type { Evidence, ModuleId, OutcomeId, PlayerId, Scene } from '../../types';
import { PLAYER_IDS } from '../../types';
import { BASE_MODULES } from '../../content/shared/modules';
import { CYCLE_START } from '../../utils/time';
import type { DiceFavorite, DiceRecord } from '../../features/dice/engine';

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
    recovery: 'PV recuperados no reinício. PE recuperados no reinício. Sanidade preservada entre os ciclos, com perdas moderadas (ajuste do mestre).',
  };
}

export function migrateMasterState(raw: unknown): MasterState {
  const base = createMasterState();
  if (!raw || typeof raw !== 'object') return base;
  const r = raw as Partial<MasterState>;
  const players = { ...base.players };
  for (const p of PLAYER_IDS) players[p] = { ...defaultPlayerPlan(), ...(r.players?.[p] ?? {}) };
  return { ...base, ...r, players, sound: { ...base.sound, ...(r.sound ?? {}) }, combat: { ...base.combat, ...(r.combat ?? {}) }, dice: { ...base.dice, ...(r.dice ?? {}) } };
}
