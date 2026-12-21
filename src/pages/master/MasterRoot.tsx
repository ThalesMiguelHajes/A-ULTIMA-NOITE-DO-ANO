import { BackupModule } from './modules/backup';
import { MesaModule } from './modules/mesa';
import { CommsModule } from './modules/comms';
import { CrumbsModule } from './modules/crumbs';
import { StatusModule } from './modules/status';
import { ContinueModule } from './modules/continue';
import { LiveMapModule } from './modules/livemap';
import { PowerModule, PowerStrip } from './modules/power';
import { AoVivoModule } from './modules/aovivo';
import { sendClockAll } from './modules/control';
import { saveMasterSnapshot } from '../../services/cloudsave';
import { followLive, getRole, publishLive, setRole, type DeviceRole, type LiveInfo } from '../../services/masterlive';
import { mesaEnabled, resumeMesa } from '../../services/mesa';
import { useChat } from '../../features/chat/useChat';
import { useEffect, useMemo, useRef, useState, type Dispatch, type ReactNode, type SetStateAction } from 'react';
import { Sigil, type Element } from '../../components/Sigils';
import {
  BookOpen, Calendar, Clapperboard, Compass, Dices, Eye, FileSearch, FlaskConical, Gauge, Ghost, Hourglass, KeyRound, LayoutDashboard, ListChecks,
  LogOut, Map as MapIcon, Menu, MessageSquare, Music, Play, DoorOpen, Split, IdCard, Lock, Target, History, PenLine, ListOrdered, NotebookPen, Radio, Search, Settings, Swords, Users, CassetteTape as Cassette, Maximize2, X, Flag,
  Download,
  Activity,
  CalendarClock,
} from 'lucide-react';
import type { MasterVault } from '../../types';
import { openMasterVault, profilesBundle } from '../../services/vault';
import { usePersistent } from '../../hooks/usePersistent';
import { createMasterState, migrateMasterState, type MasterState } from './masterState';
import { Modal, Spinner, toast } from '../../components/ui';
import { fmtTime } from '../../utils/time';
import { uid } from '../../utils/random';
import { DiceTool, type DiceHost } from '../../features/dice/DiceTool';
import { Overview, StoryModule, GuideModule, ChecklistModule, NotesModule } from './modules/docs';
import { SceneModule, TimelineModule, CyclesModule } from './modules/scenes';
import { LocationsModule, EvidenceModule, TestsModule, AnomaliesModule } from './modules/world';
import { RadioModule, RecordingsModule, SoundboardModule } from './modules/media';
import { EventsModule, MessagesModule, PlayersModule, PreviewModule } from './modules/control';
import { DiceModule, CombatModule, OutcomesModule, SettingsModule } from './modules/session';
import { buildSearchIndex, type SearchHit } from './search';
import { useNar } from './narrative/useNar';
import { NarrativeBar, IntervalReview, EndOfInterval, CycleChange, type PendingTime } from './narrative/TimeFlow';
import { ConductModule, NarrativeTimelineModule, EnvironmentsModule, SecretsModule } from './narrative/ConductPages';
import { NpcRoutinesModule, GroupsModule, CluesModule, ProcedureModule, CharactersModule, CycleHistoryModule } from './narrative/TablePages';
import { NarrativeEditorModule } from './narrative/EditorPage';
import { happeningsBetween } from '../../features/narrative/engine';

export interface MasterCtx {
  vault: MasterVault;
  ms: MasterState;
  setMs: Dispatch<SetStateAction<MasterState>>;
  go: (mod: ModuleKey, focus?: string) => void;
  focus: string | null;
  read: (title: string, text: string) => void;
  txt: (key: string, original: string) => string;
  setOverride: (key: string, value: string | null) => void;
  log: (text: string) => void;
  diceHost: DiceHost;
  /** Pede para mudar o horário: revisa os acontecimentos do intervalo antes. */
  requestTime: (to: number) => void;
}

