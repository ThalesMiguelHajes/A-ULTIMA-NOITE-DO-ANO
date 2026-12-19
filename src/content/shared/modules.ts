import type { ModuleId } from '../../types';

export interface ModuleInfo {
  id: ModuleId;
  label: string;
  route: string;
  base: boolean; // disponível desde o início
  icon: string; // nome do ícone lucide
  description: string;
}

/** Ordem estável — também define os bits do código curto de sincronização. */
export const MODULES: ModuleInfo[] = [
  { id: 'reserva', label: 'Minha reserva', route: '/reserva', base: true, icon: 'BedDouble', description: 'Dados da hospedagem' },
  { id: 'mapa', label: 'Mapa da pousada', route: '/mapa', base: true, icon: 'Map', description: 'Planta interativa' },
  { id: 'cardapio', label: 'Cardápio', route: '/cardapio', base: true, icon: 'UtensilsCrossed', description: 'Cozinha serrana' },
  { id: 'programacao', label: 'Programação', route: '/programacao', base: true, icon: 'CalendarClock', description: 'Atividades de hoje' },
  { id: 'clima', label: 'Previsão do tempo', route: '/clima', base: true, icon: 'CloudRain', description: 'Urubici e região' },
  { id: 'mensagens', label: 'Mensagens', route: '/mensagens', base: true, icon: 'MessageSquare', description: 'Recepção e avisos' },
  { id: 'servico', label: 'Serviço de quarto', route: '/servico', base: true, icon: 'ConciergeBell', description: 'Peça no chalé' },
  { id: 'codigo', label: 'Inserir código', route: '/codigo', base: true, icon: 'KeyRound', description: 'Vouchers e acessos' },
  { id: 'dados', label: 'Dados', route: '/dados', base: true, icon: 'Dices', description: 'Rolagem de dados' },
  { id: 'radio', label: 'Rádio', route: '/radio', base: false, icon: 'Radio', description: 'Receptor portátil' },
  { id: 'gravador', label: 'Gravador', route: '/gravador', base: false, icon: 'Cassette', description: 'Fitas magnéticas' },
  { id: 'cameras', label: 'Câmeras', route: '/cameras', base: false, icon: 'Cctv', description: 'Monitoramento' },
  { id: 'arquivos-adm', label: 'Arquivos administrativos', route: '/arquivos', base: false, icon: 'FolderOpen', description: 'Documentos da pousada' },
  { id: 'eletrico', label: 'Painel elétrico', route: '/eletrico', base: false, icon: 'Zap', description: 'Casa de máquinas' },
  { id: 'amigo-secreto', label: 'Amigo secreto', route: '/amigo-secreto', base: false, icon: 'Gift', description: 'Sorteio do grupo' },
  { id: 'arquivos-cientificos', label: 'Arquivos científicos', route: '/arquivos', base: false, icon: 'FlaskConical', description: 'Registros recuperados' },
  { id: 'subsolo', label: 'Áreas restritas do mapa', route: '/mapa', base: false, icon: 'Layers', description: 'Locais ocultos' },
  { id: 'desfecho', label: 'Desfecho', route: '/desfecho', base: false, icon: 'Sunrise', description: 'Atualização da reserva' },
];

export const BASE_MODULES: ModuleId[] = MODULES.filter((m) => m.base).map((m) => m.id);
export const moduleInfo = (id: ModuleId) => MODULES.find((m) => m.id === id)!;
