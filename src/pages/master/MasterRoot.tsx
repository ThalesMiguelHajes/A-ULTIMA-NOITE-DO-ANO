import { useEffect, useMemo, useState, type Dispatch, type ReactNode, type SetStateAction } from 'react';
import { Sigil, type Element } from '../../components/Sigils';
import {
  BookOpen, Calendar, Clapperboard, Compass, Dices, Eye, FileSearch, FlaskConical, Gauge, Ghost, Hourglass, KeyRound, LayoutDashboard, ListChecks,
  LogOut, Map as MapIcon, Menu, MessageSquare, Minus, Music, NotebookPen, Radio, Search, Settings, Swords, Users, CassetteTape as Cassette, Maximize2, X, Flag, RotateCcw,
} from 'lucide-react';
import type { MasterVault } from '../../types';
import { openMasterVault } from '../../services/vault';
import { usePersistent } from '../../hooks/usePersistent';
import { createMasterState, migrateMasterState, type MasterState } from './masterState';
import { Modal, Spinner, toast } from '../../components/ui';
import { cycleLabel, fmtTime, parseTime, CYCLE_START } from '../../utils/time';
import { uid } from '../../utils/random';
import { DiceTool, type DiceHost } from '../../features/dice/DiceTool';
import { Overview, StoryModule, GuideModule, ChecklistModule, NotesModule } from './modules/docs';
import { SceneModule, TimelineModule, CyclesModule } from './modules/scenes';
import { NpcModule, LocationsModule, EvidenceModule, TestsModule, AnomaliesModule } from './modules/world';
import { RadioModule, RecordingsModule, SoundboardModule } from './modules/media';
import { EventsModule, MessagesModule, PlayersModule, PreviewModule } from './modules/control';
import { DiceModule, CombatModule, OutcomesModule, SettingsModule } from './modules/session';
import { buildSearchIndex, type SearchHit } from './search';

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
}

export type ModuleKey =
  | 'visao' | 'historia' | 'guia' | 'cena' | 'linha' | 'ciclos' | 'npcs' | 'locais' | 'evidencias' | 'testes' | 'anomalias' | 'radio' | 'gravacoes'
  | 'efeitos' | 'eventos' | 'mensagens' | 'jogadores' | 'dados' | 'combate' | 'desfechos' | 'anotacoes' | 'checklist' | 'config' | 'preview';

const GROUP_ELEMENT: Record<string, Element> = { Sessão: 'morte', Controle: 'energia', Consulta: 'conhecimento', Áudio: 'medo', Mesa: 'sangue' };

