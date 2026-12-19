// Tipos centrais compartilhados entre o portal, o painel do mestre,
// os scripts de build de conteúdo e os testes.

export type PlayerId = 'j1' | 'j2' | 'j3' | 'j4' | 'j5' | 'j6';
export type ProfileId = PlayerId | 'mestre';
export const PLAYER_IDS: PlayerId[] = ['j1', 'j2', 'j3', 'j4', 'j5', 'j6'];

/** Módulos do portal que podem ser liberados/bloqueados individualmente. */
export type ModuleId =
  | 'reserva'
  | 'mapa'
  | 'cardapio'
  | 'programacao'
  | 'clima'
  | 'mensagens'
  | 'servico'
  | 'codigo'
  | 'dados'
  | 'radio'
  | 'gravador'
  | 'cameras'
  | 'arquivos-adm'
  | 'eletrico'
  | 'amigo-secreto'
  | 'arquivos-cientificos'
  | 'subsolo'
  | 'desfecho';

export type OutcomeId = 'A' | 'B' | 'C' | 'D';

export interface ProfileSource {
  id: ProfileId;
  pin: string;
  characterName: string;
  displayName: string;
  chalet: string;
  avatar?: string;
  notes?: string;
}

/** Perfil público (sem PIN) gerado no build. */
export interface PublicProfile {
  id: ProfileId;
  characterName: string;
  displayName: string;
  chalet: string;
  avatar?: string;
  pinHash: string;
}

export interface ProfilesBundle {
  salt: string;
  iterations: number;
  profiles: PublicProfile[];
}

export interface WeatherState {
  temperature: number;
  condition: string;
  detail?: string;
}

export interface Attachment {
  kind: 'imagem' | 'audio' | 'arquivo';
  label: string;
  src?: string;
}

export interface MessageDef {
  id: string;
  from: string;
  subject?: string;
  body: string;
  /** Horário narrativo em minutos desde 00h00. */
  time?: number;
  category?: 'recepcao' | 'aviso' | 'conversa' | 'individual' | 'sistema';
  corrupted?: boolean;
  temporary?: boolean;
  attachments?: Attachment[];
}

export interface DocumentDef {
  id: string;
  category: 'adm' | 'cientifico' | 'evidencia';
  title: string;
  date?: string;
  body: string;
  image?: string;
  temporary?: boolean;
}

export type EventAction =
  | { type: 'unlockModule'; module: ModuleId }
  | { type: 'lockModule'; module: ModuleId }
  | { type: 'setCycle'; cycle: number }
  | { type: 'message'; message: MessageDef }
  | { type: 'setWeather'; weather: WeatherState }
  | { type: 'document'; document: DocumentDef }
  | { type: 'unlockTape'; tapeId: string }
  | { type: 'setTheme'; level: number }
  | { type: 'setTime'; minutes: number }
  | { type: 'setOutcome'; outcome: OutcomeId }
  | { type: 'setFlag'; flag: string }
  | { type: 'npc'; npcId: string; note: string };

export interface EventNotification {
  title: string;
  body: string;
}

export interface EventDef {
  id: string;
  code: string;
  name: string;
  description: string;
  suggestedCycle: string;
  /** 'all' ou lista de perfis que podem aplicar o evento. */
  targets: 'all' | PlayerId[];
  actions: EventAction[];
  perProfile?: Partial<Record<PlayerId, EventAction[]>>;
  notification: EventNotification;
  perProfileNotification?: Partial<Record<PlayerId, EventNotification>>;
  redirect?: string;
  /** Efeito esperado, descrito para o mestre. */
  masterEffect: string;
}

/** Payload descriptografado de um evento (sem o código). */
export type EventPayload = Omit<EventDef, 'code'>;

export interface CycleVisual {
  cycle: number;
  name: string;
  level: number; // 0 a 5 — intensidade da deterioração
  clockOffset: number; // minutos de diferença do relógio da pousada
  clockFrozen?: string; // ex.: "23h59"
  dateText?: string;
  notices: { title: string; body: string; old?: boolean }[];
  duplicateMessages?: boolean;
  duplicateReservation?: boolean;
  futureMessages?: MessageDef[];
  impossibleTemps?: number[];
  mapExtraPaths?: boolean;
  photoAltered?: boolean;
  weather: WeatherState;
  forecast: { label: string; temp: string; condition: string }[];
  greetingOverride?: string;
  santaOverride?: Partial<Record<PlayerId, { gift?: string; target?: string; note?: string }>>;
}

export interface TapeInfo {
  id: string;
  label: string;
  title: string;
  file: string;
  persistent: boolean;
  duration: number; // segundos estimados (placeholder)
  transcript?: string;
}

export interface CameraRecord {
  id: string;
  cam: string;
  label: string;
  date: string;
  duration: string;
  frames: { at: string; caption: string; scene: CameraScene }[];
  important?: boolean;
}

