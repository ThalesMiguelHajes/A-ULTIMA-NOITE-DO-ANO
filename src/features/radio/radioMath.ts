import { RADIO_MAX, RADIO_MIN, stations, type RadioStation } from '../../content/shared/radio';

export function clampFreq(f: number): number {
  const c = Math.min(RADIO_MAX, Math.max(RADIO_MIN, f));
  return Math.round(c * 100) / 100;
}

export function stationPower(s: RadioStation, cycle: number): number {
  if (s.minCycle && cycle < s.minCycle) return 0;
  return s.cyclePower?.[cycle] ?? s.power;
}

/** Intensidade (0–1) de uma estação na frequência sintonizada. */
export function signalFor(s: RadioStation, freq: number, cycle: number): number {
  const d = Math.abs(freq - s.freq);
  if (d >= s.width) return 0;
  const shape = 1 - d / s.width;
  return stationPower(s, cycle) * shape * shape;
}

export interface TuneInfo {
  levels: { station: RadioStation; level: number }[];
  strongest: number;
  noise: number;
}

/** Calcula níveis de cada estação próxima e do ruído de estática. */
export function tune(freq: number, cycle: number): TuneInfo {
  const levels = stations.map((station) => ({ station, level: signalFor(station, freq, cycle) })).filter((l) => l.level > 0);
  const strongest = levels.reduce((a, l) => Math.max(a, l.level), 0);
  const top = levels.find((l) => l.level === strongest);
  const residual = top ? top.station.interference : 1;
  const noise = Math.min(1, Math.max(0.04, 1 - strongest * (1 - residual * 0.6)));
  return { levels, strongest, noise };
}

/** 0–5 barras de sinal. */
export function signalBars(strength: number): number {
  return Math.round(Math.min(1, strength) * 5);
}
