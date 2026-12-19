// EDITOR NARRATIVO: tudo editável, salvo no navegador, com restauração
// individual do original e exportação/importação em JSON.
import { useState } from 'react';
import { Download, Plus, RotateCcw, Upload } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { ClueDef, EnvObject, Environment, Happening, NpcLine, VariantKey } from '../../../types/narrative';
import { downloadText, readFileText } from '../../../utils/download';
import { fmtTime, parseTime } from '../../../utils/time';
import { uid } from '../../../utils/random';
import { toast } from '../../../components/ui';
import { cycleDef, MAIN_CYCLES, migratePatch, VARIANT_LABEL, type NarrativePatch } from '../../../features/narrative/engine';
import { useNar, type Nar } from './useNar';

type Kind = 'text' | 'area' | 'time' | 'list' | 'lines' | 'bool' | 'num' | 'env' | 'npcs';
type FieldDef = [key: string, label: string, kind: Kind];

/** Editor genérico de campos sobre um objeto (valor efetivo) + patch parcial. */
function Fields({ nar, defs, value, patched, onSet, onRestore }: { nar: Nar; defs: FieldDef[]; value: Record<string, unknown>; patched: Record<string, unknown>; onSet: (k: string, v: unknown) => void; onRestore: (k: string) => void }) {
  return (
    <div className="ed-fields">
      {defs.map(([k, label, kind]) => {
        const v = value[k];
        const changed = k in patched;
        const restore = changed ? <button className="icon-btn" title="Restaurar original deste campo" onClick={() => onRestore(k)}><RotateCcw size={13} /></button> : null;
        let input;
        switch (kind) {
          case 'area': input = <textarea rows={Math.min(14, Math.max(3, String(v ?? '').split('\n').length + 1))} value={String(v ?? '')} onChange={(e) => onSet(k, e.target.value)} />; break;
          case 'time': input = <TimeInput value={Number(v ?? 0)} onChange={(t) => onSet(k, t)} />; break;
          case 'list': input = <textarea rows={3} value={((v as string[]) ?? []).join('\n')} onChange={(e) => onSet(k, e.target.value.split('\n').map((s) => s.trim()).filter(Boolean))} placeholder="Um por linha" />; break;
          case 'lines': input = <textarea rows={4} value={((v as NpcLine[]) ?? []).map((l) => `${l.npc}: ${l.text}`).join('\n')} onChange={(e) => onSet(k, e.target.value.split('\n').map((s) => { const i = s.indexOf(':'); return i > 0 ? { npc: s.slice(0, i).trim(), text: s.slice(i + 1).trim() } : null; }).filter(Boolean))} placeholder="helena: fala…" />; break;
          case 'bool': input = <input type="checkbox" checked={!!v} onChange={(e) => onSet(k, e.target.checked)} />; break;
          case 'num': input = <input type="number" value={v == null ? '' : Number(v)} onChange={(e) => onSet(k, e.target.value === '' ? undefined : Number(e.target.value))} />; break;
          case 'env': input = <select value={String(v ?? '')} onChange={(e) => onSet(k, e.target.value)}>{nar.nv.environments.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select>; break;
          case 'npcs': input = (
            <div className="chips">
              {nar.allNpcIds.map((n) => {
                const arr = (v as string[]) ?? [];
                return <label key={n} className={`chip ${arr.includes(n) ? 'on' : ''}`}><input type="checkbox" checked={arr.includes(n)} onChange={(e) => onSet(k, e.target.checked ? [...arr, n] : arr.filter((x) => x !== n))} /> {nar.npcName(n)}</label>;
              })}
            </div>
          ); break;
          default: input = <input value={String(v ?? '')} onChange={(e) => onSet(k, e.target.value)} />;
        }
        return (
          <label key={k} className={`m-label ${kind === 'area' || kind === 'lines' || kind === 'npcs' ? 'wide' : ''} ${changed ? 'changed' : ''}`}>
            <span className="ed-label">{label} {changed && <em className="tag tiny">editado</em>} {restore}</span>
            {input}
          </label>
        );
      })}
    </div>
  );
}

function TimeInput({ value, onChange }: { value: number; onChange: (t: number) => void }) {
  const [draft, setDraft] = useState<string | null>(null);
  return <input value={draft ?? fmtTime(value)} onChange={(e) => setDraft(e.target.value)} onBlur={() => { const t = parseTime(draft ?? ''); if (t != null) onChange(t); setDraft(null); }} />;
}

const H_FIELDS: FieldDef[] = [
  ['time', 'Horário', 'time'], ['title', 'Título', 'text'], ['location', 'Local', 'env'], ['npcs', 'NPCs', 'npcs'], ['narration', 'Narração', 'area'], ['lines', 'Falas (npc: texto)', 'lines'],
  ['details', 'Detalhes', 'list'], ['questions', 'Perguntas', 'list'], ['tests', 'Testes', 'list'], ['secret', 'Segredo', 'area'], ['consequences', 'Consequências', 'area'],
  ['events', 'Códigos de evento', 'list'], ['audio', 'Áudios (ids)', 'list'], ['irreversible', 'Irreversível', 'bool'],
];
const OV_FIELDS: FieldDef[] = [
  ['change', 'O que muda neste ciclo', 'area'], ['time', 'Horário', 'time'], ['title', 'Título', 'text'], ['location', 'Local', 'env'], ['npcs', 'NPCs', 'npcs'], ['narration', 'Narração', 'area'],
  ['lines', 'Falas (npc: texto)', 'lines'], ['tests', 'Testes', 'list'], ['secret', 'Segredo', 'area'], ['consequences', 'Consequências', 'area'], ['events', 'Códigos', 'list'], ['audio', 'Áudios', 'list'], ['removed', 'Não acontece neste ciclo', 'bool'],
];
const CY_FIELDS: FieldDef[] = [
  ['name', 'Nome', 'text'], ['objective', 'Objetivo', 'area'], ['summary', 'Resumo', 'area'], ['deterioration', 'Deterioração (0–5)', 'num'], ['npcMemory', 'Memória dos NPCs', 'area'],
  ['environment', 'Alterações dos ambientes', 'area'], ['duration', 'Duração', 'text'], ['openingNarration', 'Narração de abertura', 'area'], ['closingNarration', 'Narração de encerramento', 'area'],
  ['clues', 'Pistas (ids)', 'list'], ['guidance', 'Orientações', 'list'], ['anomalies', 'Anomalias', 'list'],
];
const ENV_FIELDS: FieldDef[] = [
  ['name', 'Nome', 'text'], ['short', 'Resumo', 'area'], ['smell', 'Cheiro', 'text'], ['temperature', 'Temperatura', 'text'], ['lighting', 'Iluminação', 'text'], ['occupants', 'Ocupantes', 'text'],
  ['sounds', 'Sons (ids)', 'list'], ['items', 'Itens', 'list'], ['tests', 'Testes', 'list'], ['secrets', 'Segredos', 'list'], ['connections', 'Conexões (ids de ambiente)', 'list'],
  ['investigationTime', 'Tempo de investigação', 'text'], ['events', 'Códigos', 'list'], ['specialScene', 'Cena especial', 'area'], ['hiddenUntil', 'Acesso', 'text'],
];
const OBJ_FIELDS: FieldDef[] = [
  ['name', 'Nome', 'text'], ['description', 'Descrição', 'area'], ['actions', 'Ações', 'list'], ['tests', 'Testes / DT', 'list'], ['found', 'O que é encontrado', 'area'], ['failure', 'Falha', 'area'],
  ['secret', 'Segredo', 'area'], ['evidence', 'Pistas (ids)', 'list'], ['collectable', 'Coletável', 'bool'], ['minCycle', 'Aparece a partir do ciclo', 'num'], ['time', 'Minutos', 'num'], ['events', 'Códigos', 'list'],
];
const CLUE_FIELDS: FieldDef[] = [
  ['name', 'Nome', 'text'], ['description', 'Descrição', 'area'], ['location', 'Local', 'env'], ['cycle', 'Ciclo', 'text'], ['alternatives', 'Formas alternativas', 'list'], ['reveals', 'O que revela', 'area'],
  ['related', 'Relacionadas', 'list'], ['masterOnly', 'Só o mestre', 'area'], ['finals', 'Relevância para finais', 'area'], ['mysteries', 'Mistérios (ids)', 'list'],
];

type Tab = 'acontecimentos' | 'ciclos' | 'ambientes' | 'npcs' | 'pistas' | 'arquivo';

export function NarrativeEditorModule(ctx: MasterCtx) {
  const nar = useNar(ctx);
  const [tab, setTab] = useState<Tab>('acontecimentos');
  const p = nar.n.patch;
  const setPatch = (fn: (x: NarrativePatch) => NarrativePatch) => nar.setNar((x) => ({ ...x, patch: fn(x.patch) }));
  const count = Object.keys(p.happenings).length + p.newHappenings.length + Object.keys(p.overrides).length + Object.keys(p.cycleMeta).length + Object.keys(p.envs).length + p.newEnvs.length + Object.keys(p.objects).length + Object.keys(p.routines).length + p.newNpcs.length + Object.keys(p.clues).length + p.newClues.length + Object.values(p.cycleExtra).flat().length + Object.values(p.newObjects).flat().length;
  return (
    <div className="m-page">
      <h1 className="m-h1">Editor narrativo</h1>
      <p className="muted">Edições ficam salvas neste navegador, separadas do conteúdo original, e sobrevivem a atualizações do site. {count} alteração(ões).</p>
      <div className="tabs">
        {([['acontecimentos', 'Acontecimentos'], ['ciclos', 'Ciclos'], ['ambientes', 'Ambientes e objetos'], ['npcs', 'NPCs e rotinas'], ['pistas', 'Pistas'], ['arquivo', 'Exportar / importar']] as [Tab, string][]).map(([k, l]) => (
          <button key={k} className={`tab ${tab === k ? 'active' : ''}`} onClick={() => setTab(k)}>{l}</button>
        ))}
      </div>
      {tab === 'acontecimentos' && <HappeningsEditor ctx={ctx} nar={nar} setPatch={setPatch} />}
      {tab === 'ciclos' && <CyclesEditor nar={nar} setPatch={setPatch} />}
      {tab === 'ambientes' && <EnvEditor nar={nar} setPatch={setPatch} />}
      {tab === 'npcs' && <NpcEditor ctx={ctx} nar={nar} setPatch={setPatch} />}
      {tab === 'pistas' && <ClueEditor nar={nar} setPatch={setPatch} />}
      {tab === 'arquivo' && <FileTab ctx={ctx} nar={nar} />}
    </div>
  );
}

type SP = (fn: (x: NarrativePatch) => NarrativePatch) => void;
const without = <T extends object>(o: T, k: string): T => { const c = { ...o } as Record<string, unknown>; delete c[k]; return c as T; };

function HappeningsEditor({ ctx, nar, setPatch }: { ctx: MasterCtx; nar: Nar; setPatch: SP }) {
  const [cycle, setCycle] = useState(0); // 0 = base
  const [sel, setSel] = useState<string>('');
  const p = nar.n.patch;
  const base = nar.nv.baseTimeline;
  const def = cycle ? cycleDef(nar.nv, cycle) : null;
  const items: Happening[] = cycle ? [...base, ...(def?.extra ?? [])] : base;
  const h = items.find((x) => x.id === sel);
  const isExtra = !!def?.extra.some((x) => x.id === sel);
  const isNew = p.newHappenings.some((x) => x.id === sel) || Object.values(p.cycleExtra).flat().some((x) => x.id === sel);
  const ovKey = `${cycle}:${sel}`;
  const addNew = () => {
    const nh: Happening = { id: uid('hx'), time: ctx.ms.time, title: 'Novo acontecimento', location: nar.n.currentEnv, npcs: [], narration: '' };
    setPatch((x) => (cycle ? { ...x, cycleExtra: { ...x.cycleExtra, [cycle]: [...(x.cycleExtra[cycle] ?? []), nh] } } : { ...x, newHappenings: [...x.newHappenings, nh] }));
    setSel(nh.id);
  };
  const removeNew = () => {
    setPatch((x) => ({ ...x, newHappenings: x.newHappenings.filter((y) => y.id !== sel), cycleExtra: Object.fromEntries(Object.entries(x.cycleExtra).map(([k, v]) => [k, v.filter((y) => y.id !== sel)])), happenings: without(x.happenings, sel) }));
    setSel('');
  };
  return (
    <section className="m-card ed">
      <div className="row wrap">
        <select value={cycle} onChange={(e) => { setCycle(Number(e.target.value)); }} aria-label="Ciclo">
          <option value={0}>Linha do tempo base (vale para todos os ciclos)</option>
          {Array.from({ length: nar.maxCycle }, (_, i) => i + 1).map((c) => <option key={c} value={c}>Variação do ciclo {String(c).padStart(2, '0')}</option>)}
        </select>
        <select value={sel} onChange={(e) => setSel(e.target.value)} aria-label="Acontecimento">
          <option value="">Escolha um acontecimento…</option>
          {[...items].sort((a, b) => a.time - b.time).map((x) => <option key={x.id} value={x.id}>{fmtTime(x.time)} — {x.title}{def?.extra.some((y) => y.id === x.id) ? ' (exclusivo)' : ''}</option>)}
        </select>
        <button className="m-tbtn" onClick={addNew}><Plus size={14} /> {cycle ? `Novo acontecimento exclusivo do ciclo ${cycle}` : 'Novo acontecimento na base'}</button>
      </div>
      {h && (!cycle || isExtra) && (
        <>
          <div className="row"><strong>{isExtra ? 'Acontecimento exclusivo' : 'Acontecimento base'}</strong>
            {p.happenings[sel] && <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, happenings: without(x.happenings, sel) }))}><RotateCcw size={14} /> Restaurar original</button>}
            {isNew && <button className="m-tbtn" onClick={removeNew}>Excluir (criado por você)</button>}
          </div>
          <Fields nar={nar} defs={H_FIELDS} value={h as unknown as Record<string, unknown>} patched={p.happenings[sel] ?? {}}
            onSet={(k, v) => setPatch((x) => ({ ...x, happenings: { ...x.happenings, [sel]: { ...(x.happenings[sel] ?? {}), [k]: v } } }))}
            onRestore={(k) => setPatch((x) => ({ ...x, happenings: { ...x.happenings, [sel]: without(x.happenings[sel] ?? {}, k) } }))} />
        </>
      )}
      {h && cycle > 0 && !isExtra && (
        <>
          <div className="row"><strong>Variação no ciclo {cycle}</strong>
            {p.overrides[ovKey] && <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, overrides: without(x.overrides, ovKey) }))}><RotateCcw size={14} /> Restaurar variação original</button>}
          </div>
          <p className="tiny muted">Campos vazios mantêm o valor da linha base. Original deste ciclo: {def?.overrides[sel]?.change || 'sem mudança prevista'}.</p>
          <Fields nar={nar} defs={OV_FIELDS} value={{ ...h, change: '', ...(def?.overrides[sel] ?? {}) } as unknown as Record<string, unknown>} patched={(p.overrides[ovKey] ?? {}) as Record<string, unknown>}
            onSet={(k, v) => setPatch((x) => ({ ...x, overrides: { ...x.overrides, [ovKey]: { ...(x.overrides[ovKey] ?? {}), [k]: v } } }))}
            onRestore={(k) => setPatch((x) => ({ ...x, overrides: { ...x.overrides, [ovKey]: without(x.overrides[ovKey] ?? {}, k) } }))} />
        </>
      )}
    </section>
  );
}