export const MODULE_NAV: { key: ModuleKey; label: string; icon: typeof BookOpen; group: string }[] = [
  { key: 'visao', label: 'Visão geral', icon: LayoutDashboard, group: 'Sessão' },
  { key: 'cena', label: 'Cena atual', icon: Clapperboard, group: 'Sessão' },
  { key: 'linha', label: 'Linha do tempo', icon: Calendar, group: 'Sessão' },
  { key: 'ciclos', label: 'Ciclos', icon: Hourglass, group: 'Sessão' },
  { key: 'jogadores', label: 'Jogadores', icon: Users, group: 'Controle' },
  { key: 'eventos', label: 'Eventos', icon: KeyRound, group: 'Controle' },
  { key: 'mensagens', label: 'Mensagens individuais', icon: MessageSquare, group: 'Controle' },
  { key: 'preview', label: 'Ver como jogador', icon: Eye, group: 'Controle' },
  { key: 'historia', label: 'História completa', icon: BookOpen, group: 'Consulta' },
  { key: 'guia', label: 'Guia de condução', icon: Compass, group: 'Consulta' },
  { key: 'npcs', label: 'NPCs', icon: Ghost, group: 'Consulta' },
  { key: 'locais', label: 'Locais', icon: MapIcon, group: 'Consulta' },
  { key: 'evidencias', label: 'Evidências', icon: FileSearch, group: 'Consulta' },
  { key: 'testes', label: 'Testes', icon: Gauge, group: 'Consulta' },
  { key: 'anomalias', label: 'Anomalias', icon: FlaskConical, group: 'Consulta' },
  { key: 'radio', label: 'Rádio', icon: Radio, group: 'Áudio' },
  { key: 'gravacoes', label: 'Gravações', icon: Cassette, group: 'Áudio' },
  { key: 'efeitos', label: 'Biblioteca de efeitos', icon: Music, group: 'Áudio' },
  { key: 'dados', label: 'Rolagem de dados', icon: Dices, group: 'Mesa' },
  { key: 'combate', label: 'Ameaças e combate', icon: Swords, group: 'Mesa' },
  { key: 'desfechos', label: 'Desfechos', icon: Flag, group: 'Mesa' },
  { key: 'anotacoes', label: 'Anotações', icon: NotebookPen, group: 'Mesa' },
  { key: 'checklist', label: 'Checklist', icon: ListChecks, group: 'Mesa' },
  { key: 'config', label: 'Configurações', icon: Settings, group: 'Mesa' },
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
  const [mod, setMod] = useState<ModuleKey>(() => (sessionStorage.getItem('vdc:mod') as ModuleKey) || 'visao');
  const [focus, setFocus] = useState<string | null>(null);
  const [navOpen, setNavOpen] = useState(false);
  const [reading, setReading] = useState<{ title: string; text: string } | null>(null);
  const [diceOpen, setDiceOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [timeInput, setTimeInput] = useState('');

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
  const ctx: MasterCtx = { vault, ms, setMs, go, focus, read: (title, text) => setReading({ title, text }), txt, setOverride, log, diceHost };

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

  const addTime = (d: number) => setMs((s) => ({ ...s, time: Math.max(0, Math.min(1439, s.time + d)) }));
  const scene = [...vault.scenes, ...ms.customScenes].find((s) => s.id === ms.sceneId);

  let page: ReactNode;
  switch (mod) {
    case 'visao': page = <Overview {...ctx} />; break;
    case 'historia': page = <StoryModule {...ctx} />; break;
    case 'guia': page = <GuideModule {...ctx} />; break;
    case 'cena': page = <SceneModule {...ctx} />; break;
    case 'linha': page = <TimelineModule {...ctx} />; break;
    case 'ciclos': page = <CyclesModule {...ctx} />; break;
    case 'npcs': page = <NpcModule {...ctx} />; break;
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
    case 'preview': page = <PreviewModule {...ctx} />; break;
  }

  const groups = [...new Set(MODULE_NAV.map((m) => m.group))];
  return (
    <div className="master" style={{ ['--m-scale' as string]: String(ms.fontScale) }}>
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
            <div key={g} className="m-group">
              <p className="m-group-title">
                <Sigil element={GROUP_ELEMENT[g] ?? 'medo'} size={14} strokeWidth={6} /> {g}
              </p>
              {MODULE_NAV.filter((m) => m.group === g).map((m) => (
                <button key={m.key} className={`m-nav ${mod === m.key ? 'active' : ''}`} onClick={() => go(m.key)} aria-current={mod === m.key ? 'page' : undefined}>
                  <m.icon size={16} /> {m.label}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <button className="m-nav m-logout" onClick={onLogout}><LogOut size={16} /> Sair</button>
      </aside>

      <div className="m-mainwrap">
        <header className="m-top">
          <button className="icon-btn m-burger" onClick={() => setNavOpen(true)} aria-label="Abrir menu"><Menu size={20} /></button>
          <div className="m-pill" title="Ciclo atual">
            <Hourglass size={14} /> {cycleLabel(ms.cycle)}
          </div>
          <div className="m-time">
            <button className="icon-btn" onClick={() => addTime(-5)} aria-label="Voltar 5 minutos"><Minus size={14} /></button>
            <input
              className="m-time-input"
              value={timeInput || fmtTime(ms.time)}
              onFocus={() => setTimeInput(fmtTime(ms.time))}
              onChange={(e) => setTimeInput(e.target.value)}
              onBlur={() => {
                const t = parseTime(timeInput);
                if (t != null) setMs((s) => ({ ...s, time: t }));
                setTimeInput('');
              }}
              onKeyDown={(e) => e.key === 'Enter' && (e.target as HTMLInputElement).blur()}
              aria-label="Horário narrativo"
            />
            {[5, 15, 30, 60].map((d) => (
              <button key={d} className="m-tbtn" onClick={() => addTime(d)} aria-label={`Avançar ${d} minutos`}>+{d}</button>
            ))}
            <button className="icon-btn" onClick={() => setMs((s) => ({ ...s, time: CYCLE_START }))} title="Voltar para 17h40" aria-label="Voltar para 17h40"><RotateCcw size={14} /></button>
          </div>
          <button className="m-pill m-scene" onClick={() => go('cena')} title="Cena atual">
            <Clapperboard size={14} /> {scene?.title ?? '—'}
          </button>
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
        <p className="m-disclaimer">Mudanças de horário e ciclo aqui afetam apenas este painel. Para atualizar os celulares, envie códigos ou links de sincronização.</p>
        <main className="m-content">{page}</main>
      </div>

      <Modal open={diceOpen} onClose={() => setDiceOpen(false)} title="Dados do mestre" wide>
        <DiceTool host={diceHost} />
      </Modal>
      {reading && <ReadingMode title={reading.title} text={reading.text} onClose={() => setReading(null)} />}
      {navOpen && <div className="m-scrim" onClick={() => setNavOpen(false)} />}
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