export type CameraScene =
  | 'vazio'
  | 'pessoas'
  | 'grupo-porta'
  | 'silhueta'
  | 'interferencia'
  | 'sem-sinal'
  | 'porta-aberta';

export interface MapLocation {
  id: string;
  number: string;
  name: string;
  x: number;
  y: number;
  w: number;
  h: number;
  shape?: 'rect' | 'circle' | 'lake' | 'path';
  description: string;
  hidden?: boolean;
}

export interface OutcomeText {
  title: string;
  date: string;
  lines: string[];
}

export interface HiddenVault {
  cycles: Record<string, CycleVisual>;
  hiddenLocations: MapLocation[];
  extraPaths: { d: string }[];
  cameraRecords: CameraRecord[];
  cameraFooter: string;
  documents: DocumentDef[];
  tapes: TapeInfo[];
  outcomes: Record<OutcomeId, OutcomeText>;
  electricalSecret: { combo: string[]; message: string; requiresFlag: string };
}

/* ---------- Conteúdo do mestre ---------- */

export interface StorySection {
  id: string;
  title: string;
  body: string;
}

export interface SceneBlock {
  kind: 'narracao' | 'segredo' | 'teste' | 'evento' | 'audio' | 'consequencia' | 'preparacao' | 'instrucao';
  title?: string;
  text: string;
  ref?: string;
}

export interface Scene {
  id: string;
  title: string;
  time: string;
  duration: string;
  cycles: string;
  location: string;
  npcs: string[];
  goal: string;
  blocks: SceneBlock[];
  actions: string[];
  success: string;
  failure: string;
  evidence: string[];
  audio: string[];
  events: string[];
  next: string[];
  notes: string;
}

export interface TimelineEntry {
  id: string;
  time: string;
  minutes: number;
  title: string;
  detail: string;
  location?: string;
  npcs?: string[];
}

export interface Npc {
  id: string;
  name: string;
  age: number;
  occupation: string;
  appearance: string;
  personality: string;
  mannerisms: string[];
  quote: string;
  secrets: string;
  routine: string[];
  knows: string[];
  relations: string[];
  reactions: string;
  role: string;
  cycleChanges: { cycle: string; text: string }[];
}

export interface LocationSecret {
  id: string;
  secret: string;
  objects: string[];
  npcs: string[];
  evidence: string[];
  tests: string[];
  cycleChanges: string[];
}

export interface Evidence {
  id: string;
  title: string;
  description: string;
  questions: string[];
  source: string;
  permanent: boolean;
}

export interface Question {
  id: string;
  title: string;
  clues: string[];
}

export interface SuggestedTest {
  id: string;
  skill: string;
  dt: number;
  purpose: string;
  failure: string;
}

export interface RadioScript {
  freq: string;
  title: string;
  file: string;
  description: string;
  clue: string;
  script: string;
  cycles: string;
}

export interface Outcome {
  id: OutcomeId;
  title: string;
  requirements: string;
  narration: string;
  notes: string;
}

export interface ThreatSheet {
  id: string;
  name: string;
  type: string;
  element: string;
  vd: string;
  pvMax: number | null;
  defense: number | null;
  speed: string;
  resistances: string;
  vulnerabilities: string;
  skills: string;
  attributes: string;
  attacks: { name: string; test: string; damage: string }[];
  abilities: { name: string; text: string }[];
  disturbingPresence: string;
  fearRiddle: string;
  notes: string;
  pending: boolean;
}

export interface SoundDef {
  id: string;
  name: string;
  category: 'ambiente' | 'efeito' | 'gravacao';
  file: string;
  loop: boolean;
  volume: number;
  recipe: string;
}

export interface ChecklistItem {
  id: string;
  group: string;
  text: string;
}

export interface Anomaly {
  n: number;
  text: string;
}

export interface MasterVault {
  story: StorySection[];
  rules: StorySection[];
  guide: StorySection[];
  narrations: StorySection[];
  scenes: Scene[];
  timeline: TimelineEntry[];
  npcs: Npc[];
  locations: LocationSecret[];
  evidence: Evidence[];
  questions: Question[];
  tests: SuggestedTest[];
  anomalies: Anomaly[];
  anomalyIntensity: { cycle: string; text: string }[];
  radio: RadioScript[];
  tapes: TapeInfo[];
  outcomes: Outcome[];
  finalAct: { narration: string; objectives: string[] };
  threats: ThreatSheet[];
  sounds: SoundDef[];
  checklist: ChecklistItem[];
  events: EventDef[];
  hidden: HiddenVault;
  cycles: { cycle: number; name: string; summary: string; code: string; anomalies: number }[];
  electricalCombos: { circuits: string[]; watts: number; result: string }[];
  narrative: import('./narrative').NarrativeVault;
}

export interface VaultFile {
  salt: string;
  iv: string;
  iterations: number;
  data: string;
}

export interface EventsVaultFile {
  salt: string;
  iterations: number;
  entries: Record<string, { iv: string; data: string }>;
}