function CyclesEditor({ nar, setPatch }: { nar: Nar; setPatch: SP }) {
  const [cycle, setCycle] = useState(1);
  const def = cycleDef(nar.nv, cycle);
  const patched = (nar.n.patch.cycleMeta[cycle] ?? {}) as Record<string, unknown>;
  return (
    <section className="m-card ed">
      <div className="row wrap">
        <select value={cycle} onChange={(e) => setCycle(Number(e.target.value))} aria-label="Ciclo">
          {Array.from({ length: nar.maxCycle }, (_, i) => i + 1).map((c) => <option key={c} value={c}>Ciclo {String(c).padStart(2, '0')}{c > MAIN_CYCLES ? ' (extra)' : ''}</option>)}
        </select>
        {nar.n.patch.cycleMeta[cycle] && <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, cycleMeta: without(x.cycleMeta, String(cycle)) }))}><RotateCcw size={14} /> Restaurar original</button>}
        <span className="tiny muted">Para criar ciclos 06+, use Histórico de ciclos.</span>
      </div>
      <Fields nar={nar} defs={CY_FIELDS} value={def as unknown as Record<string, unknown>} patched={patched}
        onSet={(k, v) => setPatch((x) => ({ ...x, cycleMeta: { ...x.cycleMeta, [cycle]: { ...(x.cycleMeta[cycle] ?? {}), [k]: v } } }))}
        onRestore={(k) => setPatch((x) => ({ ...x, cycleMeta: { ...x.cycleMeta, [cycle]: without(x.cycleMeta[cycle] ?? {}, k) } }))} />
    </section>
  );
}

