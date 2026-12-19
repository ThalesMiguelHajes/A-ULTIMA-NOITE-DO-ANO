// Deterioração tipográfica determinística (legível, sem flashes).
const MARKS = ['̵', '̶', '̷', '̸', '̴', '̡', '̢'];

function seeded(text: string) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619);
  return () => {
    h ^= h << 13;
    h ^= h >>> 17;
    h ^= h << 5;
    return ((h >>> 0) % 1000) / 1000;
  };
}

/** level 0–5. Até o nível 3 apenas marcas raras; depois, repetições de palavras. */
export function corrupt(text: string, level: number): string {
  if (level <= 1) return text;
  const r = seeded(text);
  const p = [0, 0, 0.015, 0.03, 0.05, 0.07][Math.min(5, level)];
  let out = '';
  for (const ch of text) {
    out += ch;
    if (ch !== ' ' && r() < p) out += MARKS[Math.floor(r() * MARKS.length)];
  }
  if (level >= 4) {
    const words = out.split(' ');
    const i = Math.floor(r() * words.length);
    if (words[i] && words.length > 3) words.splice(i, 0, words[i]);
    out = words.join(' ');
  }
  return out;
}
