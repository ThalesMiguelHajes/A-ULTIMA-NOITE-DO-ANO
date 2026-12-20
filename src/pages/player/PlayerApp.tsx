import { useEffect, useMemo, useState, type Dispatch, type SetStateAction } from 'react';
import { Bell, Dices, Home, LayoutGrid, Map as MapIcon, MessageSquare, Smartphone, UserRound } from 'lucide-react';
import { DiceTable } from '../../features/mesa/DiceTable';
import { mesaEnabled } from '../../services/mesa';
import { BrandLockup } from '../../components/Brand';
import { Haunting } from '../../components/Haunting';
import { Modal } from '../../components/ui';
import type { CycleVisual, HiddenVault, ModuleId, PublicProfile } from '../../types';
import type { PlayerState } from '../../features/player/state';
import { fmtTime } from '../../utils/time';
import { HomePage, ToolsPage, ReservaPage, CardapioPage, ProgramacaoPage, ClimaPage, ServicoPage, CodigoPage, ConfigPage, ArquivosPage, DesfechoPage } from './pages';
import { MessagesPage, inboxFor } from './Messages';
import { DiceTool, type DiceHost } from '../../features/dice/DiceTool';
import { RadioPage } from '../../features/radio/RadioPage';
import { RecorderPage } from '../../features/recorder/RecorderPage';
import { CamerasPage } from '../../features/cameras/CamerasPage';
import { ElectricalPage } from '../../features/electrical/ElectricalPage';
import { SecretSantaPage } from './SecretSanta';
import { MapView } from '../../features/map/MapView';
import { mapLocations } from '../../content/shared/map';

export interface PlayerCtx {
  profile: PublicProfile;
  state: PlayerState;
  setState: Dispatch<SetStateAction<PlayerState>>;
  hidden: HiddenVault;
  cv: CycleVisual;
  navigate: (to: string) => void;
  has: (m: ModuleId) => boolean;
  clock: string;
  preview?: boolean;
  onLogout?: () => void;
}

export function playerDiceHost(ctx: PlayerCtx): DiceHost {
  const s = ctx.state;
  return {
    profileId: ctx.profile.id,
    name: ctx.profile.characterName,
    cycle: s.cycle,
    time: '—', // horário narrativo não aparece no histórico do jogador
    history: s.dice.history,
    favorites: s.dice.favorites,
    setDice: (fn) => ctx.setState((st) => ({ ...st, dice: fn(st.dice) })),
    sound: s.settings.sound,
    vibration: s.settings.vibration,
    reduceFx: s.settings.reduceEffects,
  };
}

const ROUTES: Record<string, { module?: ModuleId; title: string }> = {
  '/': { title: 'Início' },
  '/servicos': { title: 'Serviços' },
  '/reserva': { module: 'reserva', title: 'Minha reserva' },
  '/mapa': { module: 'mapa', title: 'Mapa da pousada' },
  '/cardapio': { module: 'cardapio', title: 'Cardápio' },
  '/programacao': { module: 'programacao', title: 'Programação' },
  '/clima': { module: 'clima', title: 'Previsão do tempo' },
  '/mensagens': { module: 'mensagens', title: 'Mensagens' },
  '/servico': { module: 'servico', title: 'Serviço de quarto' },
  '/codigo': { module: 'codigo', title: 'Inserir código' },
  '/dados': { module: 'dados', title: 'Dados' },
  '/mesa': { title: 'Mesa de dados' },
  '/config': { title: 'Configurações' },
  '/radio': { module: 'radio', title: 'Rádio' },
  '/gravador': { module: 'gravador', title: 'Gravador' },
  '/cameras': { module: 'cameras', title: 'Câmeras' },
  '/arquivos': { title: 'Arquivos' },
  '/eletrico': { module: 'eletrico', title: 'Painel elétrico' },
  '/amigo-secreto': { module: 'amigo-secreto', title: 'Amigo secreto' },
  '/desfecho': { module: 'desfecho', title: 'Reserva' },
};

