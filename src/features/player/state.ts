// Estado local do jogador e motor de eventos (funções puras e testáveis).
import type { DocumentDef, EventAction, EventNotification, EventPayload, MessageDef, ModuleId, OutcomeId, PlayerId, WeatherState } from '../../types';
import { BASE_MODULES } from '../../content/shared/modules';
import { circuits } from '../../content/shared/map';
import { CYCLE_START } from '../../utils/time';
import type { DiceFavorite, DiceRecord } from '../dice/engine';
import type { SyncPayload, ShortSync } from '../../services/sync';

export interface ReceivedMessage extends MessageDef {
  receivedAt: string;
  eventId?: string;
}

export interface RoomOrder {
  id: string;
  items: { id: string; name: string; qty: number; price: number }[];
  note: string;
  at: string;
  narrativeTime: number;
}

export interface Notice {
  id: string;
  title: string;
  body: string;
  route?: string;
}

export interface PlayerSettings {
  reduceEffects: boolean;
  sound: boolean;
  vibration: boolean;
  textScale: number;
}

export interface PlayerState {
  v: 1;
  profileId: PlayerId;
  /* Progresso permanente */
  modules: ModuleId[];
  appliedEvents: string[];
  messages: ReceivedMessage[];
  readMessages: string[];
  documents: DocumentDef[];
  tapes: string[];
  flags: string[];
  outcome: OutcomeId | null;
  lastSyncSeq: number;
  radio: { freq: number; volume: number; favorites: { freq: number; name: string }[] };
  recorderMarks: Record<string, number[]>;
  santaOpened: boolean;
  chaletOverride?: string;
  settings: PlayerSettings;
  dice: { history: DiceRecord[]; favorites: DiceFavorite[] };
  /* Estado do ciclo atual */
  cycle: number;
  time: number;
  weather: WeatherState | null;
  theme: number | null;
  cycleState: {
    electrical: { on: string[]; tripped: boolean; secretSeen: boolean };
    orders: RoomOrder[];
  };
  /* Notificações pendentes (exibidas como avisos) */
  notices: Notice[];
}

export function initialCycleState(): PlayerState['cycleState'] {
  return {
    electrical: { on: circuits.filter((c) => c.initial).map((c) => c.id), tripped: false, secretSeen: false },
    orders: [],
  };
}

export function createPlayerState(profileId: PlayerId): PlayerState {
  return {
    v: 1,
    profileId,
    modules: [...BASE_MODULES],
    appliedEvents: [],
    messages: [],
    readMessages: [],
    documents: [],
    tapes: [],
    flags: [],
    outcome: null,
    lastSyncSeq: 0,
    radio: { freq: 98.1, volume: 0.7, favorites: [] },
    recorderMarks: {},
    santaOpened: false,
    settings: { reduceEffects: false, sound: true, vibration: true, textScale: 1 },
    dice: { history: [], favorites: [] },
    cycle: 1,
    time: CYCLE_START,
    weather: null,
    theme: null,
    cycleState: initialCycleState(),
    notices: [],
  };
}

/** Garante campos novos em estados salvos por versões anteriores. */
export function migratePlayerState(raw: unknown, profileId: PlayerId): PlayerState {
  const base = createPlayerState(profileId);
  if (!raw || typeof raw !== 'object') return base;
  const r = raw as Partial<PlayerState>;
  return {
    ...base,
    ...r,
    profileId,
    settings: { ...base.settings, ...(r.settings ?? {}) },
    radio: { ...base.radio, ...(r.radio ?? {}) },
    dice: { ...base.dice, ...(r.dice ?? {}) },
    cycleState: { ...base.cycleState, ...(r.cycleState ?? {}), electrical: { ...base.cycleState.electrical, ...(r.cycleState?.electrical ?? {}) } },
  };
}

/**
 * Muda de ciclo. Preserva: identidade, ferramentas, favoritos, evidências
 * permanentes, gravações, histórico de dados e configurações. Reinicia apenas
 * o que é temporário.
 */
export function changeCycle(s: PlayerState, cycle: number): PlayerState {
  if (cycle === s.cycle) return s;
  return {
    ...s,
    cycle,
    time: CYCLE_START,
    weather: null,
    theme: null,
    messages: s.messages.filter((m) => !m.temporary),
    documents: s.documents.filter((d) => !d.temporary),
    cycleState: initialCycleState(),
  };
}

function addUnique<T>(arr: T[], v: T): T[] {
  return arr.includes(v) ? arr : [...arr, v];
}

