// Continuar campanha: tudo o que o mestre precisa para retomar o ciclo 02 numa tela só.
import { useEffect, useMemo, useState } from 'react';
import { BookOpen, Pause, Play, RotateCcw, Send, SkipForward } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { RetomadaScene } from '../../../types/narrative';
import { usePersistent } from '../../../hooks/usePersistent';
import { fmtTime, cycleLabel } from '../../../utils/time';
import { mesaEnabled } from '../../../services/mesa';
import { openConversation, sendMessage } from '../../../services/chat';
import { toast } from '../../../components/ui';
import { readFileText } from '../../../utils/download';
import { migrateMasterState } from '../masterState';
import { autoSnapshot } from '../../../services/backup';

type SceneStatus = 'pendente' | 'em andamento' | 'normal' | 'interferiram' | 'fora de cena' | 'adiada' | 'cancelada';
interface ContState {
  positions: Record<string, { where: string; doing: string }>;
  scenes: Record<string, SceneStatus>;
  notes: Record<string, string>;
  keysDelivered: boolean;
  branch: string;
  phone: { position: string; mode: string; state: string; startedAt: string; view: string; anomaly: boolean; released: boolean };
  phoneLog: { id: string; time: string; text: string; captured: boolean; revealed: boolean }[];
  loop: { active: boolean; observed: number; notes: string; attempts: string };
  possession: Record<string, string>;
}
const init = (): ContState => ({
  positions: {}, scenes: {}, notes: {}, keysDelivered: false, branch: '',
  phone: { position: '', mode: 'Vídeo e áudio', state: 'Preparando gravação', startedAt: '', view: '', anomaly: false, released: false },
  phoneLog: [], loop: { active: false, observed: 0, notes: '', attempts: '' }, possession: {},
});

const STATUS: SceneStatus[] = ['pendente', 'em andamento', 'normal', 'interferiram', 'fora de cena', 'adiada', 'cancelada'];

