import { useEffect, useRef, useState } from 'react';
import { Copy, Download, History, ImageDown, RotateCcw, Share2, Star, Trash2 } from 'lucide-react';
import {
  ATTRIBUTES, TRAINING, DiceError, multiplyDice, opTestExpression, parseExpression, recordToText, resultToRecord, rollTerms,
  type DiceFavorite, type DiceRecord, type RollResult,
} from './engine';
import { Confirm, toast } from '../../components/ui';
import { copyText, downloadBlob, downloadText, shareText } from '../../utils/download';
import { diceSound } from '../audio/engine';
import { uid } from '../../utils/random';
import { fmtRealTime } from '../../utils/time';

export interface DiceHost {
  profileId: string;
  name: string;
  cycle: number;
  time: string;
  history: DiceRecord[];
  favorites: DiceFavorite[];
  setDice: (fn: (d: { history: DiceRecord[]; favorites: DiceFavorite[] }) => { history: DiceRecord[]; favorites: DiceFavorite[] }) => void;
  sound: boolean;
  vibration: boolean;
  reduceFx: boolean;
}

type Mode = 'teste' | 'ataque' | 'dano' | 'sanidade' | 'iniciativa' | 'personalizado';
const MODES: { id: Mode; label: string }[] = [
  { id: 'teste', label: 'Teste' },
  { id: 'ataque', label: 'Ataque' },
  { id: 'dano', label: 'Dano' },
  { id: 'sanidade', label: 'Sanidade' },
  { id: 'iniciativa', label: 'Iniciativa' },
  { id: 'personalizado', label: 'Personalizado' },
];
const DICE = [4, 6, 8, 10, 12, 20, 100];