export function PlayerApp(props: {
  profile: PublicProfile;
  state: PlayerState;
  setState: Dispatch<SetStateAction<PlayerState>>;
  hidden: HiddenVault;
  route: string;
  navigate: (to: string) => void;
  onLogout?: () => void;
  preview?: boolean;
}) {
  const { state, setState, hidden, route, navigate, preview } = props;
  const profile = state.chaletOverride ? { ...props.profile, chalet: state.chaletOverride } : props.profile;
  const [phoneAt, setPhoneAt] = useState<string | null>(null);
  const [diceOpen, setDiceOpen] = useState(false);
  const cv = hidden.cycles[String(state.cycle)] ?? hidden.cycles['1'];
  const level = state.theme ?? cv.level;
  const clock = cv.clockFrozen ?? fmtTime(state.time + cv.clockOffset);
  const has = (m: ModuleId) => state.modules.includes(m);
  const ctx: PlayerCtx = { profile, state, setState, hidden, cv, navigate, has, clock, preview, onLogout: props.onLogout };

  const path = route.split('?')[0].replace(/\/$/, '') || '/';
  const def = ROUTES[path];
  const allowed = def && (!def.module || has(def.module)) && (path !== '/arquivos' || has('arquivos-adm') || has('arquivos-cientificos') || state.documents.length > 0);

  useEffect(() => {
    if (!allowed && path !== '/') navigate('/');
  }, [allowed, path, navigate]);

  const unread = useMemo(() => inboxFor(state, cv).filter((m) => !state.readMessages.includes(m.id)).length, [state, cv]);
  const notice = state.notices[0];

  let page;
  switch (allowed ? path : '/') {
    case '/servicos': page = <ToolsPage {...ctx} />; break;
    case '/reserva': page = <ReservaPage {...ctx} />; break;
    case '/mapa': page = (
      <div className="page">
        <h1 className="page-title">Mapa da pousada</h1>
        <p className="muted">Toque em um local para ver detalhes. Use os dedos ou os botões para ampliar.</p>
        <MapView locations={[...mapLocations, ...(has('subsolo') ? hidden.hiddenLocations : [])]} extraPaths={cv.mapExtraPaths ? hidden.extraPaths : []} level={level} />
      </div>
    ); break;
    case '/cardapio': page = <CardapioPage {...ctx} />; break;
    case '/programacao': page = <ProgramacaoPage {...ctx} />; break;
    case '/clima': page = <ClimaPage {...ctx} />; break;
    case '/mensagens': page = <MessagesPage {...ctx} />; break;
    case '/servico': page = <ServicoPage {...ctx} />; break;
    case '/codigo': page = <CodigoPage {...ctx} />; break;
    case '/dados': page = <div className="page"><h1 className="page-title">Dados</h1><DiceTool host={playerDiceHost(ctx)} /></div>; break;
    case '/mesa': page = <div className="page"><h1 className="page-title">Mesa de dados</h1>{preview ? <p className="muted">Indisponível na simulação.</p> : <DiceTable me={profile.id} actors={[{ id: profile.id, name: profile.characterName }]} />}</div>; break;
    case '/config': page = <ConfigPage {...ctx} />; break;
    case '/radio': page = <RadioPage {...ctx} />; break;
    case '/gravador': page = <RecorderPage {...ctx} />; break;
    case '/cameras': page = <CamerasPage {...ctx} />; break;
    case '/arquivos': page = <ArquivosPage {...ctx} />; break;
    case '/eletrico': page = <ElectricalPage {...ctx} />; break;
    case '/amigo-secreto': page = <SecretSantaPage {...ctx} />; break;
    case '/desfecho': page = <DesfechoPage {...ctx} />; break;
    default: page = <HomePage {...ctx} unread={unread} />;
  }

  const nav = [
    { to: '/', label: 'Início', icon: Home, show: true },
    { to: '/mapa', label: 'Mapa', icon: MapIcon, show: has('mapa') },
    { to: '/mensagens', label: 'Mensagens', icon: MessageSquare, show: has('mensagens'), badge: unread },
    { to: '/mesa', label: 'Mesa', icon: Dices, show: mesaEnabled },
    { to: '/servicos', label: 'Serviços', icon: LayoutGrid, show: true },
    { to: '/config', label: 'Conta', icon: UserRound, show: true },
  ].filter((n) => n.show);

  const dark = level >= 5;
  return (
    <div
      className={`player lvl-${level} ${state.settings.reduceEffects ? 'reduce-fx' : ''} ${dark ? 'player-dark' : ''} ${preview ? 'is-preview' : ''}`}
      style={{ ['--text-scale' as string]: String(state.settings.textScale) }}
    >
      <header className="p-header">
        <button className="p-brand" onClick={() => navigate('/')} aria-label="Início">
          <BrandLockup small light />
        </button>
        <button className="p-clock" onClick={() => setPhoneAt(clock)} aria-label="Consultar celular">
          <span className="p-clock-time"><Smartphone size={18} /></span>
          <span className="p-clock-temp">{(state.weather ?? cv.weather).temperature}°C</span>
        </button>
      </header>
      <Haunting level={level} />
      <main className="p-main" key={path}>{page}</main>
      {has('dados') && path !== '/dados' && (
        <button className="fab-dice" onClick={() => setDiceOpen(true)} aria-label="Abrir rolagem de dados">
          <Dices size={22} />
        </button>
      )}
      <nav className="p-nav" aria-label="Navegação principal">
        {nav.map((n) => (
          <button key={n.to} className={`p-nav-item ${path === n.to ? 'active' : ''}`} onClick={() => navigate(n.to)} aria-current={path === n.to ? 'page' : undefined}>
            <span className="p-nav-icon">
              <n.icon size={22} />
              {!!n.badge && <span className="badge">{n.badge}</span>}
            </span>
            <span>{n.label}</span>
          </button>
        ))}
      </nav>
      <Modal open={phoneAt != null} onClose={() => setPhoneAt(null)} title="Seu celular">
        <div className="phone-check">
          <span className="tiny muted">Sexta-feira, 19/12</span>
          <span className="big">{phoneAt}</span>
          <span className="tiny muted">Horário no momento em que você olhou.</span>
          <button className="btn btn-outline btn-block" onClick={() => setPhoneAt(null)}>Guardar o celular</button>
        </div>
      </Modal>
      <Modal open={diceOpen} onClose={() => setDiceOpen(false)} title="Rolagem de dados" className="sheet">
        <DiceTool host={playerDiceHost(ctx)} compact />
      </Modal>
      <Modal
        open={!!notice}
        onClose={() => setState((s) => ({ ...s, notices: s.notices.slice(1) }))}
        title={<span className="notice-title"><Bell size={18} /> Notificação</span>}
        className="notice-modal"
      >
        {notice && (
          <div className="notice">
            <h2>{notice.title}</h2>
            <p>{notice.body}</p>
            <button
              className="btn btn-gold btn-block"
              onClick={() => {
                setState((s) => ({ ...s, notices: s.notices.slice(1) }));
                if (notice.route) navigate(notice.route);
              }}
            >
              {notice.route && notice.route !== '/' ? 'Abrir' : 'Ok'}
            </button>
          </div>
        )}
      </Modal>
    </div>
  );
}
