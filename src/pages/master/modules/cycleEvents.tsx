// Acontecimentos do ciclo: cronologia com cores, bastidores e status. Só no painel do mestre.
// Não avança o relógio; marcar status usa o mesmo registro de "Conduzir sessão".
import { useEffect, useMemo, useState } from 'react';
import { Eye } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { HappeningStatus } from '../../../types/narrative';
import { useNar, STATUS_LABEL } from '../narrative/useNar';
import { fmtTime } from '../../../utils/time';
import { subscribeTokens, type TokenRow } from '../../../services/maptokens';
import { mapLocations } from '../../../content/shared/map';
import { placeAt } from '../../../features/map/MapView';

type Kind = 'obrigatorio' | 'impedivel' | 'oportunidade';
const KIND_LABEL: Record<Kind, string> = { obrigatorio: 'Obrigatório', impedivel: 'Pode ser impedido/alterado', oportunidade: 'Oportunidade narrativa' };
const KIND: Record<string, Kind> = {
  'h-chegada': 'obrigatorio', 'h-tacas': 'obrigatorio', 'h-oscilacao': 'obrigatorio', 'h-tempestade': 'obrigatorio', 'h-arvore': 'obrigatorio',
  'h-som': 'obrigatorio', 'h-relogios': 'obrigatorio', 'h-transmissao': 'obrigatorio', 'h-silencio': 'obrigatorio', 'h-morte': 'obrigatorio',
  'h-checkin': 'impedivel', 'h-chales': 'impedivel', 'h-ligacao': 'impedivel', 'h-mauro-desce': 'impedivel', 'h-apagao': 'impedivel',
  'h-sinuca': 'oportunidade', 'h-foto': 'oportunidade', 'h-radio-mauro': 'oportunidade', 'h-jantar': 'oportunidade', 'h-amigo': 'oportunidade',
};
const OFFSCREEN: Record<string, string> = {
  'h-oscilacao': 'As luzes oscilam em toda a pousada, com ou sem agentes por perto.',
  'h-tempestade': 'A tempestade aperta para todos; quem estiver fora se molha e escuta os trovões.',
  'h-ligacao': 'O telefone da recepção toca; se ninguém atender, Lívia ou Beatriz atendem e comentam depois.',
  'h-mauro-desce': 'Mauro vai sozinho à casa de máquinas e começa a sequência do estabilizador (ver itens de Mauro abaixo).',
  'h-arvore': 'A árvore cai na estrada; Osvaldo tenta tirá-la sozinho com a caminhonete e demora mais.',
  'h-apagao': 'Se o estabilizador foi destruído, a energia cai; os agentes percebem onde estiverem.',
  'h-som': 'O som subterrâneo é ouvido em toda a propriedade.',
};

// Sequência intermediária de Mauro (verdade oficial, ciclo 02+). Horários editáveis na lore.
const MAURO = [
  { id: 'm-2204', time: 22 * 60 + 4, title: 'Mauro verifica o gerador', text: 'Mauro entra na casa de máquinas e confere o gerador auxiliar.' },
  { id: 'm-2212', time: 22 * 60 + 12, title: 'Mauro recebe uma transmissão de rádio', text: 'O receptor de Mauro capta uma transmissão — uma versão anterior dele mesmo.' },
  { id: 'm-2219', time: 22 * 60 + 19, title: 'Mauro examina o estabilizador', text: 'Ele tenta entender por que o estabilizador consome tanta energia.' },
  { id: 'm-2236', time: 22 * 60 + 36, title: 'Mauro recebe um aviso de perigo', text: 'Nova transmissão: um aviso sobre o perigo. Mauro decide agir.' },
  { id: 'm-2243', time: 22 * 60 + 43, title: 'Mauro pode destruir o estabilizador', text: 'Tenta desligar; como continua funcionando, destrói o equipamento. Isso remove parte da contenção.' },
  { id: 'm-2244', time: 22 * 60 + 44, title: 'Deslocamento temporal de Mauro', text: 'Se o estabilizador foi destruído, uma distorção leva Mauro à sala de observação (repetição de 43 s).' },
];

export interface CycleEventsState { mauroEv: Record<string, HappeningStatus>; phone: { position: string; state: string }; phoneLog: { id: string; time: string; text: string; captured: boolean; revealed: boolean }[]; branch: string }

type Row = { id: string; time: number; title: string; kind: Kind; offscreen: boolean; status: HappeningStatus; location?: string; npcs: string[]; narration?: string; lines?: { npc: string; text: string }[]; consequences?: string; secret?: string; clues: string[]; ifNobody?: string; mauro?: boolean; changes?: string[] };