function EnvEditor({ nar, setPatch }: { nar: Nar; setPatch: SP }) {
  const [sel, setSel] = useState(nar.n.currentEnv);
  const [obj, setObj] = useState('');
  const env = nar.env(sel);
  const p = nar.n.patch;
  const ep = (p.envs[sel] ?? {}) as Partial<Environment>;
  const o = env?.objects.find((x) => x.id === obj);
  const addEnv = () => {
    const ne: Environment = { id: uid('amb'), number: Math.max(...nar.nv.environments.map((e) => e.number)) + 1, name: 'Novo ambiente', category: 'pousada', short: '', narration: { first: '' }, sounds: [], smell: '', temperature: '', lighting: '', objects: [], tests: [], secrets: [], connections: [], investigationTime: '', events: [] };
    setPatch((x) => ({ ...x, newEnvs: [...x.newEnvs, ne] }));
    setSel(ne.id);
  };
  const addObj = () => {
    const no: EnvObject = { id: uid('obj'), name: 'Novo objeto', description: '' };
    setPatch((x) => ({ ...x, newObjects: { ...x.newObjects, [sel]: [...(x.newObjects[sel] ?? []), no] } }));
    setObj(no.id);
  };
  return (
    <section className="m-card ed">
      <div className="row wrap">
        <select value={sel} onChange={(e) => { setSel(e.target.value); setObj(''); }} aria-label="Ambiente">
          {nar.nv.environments.map((e) => <option key={e.id} value={e.id}>{String(e.number).padStart(2, '0')} · {e.name}</option>)}
        </select>
        <button className="m-tbtn" onClick={addEnv}><Plus size={14} /> Novo ambiente</button>
        {p.envs[sel] && <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, envs: without(x.envs, sel) }))}><RotateCcw size={14} /> Restaurar ambiente original</button>}
      </div>
      {env && (
        <>
          <Fields nar={nar} defs={ENV_FIELDS} value={env as unknown as Record<string, unknown>} patched={without(ep, 'narration') as Record<string, unknown>}
            onSet={(k, v) => setPatch((x) => ({ ...x, envs: { ...x.envs, [sel]: { ...(x.envs[sel] ?? {}), [k]: v } } }))}
            onRestore={(k) => setPatch((x) => ({ ...x, envs: { ...x.envs, [sel]: without(x.envs[sel] ?? {}, k) } }))} />
          <h3 className="m-h3">Narrações</h3>
          <Fields nar={nar} defs={(Object.keys(VARIANT_LABEL) as VariantKey[]).map((k) => [k, VARIANT_LABEL[k], 'area'] as FieldDef)} value={env.narration as Record<string, unknown>} patched={(ep.narration ?? {}) as Record<string, unknown>}
            onSet={(k, v) => setPatch((x) => ({ ...x, envs: { ...x.envs, [sel]: { ...(x.envs[sel] ?? {}), narration: { ...(x.envs[sel]?.narration ?? {}), [k]: v } } } }))}
            onRestore={(k) => setPatch((x) => ({ ...x, envs: { ...x.envs, [sel]: { ...(x.envs[sel] ?? {}), narration: without(x.envs[sel]?.narration ?? {}, k) } } }))} />
          <h3 className="m-h3">Objetos</h3>
          <div className="row wrap">
            <select value={obj} onChange={(e) => setObj(e.target.value)} aria-label="Objeto">
              <option value="">Escolha um objeto…</option>
              {env.objects.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
            </select>
            <button className="m-tbtn" onClick={addObj}><Plus size={14} /> Novo objeto</button>
            {o && p.objects[obj] && <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, objects: without(x.objects, obj) }))}><RotateCcw size={14} /> Restaurar objeto</button>}
          </div>
          {o && (
            <Fields nar={nar} defs={OBJ_FIELDS} value={o as unknown as Record<string, unknown>} patched={(p.objects[obj] ?? {}) as Record<string, unknown>}
              onSet={(k, v) => setPatch((x) => ({ ...x, objects: { ...x.objects, [obj]: { ...(x.objects[obj] ?? {}), [k]: v } } }))}
              onRestore={(k) => setPatch((x) => ({ ...x, objects: { ...x.objects, [obj]: without(x.objects[obj] ?? {}, k) } }))} />
          )}
        </>
      )}
    </section>
  );
}

