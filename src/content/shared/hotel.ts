// Conteúdo público da Pousada Vale do Cedro (portal dos jogadores).
// Pode ser editado livremente — não contém spoilers.

export const hotel = {
  name: 'Pousada Vale do Cedro',
  slogan: 'Um lugar para esquecer o tempo.',
  location: 'Região serrana de Urubici · Santa Catarina',
  dateText: '19 de dezembro de 2025',
  dateShort: '19/12/2025',
  weekday: 'sexta-feira',
  about: `Fundada em 1998 pela família Ribeiro, a Pousada Vale do Cedro ocupa um vale cercado por araucárias centenárias, a poucos quilômetros do centro de Urubici. São seis chalés de madeira, uma casa principal com lareira e um pequeno lago onde a neblina costuma repousar ao entardecer.

Aqui, o relógio anda mais devagar. Venha para descansar, comer bem e ouvir a chuva no telhado.`,
  reception: { phone: '(49) 3278-0000 · ramal 9', hours: 'Recepção 24 horas', email: 'recepcao@valedocedro.example' },
  wifi: { network: 'ValeDoCedro_Hospedes', password: 'araucaria2025' },
  breakfast: '7h00 às 10h30 · Salão de refeições',
  dinner: '19h40 · Jantar de confraternização (reserva de grupo)',
  checkin: 'Check-in a partir das 14h · Check-out até 12h',
  silence: 'Horário de silêncio das 23h às 7h. Pedimos atenção especial nos chalés próximos ao lago.',
  rules: [
    'Animais de estimação somente com aviso prévio.',
    'Não é permitido fumar dentro dos chalés e da casa principal.',
    'A lareira da sala de estar é acesa pela equipe — não adicione lenha sozinho.',
    'A casa de máquinas, a antena e a construção ao norte do lago são de acesso restrito a funcionários.',
    'Em caso de queda de energia, permaneça no chalé e utilize a lanterna da gaveta.',
    'Trilhas noturnas apenas com acompanhamento.',
  ],
  services: [
    { id: 'lareira', title: 'Sala de estar com lareira', text: 'Acesa a partir das 18h, com chocolate quente e pinhão.' },
    { id: 'jogos', title: 'Sala de jogos', text: 'Sinuca, carteado e jogos de tabuleiro.' },
    { id: 'trilha', title: 'Trilha das Araucárias', text: '1,2 km até o mirante do vale. Saídas guiadas às 9h.' },
    { id: 'lago', title: 'Lago e deck', text: 'Ideal para o pôr do sol. Não é permitido nadar.' },
    { id: 'servico', title: 'Serviço de quarto', text: 'Lanches, bebidas quentes e vinhos até 23h.' },
    { id: 'traslado', title: 'Passeios', text: 'Morro da Igreja, Serra do Corvo Branco e Cascata do Avencal (sob consulta).' },
  ],
  region: `Urubici fica no coração da Serra Catarinense, a cerca de 1.000 m de altitude. É uma das cidades mais frias do Brasil, conhecida pelo Morro da Igreja, pela Pedra Furada e pelas cachoeiras. Em dezembro, as tardes costumam ser amenas e as noites frias, com neblina e chuva fina.`,
  reservation: {
    code: 'VDC-25-1219-G06',
    group: 'Confraternização — Grupo Duarte',
    checkin: '19/12/2025 · 17h40',
    checkout: '21/12/2025 · 12h00',
    nights: 2,
    guests: 7,
    plan: 'Café da manhã + jantar de confraternização',
    responsible: 'Helena Duarte',
  },
};

export const schedule = [
  { time: '17h40', title: 'Chegada dos hóspedes', place: 'Portão principal' },
  { time: '18h10', title: 'Acomodação', place: 'Chalés' },
  { time: '18h30', title: 'Atividades recreativas', place: 'Sala de jogos' },
  { time: '19h40', title: 'Jantar', place: 'Salão de refeições' },
  { time: '20h30', title: 'Confraternização', place: 'Sala de estar' },
  { time: '21h30', title: 'Atividades livres', place: 'Toda a pousada' },
];

export interface MenuItem {
  id: string;
  name: string;
  desc: string;
  price: number;
  roomService?: boolean;
}

