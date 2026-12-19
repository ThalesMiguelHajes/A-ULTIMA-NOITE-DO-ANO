// Camada de assombração do portal: anotações à mão, manchas e sigilos que
// aparecem conforme o ciclo avança. Puramente decorativa (aria-hidden).
import { Sigil } from './Sigils';

const NOTES: { lvl: number; text: string; cls: string }[] = [
  { lvl: 2, text: 'de novo?', cls: 'sc-a' },
  { lvl: 2, text: '17h40', cls: 'sc-b' },
  { lvl: 3, text: 'você já leu isso', cls: 'sc-c' },
  { lvl: 3, text: 'NÃO durma', cls: 'sc-d' },
  { lvl: 4, text: 'conte as portas', cls: 'sc-e' },
  { lvl: 4, text: 'quantas vezes?', cls: 'sc-f' },
  { lvl: 5, text: 'ainda aqui', cls: 'sc-g' },
];

export function Haunting({ level }: { level: number }) {
  if (level < 1) return null;
  return (
    <div className="fx-layer" aria-hidden="true">
      {level >= 1 && <i className="stain stain-ring" />}
      {level >= 3 && <i className="stain stain-blood" />}
      {level >= 4 && <i className="stain stain-hand" />}
      {level >= 4 && <i className="burn-edge" />}
      {level >= 3 && <Sigil element={level >= 5 ? 'morte' : 'sangue'} className="fx-sigil fx-sigil-a" size={level >= 5 ? 380 : 260} strokeWidth={1.6} />}
      {level >= 4 && <Sigil element={level >= 5 ? 'energia' : 'conhecimento'} className="fx-sigil fx-sigil-b" size={level >= 5 ? 300 : 180} strokeWidth={1.6} />}
      {NOTES.filter((n) => n.lvl <= level).map((n) => (
        <span key={n.cls} className={`scrawl ${n.cls}`}>
          {n.text}
        </span>
      ))}
    </div>
  );
}
