import type { MapLocation } from '../../types';

// Planta original da pousada (coordenadas no viewBox 0 0 1000 700).
// Locais ocultos (20 e 21) ficam no conteúdo protegido e só aparecem
// após o desbloqueio "subsolo".
const L = (id: string, number: string, name: string, x: number, y: number, w: number, h: number, description: string, shape: MapLocation['shape'] = 'rect'): MapLocation => ({ id, number, name, x, y, w, h, description, shape });

export const mapLocations: MapLocation[] = [
  L('L01', '01', 'Portão principal', 470, 630, 70, 40, 'Portão de ferro e a placa de madeira da pousada. Estrada SC-370 a 2 km.'),
  L('L02', '02', 'Estacionamento', 300, 560, 150, 70, 'Vagas cobertas para hóspedes.'),
  L('L03', '03', 'Recepção', 440, 450, 120, 70, 'Casa principal. Atendimento 24 horas e balcão de informações.'),
  L('L04', '04', 'Sala de estar', 565, 450, 110, 70, 'Lareira, poltronas e biblioteca.'),
  L('L05', '05', 'Salão de refeições', 440, 345, 135, 85, 'Café da manhã e jantar.'),
  L('L06', '06', 'Cozinha', 580, 345, 95, 85, 'Acesso restrito à equipe.'),
  L('L07', '07', 'Sala de jogos', 300, 390, 115, 70, 'Sinuca e jogos de mesa.'),
  L('L08', '08', 'Chalé 01', 720, 540, 70, 48, 'Chalé de madeira com lareira.'),
  L('L09', '09', 'Chalé 02', 770, 465, 70, 48, 'Chalé de madeira com lareira.'),
  L('L10', '10', 'Chalé 03', 805, 390, 70, 48, 'Chalé de madeira com lareira.'),
  L('L11', '11', 'Chalé 04', 815, 312, 70, 48, 'Chalé de madeira com lareira.'),
  L('L12', '12', 'Chalé 05', 800, 235, 70, 48, 'Chalé de madeira com lareira.'),
  L('L13', '13', 'Chalé 06', 760, 160, 70, 48, 'Chalé de madeira com lareira.'),
  L('L14', '14', 'Lago', 70, 360, 190, 120, 'Deck de madeira. Não é permitido nadar.', 'lake'),
  L('L15', '15', 'Trilha', 120, 160, 110, 44, 'Trilha das Araucárias até o mirante (1,2 km).', 'path'),
  L('L16', '16', 'Casa de máquinas', 290, 200, 105, 65, 'Gerador e quadro de energia. Acesso restrito.'),
  L('L17', '17', 'Antena de rádio', 445, 120, 50, 70, 'Antena de comunicação da manutenção.'),
  L('L18', '18', 'Construção interditada', 560, 150, 125, 75, 'Antiga construção em reforma. Proibida a entrada.'),
  L('L19', '19', 'Depósito', 610, 560, 90, 58, 'Ferramentas e arquivo morto.'),
];

export const cameraList = [
  { id: 'CAM 01', label: 'Recepção' },
  { id: 'CAM 02', label: 'Cozinha' },
  { id: 'CAM 03', label: 'Corredor dos chalés' },
  { id: 'CAM 04', label: 'Entrada' },
  { id: 'CAM 05', label: 'Casa de máquinas' },
  { id: 'CAM 06', label: 'Construção interditada' },
];

export const circuits = [
  { id: 'recepcao', name: 'Recepção', watts: 150, initial: true },
  { id: 'iluminacao', name: 'Iluminação', watts: 300, initial: true },
  { id: 'cameras', name: 'Câmeras', watts: 250, initial: false },
  { id: 'aquecimento', name: 'Aquecimento', watts: 400, initial: true },
  { id: 'portao', name: 'Portão', watts: 350, initial: false },
  { id: 'radio', name: 'Rádio', watts: 200, initial: false },
  { id: 'subsolo', name: 'Subsolo', watts: 500, initial: false },
];
export const PANEL_CAPACITY = 1000;

// Amigo secreto — configuração circular predeterminada (ninguém tira a si mesmo).
// "target" pode ser um perfil (j1..j6) ou um nome livre (ex.: um NPC).
export const secretSanta: Record<string, { target: string; preferences: string; message: string }> = {
  j1: { target: 'j2', preferences: 'Gosta de café, livros de mistério e meias quentes.', message: 'Feliz Natal! Que o ano novo seja mais tranquilo que esse. 🎄' },
  j2: { target: 'j3', preferences: 'Chocolate amargo, plantas e jogos de tabuleiro.', message: 'Obrigado por segurar as pontas esse ano!' },
  j3: { target: 'j4', preferences: 'Vinho, música antiga e qualquer coisa com araucária.', message: 'Que venham dias mais calmos!' },
  j4: { target: 'j5', preferences: 'Canecas, chás e cadernos de capa dura.', message: 'Você merece um descanso de verdade.' },
  j5: { target: 'j6', preferences: 'Fones de ouvido, salgadinhos e cobertores.', message: 'Boas festas! Nada de trabalho até janeiro. 😄' },
  j6: { target: 'j1', preferences: 'Livros de bolso, lanternas e doces de leite.', message: 'Que 2026 traga só sustos de mentira.' },
};