export type ModuleKey =
  | 'conduzir' | 'ambientes' | 'grupos' | 'pistas' | 'segredos' | 'procedimento' | 'personagens' | 'historico' | 'editor' | 'roteiro'
  | 'visao' | 'historia' | 'guia' | 'cena' | 'linha' | 'ciclos' | 'npcs' | 'locais' | 'evidencias' | 'testes' | 'anomalias' | 'radio' | 'gravacoes'
  | 'efeitos' | 'eventos' | 'mensagens' | 'jogadores' | 'dados' | 'combate' | 'desfechos' | 'anotacoes' | 'checklist' | 'config' | 'preview' | 'mesa' | 'backup' | 'comms' | 'migalhas' | 'status' | 'continuar' | 'mapavivo' | 'energia' | 'aovivo';

const GROUP_ELEMENT: Record<string, Element> = { Mapa: 'conhecimento', Personagens: 'sangue', Comunicação: 'energia', 'Mais ferramentas': 'conhecimento', Conduzir: 'morte', Investigação: 'conhecimento', Roteiro: 'energia', Sessão: 'morte', Controle: 'energia', Consulta: 'conhecimento', Áudio: 'medo', Mesa: 'sangue' };

export const MODULE_NAV: { key: ModuleKey; label: string; icon: typeof BookOpen; group: string }[] = [
  { key: 'aovivo', label: 'Conduzir ao vivo', icon: Play, group: 'Sessão' },
  { key: 'continuar', label: 'Continuar campanha', icon: Flag, group: 'Sessão' },
  { key: 'conduzir', label: 'Conduzir sessão', icon: Play, group: 'Sessão' },
  { key: 'linha', label: 'Linha do tempo', icon: Calendar, group: 'Sessão' },
  { key: 'pistas', label: 'Pistas', icon: Search, group: 'Sessão' },
  { key: 'grupos', label: 'Grupos separados', icon: Split, group: 'Sessão' },
  { key: 'historico', label: 'Histórico de ciclos', icon: History, group: 'Sessão' },
  { key: 'ciclos', label: 'Ciclos (reinício)', icon: Hourglass, group: 'Sessão' },
  { key: 'mapavivo', label: 'Mapa ao vivo', icon: MapIcon, group: 'Mapa' },
  { key: 'energia', label: 'Quadro de energia', icon: Activity, group: 'Mapa' },
  { key: 'locais', label: 'Mapa e locais', icon: MapIcon, group: 'Mapa' },
  { key: 'ambientes', label: 'Ambientes', icon: DoorOpen, group: 'Mapa' },
  { key: 'personagens', label: 'Fichas', icon: IdCard, group: 'Personagens' },
  { key: 'npcs', label: 'NPCs e rotinas', icon: Ghost, group: 'Personagens' },
  { key: 'comms', label: 'Central de comunicações', icon: MessageSquare, group: 'Comunicação' },
  { key: 'migalhas', label: 'Migalhas agendadas', icon: CalendarClock, group: 'Comunicação' },
  { key: 'jogadores', label: 'Liberações (jogadores)', icon: Users, group: 'Comunicação' },
  { key: 'mensagens', label: 'Mensagens individuais', icon: MessageSquare, group: 'Comunicação' },
  { key: 'eventos', label: 'Eventos', icon: KeyRound, group: 'Comunicação' },
  { key: 'status', label: 'Status da mesa', icon: Activity, group: 'Comunicação' },
  { key: 'preview', label: 'Ver como jogador', icon: Eye, group: 'Comunicação' },
  { key: 'mesa', label: 'Mesa de dados', icon: Dices, group: 'Mesa' },
  { key: 'dados', label: 'Rolagem de dados', icon: Dices, group: 'Mesa' },
  { key: 'combate', label: 'Ameaças e combate', icon: Swords, group: 'Mesa' },
  { key: 'testes', label: 'Testes', icon: Gauge, group: 'Mesa' },
  { key: 'desfechos', label: 'Desfechos', icon: Flag, group: 'Mesa' },
  { key: 'anotacoes', label: 'Anotações', icon: NotebookPen, group: 'Mesa' },
  { key: 'efeitos', label: 'Biblioteca de efeitos', icon: Music, group: 'Áudio' },
  { key: 'radio', label: 'Rádio', icon: Radio, group: 'Áudio' },
  { key: 'gravacoes', label: 'Gravações', icon: Cassette, group: 'Áudio' },
  { key: 'historia', label: 'História completa', icon: BookOpen, group: 'Mais ferramentas' },
  { key: 'editor', label: 'Editor narrativo', icon: PenLine, group: 'Mais ferramentas' },
  { key: 'segredos', label: 'Segredos', icon: Lock, group: 'Mais ferramentas' },
  { key: 'procedimento', label: 'Procedimento e finais', icon: Target, group: 'Mais ferramentas' },
  { key: 'guia', label: 'Guia de condução', icon: Compass, group: 'Mais ferramentas' },
  { key: 'visao', label: 'Visão geral', icon: LayoutDashboard, group: 'Mais ferramentas' },
  { key: 'cena', label: 'Cenas do roteiro', icon: Clapperboard, group: 'Mais ferramentas' },
  { key: 'roteiro', label: 'Roteiro das cenas', icon: ListOrdered, group: 'Mais ferramentas' },
  { key: 'evidencias', label: 'Evidências (cartões)', icon: FileSearch, group: 'Mais ferramentas' },
  { key: 'anomalias', label: 'Anomalias', icon: FlaskConical, group: 'Mais ferramentas' },
  { key: 'checklist', label: 'Checklist', icon: ListChecks, group: 'Mais ferramentas' },
  { key: 'backup', label: 'Backup e restauração', icon: Download, group: 'Mais ferramentas' },
  { key: 'config', label: 'Configurações', icon: Settings, group: 'Mais ferramentas' },
];

