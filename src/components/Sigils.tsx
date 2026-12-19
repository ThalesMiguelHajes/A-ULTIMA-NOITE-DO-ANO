// Sigilos originais dos cinco elementos do Outro Lado (Sangue, Morte,
// Conhecimento, Energia, Medo). Desenhados à mão para este projeto: não são
// os símbolos oficiais do sistema. Traços levemente irregulares de propósito.
import type { CSSProperties } from 'react';

export type Element = 'sangue' | 'morte' | 'conhecimento' | 'energia' | 'medo';

export const ELEMENT_COLOR: Record<Element, string> = {
  sangue: '#8f1d1d',
  morte: '#3a3631',
  conhecimento: '#b8902f',
  energia: '#6c3fb5',
  medo: '#d8d2c4',
};

export const ELEMENT_NAME: Record<Element, string> = {
  sangue: 'Sangue',
  morte: 'Morte',
  conhecimento: 'Conhecimento',
  energia: 'Energia',
  medo: 'Medo',
};

const paths: Record<Element, string[]> = {
  // anel com triângulo invertido que escorre
  sangue: [
    'M50 6.5c24.6.4 43.2 19.8 43.4 43.6.3 24.4-19.6 43.9-43.7 43.5C26 93.2 6.8 74.1 6.6 50.3 6.4 26 25.7 6.1 50 6.5z',
    'M24.5 30.5 L75.8 29.8 L50.4 74.6 Z',
    'M50.4 74.6 L50.6 92',
    'M37.2 52.8 C36.4 60 35.6 64 36.8 70.5',
    'M63.4 52.2 C64.6 57 64.3 61 63.5 64',
    'M22 22 L30 29 M78 22 L70.6 29',
  ],
  // espiral que não fecha
  morte: [
    'M50 6.5c24.6.4 43.2 19.8 43.4 43.6.3 24.4-19.6 43.9-43.7 43.5C26 93.2 6.8 74.1 6.6 50.3',
    'M50.5 50.2c2.6-.8 4.4 2.4 2.6 4.4-2.8 3.1-8.3 1.2-8.8-3-.6-5.6 5.3-9.8 10.4-8.2 7.2 2.2 9.4 11.1 5.4 16.9-5 7.4-15.8 8.2-22.1 2.4C30.6 55.8 31.4 43 39.3 36.3c9.4-8 24.6-6.6 32 3.3',
    'M71.3 39.6 L82 33',
    'M6.6 50.3 L18 50.6',
  ],
  // olho vertical atravessado
  conhecimento: [
    'M50 6.5c24.6.4 43.2 19.8 43.4 43.6.3 24.4-19.6 43.9-43.7 43.5C26 93.2 6.8 74.1 6.6 50.3 6.4 26 25.7 6.1 50 6.5z',
    'M50 17.5 C66.4 30 66.8 70 50.2 82.6 C33.8 70.2 33.4 30.3 50 17.5 Z',
    'M50.3 41.5c4.6.1 8.2 3.9 8.1 8.6 0 4.7-3.8 8.4-8.4 8.3-4.7-.1-8.3-3.9-8.2-8.6.1-4.6 3.9-8.4 8.5-8.3z',
    'M50 4 L50.2 96',
    'M28 50 L18.5 50.4 M72 49.8 L81.5 50',
  ],
  // raio partido em ziguezague, anel rompido
  energia: [
    'M45 6.8C22.4 9.4 6.2 28.4 6.6 50.6 7 73.8 25.6 92.8 48.6 93.6',
    'M56.4 6.9c21.4 3.3 37.4 21.8 37 43.8-.4 21.6-16.2 39.6-37 42.8',
    'M56 12 L38.6 47.2 L60.8 46.4 L41.2 88.4',
    'M30.5 26 L24 20.6 M70 74 L77 80.5',
    'M68.5 28 L75.8 33',
  ],
  // círculo rachado e vazio
  medo: [
    'M50 6.5c24.6.4 43.2 19.8 43.4 43.6.3 24.4-19.6 43.9-43.7 43.5C26 93.2 6.8 74.1 6.6 50.3 6.4 26 25.7 6.1 50 6.5z',
    'M50 6.5 L47.4 22 L53.6 30.2 L46.8 41 L51.5 50',
    'M50.3 93.6 L52.4 80 L47.2 71.4',
    'M38 50a12 12 0 1 0 24 0a12 12 0 1 0 -24 0',
  ],
};

export function Sigil({
  element,
  size = 40,
  color,
  strokeWidth = 2.6,
  className = '',
  style,
  title,
}: {
  element: Element;
  size?: number | string;
  color?: string;
  strokeWidth?: number;
  className?: string;
  style?: CSSProperties;
  title?: string;
}) {
  return (
    <svg
      className={`sigil sigil-${element} ${className}`}
      width={size}
      height={size}
      viewBox="0 0 100 100"
      style={style}
      role={title ? 'img' : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
    >
      <g fill="none" stroke={color ?? 'currentColor'} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round">
        {paths[element].map((d, i) => (
          <path key={i} d={d} />
        ))}
      </g>
    </svg>
  );
}

/** Filtros SVG globais (bordas de tinta irregulares). Renderize uma vez. */
export function InkFilters() {
  return (
    <svg width="0" height="0" style={{ position: 'absolute' }} aria-hidden="true" focusable="false">
      <defs>
        <filter id="ink-rough">
          <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="3" seed="7" />
          <feDisplacementMap in="SourceGraphic" scale="3" />
        </filter>
        <filter id="ink-bleed">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" />
        </filter>
        <filter id="paper-burn">
          <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="4" seed="11" />
          <feDisplacementMap in="SourceGraphic" scale="14" />
        </filter>
      </defs>
    </svg>
  );
}