function Scene({ sc, reading, st, setSt, extra }: { sc: RetomadaScene; reading: boolean; st: ContState; setSt: (f: (s: ContState) => ContState) => void; extra?: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  return (
    <section className={`m-card cont-scene ${open ? 'open' : ''}`}>
      <header className="row wrap" style={{ justifyContent: 'space-between' }}>
        <button className="cont-scene-title" onClick={() => setOpen((x) => !x)}><strong>{sc.title}</strong> <span className="tiny muted">· {sc.place}</span></button>
        {!reading && (
          <select value={st.scenes[sc.id] ?? 'pendente'} onChange={(e) => setSt((s) => ({ ...s, scenes: { ...s.scenes, [sc.id]: e.target.value as SceneStatus } }))} aria-label={`Situação da ${sc.title}`}>
            {STATUS.map((x) => <option key={x} value={x}>{x}</option>)}
          </select>
        )}
      </header>
      {open && (
        <div className="cont-body">
          {sc.narration && <><p className="cont-tag">NARRAÇÃO</p><div className="cont-narr">{sc.narration}</div></>}
          {sc.dialogues && <><p className="cont-tag">DIÁLOGOS</p>{sc.dialogues.map((d, i) => <p key={i} className="cont-line"><strong>{d.who}:</strong> “{d.line}”</p>)}</>}
          {!reading && (
            <>
              {sc.actions && <><p className="cont-tag">INTERAÇÕES</p><ul>{sc.actions.map((a) => <li key={a}>{a}</li>)}</ul></>}
              {sc.options && <><p className="cont-tag">AÇÕES DO MESTRE</p><ul>{sc.options.map((a) => <li key={a}>{a}</li>)}</ul></>}
              {sc.tests && <><p className="cont-tag">TESTES</p><ul>{sc.tests.map((a) => <li key={a}>{a}</li>)}</ul></>}
              {sc.secrets && <><p className="cont-tag secret">SEGREDOS</p><ul>{sc.secrets.map((a) => <li key={a}>{a}</li>)}</ul></>}
              {sc.previous && <><p className="cont-tag">NO CICLO ANTERIOR</p><ul>{sc.previous.map((a) => <li key={a}>{a}</li>)}</ul></>}
              {sc.now && <><p className="cont-tag">NESTE CICLO</p><ul>{sc.now.map((a) => <li key={a}>{a}</li>)}</ul></>}
              {sc.optional && <><p className="cont-tag">OPCIONAL (não acontece sozinho)</p><ul>{sc.optional.map((a) => <li key={a}>{a}</li>)}</ul></>}
              {extra}
              <textarea className="cont-notes" rows={2} placeholder="Anotações desta cena (o que os jogadores fizeram)…" value={st.notes[sc.id] ?? ''} onChange={(e) => setSt((s) => ({ ...s, notes: { ...s.notes, [sc.id]: e.target.value } }))} />
            </>
          )}
        </div>
      )}
    </section>
  );
}

function LoopTool({ st, setSt, steps, actions }: { st: ContState; setSt: (f: (s: ContState) => ContState) => void; steps: { s: number; text: string }[]; actions: string[] }) {
  const [sec, setSec] = useState(0);
  const [running, setRunning] = useState(false);
  useEffect(() => {
    if (!running) return;
    const t = setInterval(() => setSec((x) => {
      if (x >= 43) { setSt((s) => ({ ...s, loop: { ...s.loop, observed: s.loop.observed + 1 } })); return 0; }
      return x + 1;
    }), 1000);
    return () => clearInterval(t);
  }, [running, setSt]);
  const cur = [...steps].reverse().find((x) => x.s <= sec) ?? steps[0];
  return (
    <section className="m-card">
      <h2 className="m-h2">Sala de observação — repetição de 43 s (Mauro)</h2>
      <label className="tiny"><input type="checkbox" checked={st.loop.active} onChange={(e) => setSt((s) => ({ ...s, loop: { ...s.loop, active: e.target.checked } }))} /> Mauro está preso nesta repetição (estado ativo)</label>
      <p className="loop-clock" aria-live="polite">{String(sec).padStart(2, '0')}s</p>
      <p className="cont-narr">{cur.text}</p>
      <input type="range" min={0} max={43} value={sec} onChange={(e) => setSec(Number(e.target.value))} aria-label="Momento da repetição" style={{ width: '100%' }} />
      <div className="row wrap">
        <button className="m-tbtn gold" onClick={() => setRunning((x) => !x)}>{running ? <><Pause size={14} /> Pausar</> : <><Play size={14} /> Iniciar / retomar</>}</button>
        <button className="m-tbtn" onClick={() => setSec((x) => Math.min(43, (steps.find((y) => y.s > x)?.s ?? 43)))}><SkipForward size={14} /> Próximo momento</button>
        <button className="m-tbtn" onClick={() => { setSec(0); setSt((s) => ({ ...s, loop: { ...s.loop, observed: s.loop.observed + 1 } })); }}><RotateCcw size={14} /> Reiniciar repetição</button>
        <span className="tiny">Repetições observadas: <strong>{st.loop.observed}</strong></span>
        <button className="m-tbtn" onClick={() => setSt((s) => ({ ...s, loop: { ...s.loop, observed: 0 } }))}>zerar</button>
      </div>
      <p className="tiny muted">O contador é só um apoio: os jogadores não precisam decidir em 43 s reais. Não tem relação com o ciclo principal de 6h19.</p>
      <p className="cont-tag">O QUE OS AGENTES PODEM TENTAR</p>
      <ul>{actions.map((a) => <li key={a}>{a}</li>)}</ul>
      <textarea className="cont-notes" rows={2} placeholder="Tentativas de intervenção…" value={st.loop.attempts} onChange={(e) => setSt((s) => ({ ...s, loop: { ...s.loop, attempts: e.target.value } }))} />
    </section>
  );
}

export function ContinueModule(ctx: MasterCtx) {
  const r = ctx.vault.narrative.retomada;
  const [st, setSt] = usePersistent<ContState>('mestre', 'retomada', init, (raw) => ({ ...init(), ...(raw as Partial<ContState>) }));
  const [reading, setReading] = useState(false);
  const [font, setFont] = useState(1);
  const [logText, setLogText] = useState('');
  const pos = useMemo(() => r?.positions.map((p) => ({ ...p, ...(st.positions[p.who] ?? {}) })) ?? [], [r, st.positions]);
  if (!r) return <div className="m-page"><p>Conteúdo de retomada indisponível.</p></div>;

  async function leroyMsg() {
    if (!mesaEnabled) return toast('Mesa ao vivo desligada.', 'erro');
    if (!confirm('Enviar como Leroy para Salles, Caio, Agnes e Kim: “Tô com as chaves dos quartos. Onde vocês se enfiaram?”')) return;
    try {
      const cid = await openConversation('grupo', ['j1', 'j3', 'j4', 'j5'], null, 'Agentes', true);
      await sendMessage(cid, 'Tô com as chaves dos quartos. Onde vocês se enfiaram?', { asKind: 'npc', asName: 'Leroy Zuch' });
      toast('Mensagem enviada como Leroy.', 'ok');
      ctx.log('Leroy avisou o grupo sobre as chaves');
    } catch (e) { toast(e instanceof Error ? e.message : 'Falha ao enviar', 'erro'); }
  }
  const setPhone = (patch: Partial<ContState['phone']>) => setSt((s) => ({ ...s, phone: { ...s.phone, ...patch } }));

  return (
    <div className="m-page cont" style={{ fontSize: `${font}em` }}>
      <div className="row wrap" style={{ justifyContent: 'space-between' }}>
        <h1 className="m-h1">Continuar campanha</h1>
        <div className="row wrap">
          <button className={`m-tbtn ${reading ? 'gold' : ''}`} onClick={() => setReading((x) => !x)}><BookOpen size={14} /> Modo leitura {reading ? '(ligado)' : ''}</button>
          <label className="m-tbtn" title="Carrega um arquivo sessao-mestre-AAAA-MM-DD.json">
            Importar progresso (JSON)
            <input type="file" accept="application/json" hidden onChange={async (e) => {
              const f = e.target.files?.[0];
              e.target.value = '';
              if (!f) return;
              try {
                const data = JSON.parse(await readFileText(f));
                if (data.app !== 'vale-do-cedro' || !data.state) throw new Error('formato');
                const next = migrateMasterState(data.state);
                if (!confirm(`Carregar este progresso (Ciclo ${String(next.cycle).padStart(2, '0')} · ${fmtTime(next.time)})? O estado atual do painel será substituído. Uma cópia do estado atual fica guardada no histórico de backups.`)) return;
                autoSnapshot('antes de importar progresso');
                ctx.setMs(next);
                toast('Progresso importado.', 'ok');
              } catch { toast('Arquivo inválido: use o “Exportar progresso (JSON)” do painel.', 'erro'); }
            }} />
          </label>
          <button className="m-tbtn" onClick={() => setFont((f) => Math.max(0.85, f - 0.1))} aria-label="Diminuir fonte">A−</button>
          <button className="m-tbtn" onClick={() => setFont((f) => Math.min(1.6, f + 0.1))} aria-label="Aumentar fonte">A+</button>
        </div>
      </div>
      <p className="muted">Estado salvo: <strong>{cycleLabel(ctx.ms.cycle)}</strong> · <strong>{fmtTime(ctx.ms.time)}</strong>. Nada nesta tela muda o horário ou envia algo sozinho. {reading && 'Modo leitura: só narração e diálogos.'}</p>

      {!reading && (
        <section className="m-card">
          <h2 className="m-h2">Onde está cada um (edite se mudou)</h2>
          <table className="m-table">
            <tbody>
              {pos.map((p) => (
                <tr key={p.who}>
                  <td><strong>{p.who}</strong></td>
                  <td><input value={p.where} onChange={(e) => setSt((s) => ({ ...s, positions: { ...s.positions, [p.who]: { where: e.target.value, doing: p.doing } } }))} aria-label={`Local de ${p.who}`} /></td>
                  <td><input value={p.doing} onChange={(e) => setSt((s) => ({ ...s, positions: { ...s.positions, [p.who]: { where: p.where, doing: e.target.value } } }))} aria-label={`Atividade de ${p.who}`} style={{ width: '100%' }} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {r.scenes.map((sc) => (
        <Scene key={sc.id} sc={sc} reading={reading} st={st} setSt={setSt} extra={sc.id === 'D' ? (
          <div className="row wrap">
            <label className="tiny"><input type="checkbox" checked={st.keysDelivered} onChange={(e) => setSt((s) => ({ ...s, keysDelivered: e.target.checked }))} /> Leroy recebeu as chaves dos chalés 01–03</label>
            <button className="m-tbtn" onClick={leroyMsg}><Send size={14} /> Enviar a mensagem opcional como Leroy…</button>
          </div>
        ) : undefined} />
      ))}

      {!reading && (
        <>
          <section className="m-card">
            <h2 className="m-h2">Celular de Salles (casa de máquinas · ciclo 02)</h2>
            <div className="row wrap">
              <label className="field"><span>Posição</span><input value={st.phone.position} onChange={(e) => setPhone({ position: e.target.value })} placeholder="a confirmar (prateleira, atrás do gerador…)" /></label>
              <label className="field"><span>Campo de visão</span><input value={st.phone.view} onChange={(e) => setPhone({ view: e.target.value })} placeholder="o que aparece no vídeo" /></label>
              <label className="field"><span>Tipo</span><select value={st.phone.mode} onChange={(e) => setPhone({ mode: e.target.value })}><option>Vídeo e áudio</option><option>Só áudio</option></select></label>
              <label className="field"><span>Estado</span><select value={st.phone.state} onChange={(e) => setPhone({ state: e.target.value })}>{['Preparando gravação', 'Gravando', 'Desligado', 'Recuperado', 'Danificado', 'Desaparecido'].map((x) => <option key={x}>{x}</option>)}</select></label>
              <label className="field"><span>Começou a gravar às</span><input value={st.phone.startedAt} onChange={(e) => setPhone({ startedAt: e.target.value })} placeholder={fmtTime(ctx.ms.time)} /></label>
            </div>
            <p className="tiny muted">Registre só o que realmente aconteceu diante do aparelho. “Captado” = o celular conseguiu registrar (posição e campo de visão). “Revelar” = você decidiu mostrar ao Salles.</p>
            <div className="row">
              <input value={logText} onChange={(e) => setLogText(e.target.value)} placeholder="ex.: Mauro entra e vai direto ao painel" style={{ flex: 1 }} />
              <button className="m-tbtn" onClick={() => { if (!logText.trim()) return; setSt((s) => ({ ...s, phoneLog: [...s.phoneLog, { id: crypto.randomUUID(), time: fmtTime(ctx.ms.time), text: logText.trim(), captured: true, revealed: false }] })); setLogText(''); }}>Registrar às {fmtTime(ctx.ms.time)}</button>
            </div>
            <ul className="phone-log">
              {st.phoneLog.map((l) => (
                <li key={l.id}>
                  <strong>{l.time}</strong> — {l.text}
                  <label className="tiny"><input type="checkbox" checked={l.captured} onChange={(e) => setSt((s) => ({ ...s, phoneLog: s.phoneLog.map((x) => (x.id === l.id ? { ...x, captured: e.target.checked } : x)) }))} /> captado</label>
                  <label className="tiny"><input type="checkbox" checked={l.revealed} onChange={(e) => setSt((s) => ({ ...s, phoneLog: s.phoneLog.map((x) => (x.id === l.id ? { ...x, revealed: e.target.checked } : x)) }))} /> revelar</label>
                  <button className="m-tbtn" onClick={() => setSt((s) => ({ ...s, phoneLog: s.phoneLog.filter((x) => x.id !== l.id) }))}>remover</button>
                </li>
              ))}
            </ul>
            <label className="tiny"><input type="checkbox" checked={st.phone.anomaly} onChange={(e) => setPhone({ anomaly: e.target.checked })} /> Anomalia opcional: o arquivo tem duração incompatível e fragmentos de ciclos anteriores (não confirmada)</label>
            {st.phoneLog.some((l) => l.captured && l.revealed) && (
              <details><summary className="tiny">Texto para mostrar ao Salles (só itens captados e revelados)</summary>
                <pre className="cont-narr">{st.phoneLog.filter((l) => l.captured && l.revealed).map((l) => `${l.time} — ${l.text}`).join('\n')}</pre>
              </details>
            )}
          </section>

          <section className="m-card">
            <h2 className="m-h2">Mauro — rotina sugerida no ciclo 02 (nada é automático)</h2>
            <table className="m-table"><tbody>{r.mauroRoutine.map((x) => <tr key={x.time}><td><strong>{x.time}</strong></td><td>{x.place}</td><td className="tiny">{x.note}</td></tr>)}</tbody></table>
            <p className="cont-tag">RAMIFICAÇÕES DA CASA DE MÁQUINAS</p>
            {r.branches.map((b) => (
              <label key={b.id} className="cont-branch"><input type="radio" name="branch" checked={st.branch === b.id} onChange={() => setSt((s) => ({ ...s, branch: b.id }))} /> <strong>{b.id}. {b.title}</strong> — {b.text}</label>
            ))}
            <button className="m-tbtn" onClick={() => setSt((s) => ({ ...s, branch: '' }))}>Limpar escolha</button>
            <p className="tiny muted">Verdade oficial completa em Mais ferramentas → História completa → “Desaparecimento de Mauro”.</p>
          </section>

          <LoopTool st={st} setSt={setSt} steps={r.loop} actions={r.loopActions} />

          <section className="m-card">
            <h2 className="m-h2">Conhecimento × posse × funcionamento</h2>
            <table className="m-table">
              <thead><tr><th>Quem</th><th>Item</th><th>Conhecimento</th><th>Posse</th><th>Estado</th></tr></thead>
              <tbody>
                {r.possession.map((p) => {
                  const k = `${p.who}|${p.item}`;
                  return (
                    <tr key={k}><td>{p.who}</td><td>{p.item}</td><td>{p.knowledge}</td><td>{p.possession}</td>
                      <td><select value={st.possession[k] ?? p.status} onChange={(e) => setSt((s) => ({ ...s, possession: { ...s.possession, [k]: e.target.value } }))}>
                        {[...new Set([p.status, 'Conhecido', 'Localizado', 'Coletado', 'Entregue', 'Emprestado', 'Danificado', 'Funcionando', 'Perdido', 'Reiniciado', 'Preservado entre ciclos'])].map((x) => <option key={x}>{x}</option>)}
                      </select></td></tr>
                  );
                })}
              </tbody>
            </table>
          </section>
        </>
      )}
    </div>
  );
}
