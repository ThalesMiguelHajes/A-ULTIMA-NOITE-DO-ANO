// Estações do rádio. Todas existem simultaneamente desde o desbloqueio.
// Arquivos em public/assets/audio/radio/. Sem arquivo → placeholder procedural.
export interface RadioStation {
  freq: number; // centro em MHz
  width: number; // meia-largura da faixa audível (MHz)
  power: number; // 0–1 intensidade máxima do sinal
  volume: number; // 0–1 volume da gravação
  file: string;
  loop: boolean;
  interference: number; // 0–1 ruído residual mesmo sintonizado
  minCycle?: number; // só transmite a partir deste ciclo
  cyclePower?: Record<number, number>; // variação de potência por ciclo
  recipe: string; // placeholder sonoro
}

export const RADIO_MIN = 87.5;
export const RADIO_MAX = 108.0;

export const stations: RadioStation[] = [
  { freq: 87.9, width: 0.18, power: 0.9, volume: 0.8, file: 'radio-8790.mp3', loop: true, interference: 0.05, recipe: 'melody-folk' },
  { freq: 89.3, width: 0.16, power: 0.8, volume: 0.8, file: 'radio-8930.mp3', loop: true, interference: 0.08, recipe: 'talk-1' },
  { freq: 91.7, width: 0.15, power: 0.85, volume: 0.8, file: 'radio-9170.mp3', loop: true, interference: 0.1, recipe: 'talk-weather' },
  { freq: 93.5, width: 0.15, power: 0.7, volume: 0.7, file: 'radio-9350.mp3', loop: true, interference: 0.15, recipe: 'melody-waltz' },
  { freq: 95.2, width: 0.15, power: 0.8, volume: 0.8, file: 'radio-9520.mp3', loop: true, interference: 0.08, recipe: 'talk-sport' },
  { freq: 96.45, width: 0.08, power: 0.55, volume: 0.9, file: 'radio-9645.mp3', loop: true, interference: 0.3, recipe: 'talk-walkie' },
  { freq: 98.1, width: 0.15, power: 0.9, volume: 0.8, file: 'radio-9810.mp3', loop: true, interference: 0.05, recipe: 'jingle' },
  { freq: 99.9, width: 0.15, power: 0.75, volume: 0.75, file: 'radio-9990.mp3', loop: true, interference: 0.2, recipe: 'melody-skip' },
  { freq: 101.37, width: 0.05, power: 0.5, volume: 0.9, file: 'radio-10137.mp3', loop: true, interference: 0.35, recipe: 'beacon-science' },
  { freq: 102.6, width: 0.12, power: 0.6, volume: 0.8, file: 'radio-10260.mp3', loop: true, interference: 0.2, recipe: 'room' },
  { freq: 104.73, width: 0.05, power: 0.45, volume: 0.9, file: 'radio-10473.mp3', loop: true, interference: 0.4, minCycle: 3, recipe: 'talk-echo' },
  { freq: 105.5, width: 0.15, power: 0.8, volume: 0.7, file: 'radio-10550.mp3', loop: true, interference: 0.05, recipe: 'melody-lounge' },
  { freq: 106.66, width: 0.05, power: 0.5, volume: 0.9, file: 'radio-10666.mp3', loop: true, interference: 0.3, recipe: 'countdown' },
  { freq: 107.93, width: 0.05, power: 0.35, volume: 1, file: 'radio-10793.mp3', loop: true, interference: 0.45, cyclePower: { 1: 0.3, 2: 0.5, 3: 0.65, 4: 0.8, 5: 0.95, 6: 1 }, recipe: 'sos' },
];
