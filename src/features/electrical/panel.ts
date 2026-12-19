import { circuits, PANEL_CAPACITY } from '../../content/shared/map';

export interface PanelState {
  on: string[];
  tripped: boolean;
  secretSeen: boolean;
}

export function load(on: string[]): number {
  return circuits.filter((c) => on.includes(c.id)).reduce((a, c) => a + c.watts, 0);
}

export type ToggleResult = { state: PanelState; overload: boolean };

/** Liga/desliga um disjuntor. Acima da capacidade, desarma o geral. */
export function toggleCircuit(s: PanelState, id: string): ToggleResult {
  const on = s.on.includes(id) ? s.on.filter((x) => x !== id) : [...s.on, id];
  if (s.tripped) return { state: { ...s, on }, overload: false };
  const overload = load(on) > PANEL_CAPACITY;
  return { state: { ...s, on, tripped: overload }, overload };
}

/** Religa o disjuntor geral (somente se a carga estiver dentro da capacidade). */
export function resetMain(s: PanelState): { state: PanelState; ok: boolean } {
  if (load(s.on) > PANEL_CAPACITY) return { state: s, ok: false };
  return { state: { ...s, tripped: false }, ok: true };
}

export function effectiveLoad(s: PanelState): number {
  return s.tripped ? 0 : load(s.on);
}

export function comboActive(s: PanelState, combo: string[]): boolean {
  return !s.tripped && combo.every((c) => s.on.includes(c)) && load(s.on) <= PANEL_CAPACITY;
}

export function panelSummary(s: PanelState, name: string, time: string): string {
  const list = circuits.map((c) => `${s.on.includes(c.id) ? '■' : '□'} ${c.name} (${c.watts} W)`).join('\n');
  return `Painel elétrico — ${name} (${time})\nGeral: ${s.tripped ? 'DESARMADO' : 'LIGADO'}\nConsumo: ${effectiveLoad(s)} / ${PANEL_CAPACITY} W\n${list}`;
}