function NpcEditor({ ctx, nar, setPatch }: { ctx: MasterCtx; nar: Nar; setPatch: SP }) {
  const [sel, setSel] = useState(nar.allNpcIds[0]);
  const [draft, setDraft] = useState<string | null>(null);
  const [name, setName] = useState('');
  const r = nar.routine(sel);
  const text = (r?.stops ?? []).map((s) => `${fmtTime(s.time)} ${s.location}${s.note ? ` ${s.note}` : ''}`).join('\n');
  const save = () => {
    const stops = (draft ?? text).split('\n').map((l) => {
      const m = /^(\S+)\s+(\S+)(?:\s+(.*))?$/.exec(l.trim());
      const t = m ? parseTime(m[1]) : null;
      return m && t != null && nar.env(m[2]) ? { time: t, location: m[2], note: m[3] || undefined } : null;
    });
    if (stops.some((s) => !s)) return toast('Linha inválida: use "17h40 id-do-ambiente nota".', 'erro');
    setPatch((x) => ({ ...x, routines: { ...x.routines, [sel]: (stops as { time: number; location: string; note?: string }[]).sort((a, b) => a.time - b.time) } }));
    setDraft(null);
    toast('Rotina salva.', 'ok');
  };
  return (
    <section className="m-card ed">
      <div className="row wrap">
        <select value={sel} onChange={(e) => { setSel(e.target.value); setDraft(null); }} aria-label="NPC">{nar.allNpcIds.map((n) => <option key={n} value={n}>{nar.npcName(n)}</option>)}</select>
        {nar.n.patch.routines[sel] && <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, routines: without(x.routines, sel) }))}><RotateCcw size={14} /> Restaurar rotina original</button>}
        <button className="m-tbtn" onClick={() => ctx.go('npcs', sel)}>Ficha (falas e textos editáveis)</button>
      </div>
      <label className="m-label wide">Rotina (uma parada por linha: horário id-do-ambiente nota)
        <textarea rows={12} value={draft ?? text} onChange={(e) => setDraft(e.target.value)} />
      </label>
      <p className="tiny muted">Ids: {nar.nv.environments.map((e) => e.id).join(', ')}</p>
      <button className="m-tbtn gold" onClick={save} disabled={draft == null}>Salvar rotina</button>
      <h3 className="m-h3">Novo NPC</h3>
      <div className="row">
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Nome" aria-label="Nome do novo NPC" />
        <button className="m-tbtn" disabled={!name.trim()} onClick={() => { const id = uid('npc'); setPatch((x) => ({ ...x, newNpcs: [...x.newNpcs, { id, name: name.trim(), occupation: '', notes: '' }], routines: { ...x.routines, [id]: [{ time: 1060, location: nar.n.currentEnv }] } })); setName(''); setSel(id); }}><Plus size={14} /> Criar</button>
      </div>
      {nar.n.patch.newNpcs.map((n) => (
        <div key={n.id} className="row">
          <input value={n.name} onChange={(e) => setPatch((x) => ({ ...x, newNpcs: x.newNpcs.map((y) => (y.id === n.id ? { ...y, name: e.target.value } : y)) }))} aria-label="Nome" />
          <input value={n.notes} onChange={(e) => setPatch((x) => ({ ...x, newNpcs: x.newNpcs.map((y) => (y.id === n.id ? { ...y, notes: e.target.value } : y)) }))} placeholder="Notas" aria-label="Notas" />
          <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, newNpcs: x.newNpcs.filter((y) => y.id !== n.id), routines: without(x.routines, n.id) }))}>Excluir</button>
        </div>
      ))}
    </section>
  );
}