function applyAction(s: PlayerState, a: EventAction, eventId: string, nowIso: string): PlayerState {
  switch (a.type) {
    case 'unlockModule':
      return { ...s, modules: addUnique(s.modules, a.module) };
    case 'lockModule':
      return { ...s, modules: s.modules.filter((m) => m !== a.module) };
    case 'setCycle':
      return changeCycle(s, a.cycle);
    case 'message':
      if (s.messages.some((m) => m.id === a.message.id)) return s;
      return { ...s, messages: [...s.messages, { ...a.message, time: a.message.time ?? s.time, receivedAt: nowIso, eventId }] };
    case 'setWeather':
      return { ...s, weather: a.weather };
    case 'document':
      if (s.documents.some((d) => d.id === a.document.id)) return s;
      return { ...s, documents: [...s.documents, a.document] };
    case 'unlockTape':
      return { ...s, tapes: addUnique(s.tapes, a.tapeId) };
    case 'setTheme':
      return { ...s, theme: a.level };
    case 'setTime':
      return { ...s, time: a.minutes };
    case 'setOutcome':
      return { ...s, outcome: a.outcome };
    case 'setFlag':
      return { ...s, flags: addUnique(s.flags, a.flag) };
    case 'npc':
      return s; // alterações de NPC são registradas pelo mestre
  }
}

export type ApplyResult =
  | { status: 'applied'; state: PlayerState; notification: EventNotification; redirect?: string }
  | { status: 'duplicate'; state: PlayerState; notification: EventNotification; redirect?: string }
  | { status: 'not-target'; state: PlayerState };

/**
 * Aplica um evento de forma idempotente. Abrir o mesmo código várias vezes
 * não duplica mensagens nem reinicia o progresso.
 */
export function applyEvent(s: PlayerState, ev: EventPayload, nowIso = new Date().toISOString()): ApplyResult {
  const pid = s.profileId;
  if (ev.targets !== 'all' && !ev.targets.includes(pid)) return { status: 'not-target', state: s };
  const notification = ev.perProfileNotification?.[pid] ?? ev.notification;
  if (s.appliedEvents.includes(ev.id)) return { status: 'duplicate', state: s, notification, redirect: ev.redirect };
  let next = s;
  for (const a of [...ev.actions, ...(ev.perProfile?.[pid] ?? [])]) next = applyAction(next, a, ev.id, nowIso);
  next = { ...next, appliedEvents: [...next.appliedEvents, ev.id] };
  return { status: 'applied', state: next, notification, redirect: ev.redirect };
}

export type SyncResult =
  | { status: 'applied'; state: PlayerState; added: ModuleId[]; removed: ModuleId[] }
  | { status: 'old'; state: PlayerState }
  | { status: 'wrong-profile'; state: PlayerState };

function setModules(s: PlayerState, modules: ModuleId[], mode: 'set' | 'add') {
  const target = mode === 'set' ? [...new Set(modules)] : [...new Set([...s.modules, ...modules])];
  const added = target.filter((m) => !s.modules.includes(m));
  const removed = s.modules.filter((m) => !target.includes(m));
  return { modules: target, added, removed };
}

/** Aplica um link de sincronização (eventos devem ser resolvidos antes). */
export function applySync(s: PlayerState, p: SyncPayload, resolvedEvents: EventPayload[], nowIso = new Date().toISOString()): SyncResult {
  if (p.p !== s.profileId) return { status: 'wrong-profile', state: s };
  if (p.s <= s.lastSyncSeq) return { status: 'old', state: s };
  let next = s;
  if (p.c && p.c !== next.cycle) next = changeCycle(next, p.c);
  for (const ev of resolvedEvents) {
    const r = applyEvent(next, ev, nowIso);
    next = r.state;
  }
  const { modules, added, removed } = setModules(next, p.m, p.mode);
  next = { ...next, modules, lastSyncSeq: p.s };
  if (p.t != null) next = { ...next, time: p.t };
  if (p.g) next = { ...next, tapes: [...new Set([...next.tapes, ...p.g])] };
  if (p.o !== undefined) next = { ...next, outcome: p.o };
  if (p.ch) next = { ...next, chaletOverride: p.ch };
  return { status: 'applied', state: next, added, removed };
}

/** Aplica um código curto (sequência de 8 bits com comparação circular). */
export function applyShortSync(s: PlayerState, c: ShortSync): SyncResult {
  if (c.p !== s.profileId) return { status: 'wrong-profile', state: s };
  const diff = (c.seq8 - (s.lastSyncSeq & 0xff) + 256) % 256;
  if (diff === 0 || diff >= 128) return { status: 'old', state: s };
  let next = s;
  if (c.cycle && c.cycle !== next.cycle) next = changeCycle(next, c.cycle);
  const { modules, added, removed } = setModules(next, c.modules, c.mode);
  next = { ...next, modules, lastSyncSeq: s.lastSyncSeq + diff };
  return { status: 'applied', state: next, added, removed };
}