export function CycleEvents({ ctx, st, setSt }: { ctx: MasterCtx; st: CycleEventsState; setSt: (f: (s: CycleEventsState) => CycleEventsState) => void }) {
  const nar = useNar(ctx);
  const now = ctx.ms.time;
  const [open, setOpen] = useState<string | null>(null);
  const [tokens, setTokens] = useState<TokenRow[]>([]);
  useEffect(() => subscribeTokens('mestre', (r) => setTokens(r)), []);

  // Situação de Mauro: intervenções (ramificação), posição manual no mapa ou em NPCs e rotinas.
  const mauroTok = tokens.find((t) => t.id === 'npc:Mauro Becker');
  const mauroPlace = mauroTok ? placeAt(mapLocations, mauroTok.x, mauroTok.y)?.name ?? 'área externa' : null;
  const mauroManual = ctx.ms.nar.npcManual.mauro?.location ?? null;
  const mauroWarn = st.branch === 'C' ? 'Ramificação C: Mauro foi impedido de sair — a sequência não acontece.'
    : st.branch === 'E' ? 'Ramificação E: Mauro colabora com os agentes — a destruição só ocorre se algo mudar.'
    : st.branch === 'B' ? 'Ramificação B: um agente acompanha Mauro — pode impedir a destruição.'
    : mauroTok && mauroPlace !== 'Casa de máquinas' ? `Mauro foi posicionado manualmente em ${mauroPlace} — confira antes de aplicar a sequência.`
    : mauroManual && mauroManual !== 'casa-maquinas' ? `Mauro está com posição manual (${nar.envName(mauroManual)}).` : '';
  const [filter, setFilter] = useState('all');
  const eventKey = (id: string) => ctx.ms.cycle === 2 ? id : ctx.ms.cycle + ':' + id;
  const recording = st.phone.state === 'Gravando' && !!st.phone.position.trim();

  const rows: Row[] = useMemo(() => {
    const base: Row[] = nar.list.map((h) => ({
      id: h.id, time: h.time, title: h.title, kind: KIND[h.id] ?? (h.irreversible ? 'obrigatorio' : 'impedivel'), offscreen: !!OFFSCREEN[h.id],
      status: nar.status(h), location: h.location, npcs: h.npcs, narration: h.narration, lines: h.lines, consequences: h.consequences, secret: h.secret,
      clues: h.objects ?? [], ifNobody: OFFSCREEN[h.id], changes: h.changes,
    }));
    const extra: Row[] = ctx.ms.cycle >= 2 ? MAURO.map((m) => ({ id: m.id, time: m.time, title: m.title, kind: 'impedivel', offscreen: true, status: st.mauroEv[ctx.ms.cycle === 2 ? m.id : ctx.ms.cycle + ':' + m.id] ?? 'pendente', location: 'casa-maquinas', npcs: ['mauro'], narration: m.text, clues: [], ifNobody: m.text, mauro: true })) : [];
    return [...base, ...extra].sort((a, b) => a.time - b.time);
  }, [nar, st.mauroEv, ctx.ms.cycle]);

  const resolved = (s: HappeningStatus) => s !== 'pendente' && s !== 'acontecendo' && s !== 'adiado';
  const next = rows.find((r) => r.time >= now && !resolved(r.status));
  const overdue = rows.filter((r) => r.time < now && !resolved(r.status));

  const setStatus = (r: Row, s: HappeningStatus) => {
    if (r.mauro) { setSt((x) => ({ ...x, mauroEv: { ...x.mauroEv, [eventKey(r.id)]: s } })); ctx.log(`${r.title} (${fmtTime(r.time)}): ${STATUS_LABEL[s]}`); return; }
    const h = nar.list.find((x) => x.id === r.id);
    if (h) nar.setStatus(h, s);
  };
  const toPhone = (r: Row) => setSt((x) => ({ ...x, phoneLog: [...x.phoneLog, { id: crypto.randomUUID(), time: fmtTime(r.time), text: r.title, captured: true, revealed: false }] }));

  return (
    <section className="m-card cyc">
      <header className="cyc-head">
        <h2 className="m-h2">Acontecimentos do ciclo</h2>
        <p><strong>Agora: {fmtTime(now)}</strong>{next ? <> · Próximo: <strong>{next.title}</strong> às {fmtTime(next.time)} (em {next.time - now} min)</> : ' · nada pendente à frente'}</p>
        {overdue.length > 0 && <p className="cyc-overdue">⚠ {overdue.length} acontecimento(s) vencido(s) sem resolução.</p>}
        <p className="tiny cyc-legend"><span className="cyc-dot obrigatorio" /> obrigatório <span className="cyc-dot impedivel" /> pode ser impedido/alterado <span className="cyc-dot oportunidade" /> oportunidade <Eye size={12} /> acontece nos bastidores</p>
      </header>
      <div className="row wrap">
        {[['now','Agora'],['15','Próx. 15 min'],['soon','Próxima hora'],['req','Obrigatórios'],['off','Bastidores'],['late','Atrasados'],['all','Todos']].map(([id,label]) =>
          <button key={id} className={filter === id ? 'm-tbtn gold' : 'm-tbtn'} aria-pressed={filter === id} onClick={() => setFilter(id)}>{label}</button>)}
      </div>
      {filter === 'late' && overdue.length > 1 && (
        <button className="m-tbtn" onClick={() => { if (confirm(`Marcar ${overdue.length} acontecimentos vencidos como "ignorado"? (nada destrutivo acontece)`)) overdue.forEach((r) => setStatus(r, 'ignorado')); }}>Resolver todos os vencidos como ignorados</button>
      )}
      <ol className="cyc-list">
        {rows.filter(r => filter === 'all' || (!resolved(r.status) && (
          filter === 'now' ? Math.abs(r.time - now) <= 10 :
          filter === '15' ? r.time >= now && r.time <= now + 15 :
          filter === 'req' ? r.kind === 'obrigatorio' :
          filter === 'soon' ? r.time >= now && r.time <= now + 60 :
          filter === 'off' ? r.offscreen : r.time < now
        ))).map((r) => {
          const isNext = r === next;
          const late = r.time < now && !resolved(r.status);
          const done = r.status === 'concluido';
          return (
            <li key={r.id} className={`cyc-item ${r.kind} ${isNext ? 'next' : ''} ${late ? 'late' : ''} ${resolved(r.status) ? 'resolved' : ''}`}>
              <div className="cyc-row">
                <input type="checkbox" checked={done} onChange={(e) => setStatus(r, e.target.checked ? 'concluido' : 'pendente')} aria-label={`Marcar ${r.title} como ocorrido`} />
                <button className="cyc-title" onClick={() => setOpen(open === r.id ? null : r.id)}>
                  <span className="cyc-time">{fmtTime(r.time)}</span> {r.offscreen && <Eye size={13} aria-label="bastidores" />} {r.title}
                  {r.status !== 'pendente' && !done && <span className="tag tiny">{STATUS_LABEL[r.status]}</span>}
                  {isNext && <span className="tag tiny ok">próximo</span>}
                  {late && <span className="tag tiny warn">vencido</span>}
                </button>
                <select value={r.status} onChange={(e) => setStatus(r, e.target.value as HappeningStatus)} aria-label="Situação">
                  {(Object.keys(STATUS_LABEL) as HappeningStatus[]).map((s) => <option key={s} value={s}>{STATUS_LABEL[s]}</option>)}
                </select>
              </div>
              {open === r.id && (
                <div className="cyc-body">
                  <p className="tiny">{KIND_LABEL[r.kind]}{r.location ? ` · ${nar.envName(r.location)}` : ''}{r.npcs.length ? ` · NPCs: ${r.npcs.map(nar.npcName).join(', ')}` : ''}</p>
                  {r.changes && r.changes.length > 0 && <p className="cont-tag">NESTE CICLO</p>}
                  {r.changes?.map((c, i) => <p key={i}>{c}</p>)}
                  {r.narration && <><p className="cont-tag">NARRAÇÃO</p><div className="cont-narr">{r.narration}</div></>}
                  {r.lines && r.lines.length > 0 && <><p className="cont-tag">FALAS</p>{r.lines.map((l, i) => <p key={i} className="cont-line"><strong>{nar.npcName(l.npc)}:</strong> “{l.text}”</p>)}</>}
                  {r.consequences && <><p className="cont-tag">CONSEQUÊNCIAS</p><p>{r.consequences}</p></>}
                  {r.clues.length > 0 && <><p className="cont-tag">OBJETOS / PISTAS</p><p>{r.clues.join(' · ')}</p></>}
                  {r.secret && <><p className="cont-tag secret">SEGREDO</p><p>{r.secret}</p></>}
                  {r.ifNobody && <><p className="cont-tag">SE NINGUÉM ESTIVER PRESENTE</p><p>{r.ifNobody}</p></>}
                  {(r.mauro || r.id === 'h-mauro-desce' || r.id === 'h-apagao') && (
                    <>
                      {mauroWarn && <p className="cyc-overdue">{mauroWarn}</p>}
                      <p className="cont-tag">CELULAR DE SALLES</p>
                      <p>{recording ? `Gravando em: ${st.phone.position}. Se o acontecimento ocorrer no campo de visão, registre-o.` : 'O celular não está gravando (ou a posição não foi definida) — nada é registrado.'}</p>
                      {recording && <button className="m-tbtn" onClick={() => toPhone(r)}>Registrar na gravação</button>}
                    </>
                  )}
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </section>
  );
}