function ClueEditor({ nar, setPatch }: { nar: Nar; setPatch: SP }) {
  const [sel, setSel] = useState(nar.nv.clues[0]?.id ?? '');
  const c = nar.nv.clues.find((x) => x.id === sel);
  const add = () => {
    const id = `E${String(nar.nv.clues.length + 1).padStart(2, '0')}`;
    const nc: ClueDef = { id, name: 'Nova pista', description: '', location: nar.n.currentEnv, cycle: '01+', alternatives: [], reveals: '', related: [], masterOnly: '', finals: '', mysteries: [] };
    setPatch((x) => ({ ...x, newClues: [...x.newClues, nc] }));
    setSel(id);
  };
  return (
    <section className="m-card ed">
      <div className="row wrap">
        <select value={sel} onChange={(e) => setSel(e.target.value)} aria-label="Pista">{nar.nv.clues.map((x) => <option key={x.id} value={x.id}>{x.id} — {x.name}</option>)}</select>
        <button className="m-tbtn" onClick={add}><Plus size={14} /> Nova pista</button>
        {nar.n.patch.clues[sel] && <button className="m-tbtn" onClick={() => setPatch((x) => ({ ...x, clues: without(x.clues, sel) }))}><RotateCcw size={14} /> Restaurar original</button>}
      </div>
      {c && (
        <Fields nar={nar} defs={CLUE_FIELDS} value={c as unknown as Record<string, unknown>} patched={(nar.n.patch.clues[sel] ?? {}) as Record<string, unknown>}
          onSet={(k, v) => setPatch((x) => ({ ...x, clues: { ...x.clues, [sel]: { ...(x.clues[sel] ?? {}), [k]: v } } }))}
          onRestore={(k) => setPatch((x) => ({ ...x, clues: { ...x.clues, [sel]: without(x.clues[sel] ?? {}, k) } }))} />
      )}
    </section>
  );
}