export default function MasterRoot({ masterKey, onLogout }: { masterKey: string; onLogout: () => void }) {
  const [vault, setVault] = useState<MasterVault | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    openMasterVault(masterKey).then(setVault, () => setFailed(true));
  }, [masterKey]);
  if (failed)
    return (
      <div className="fatal">
        <p>Não foi possível abrir o arquivo do mestre (versão do conteúdo mudou?). Entre novamente.</p>
        <button className="btn btn-gold" onClick={onLogout}>Entrar novamente</button>
      </div>
    );
  if (!vault) return <Spinner label="Abrindo arquivo…" />;
  return <MasterApp vault={vault} onLogout={onLogout} />;
}

function MasterApp({ vault, onLogout }: { vault: MasterVault; onLogout: () => void }) {
  const [ms, setMs] = usePersistent<MasterState>('mestre', 'state', createMasterState, migrateMasterState);
  // Salvamento automático na nuvem (depois de 15 s sem mudanças; e a cada 2 min no máximo)
  const [role, setRoleState] = useState<DeviceRole | null>(() => (mesaEnabled ? getRole() : 'principal'));
  const [live, setLive] = useState<LiveInfo>({ at: null, device: null, error: '' });
  const chooseRole = (r: DeviceRole) => { setRole(r); setRoleState(r); };
  useEffect(() => {
    if (role !== 'principal') return;
    const t = setTimeout(() => void resumeMesa('mestre').then((ok) => ok && saveMasterSnapshot()), 15_000);
    return () => clearTimeout(t);
  }, [ms, role]);
  // Principal: publica o painel ao vivo para os aparelhos auxiliares (a cada 2 s, só se mudou)
  useEffect(() => {
    if (role !== 'principal' || !mesaEnabled) return;
    const t = setInterval(() => void publishLive().catch(() => {}), 2000);
    return () => clearInterval(t);
  }, [role]);
  // Auxiliar: acompanha o principal
  useEffect(() => (role === 'auxiliar' ? followLive(setLive) : undefined), [role]);
  // Aviso quando um jogador escreve (em qualquer tela do painel)
  const chatAll = useChat('mestre', mesaEnabled);
  const seenMsgs = useRef<Set<string> | null>(null);
  useEffect(() => {
    if (!chatAll) return;
    if (seenMsgs.current) {
      for (const m of chatAll.messages) {
        if (seenMsgs.current.has(m.id) || m.created_by === 'mestre') continue;
        const c = chatAll.conversations.find((x) => x.id === m.conversation_id);
        const who = profilesBundle.profiles.find((x) => x.id === m.sender_id)?.characterName.split(' ')[0] ?? m.sender_name;
        toast(c?.kind === 'npc' ? `${who} respondeu a ${c.npc_name}.` : `Nova mensagem de ${who}.`, 'info');
      }
    }
    seenMsgs.current = new Set(chatAll.messages.map((m) => m.id));
  }, [chatAll]);
  const [mod, setMod] = useState<ModuleKey>(() => (sessionStorage.getItem('vdc:mod') as ModuleKey) || 'aovivo');
  const [focus, setFocus] = useState<string | null>(null);
  const [navOpen, setNavOpen] = useState(false);
  const [reading, setReading] = useState<{ title: string; text: string } | null>(null);
  const [draft, setDraft] = useState('');
  const [sentTime, setSentTime] = useState(ms.time);
  const [sendingClock, setSendingClock] = useState(false);
  const [diceOpen, setDiceOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [pendingT, setPendingT] = useState<PendingTime | null>(null);
  const [endOpen, setEndOpen] = useState(false);
  const [cycleKind, setCycleKind] = useState<'advance' | 'restart' | null>(null);

  useEffect(() => sessionStorage.setItem('vdc:mod', mod), [mod]);
  useEffect(() => {
    document.title = 'Arquivo — Mestre';
    return () => {
      document.title = 'Pousada Vale do Cedro';
    };
  }, []);

  const go = (m: ModuleKey, f?: string) => {
    setMod(m);
    setFocus(f ?? null);
    setNavOpen(false);
    setQuery('');
    document.querySelector('.m-content')?.scrollTo?.(0, 0);
  };
  const log = (text: string) => setMs((s) => ({ ...s, log: [{ id: uid('l'), at: new Date().toISOString(), cycle: s.cycle, time: s.time, text }, ...s.log].slice(0, 500) }));
  const txt = (key: string, original: string) => ms.overrides[key] ?? original;
  const setOverride = (key: string, value: string | null) =>
    setMs((s) => {
      const o = { ...s.overrides };
      if (value === null) delete o[key];
      else o[key] = value;
      return { ...s, overrides: o };
    });
  const diceHost: DiceHost = {
    profileId: 'mestre', name: 'Mestre', cycle: ms.cycle, time: fmtTime(ms.time), history: ms.dice.history, favorites: ms.dice.favorites,
    setDice: (fn) => setMs((s) => ({ ...s, dice: fn(s.dice) })), sound: true, vibration: false, reduceFx: false,
  };
  const requestTime = (raw: number) => {
    const to = Math.max(0, Math.min(1439, Math.round(raw)));
    const from = ms.time;
    if (to === from) {
      if (to >= 1439) setEndOpen(true);
      return;
    }
    const items = happeningsBetween(nar.list, from, to, (h) => nar.status(h));
    if (items.length === 0) {
      setMs((s) => ({ ...s, time: to }));
      if (to >= 1439) setEndOpen(true);
    } else setPendingT({ from, to });
  };
  const ctx: MasterCtx = { vault, ms, setMs, go, focus, read: (title, text) => setReading({ title, text }), txt, setOverride, log, diceHost, requestTime };
  const nar = useNar(ctx);

  const index = useMemo(() => buildSearchIndex(vault), [vault]);
  const hits: SearchHit[] = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (q.length < 2) return [];
    return index.filter((h) => h.text.toLowerCase().includes(q)).slice(0, 30);
  }, [index, query]);

  // Atalhos de teclado globais (mestre, desktop)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement).tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      if (e.key === '/' ) { e.preventDefault(); document.getElementById('m-search')?.focus(); }
      if (e.key.toLowerCase() === 'd' && e.altKey) setDiceOpen(true);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);


  let page: ReactNode;
  switch (mod) {
    case 'conduzir': page = <ConductModule {...ctx} />; break;
    case 'ambientes': page = <EnvironmentsModule {...ctx} />; break;
    case 'grupos': page = <GroupsModule {...ctx} />; break;
    case 'pistas': page = <CluesModule {...ctx} />; break;
    case 'segredos': page = <SecretsModule {...ctx} />; break;
    case 'procedimento': page = <ProcedureModule {...ctx} />; break;
    case 'personagens': page = <CharactersModule {...ctx} />; break;
    case 'historico': page = <CycleHistoryModule {...ctx} />; break;
    case 'editor': page = <NarrativeEditorModule {...ctx} />; break;
    case 'roteiro': page = <TimelineModule {...ctx} />; break;
    case 'visao': page = <Overview {...ctx} />; break;
    case 'historia': page = <StoryModule {...ctx} />; break;
    case 'guia': page = <GuideModule {...ctx} />; break;
    case 'cena': page = <SceneModule {...ctx} />; break;
    case 'linha': page = <NarrativeTimelineModule {...ctx} />; break;
    case 'ciclos': page = <CyclesModule {...ctx} />; break;
    case 'npcs': page = <NpcRoutinesModule {...ctx} />; break;
    case 'locais': page = <LocationsModule {...ctx} />; break;
    case 'evidencias': page = <EvidenceModule {...ctx} />; break;
    case 'testes': page = <TestsModule {...ctx} />; break;
    case 'anomalias': page = <AnomaliesModule {...ctx} />; break;
    case 'radio': page = <RadioModule {...ctx} />; break;
    case 'gravacoes': page = <RecordingsModule {...ctx} />; break;
    case 'efeitos': page = <SoundboardModule {...ctx} />; break;
    case 'eventos': page = <EventsModule {...ctx} />; break;
    case 'mensagens': page = <MessagesModule {...ctx} />; break;
    case 'jogadores': page = <PlayersModule {...ctx} />; break;
    case 'dados': page = <DiceModule {...ctx} />; break;
    case 'combate': page = <CombatModule {...ctx} />; break;
    case 'desfechos': page = <OutcomesModule {...ctx} />; break;
    case 'anotacoes': page = <NotesModule {...ctx} />; break;
    case 'checklist': page = <ChecklistModule {...ctx} />; break;
    case 'config': page = <SettingsModule {...ctx} onLogout={onLogout} />; break;
    case 'backup': page = <BackupModule {...ctx} />; break;
    case 'continuar': page = <ContinueModule {...ctx} />; break;
    case 'mapavivo': page = <LiveMapModule {...ctx} />; break;
    case 'energia': page = <PowerModule {...ctx} />; break;
    case 'aovivo': page = <AoVivoModule {...ctx} />; break;
    case 'status': page = <StatusModule {...ctx} />; break;
    case 'comms': page = <CommsModule {...ctx} />; break;
    case 'migalhas': page = <CrumbsModule {...ctx} />; break;
    case 'mesa': page = <MesaModule {...ctx} />; break;
    case 'preview': page = <PreviewModule {...ctx} />; break;
  }

  const groups = [...new Set(MODULE_NAV.map((m) => m.group))];
  if (!role) {
    return (
      <div className="master m-role-pick">
        <div className="m-card" style={{ maxWidth: 560, margin: '10vh auto' }}>
          <h1 className="m-h1">Este aparelho é…</h1>
          <button className="m-tbtn gold m-role-btn" onClick={() => chooseRole('principal')}><strong>Principal</strong><span>O computador onde você controla horário, cenas e liberações. Use só UM principal.</span></button>
          <button className="m-tbtn m-role-btn" onClick={() => chooseRole('auxiliar')}><strong>Auxiliar</strong><span>Segundo computador ou celular: acompanha o principal ao vivo, para chat, dados, sons e consulta. Não salva por cima.</span></button>
          <p className="tiny muted">Dá para trocar depois em Status da mesa.</p>
        </div>
      </div>
    );
  }
  return (
    <div className={`master ${role === 'auxiliar' ? 'is-aux' : ''}`} style={{ ['--m-scale' as string]: String(ms.fontScale) }}>
      <aside className={`m-side ${navOpen ? 'open' : ''}`} aria-label="Módulos">
        <div className="m-logo">
          <Sigil element="medo" size={38} strokeWidth={3} className="m-logo-sigil" />
          <div>
            <strong>Arquivo do Mestre</strong>
            <span>Ordem Paranormal · NEX 20%</span>
            <em className="m-stamp">Confidencial</em>
          </div>
          <button className="icon-btn m-close" onClick={() => setNavOpen(false)} aria-label="Fechar menu"><X size={18} /></button>
        </div>
        <nav>
          {groups.map((g) => (
            <details key={g} className="m-group" open={g !== 'Mais ferramentas' || MODULE_NAV.some((m) => m.group === g && m.key === mod)}>
              <summary className="m-group-title">
                <Sigil element={GROUP_ELEMENT[g] ?? 'medo'} size={14} strokeWidth={6} /> {g}
              </summary>
              {MODULE_NAV.filter((m) => m.group === g).map((m) => (
                <button key={m.key} className={`m-nav ${mod === m.key ? 'active' : ''}`} onClick={() => go(m.key)} aria-current={mod === m.key ? 'page' : undefined}>
                  <m.icon size={16} /> {m.label}
                </button>
              ))}
            </details>
          ))}
        </nav>
        <button className="m-nav m-logout" onClick={onLogout}><LogOut size={16} /> Sair</button>
      </aside>

      <div className="m-mainwrap">
        {role === 'auxiliar' && (
          <div className="m-aux-banner" role="status">
            <strong>Auxiliar</strong>
            <span>{live.error ? live.error : live.at ? `espelhando · ${new Date(live.at).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}` : 'aguardando o principal…'}</span>
            <span className="m-aux-long">Horário, liberações e cenas mudam só no principal. Chat, dados e sons funcionam normalmente aqui.</span>
            <button className="m-tbtn" onClick={() => { if (confirm('Tornar ESTE aparelho o principal? O outro principal deve passar a auxiliar, senão um sobrescreve o outro.')) chooseRole('principal'); }}>Tornar principal</button>
          </div>
        )}
        <header className="m-top">
          <button className="icon-btn m-burger" onClick={() => setNavOpen(true)} aria-label="Abrir menu"><Menu size={20} /></button>
          <NarrativeBar ctx={ctx} nar={nar} onCycle={setCycleKind} />
          {role === 'principal' && ms.time !== sentTime && (
            <button className="m-tbtn gold clock-send" disabled={sendingClock} onClick={() => {
              setSendingClock(true);
              void sendClockAll(ctx).then((n) => { if (n > 0) { setSentTime(ms.time); toast(`Relógio dos jogadores em ${fmtTime(ms.time)}.`, 'ok'); } }).finally(() => setSendingClock(false));
            }}>{sendingClock ? 'Enviando…' : `OK · enviar ${fmtTime(ms.time)} aos jogadores`}</button>
          )}
          <div className="m-search">
            <Search size={16} />
            <input id="m-search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Buscar na história… (/)" aria-label="Busca global" />
            {hits.length > 0 && (
              <div className="m-search-results" role="listbox">
                {hits.map((h, i) => (
                  <button key={i} role="option" aria-selected="false" onClick={() => go(h.module, h.focus)}>
                    <strong>{h.title}</strong>
                    <span>{snippet(h.text, query)}</span>
                  </button>
                ))}
              </div>
            )}
            {query.trim().length >= 2 && hits.length === 0 && <div className="m-search-results"><p className="muted">Nada encontrado.</p></div>}
          </div>
          <button className="m-tbtn" onClick={() => setDiceOpen(true)} title="Dados (Alt+D)"><Dices size={16} /> Dados</button>
          <button className="m-tbtn gold" onClick={() => go('eventos')}><KeyRound size={16} /> Eventos</button>
          <button className="m-tbtn" onClick={() => go('jogadores')}><Users size={16} /> Jogadores</button>
        </header>
        <p className="m-disclaimer">Mudanças de horário e ciclo não aparecem nos celulares dos jogadores até você clicar em “Enviar ao vivo” nas Liberações.</p>
        <main className="m-content">
          {role === 'principal' && <section aria-label="Mesa rápida" className="quick-bar">
            <form className="row wrap" onSubmit={(e) => {
              e.preventDefault();
              if (!draft.trim()) return;
              const note = { id: uid('nt'), title: `Ciclo ${ms.cycle} · ${fmtTime(ms.time)} · ${draft.trim().slice(0, 36)}`, body: draft.trim(), updatedAt: new Date().toISOString() };
              setMs(s => ({ ...s, notes: [note, ...s.notes] }));
              setDraft('');
            }}>
              <input className="quick-input" placeholder="O que aconteceu? Enter para anotar" aria-label="Nota do mestre" value={draft} onChange={e => setDraft(e.target.value)} />
              <button className="m-tbtn gold" disabled={!draft.trim()}>Anotar · {fmtTime(ms.time)}</button>
              {([['mapavivo','Mapa'],['continuar','Cronologia'],['pistas','Pistas'],['comms','Chat'],['efeitos','Sons'],['anotacoes','Notas']] as const).map(([key,label]) =>
                <button type="button" className={`quick-nav ${mod === key ? 'm-tbtn gold' : 'm-tbtn'}`} key={key} onClick={() => go(key)}>{label}</button>)}
            </form>
            {ms.notes.length > 0 && <details className="quick-last">
              <summary aria-live="polite">Última nota · {ms.notes[0].title}</summary>
              {ms.notes.slice(0, 3).map(n => <p key={n.id}><strong>{n.title}</strong><br />{n.body}</p>)}
            </details>}
          </section>}
          {page}
        </main>
      </div>

      <Modal open={diceOpen} onClose={() => setDiceOpen(false)} title="Dados do mestre" wide>
        <DiceTool host={diceHost} />
      </Modal>
      <IntervalReview ctx={ctx} nar={nar} pending={pendingT} onClose={(end) => { setPendingT(null); if (end) setEndOpen(true); }} />
      <EndOfInterval ctx={ctx} nar={nar} open={endOpen} onClose={() => setEndOpen(false)} onCycle={() => setCycleKind('advance')} />
      <CycleChange ctx={ctx} nar={nar} kind={cycleKind} onClose={() => setCycleKind(null)} />
      {reading && <ReadingMode title={reading.title} text={reading.text} onClose={() => setReading(null)} />}
      {navOpen && <div className="m-scrim" onClick={() => setNavOpen(false)} />}
      {mod !== 'energia' && <PowerStrip onOpen={() => go('energia')} />}
    </div>
  );
}