export const menu: { id: string; title: string; items: MenuItem[] }[] = [
  {
    id: 'entradas', title: 'Entradas', items: [
      { id: 'pinhao', name: 'Pinhão cozido na manteiga de ervas', desc: 'Pinhão da serra, sal grosso e alecrim.', price: 24, roomService: true },
      { id: 'queijo', name: 'Tábua de queijo serrano', desc: 'Queijo artesanal curado, mel de bracatinga e pão de fermentação natural.', price: 48, roomService: true },
      { id: 'sopa', name: 'Sopa de capeletti', desc: 'Caldo de galinha caipira com capeletti caseiro.', price: 36, roomService: true },
    ],
  },
  {
    id: 'pratos', title: 'Pratos principais', items: [
      { id: 'entrevero', name: 'Entrevero de pinhão', desc: 'Carnes, linguiça campeira, pinhão e legumes salteados na chapa.', price: 78 },
      { id: 'carreteiro', name: 'Arroz carreteiro', desc: 'Charque desfiado, arroz soltinho e cheiro-verde.', price: 62, roomService: true },
      { id: 'truta', name: 'Truta da serra grelhada', desc: 'Com batatas rústicas e manteiga de limão-siciliano.', price: 84 },
      { id: 'polenta', name: 'Polenta mole com ragu de costela', desc: 'Costela cozida por 8 horas no vinho tinto.', price: 72, roomService: true },
      { id: 'fondue', name: 'Fondue de queijo (2 pessoas)', desc: 'Queijos serranos, pães e legumes.', price: 128 },
    ],
  },
  {
    id: 'sobremesas', title: 'Sobremesas', items: [
      { id: 'sagu', name: 'Sagu de vinho com creme', desc: 'Receita da casa.', price: 22, roomService: true },
      { id: 'cuca', name: 'Cuca de uva', desc: 'Massa amanteigada e farofa doce.', price: 18, roomService: true },
      { id: 'fondue-choc', name: 'Fondue de chocolate', desc: 'Frutas da estação e marshmallow.', price: 64 },
      { id: 'pudim', name: 'Pudim de leite', desc: 'Com calda de caramelo.', price: 16, roomService: true },
    ],
  },
  {
    id: 'bebidas', title: 'Bebidas', items: [
      { id: 'quentao', name: 'Quentão', desc: 'Cachaça, gengibre, cravo e canela.', price: 22, roomService: true },
      { id: 'vinho-quente', name: 'Vinho quente', desc: 'Vinho tinto, especiarias e laranja.', price: 24, roomService: true },
      { id: 'chocolate', name: 'Chocolate quente cremoso', desc: 'Chocolate 50% e chantilly.', price: 18, roomService: true },
      { id: 'chimarrao', name: 'Chimarrão', desc: 'Cuia, bomba e erva-mate da região (refil à vontade).', price: 12, roomService: true },
      { id: 'vinho-serra', name: 'Vinho de altitude (garrafa)', desc: 'Cabernet Sauvignon de São Joaquim.', price: 140, roomService: true },
      { id: 'cha', name: 'Chá de marcela', desc: 'Colhido na própria serra.', price: 10, roomService: true },
      { id: 'refri', name: 'Refrigerante / água', desc: 'Lata ou garrafa 500 ml.', price: 8, roomService: true },
    ],
  },
];

export const baseMessages = [
  { id: 'boas-vindas', from: 'Recepção', subject: 'Bem-vindo!', body: 'Olá! Seja bem-vindo à Pousada Vale do Cedro. Seu chalé já está preparado, com lenha e cobertores extras. Qualquer necessidade, fale com a recepção pelo ramal 9 ou por aqui.', time: 17 * 60 + 50, category: 'recepcao' as const },
  { id: 'jantar', from: 'Cozinha', subject: 'Jantar de confraternização', body: 'O jantar será servido às 19h40 no salão de refeições. Hoje teremos entrevero de pinhão e sagu de vinho!', time: 18 * 60 + 15, category: 'aviso' as const },
  { id: 'helena', from: 'Helena (grupo)', subject: 'Amigo secreto', body: 'Gente!!! Não esqueçam do presente do amigo secreto. 20h30 na sala da lareira. E hoje NINGUÉM fala de trabalho 😅', time: 18 * 60 + 20, category: 'conversa' as const },
];
