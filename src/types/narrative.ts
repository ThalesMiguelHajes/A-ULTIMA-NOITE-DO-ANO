// Modelo narrativo do painel do mestre (Conduzir sessão).
// Horários em minutos desde 00h00 (17h40 = 1060, 23h59 = 1439).

export type HappeningStatus = 'pendente' | 'acontecendo' | 'concluido' | 'impedido' | 'alterado' | 'ignorado' | 'adiado';

export interface NpcLine {
  npc: string; // id do NPC
  text: string;
}

/** Acontecimento da linha do tempo base (ciclo 01). */
export interface Happening {
  id: string;
  time: number;
  title: string;
  location: string; // id do ambiente
  npcs: string[];
  narration: string;
  lines?: NpcLine[];
  details?: string[]; // acontecimentos menores / descrição do que ocorre
  questions?: string[]; // perguntas para os jogadores
  objects?: string[];
  tests?: string[];
  secret?: string;
  consequences?: string;
  events?: string[]; // códigos de evento
  audio?: string[]; // ids do soundboard
  narrationRef?: string; // id de StorySection a ler (ex.: morte-1)
  irreversible?: boolean;
  /** horário em que o acontecimento termina (padrão: time) */
  until?: number;
}

/** Substituição de um acontecimento em um ciclo específico. */
export interface HappeningOverride {
  change: string; // o que muda neste ciclo (sempre exibido em destaque)
  title?: string;
  time?: number;
  location?: string;
  npcs?: string[];
  narration?: string;
  lines?: NpcLine[];
  tests?: string[];
  secret?: string;
  consequences?: string;
  events?: string[];
  audio?: string[];
  removed?: boolean;
}

export interface CycleNarrative {
  cycle: number;
  name: string;
  objective: string;
  summary: string;
  deterioration: number; // 0–5
  npcMemory: string;
  environment: string;
  duration: string;
  openingNarration: string;
  closingNarration: string;
  codes: { code: string; when: string }[];
  clues: string[]; // ids de pistas (E01…)
  guidance?: string[];
  overrides: Record<string, HappeningOverride>;
  extra: Happening[];
  /** ciclos extras (06+) herdam de baseCycle */
  baseCycle?: number;
  anomalies?: string[];
}

/** Acontecimento resolvido para um ciclo (base + substituição). */
export interface ResolvedHappening extends Happening {
  cycle: number;
  changes: string[];
  isExtra: boolean;
  edited: boolean;
}

export type VariantKey = 'first' | 'return' | 'night' | 'blackout' | 'c2' | 'c3' | 'c4' | 'c5' | 'collapse';

export interface EnvObject {
  id: string;
  name: string;
  description: string;
  actions?: string[];
  tests?: string[];
  found?: string;
  failure?: string;
  secret?: string;
  evidence?: string[]; // ids de pistas
  collectable?: boolean;
  cycleNotes?: Partial<Record<number, string>>;
  minCycle?: number;
  time?: number; // minutos sugeridos
  events?: string[];
}

export interface Environment {
  id: string;
  number: number;
  name: string;
  category: 'exterior' | 'pousada' | 'chale' | 'servico' | 'subterraneo';
  mapId?: string; // id no mapa público (L01…)
  image?: string;
  short: string;
  narration: Partial<Record<VariantKey, string>>;
  sounds: string[];
  smell: string;
  temperature: string;
  lighting: string;
  occupants?: string;
  objects: EnvObject[];
  items?: string[]; // itens coletáveis simples
  tests: string[];
  secrets: string[];
  connections: string[]; // ids de ambientes
  investigationTime: string;
  events: string[];
  specialScene?: string;
  hiddenUntil?: string; // descrição de quando fica acessível
}

export interface NpcRoutine {
  npc: string;
  stops: { time: number; location: string; note?: string }[];
}

export interface ClueDef {
  id: string; // E01…
  name: string;
  description: string;
  location: string; // id do ambiente
  cycle: string;
  alternatives: string[];
  reveals: string;
  related: string[];
  masterOnly: string;
  finals: string;
  mysteries: string[]; // ids de mistério
}

export interface Mystery {
  id: string;
  title: string;
  needed: number; // pistas mínimas para considerar respondido
}

export interface ProcedureObjective {
  id: string;
  title: string;
  description: string;
  test: string;
  consequence: string;
  location: string;
}

export interface FinalCondition {
  id: 'A' | 'B' | 'C' | 'D';
  title: string;
  conditions: string[];
  clues: string[];
  objectives: string[];
}

export interface NarrativeVault {
  baseTimeline: Happening[];
  cycles: CycleNarrative[];
  environments: Environment[];
  routines: NpcRoutine[];
  clues: ClueDef[];
  mysteries: Mystery[];
  procedure: ProcedureObjective[];
  finals: FinalCondition[];
  collapseIdeas: string[];
  timeCosts: { label: string; minutes: number }[];
  /** Valores iniciais das fichas (privados, só no cofre do mestre). */
  characters?: Record<string, Record<string, string>>;
  /** Retomada do ciclo 02 (sessão real), loop de Mauro e ramificações. */
  retomada?: Retomada;
  /** Continuidade oficial (histórico narrado, ciclo 03, NPCs, objetos). */
  campaign?: Campaign;
}

export interface CampaignNpc { id: string; name: string; level: number; knows: string; remembers: string; hides: string; wants: string; fears: string; bonds: string; last: string; lines: string[]; onPast: string; onAnticipation: string }
export interface Campaign {
  history: { cycle: number; name: string; sections: { title: string; items: string[] }[] }[];
  agents: { id: string; name: string; memory: string[] }[];
  npcs: CampaignNpc[];
  bonds: { title: string; text: string }[];
  objects: { id: string; name: string; history: string[]; c3: string; initial: string; audio?: string }[];
  chrono3: { time: string; text: string }[];
  suggestions: string[];
}

export interface RetomadaScene {
  id: string;
  title: string;
  who: string;
  place: string;
  narration?: string;
  dialogues?: { who: string; line: string }[];
  actions?: string[];
  tests?: string[];
  secrets?: string[];
  previous?: string[];
  now?: string[];
  options?: string[];
  optional?: string[];
}
export interface Retomada {
  positions: { who: string; where: string; doing: string }[];
  scenes: RetomadaScene[];
  mauroRoutine: { time: string; place: string; note?: string }[];
  branches: { id: string; title: string; text: string }[];
  loop: { s: number; text: string }[];
  loopActions: string[];
  possession: { who: string; item: string; knowledge: string; possession: string; status: string }[];
  phoneLog: string[];
}
