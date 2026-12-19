import { useState } from 'react';
import { ArrowDown, ArrowUp, Dices, Download, Heart, Plus, RotateCcw, Sword, Trash2, Upload } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { OutcomeId } from '../../../types';
import { DiceTool } from '../../../features/dice/DiceTool';
import { recordToText, roll, type DiceRecord } from '../../../features/dice/engine';
import { Collapse, Editable, EventCode } from '../kit';
import { Confirm, toast } from '../../../components/ui';
import { downloadText, readFileText } from '../../../utils/download';
import { fmtRealTime, cycleLabel } from '../../../utils/time';
import { uid } from '../../../utils/random';
import { createMasterState, migrateMasterState, type Combatant } from '../masterState';
import { BUILD } from '../../../services/vault';
import { storage } from '../../../services/storage';
import { disableOffline, enableOffline } from '../../../services/offline';

/* ---------------- Dados ---------------- */
export function DiceModule(ctx: MasterCtx) {
  const { ms, setMs } = ctx;
  const [paste, setPaste] = useState('');
  function importRolls() {
    const found: DiceRecord[] = [];
    for (const m of paste.matchAll(/#ROLAGEM (\{.*\})/g)) {
      try {
        found.push(JSON.parse(m[1]) as DiceRecord);
      } catch {
        /* ignora */
      }
    }
    try {
      const j = JSON.parse(paste);
      if (Array.isArray(j)) found.push(...(j as DiceRecord[]));
    } catch {
      /* não é JSON puro */
    }
    const valid = found.filter((r) => r && typeof r.total === 'number' && r.id);
    if (!valid.length) {
      toast('Nenhuma rolagem reconhecida. Peça ao jogador para usar “Compartilhar” ou “Exportar”.', 'erro');
      return;
    }
    setMs((s) => ({ ...s, importedRolls: [...valid.filter((v) => !s.importedRolls.some((x) => x.id === v.id)), ...s.importedRolls] }));
    setPaste('');
    toast(`${valid.length} rolagem(ns) importada(s).`, 'ok');
  }
  return (
    <div className="m-page">
      <h1 className="m-h1">Rolagem de dados</h1>
      <div className="m-grid-2 dice-master">
        <section className="m-card"><DiceTool host={ctx.diceHost} /></section>
        <section className="m-card">
          <h2 className="m-h2">Resultados recebidos dos jogadores</h2>
          <p className="tiny muted">Sem servidor, as rolagens ficam nos celulares. Cole aqui o texto compartilhado (“Compartilhar”) ou o arquivo exportado.</p>
          <textarea className="full" rows={4} value={paste} onChange={(e) => setPaste(e.target.value)} placeholder="Cole o resultado compartilhado…" />
          <div className="row wrap">
            <button className="m-tbtn gold" onClick={importRolls}>Importar</button>
            <label className="m-tbtn"><Upload size={14} /> Arquivo .json<input type="file" accept="application/json" hidden onChange={async (e) => { const f = e.target.files?.[0]; if (f) setPaste(await readFileText(f)); }} /></label>
            <button className="m-tbtn" onClick={() => setMs((s) => ({ ...s, importedRolls: [] }))}>Limpar</button>
          </div>
          <ul className="hist-list">
            {ms.importedRolls.map((r) => (
              <li key={r.id}>
                <span><strong>{r.total}</strong> · {r.characterName} — {r.label} <code>{r.expression}</code>{r.dt != null && <span className={`tag tiny ${r.total >= r.dt ? 'ok' : 'warn'}`}>DT {r.dt}</span>}</span>
                <span className="tiny muted">{r.narrativeTime} · C{r.cycle} · {fmtRealTime(r.at)}</span>
                <pre className="tiny pre">{recordToText(r).split('\n')[2]}</pre>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}

/* ---------------- Ameaças e combate ---------------- */
const CONDITIONS = ['Abalado', 'Apavorado', 'Atordoado', 'Caído', 'Cego', 'Confuso', 'Desprevenido', 'Enredado', 'Fraco', 'Inconsciente', 'Lento', 'Morrendo', 'Paralisado', 'Sangrando', 'Surdo', 'Vulnerável'];

export function CombatModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const c = ms.combat;
  const [rollOut, setRollOut] = useState<string>('');
  const [hpDelta, setHpDelta] = useState<Record<string, string>>({});
  const setC = (fn: (x: typeof c) => typeof c) => setMs((s) => ({ ...s, combat: fn(s.combat) }));
  const addLog = (t: string) => setC((x) => ({ ...x, log: [`R${x.round}: ${t}`, ...x.log].slice(0, 200) }));
  const sorted = [...c.combatants].sort((a, b) => b.init - a.init);
  const current = sorted[c.turn % Math.max(1, sorted.length)];
  const threat = vault.threats[0];
  const tv = (f: string, orig: string) => ms.threatEdits[threat.id]?.[f] ?? orig;
  const setTv = (f: string, v: string) => setMs((s) => ({ ...s, threatEdits: { ...s.threatEdits, [threat.id]: { ...(s.threatEdits[threat.id] ?? {}), [f]: v } } }));

  function add(isEnemy: boolean, name = isEnemy ? 'Inimigo' : 'Agente', pvMax = 20, threatId?: string) {
    const cb: Combatant = { id: uid('c'), name, init: 10, pv: pvMax, pvMax, defense: '', conditions: [], distance: 'curto', group: isEnemy ? 'Inimigos' : 'Agentes', isEnemy, threatId };
    setC((x) => ({ ...x, combatants: [...x.combatants, cb] }));
  }
  const upd = (id: string, patch: Partial<Combatant>) => setC((x) => ({ ...x, combatants: x.combatants.map((cb) => (cb.id === id ? { ...cb, ...patch } : cb)) }));
  function hp(cb: Combatant, sign: 1 | -1) {
    const n = Number(hpDelta[cb.id] || 0);
    if (!n) return;
    const pv = Math.max(-99, Math.min(cb.pvMax, cb.pv + sign * n));
    upd(cb.id, { pv });
    addLog(`${cb.name} ${sign < 0 ? 'sofre' : 'recupera'} ${n} PV (${pv}/${cb.pvMax})`);
    setHpDelta((d) => ({ ...d, [cb.id]: '' }));
  }
  function next() {
    setC((x) => {
      const n = x.combatants.length || 1;
      const turn = x.turn + 1;
      return { ...x, turn: turn % n, round: turn >= n ? x.round + 1 : x.round };
    });
  }
  function quickRoll(expr: string, label: string) {
    try {
      const r = roll(expr);
      const text = `${label}: ${r.total} (${r.terms.flatMap((t) => t.dice.map((d) => (d.kept ? d.value : `(${d.value})`))).join(', ')}${r.modifier ? ` ${r.modifier > 0 ? '+' : ''}${r.modifier}` : ''})`;
      setRollOut(text);
      addLog(text);
    } catch {
      toast('Expressão inválida na ficha.', 'erro');
    }
  }

  return (
    <div className="m-page">
      <h1 className="m-h1">Ameaças e combate</h1>
      <div className="m-grid-2">
        <section className="m-card">
          <div className="row wrap">
            <h2 className="m-h2">Iniciativa · Rodada {c.round}</h2>
            <button className="m-tbtn gold" onClick={next} disabled={!sorted.length}>Próximo turno</button>
            <button className="m-tbtn" onClick={() => setC((x) => ({ ...x, round: 1, turn: 0, log: [] }))}><RotateCcw size={14} /> Reiniciar</button>
          </div>
          <div className="row wrap">
            <button className="m-tbtn" onClick={() => add(false)}><Plus size={14} /> Agente</button>
            <button className="m-tbtn" onClick={() => add(true)}><Plus size={14} /> Inimigo</button>
            <button className="m-tbtn" onClick={() => add(true, threat.name, Number(tv('pvMax', String(threat.pvMax ?? ''))) || 100, threat.id)}><Plus size={14} /> {threat.name}</button>
          </div>
          <ul className="initiative">
            {sorted.map((cb) => (
              <li key={cb.id} className={`${cb === current ? 'current' : ''} ${cb.isEnemy ? 'enemy' : ''} ${cb.pv <= 0 ? 'down' : ''}`}>
                <div className="row">
                  <input className="init-input" type="number" value={cb.init} onChange={(e) => upd(cb.id, { init: Number(e.target.value) })} aria-label="Iniciativa" />
                  <input className="grow" value={cb.name} onChange={(e) => upd(cb.id, { name: e.target.value })} aria-label="Nome" />
                  <input className="tiny-input" value={cb.group} onChange={(e) => upd(cb.id, { group: e.target.value })} aria-label="Grupo" placeholder="Grupo" />
                  <button className="icon-btn" onClick={() => setC((x) => ({ ...x, combatants: x.combatants.filter((y) => y.id !== cb.id) }))} aria-label="Remover"><Trash2 size={14} /></button>
                </div>
                <div className="row wrap">
                  <span className="hp"><Heart size={14} /> <input type="number" value={cb.pv} onChange={(e) => upd(cb.id, { pv: Number(e.target.value) })} aria-label="PV atuais" /> / <input type="number" value={cb.pvMax} onChange={(e) => upd(cb.id, { pvMax: Number(e.target.value) })} aria-label="PV máximos" /></span>
                  <input className="tiny-input" value={hpDelta[cb.id] ?? ''} onChange={(e) => setHpDelta((d) => ({ ...d, [cb.id]: e.target.value.replace(/\D/g, '') }))} placeholder="qtd" aria-label="Quantidade" />
                  <button className="m-tbtn danger" onClick={() => hp(cb, -1)}>Dano</button>
                  <button className="m-tbtn ok" onClick={() => hp(cb, 1)}>Cura</button>
                  <input className="tiny-input" value={cb.defense} onChange={(e) => upd(cb.id, { defense: e.target.value })} placeholder="Def" aria-label="Defesa" />
                  <select value={cb.distance} onChange={(e) => upd(cb.id, { distance: e.target.value })} aria-label="Distância narrativa">
                    {['adjacente', 'curto', 'médio', 'longo', 'extremo'].map((d) => <option key={d}>{d}</option>)}
                  </select>
                </div>
                <div className="chips">
                  {cb.conditions.map((k) => <button key={k} className="chip active" onClick={() => upd(cb.id, { conditions: cb.conditions.filter((x) => x !== k) })}>{k} ×</button>)}
                  <select value="" onChange={(e) => e.target.value && upd(cb.id, { conditions: [...cb.conditions, e.target.value] })} aria-label="Adicionar condição">
                    <option value="">+ condição</option>
                    {CONDITIONS.filter((k) => !cb.conditions.includes(k)).map((k) => <option key={k}>{k}</option>)}
                  </select>
                </div>
              </li>
            ))}
          </ul>
          {rollOut && <p className="m-card roll-out"><Dices size={14} /> {rollOut}</p>}
          <h3 className="m-h3">Histórico</h3>
          <ul className="m-list small">{c.log.map((l, i) => <li key={i}>{l}</li>)}</ul>
        </section>
        <section className="m-card threat">
          <h2 className="m-h2">{threat.name}</h2>
          {threat.pending && <p className="tag warn">Ficha mecânica PENDENTE de balanceamento para 5 personagens NEX 20% — nenhum número é oficial.</p>}
          <div className="form-grid">
            {([['type', 'Tipo', threat.type], ['element', 'Elemento', threat.element], ['vd', 'VD', threat.vd], ['pvMax', 'PV máx.', String(threat.pvMax ?? '')], ['defense', 'Defesa', String(threat.defense ?? '')], ['speed', 'Deslocamento', threat.speed], ['resistances', 'Resistências', threat.resistances], ['vulnerabilities', 'Vulnerabilidades', threat.vulnerabilities], ['skills', 'Perícias', threat.skills], ['attributes', 'Atributos', threat.attributes], ['disturbingPresence', 'Presença perturbadora', threat.disturbingPresence], ['fearRiddle', 'Enigma de medo', threat.fearRiddle]] as const).map(([f, label, orig]) => (
              <label key={f} className="field"><span>{label}</span><input value={tv(f, orig)} onChange={(e) => setTv(f, e.target.value)} /></label>
            ))}
          </div>
          <h3 className="m-h3">Ataques</h3>
          {threat.attacks.map((a, i) => (
            <div key={i} className="row wrap">
              <strong>{a.name}</strong>
              <input className="tiny-input" value={tv(`atk${i}test`, a.test)} onChange={(e) => setTv(`atk${i}test`, e.target.value)} placeholder="teste ex.: 3d20kh1+10" aria-label="Teste" />
              <input className="tiny-input" value={tv(`atk${i}dmg`, a.damage)} onChange={(e) => setTv(`atk${i}dmg`, e.target.value)} placeholder="dano ex.: 2d8+5" aria-label="Dano" />
              <button className="m-tbtn" disabled={!tv(`atk${i}test`, a.test)} onClick={() => quickRoll(tv(`atk${i}test`, a.test), `${a.name} (ataque)`)}><Sword size={14} /> Ataque</button>
              <button className="m-tbtn" disabled={!tv(`atk${i}dmg`, a.damage)} onClick={() => quickRoll(tv(`atk${i}dmg`, a.damage), `${a.name} (dano)`)}>Dano</button>
            </div>
          ))}
          <h3 className="m-h3">Habilidades narrativas</h3>
          <ul>{threat.abilities.map((a) => <li key={a.name}><strong>{a.name}.</strong> {a.text}</li>)}</ul>
          <Editable ctx={ctx} k={`threat:${threat.id}:notes`} original={threat.notes} />
        </section>
      </div>
    </div>
  );
}

/* ---------------- Desfechos ---------------- */
export function OutcomesModule(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const doneCount = vault.finalAct.objectives.filter((_, i) => ms.objectives[i]).length;
  return (
    <div className="m-page">
      <h1 className="m-h1">Ato final e desfechos</h1>
      <section className="m-card block block-narracao">
        <div className="block-head"><span className="block-kind">NARRAÇÃO — ATO FINAL</span><button className="m-tbtn" onClick={() => ctx.read('Ato final', ctx.txt('final:narr', vault.finalAct.narration))}>Modo leitura</button></div>
        <Editable ctx={ctx} k="final:narr" original={vault.finalAct.narration} readTitle="Ato final" />
      </section>
      <section className="m-card">
        <h2 className="m-h2">Objetivos do confronto ({doneCount}/{vault.finalAct.objectives.length})</h2>
        {vault.finalAct.objectives.map((o, i) => (
          <label key={i} className="check block-check">
            <input type="checkbox" checked={!!ms.objectives[i]} onChange={(e) => { setMs((s) => ({ ...s, objectives: { ...s.objectives, [i]: e.target.checked } })); if (e.target.checked) ctx.log(`Objetivo concluído: ${o}`); }} />
            <span>{i + 1}. {o}</span>
          </label>
        ))}
      </section>
      <p className="muted">O app nunca escolhe um final automaticamente. Marque o desfecho escolhido e, para mostrá-lo no celular, libere “Desfecho” (681307) e defina o desfecho na aba Jogadores.</p>
      <div className="m-grid-2">
        {vault.outcomes.map((o) => (
          <section key={o.id} className={`m-card outcome-card ${ms.chosenOutcome === o.id ? 'chosen' : ''}`}>
            <div className="row">
              <h2 className="m-h2">Desfecho {o.id} — {o.title}</h2>
              <button className={`m-tbtn ${ms.chosenOutcome === o.id ? 'gold' : ''}`} onClick={() => { setMs((s) => ({ ...s, chosenOutcome: s.chosenOutcome === o.id ? null : (o.id as OutcomeId) })); ctx.log(`Desfecho escolhido: ${o.id}`); }}>
                {ms.chosenOutcome === o.id ? 'Escolhido' : 'Escolher'}
              </button>
            </div>
            <p className="tiny"><strong>Requisitos:</strong> {o.requirements}</p>
            <Editable ctx={ctx} k={`outcome:${o.id}`} original={o.narration} readTitle={`Desfecho ${o.id}`} />
            <p className="tiny muted">{o.notes}</p>
            <p className="tiny">No celular: “{vault.hidden.outcomes[o.id].title}” · {vault.hidden.outcomes[o.id].date}</p>
          </section>
        ))}
      </div>
      {ms.chosenOutcome && (
        <div className="row wrap">
          <button className="m-tbtn gold" onClick={() => { setMs((s) => ({ ...s, players: Object.fromEntries(Object.entries(s.players).map(([p, pl]) => [p, { ...pl, outcome: s.chosenOutcome, modules: [...new Set([...pl.modules, 'desfecho' as const])] }])) as typeof s.players })); toast('Planejamento atualizado. Sincronize cada jogador na aba Jogadores.', 'ok'); }}>
            Aplicar desfecho {ms.chosenOutcome} ao planejamento de todos
          </button>
          <EventCode code="681307" name="Liberar desfecho" />
        </div>
      )}
    </div>
  );
}

/* ---------------- Configurações ---------------- */
export function SettingsModule(ctx: MasterCtx & { onLogout: () => void }) {
  const { ms, setMs } = ctx;
  const [confirmReset, setConfirmReset] = useState(false);
  const [confirmRestore, setConfirmRestore] = useState(false);
  return (
    <div className="m-page">
      <h1 className="m-h1">Configurações</h1>
      <section className="m-card">
        <h2 className="m-h2">Progresso da sessão</h2>
        <div className="row wrap">
          <button className="m-tbtn gold" onClick={() => downloadText(`sessao-mestre-${new Date().toISOString().slice(0, 10)}.json`, JSON.stringify({ app: 'vale-do-cedro', version: BUILD.version, state: ms }, null, 2))}><Download size={14} /> Exportar progresso (JSON)</button>
          <label className="m-tbtn">
            <Upload size={14} /> Importar backup
            <input type="file" accept="application/json" hidden onChange={async (e) => {
              const f = e.target.files?.[0];
              if (!f) return;
              try {
                const data = JSON.parse(await readFileText(f));
                if (data.app !== 'vale-do-cedro' || !data.state) throw new Error('formato');
                setMs(migrateMasterState(data.state));
                toast('Backup importado.', 'ok');
              } catch {
                toast('Arquivo de backup inválido.', 'erro');
              }
            }} />
          </label>
          <button className="m-tbtn danger" onClick={() => setConfirmReset(true)}><Trash2 size={14} /> Resetar sessão</button>
        </div>
      </section>
      <section className="m-card">
        <h2 className="m-h2">Conteúdo editado localmente</h2>
        <p>{Object.keys(ms.overrides).length} texto(s) editado(s). As edições ficam separadas do conteúdo original, sobrevivem a novas versões do app e <strong>não</strong> são distribuídas aos jogadores.</p>
        <button className="m-tbtn" onClick={() => setConfirmRestore(true)} disabled={!Object.keys(ms.overrides).length}><RotateCcw size={14} /> Restaurar conteúdo original</button>
      </section>
      <section className="m-card">
        <h2 className="m-h2">Exibição</h2>
        <label className="field inline"><span>Tamanho da fonte do painel</span>
          <span className="row"><button className="m-tbtn" onClick={() => setMs((s) => ({ ...s, fontScale: Math.max(0.8, s.fontScale - 0.1) }))}><ArrowDown size={14} /></button> {Math.round(ms.fontScale * 100)}% <button className="m-tbtn" onClick={() => setMs((s) => ({ ...s, fontScale: Math.min(1.6, s.fontScale + 0.1) }))}><ArrowUp size={14} /></button></span>
        </label>
      </section>
      <section className="m-card">
        <h2 className="m-h2">Cache offline</h2>
        <p className="tiny">Versão publicada: <code>{BUILD.version}</code> ({fmtRealTime(BUILD.builtAt)}). Novas publicações substituem o cache automaticamente.</p>
        <div className="row wrap">
          <button className="m-tbtn" onClick={() => { enableOffline(); toast('Cache offline ativado (vale na próxima abertura).', 'ok'); }}>Ativar</button>
          <button className="m-tbtn" onClick={async () => { await disableOffline(); toast('Cache offline removido.', 'ok'); }}>Desativar e limpar</button>
        </div>
      </section>
      <Collapse title="Limitações da aplicação estática" open>
        <ul>
          <li>Não há servidor: cada celular guarda seu próprio progresso. O painel não sabe o que cada jogador já aplicou.</li>
          <li>Os PINs de 4 dígitos e a criptografia oferecem apenas proteção contra spoilers casuais.</li>
          <li>Arquivos de áudio importados localmente só existem neste navegador.</li>
          <li>Mudanças de horário/ciclo aqui não chegam aos jogadores sem código ou link.</li>
        </ul>
      </Collapse>
      <p className="tiny muted">{cycleLabel(ms.cycle)} · <button className="link-btn" onClick={ctx.onLogout}>Sair do painel</button></p>
      <Confirm open={confirmReset} onClose={() => setConfirmReset(false)} title="Resetar sessão?" danger confirmLabel="Resetar" text="Ciclo, horário, evidências, anotações, registros e planejamento dos jogadores voltam ao início. Exporte antes se quiser guardar. As edições de texto são mantidas." onConfirm={() => { setMs((s) => ({ ...createMasterState(), overrides: s.overrides, players: Object.fromEntries(Object.entries(createMasterState().players).map(([p, pl]) => [p, { ...pl, seq: s.players[p as keyof typeof s.players].seq + 10 }])) as typeof s.players })); storage.remove('mestre', 'tmp'); toast('Sessão resetada.', 'ok'); }} />
      <Confirm open={confirmRestore} onClose={() => setConfirmRestore(false)} title="Restaurar conteúdo original?" danger confirmLabel="Restaurar" text="Todas as edições locais de texto serão descartadas." onConfirm={() => setMs((s) => ({ ...s, overrides: {} }))} />
    </div>
  );
}