export function DiceTool({ host, compact }: { host: DiceHost; compact?: boolean }) {
  const [mode, setMode] = useState<Mode>('teste');
  const [label, setLabel] = useState('');
  const [dt, setDt] = useState('');
  // OP
  const [attr, setAttr] = useState<string>(ATTRIBUTES[2]);
  const [attrVal, setAttrVal] = useState(2);
  const [skill, setSkill] = useState('Investigação');
  const [training, setTraining] = useState(0);
  const [bonus, setBonus] = useState(0);
  const [penalty, setPenalty] = useState(0);
  const [extraDice, setExtraDice] = useState(0);
  const [removedDice, setRemovedDice] = useState(0);
  const [threat, setThreat] = useState(20);
  // Personalizado / dano
  const [count, setCount] = useState(1);
  const [sides, setSides] = useState(20);
  const [mod, setMod] = useState(0);
  const [keep, setKeep] = useState<'soma' | 'kh1' | 'kl1' | 'khN' | 'klN'>('soma');
  const [keepN, setKeepN] = useState(2);
  const [expr, setExpr] = useState('');
  const [crit, setCrit] = useState(false);
  const [mult, setMult] = useState(2);
  // Resultado
  const [result, setResult] = useState<{ r: RollResult; rec: DiceRecord; threatHit: boolean } | null>(null);
  const [rolling, setRolling] = useState(false);
  const [error, setError] = useState('');
  const [showHist, setShowHist] = useState(false);
  const [confirmClear, setConfirmClear] = useState(false);
  const timer = useRef<number | undefined>(undefined);
  useEffect(() => () => window.clearTimeout(timer.current), []);

  const opMode = mode === 'teste' || mode === 'ataque' || mode === 'iniciativa';
  const opExpr = opTestExpression({ attributeValue: attrVal, training, bonus, penalty, extraDice, removedDice });
  const builtExpr = (() => {
    const k = keep === 'soma' ? '' : keep === 'kh1' ? 'kh1' : keep === 'kl1' ? 'kl1' : keep === 'khN' ? `kh${Math.min(keepN, count)}` : `kl${Math.min(keepN, count)}`;
    return `${count}d${sides}${k}${mod > 0 ? '+' + mod : mod < 0 ? mod : ''}`;
  })();
  const expression = opMode ? opExpr : expr.trim() || builtExpr;
  const defaultLabel = mode === 'iniciativa' ? 'Iniciativa' : opMode ? skill || attr : mode === 'dano' ? 'Dano' : mode === 'sanidade' ? 'Sanidade' : 'Rolagem';

  function doRoll(expression: string, name: string, dtNum?: number) {
    setError('');
    let terms;
    try {
      terms = parseExpression(expression);
    } catch (e) {
      setError(e instanceof DiceError ? e.message : 'Expressão inválida.');
      return;
    }
    if (mode === 'dano' && crit && mult > 1) terms = multiplyDice(terms, mult);
    const r = rollTerms(terms);
    const rec = resultToRecord(r, {
      id: uid('r'), profileId: host.profileId, characterName: host.name, at: new Date().toISOString(), narrativeTime: host.time, cycle: host.cycle, label: name, dt: dtNum,
      note: mode === 'dano' && crit ? `Crítico ×${mult} (apenas dados)` : undefined,
    });
    const threatHit = mode === 'ataque' && r.keptD20 != null && r.keptD20 >= threat;
    if (host.sound) diceSound();
    if (host.vibration && navigator.vibrate) navigator.vibrate(40);
    setRolling(true);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => {
      setRolling(false);
      setResult({ r, rec, threatHit });
      host.setDice((d) => ({ ...d, history: [rec, ...d.history].slice(0, 300) }));
    }, host.reduceFx ? 0 : 450);
  }

  const roll = () => doRoll(expression, label.trim() || defaultLabel, dt ? Number(dt) : undefined);

  function favorite() {
    const fav = { id: uid('f'), label: label.trim() || defaultLabel, expression };
    host.setDice((d) => ({ ...d, favorites: [fav, ...d.favorites.filter((f) => f.expression !== expression || f.label !== fav.label)].slice(0, 30) }));
    toast('Combinação favoritada.', 'ok');
  }

  async function card(rec: DiceRecord) {
    const c = document.createElement('canvas');
    c.width = 720;
    c.height = 420;
    const g = c.getContext('2d')!;
    g.fillStyle = '#132C24';
    g.fillRect(0, 0, 720, 420);
    g.strokeStyle = '#D1B57B';
    g.lineWidth = 3;
    g.strokeRect(18, 18, 684, 384);
    g.fillStyle = '#D1B57B';
    g.font = '600 30px Georgia, serif';
    g.fillText((rec.label || 'Rolagem').toUpperCase(), 48, 80);
    g.fillStyle = '#F5EFE3';
    g.font = '24px system-ui, sans-serif';
    g.fillText(`${rec.characterName} · ${rec.expression}`, 48, 120);
    g.font = '28px ui-monospace, monospace';
    const dice = rec.dice.map((d) => d.values.map((v, i) => (d.kept[i] ? `[${String(v).padStart(2, '0')}]` : `(${String(v).padStart(2, '0')})`)).join(' ')).join('  ');
    g.fillText(dice.slice(0, 40), 48, 190);
    g.font = '24px system-ui, sans-serif';
    g.fillText(`Modificador: ${rec.modifier >= 0 ? '+' : ''}${rec.modifier}`, 48, 240);
    g.fillStyle = '#D1B57B';
    g.font = '700 64px Georgia, serif';
    g.fillText(`TOTAL ${rec.total}`, 48, 320);
    if (rec.dt != null) {
      g.font = '26px system-ui, sans-serif';
      g.fillText(`DT ${rec.dt} — ${rec.total >= rec.dt ? 'SUCESSO' : 'FALHA'}`, 420, 320);
    }
    g.fillStyle = '#E5DDCD';
    g.font = '18px system-ui, sans-serif';
    g.fillText(`${rec.narrativeTime} · ciclo ${rec.cycle} · ${fmtRealTime(rec.at)}`, 48, 375);
    const blob = await new Promise<Blob | null>((res) => c.toBlob(res, 'image/png'));
    if (!blob) return;
    const file = new File([blob], `rolagem-${rec.id}.png`, { type: 'image/png' });
    if (navigator.canShare?.({ files: [file] })) {
      try {
        await navigator.share({ files: [file], title: 'Rolagem' });
        return;
      } catch {
        /* cancelado */
      }
    }
    downloadBlob(file.name, blob);
  }

  const share = async (rec: DiceRecord) => {
    const r = await shareText('Rolagem de dados', recordToText(rec) + `\n#ROLAGEM ${JSON.stringify(rec)}`);
    if (r === 'copied') toast('Resultado copiado para enviar ao mestre.', 'ok');
  };

  const num = (v: number, set: (n: number) => void, min = -99, max = 99) => (
    <input type="number" inputMode="numeric" value={v} min={min} max={max} onChange={(e) => set(Math.max(min, Math.min(max, Number(e.target.value) || 0)))} />
  );

  return (
    <div className={`dice ${compact ? 'dice-compact' : ''}`}>
      <div className="chips" role="tablist" aria-label="Modo de rolagem">
        {MODES.map((m) => (
          <button key={m.id} role="tab" aria-selected={mode === m.id} className={`chip ${mode === m.id ? 'active' : ''}`} onClick={() => {
            setMode(m.id);
            if (m.id === 'iniciativa') { setAttr('Agilidade'); setSkill('Iniciativa'); }
            if (m.id === 'sanidade' && !expr) setExpr('1d6');
          }}>
            {m.label}
          </button>
        ))}
      </div>

      {opMode ? (
        <div className="dice-form">
          <label className="field">
            <span>Atributo</span>
            <select value={attr} onChange={(e) => setAttr(e.target.value)}>
              {ATTRIBUTES.map((a) => <option key={a}>{a}</option>)}
            </select>
          </label>
          <label className="field"><span>Valor</span>{num(attrVal, setAttrVal, -5, 10)}</label>
          <label className="field wide">
            <span>Perícia</span>
            <input value={skill} onChange={(e) => setSkill(e.target.value)} placeholder="Ex.: Investigação" />
          </label>
          <label className="field wide">
            <span>Treinamento</span>
            <select value={training} onChange={(e) => setTraining(Number(e.target.value))}>
              {TRAINING.map((t) => <option key={t.bonus} value={t.bonus}>{t.label} (+{t.bonus})</option>)}
            </select>
          </label>
          <label className="field"><span>Bônus</span>{num(bonus, setBonus, 0, 99)}</label>
          <label className="field"><span>Penalidade</span>{num(penalty, setPenalty, 0, 99)}</label>
          <label className="field"><span>+ Dados</span>{num(extraDice, setExtraDice, 0, 20)}</label>
          <label className="field"><span>− Dados</span>{num(removedDice, setRemovedDice, 0, 20)}</label>
          {mode === 'ataque' && <label className="field"><span>Margem de ameaça</span>{num(threat, setThreat, 2, 20)}</label>}
          <label className="field"><span>DT (opcional)</span><input inputMode="numeric" value={dt} onChange={(e) => setDt(e.target.value.replace(/\D/g, '').slice(0, 3))} /></label>
          {attrVal + extraDice - removedDice <= 0 && <p className="tiny muted wide">Atributo 0 ou menos: rola 2d20 (ou mais) e usa o menor resultado.</p>}
        </div>
      ) : (
        <div className="dice-form">
          <div className="dice-pick wide" role="group" aria-label="Tipo de dado">
            {DICE.map((d) => (
              <button key={d} className={`die-btn ${sides === d && !expr ? 'active' : ''}`} onClick={() => { setSides(d); setExpr(''); }}>
                d{d}
              </button>
            ))}
          </div>
          <label className="field"><span>Quantidade</span>{num(count, (n) => { setCount(Math.max(1, n)); setExpr(''); }, 1, 100)}</label>
          <label className="field"><span>Modificador</span>{num(mod, (n) => { setMod(n); setExpr(''); }, -999, 999)}</label>
          <label className="field wide">
            <span>Resultado</span>
            <select value={keep} onChange={(e) => { setKeep(e.target.value as typeof keep); setExpr(''); }}>
              <option value="soma">Somar todos</option>
              <option value="kh1">Manter o maior</option>
              <option value="kl1">Manter o menor</option>
              <option value="khN">Manter os N maiores</option>
              <option value="klN">Manter os N menores</option>
            </select>
          </label>
          {(keep === 'khN' || keep === 'klN') && <label className="field"><span>N</span>{num(keepN, setKeepN, 1, 100)}</label>}
          <label className="field wide">
            <span>Expressão livre</span>
            <input value={expr} onChange={(e) => setExpr(e.target.value)} placeholder={builtExpr} autoCapitalize="off" autoCorrect="off" spellCheck={false} />
          </label>
          {mode === 'dano' && (
            <div className="wide row">
              <label className="check"><input type="checkbox" checked={crit} onChange={(e) => setCrit(e.target.checked)} /> Crítico</label>
              <label className="field inline"><span>×</span>{num(mult, setMult, 2, 5)}</label>
              <span className="tiny muted">Multiplica só os dados, nunca os bônus fixos.</span>
            </div>
          )}
          <label className="field"><span>DT (opcional)</span><input inputMode="numeric" value={dt} onChange={(e) => setDt(e.target.value.replace(/\D/g, '').slice(0, 3))} /></label>
        </div>
      )}
      <label className="field">
        <span>Nome da rolagem</span>
        <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder={defaultLabel} />
      </label>

      <div className="dice-actions">
        <code className="dice-expr">{expression}</code>
        <button className="btn btn-gold btn-roll" onClick={roll} disabled={rolling}>
          Rolar
        </button>
      </div>
      {error && <p className="login-error" role="alert">{error}</p>}

      {host.favorites.length > 0 && (
        <div className="chips favs" aria-label="Favoritos">
          {host.favorites.map((f) => (
            <span key={f.id} className="fav-chip">
              <button className="chip" onClick={() => doRoll(f.expression, f.label)} title={f.expression}>
                <Star size={14} /> {f.label} <small>{f.expression}</small>
              </button>
              <button className="chip-x" aria-label={`Remover favorito ${f.label}`} onClick={() => host.setDice((d) => ({ ...d, favorites: d.favorites.filter((x) => x.id !== f.id) }))}>×</button>
            </span>
          ))}
        </div>
      )}

      <div className={`dice-result ${rolling ? 'rolling' : ''}`} aria-live="polite">
        {rolling && <div className="dice-rolling">{Array.from({ length: 3 }, (_, i) => <span key={i} className="die-face spin">?</span>)}</div>}
        {!rolling && result && (
          <>
            <p className="res-label">{result.rec.label.toUpperCase()}</p>
            <p className="res-expr">{result.rec.expression}{result.rec.note ? ` · ${result.rec.note}` : ''}</p>
            <div className="res-dice">
              {result.r.terms.filter((t) => t.term.kind === 'dice').map((t, gi) =>
                t.dice.map((d, i) => {
                  const s = t.term.kind === 'dice' ? t.term.sides : 0;
                  return (
                    <span key={`${gi}-${i}`} className={`die-face ${d.kept ? 'kept' : 'dropped'} ${s === 20 && d.value === 20 ? 'nat20' : ''} ${s === 20 && d.value === 1 ? 'nat1' : ''}`} title={`d${s}`}>
                      {String(d.value).padStart(2, '0')}
                    </span>
                  );
                }),
              )}
            </div>
            {result.r.keptD20 != null && <p>Resultado considerado: <strong>{result.r.keptD20}</strong></p>}
            <p>Modificador: <strong>{result.r.modifier >= 0 ? '+' : ''}{result.r.modifier}</strong></p>
            <p className="res-total">TOTAL: {result.r.total}</p>
            {result.r.nat20 && <p className="tag tag-good">20 natural</p>}
            {result.r.nat1 && <p className="tag tag-bad">1 natural</p>}
            {result.threatHit && <p className="tag tag-good">Ameaça de crítico (margem {threat}) — confirme com o mestre</p>}
            {result.rec.dt != null && <p className={`tag ${result.r.total >= result.rec.dt ? 'tag-good' : 'tag-bad'}`}>DT {result.rec.dt}: {result.r.total >= result.rec.dt ? 'SUCESSO' : 'FALHA'}</p>}
            <div className="res-actions">
              <button className="btn btn-ghost" onClick={roll}><RotateCcw size={16} /> Repetir</button>
              <button className="btn btn-ghost" onClick={favorite}><Star size={16} /> Favoritar</button>
              <button className="btn btn-ghost" onClick={async () => (await copyText(recordToText(result.rec))) && toast('Copiado.', 'ok')}><Copy size={16} /> Copiar</button>
              <button className="btn btn-ghost" onClick={() => share(result.rec)}><Share2 size={16} /> Compartilhar</button>
              <button className="btn btn-ghost" onClick={() => card(result.rec)}><ImageDown size={16} /> Cartão</button>
            </div>
            <p className="tiny muted">O resultado fica neste aparelho até ser compartilhado.</p>
          </>
        )}
        {!rolling && !result && <p className="muted center">Configure e toque em Rolar.</p>}
      </div>

      <div className="dice-hist">
        <button className="link-btn" onClick={() => setShowHist((s) => !s)} aria-expanded={showHist}>
          <History size={16} /> Histórico ({host.history.length})
        </button>
        {showHist && (
          <>
            <div className="row">
              <button className="btn btn-ghost" onClick={() => downloadText(`historico-dados-${host.profileId}.json`, JSON.stringify(host.history, null, 2))}><Download size={16} /> Exportar</button>
              <button className="btn btn-ghost danger-text" onClick={() => setConfirmClear(true)} disabled={!host.history.length}><Trash2 size={16} /> Limpar</button>
            </div>
            <ul className="hist-list">
              {host.history.slice(0, 50).map((h) => (
                <li key={h.id}>
                  <span><strong>{h.total}</strong> · {h.label} <code>{h.expression}</code></span>
                  <span className="tiny muted">{h.narrativeTime} · C{h.cycle} · {fmtRealTime(h.at)}</span>
                  <button className="link-btn" onClick={() => doRoll(h.expression, h.label, h.dt)}>Repetir</button>
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
      <Confirm open={confirmClear} onClose={() => setConfirmClear(false)} title="Limpar histórico?" text="Todas as rolagens salvas neste aparelho serão apagadas." danger confirmLabel="Limpar" onConfirm={() => host.setDice((d) => ({ ...d, history: [] }))} />
    </div>
  );
}