function FileTab({ ctx, nar }: { ctx: MasterCtx; nar: Nar }) {
  const exportJson = () => downloadText(`narrativa-editada-${new Date().toISOString().slice(0, 10)}.json`, JSON.stringify({ kind: 'vdc-narrativa', v: 1, patch: nar.n.patch, customCycles: nar.n.customCycles }, null, 2));
  const importJson = async (f: File | undefined) => {
    if (!f) return;
    try {
      const data = JSON.parse(await readFileText(f)) as { kind?: string; patch?: unknown; customCycles?: unknown };
      if (data.kind !== 'vdc-narrativa' || typeof data.patch !== 'object') throw new Error('formato');
      const patch = migratePatch(data.patch);
      const customCycles = Array.isArray(data.customCycles) ? (data.customCycles as typeof nar.n.customCycles).filter((c) => typeof c?.cycle === 'number' && c.cycle > MAIN_CYCLES) : [];
      nar.setNar((x) => ({ ...x, patch, customCycles }));
      ctx.log('Edições narrativas importadas');
      toast('Edições importadas.', 'ok');
    } catch {
      toast('Arquivo inválido.', 'erro');
    }
  };
  return (
    <section className="m-card ed">
      <p>Exporte as edições narrativas para guardar ou levar para outro computador. O backup completo do painel (em Configurações) também inclui estas edições.</p>
      <div className="row wrap">
        <button className="m-tbtn gold" onClick={exportJson}><Download size={14} /> Exportar edições (JSON)</button>
        <label className="m-tbtn"><Upload size={14} /> Importar edições<input type="file" accept="application/json,.json" hidden onChange={(e) => importJson(e.target.files?.[0])} /></label>
        <button className="m-tbtn" onClick={() => { if (window.confirm('Descartar TODAS as edições narrativas e voltar ao conteúdo original?')) { nar.setNar((x) => ({ ...x, patch: migratePatch(null) })); toast('Conteúdo original restaurado.', 'ok'); } }}><RotateCcw size={14} /> Restaurar tudo ao original</button>
      </div>
    </section>
  );
}