function snippet(text: string, q: string) {
  const i = text.toLowerCase().indexOf(q.trim().toLowerCase());
  const start = Math.max(0, i - 40);
  return (start > 0 ? '…' : '') + text.slice(start, start + 120).replace(/\s+/g, ' ') + '…';
}

/** Modo de leitura focada para narrações (fonte ajustável e tela cheia). */
export function ReadingMode({ title, text, onClose }: { title: string; text: string; onClose: () => void }) {
  const [size, setSize] = useState(() => Number(localStorage.getItem('vdc:v1:mestre:readsize')) || 28);
  useEffect(() => localStorage.setItem('vdc:v1:mestre:readsize', String(size)), [size]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);
  return (
    <div className="reading" role="dialog" aria-modal="true" aria-label={title}>
      <div className="reading-bar">
        <strong>{title}</strong>
        <div className="row">
          <button className="m-tbtn" onClick={() => setSize((s) => Math.max(16, s - 2))} aria-label="Diminuir fonte">A−</button>
          <button className="m-tbtn" onClick={() => setSize((s) => Math.min(64, s + 2))} aria-label="Aumentar fonte">A+</button>
          <button className="m-tbtn" onClick={() => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.())} aria-label="Tela cheia"><Maximize2 size={16} /></button>
          <button className="m-tbtn" onClick={onClose} aria-label="Fechar"><X size={16} /></button>
        </div>
      </div>
      <div className="reading-text" style={{ fontSize: size }}>
        {text.split('\n\n').map((p, i) => <p key={i}>{p}</p>)}
      </div>
    </div>
  );
}

export function useToastCopy() {
  return (ok: boolean, what = 'Copiado') => toast(ok ? `${what}.` : 'Não foi possível copiar.', ok ? 'ok' : 'erro');
}

