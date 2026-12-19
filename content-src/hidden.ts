// CONTEÚDO OCULTO DOS JOGADORES
// Textos que aparecem no portal apenas depois de ciclos/eventos.
// No build, este arquivo é ofuscado (AES-GCM com chave fixa) para evitar
// spoilers casuais ao inspecionar o código-fonte publicado. NÃO é segredo forte.
import type { HiddenVault } from '../src/types';
import { tapes } from './master/tapes';

const baseForecast = [
  { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
  { label: 'Sáb, 20/12', temp: '14° / 6°', condition: 'Nublado com aberturas' },
  { label: 'Dom, 21/12', temp: '18° / 8°', condition: 'Sol entre nuvens' },
];

export const hidden: HiddenVault = {
  cycles: {
    '1': {
      cycle: 1,
      name: 'Normalidade',
      level: 0,
      clockOffset: 0,
      notices: [
        { title: 'Lareira acesa', body: 'A lareira da sala de estar estará acesa a partir das 18h. Aproveite!' },
        { title: 'Neblina na estrada', body: 'Evite deslocamentos noturnos pela SC-370. A recepção tem lanternas disponíveis.' },
      ],
      weather: { temperature: 11, condition: 'Chuva fina', detail: 'Neblina nas montanhas · Umidade 94%' },
      forecast: baseForecast,
    },
    '2': {
      cycle: 2,
      name: 'Déjà-vu',
      level: 1,
      clockOffset: -7,
      notices: [
        { title: 'Lareira acesa', body: 'A lareira da sala de estar estará acesa a partir das 18h. Aproveite!' },
        { title: 'Lareira acesa', body: 'A lareira da sala de estar estará acesa a partir das 18h. Aproveite!' },
        { title: 'Neblina na estrada', body: 'Evite deslocamentos noturnos pela SC-370. A recepção tem lanternas disponíveis.' },
      ],
      duplicateMessages: true,
      duplicateReservation: true,
      weather: { temperature: 11, condition: 'Chuva fina', detail: 'Neblina nas montanhas · Umidade 94%' },
      forecast: [
        { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
        { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
        { label: 'Dom, 21/12', temp: '18° / 8°', condition: 'Sol entre nuvens' },
      ],
    },
    '3': {
      cycle: 3,
      name: 'Inconsistência',
      level: 2,
      clockOffset: -7,
      notices: [
        { title: 'Lareira acesa', body: 'A lareira da sala de estar estará acesa a partir das 18h. Aproveite!' },
        { title: 'Aviso da administração', body: 'O jantar de hoje foi servido às 19h40. Obrigado pela presença de todos.' },
      ],
      duplicateMessages: true,
      duplicateReservation: true,
      photoAltered: true,
      impossibleTemps: [-41, 11, 38],
      futureMessages: [
        { id: 'fut-1', from: 'Recepção', body: 'Informamos que a energia foi restabelecida às 00h00. Pedimos desculpas pelo transtorno.', time: 23 * 60 + 59, category: 'recepcao', temporary: true },
        { id: 'fut-2', from: 'Recepção', body: 'Lembrete: o café da manhã de sábado será servido até as 10h30.', time: 22 * 60 + 43, category: 'recepcao', temporary: true },
      ],
      weather: { temperature: 11, condition: 'Chuva fina', detail: 'Sensação térmica: -41° · Umidade 94%' },
      forecast: [
        { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
        { label: 'Hoje, 19/12', temp: '38° / -41°', condition: 'Chuva fina e neblina' },
        { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
      ],
    },
    '4': {
      cycle: 4,
      name: 'Deterioração',
      level: 3,
      clockOffset: -7,
      dateText: '19 de dezembro de 2025 · 19 de dezembro de 2025',
      notices: [
        { title: 'AVISO — 1998', body: 'Proibida a entrada na construção ao norte do lago. Obras de contenção em andamento.', old: true },
        { title: 'Aviso aos funcionários', body: 'Não descer ao nível inferior da casa de máquinas sem autorização do Sr. Osvaldo.', old: true },
        { title: 'Lareira acesa', body: 'A lareira da sala de estar estará acesa a partir das 18h.' },
      ],
      duplicateMessages: true,
      duplicateReservation: true,
      photoAltered: true,
      mapExtraPaths: true,
      impossibleTemps: [-41, 11, 38],
      weather: { temperature: 11, condition: 'Chuva fina', detail: 'Última atualização: 19/12/2025 17h40' },
      forecast: [
        { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
        { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
        { label: 'Hoje, 19/12', temp: '11° / 7°', condition: 'Chuva fina e neblina' },
      ],
      greetingOverride: 'Bem-vindo de volta',
    },
    '5': {
      cycle: 5,
      name: 'Colapso',
      level: 4,
      clockOffset: 0,
      clockFrozen: '23h59',
      dateText: '19/12/2025 · 19/12/2025 · 19/12/2025',
      notices: [
        { title: 'Aviso', body: 'Pedimos que os hóspedes não deixem a recepção sozinha. Ela sempre volta para a casa de máquinas.' },
        { title: 'Registro', body: 'Você já esteve aqui 1.847 vezes. Obrigado pela preferência.' },
      ],
      duplicateMessages: true,
      duplicateReservation: true,
      photoAltered: true,
      mapExtraPaths: true,
      impossibleTemps: [-41, 11, 38, 0],
      futureMessages: [
        { id: 'fut-5a', from: 'Recepção', body: 'Lívia não está mais na recepção. Lívia não está mais na recepção.', time: 23 * 60 + 59, category: 'recepcao', corrupted: true, temporary: true },
        { id: 'fut-5b', from: '???', body: 'Lembra da última vez? Você estava ao lado da lareira. Doeu menos do que da vez anterior.', time: 23 * 60 + 59, category: 'individual', corrupted: true, temporary: true },
      ],
      weather: { temperature: 11, condition: 'Chuva parada no ar', detail: 'Atualização congelada em 23h59' },
      forecast: [
        { label: 'Hoje, 19/12', temp: '—', condition: 'Sem previsão' },
        { label: 'Hoje, 19/12', temp: '—', condition: 'Sem previsão' },
        { label: 'Hoje, 19/12', temp: '—', condition: 'Sem previsão' },
      ],
      greetingOverride: 'Você voltou',
      santaOverride: {
        j1: { note: 'Esse presente já foi aberto 1.846 vezes.' },
        j3: { target: 'Lívia Martins', gift: 'Um relógio de pulso parado em 23h59.' },
        j5: { note: 'Você prometeu.' },
        j6: { note: 'Você abriu este embrulho antes. A fita estava dentro.' },
      },
    },
    '6': {
      cycle: 6,
      name: 'Manifestação',
      level: 5,
      clockOffset: 0,
      clockFrozen: '23h59',
      dateText: '19/12/2025',
      notices: [{ title: '23h59', body: 'O tempo que vocês perderam ainda está aqui.' }],
      duplicateMessages: true,
      photoAltered: true,
      mapExtraPaths: true,
      weather: { temperature: 0, condition: '—', detail: '—' },
      forecast: [
        { label: '19/12', temp: '—', condition: '23h59' },
        { label: '19/12', temp: '—', condition: '23h59' },
        { label: '19/12', temp: '—', condition: '23h59' },
      ],
      greetingOverride: 'Ainda aqui',
    },
  },
  hiddenLocations: [
    { id: 'L20', number: '20', name: 'Estação subterrânea', x: 225, y: 40, w: 150, h: 62, description: 'Corredores de concreto sob a casa de máquinas. Placas metálicas com a inscrição "P-2". O ar é frio e cheira a ozônio.', hidden: true },
    { id: 'L21', number: '21', name: 'Câmara central', x: 410, y: 22, w: 140, h: 62, description: 'Uma sala circular. Um relógio mecânico marca 23h59. Cabos convergem para bobinas ao redor de algo que se move em espiral.', hidden: true },
  ],
  extraPaths: [
    { d: 'M345 200 C 330 150, 300 120, 300 102' },
    { d: 'M375 71 C 390 60, 400 55, 410 53' },
    { d: 'M595 230 C 560 260, 470 250, 430 300' },
  ],
  cameraFooter: 'Exibindo 9 de 1.847 registros.',
  cameraRecords: [
    { id: 'r1', cam: 'CAM 01', label: 'Recepção', date: '19/12/2025', duration: '6h19min', frames: [
      { at: '17h40', caption: 'Hóspedes chegando. Funcionária segura uma caixa.', scene: 'pessoas' },
      { at: '17h43', caption: 'Caixa no chão. Vidro espalhado.', scene: 'pessoas' },
      { at: '23h59', caption: 'Sem sinal.', scene: 'sem-sinal' },
    ] },
    { id: 'r2', cam: 'CAM 04', label: 'Entrada', date: '19/12/2025', duration: '6h19min', frames: [
      { at: '17h40', caption: 'Um carro chega ao portão.', scene: 'pessoas' },
      { at: '22h17', caption: 'Faróis na estrada. O carro retorna ao portão.', scene: 'pessoas' },
      { at: '22h18', caption: 'O mesmo carro chega ao portão.', scene: 'interferencia' },
    ] },
    { id: 'r3', cam: 'CAM 02', label: 'Cozinha', date: '19/12/2025', duration: '6h19min', frames: [
      { at: '19h20', caption: 'Helena cozinha. Uma taça de vinho na bancada.', scene: 'pessoas' },
      { at: '23h31', caption: 'A cozinha está vazia. O relógio da parede gira para trás.', scene: 'vazio' },
    ] },
    { id: 'r4', cam: 'CAM 05', label: 'Casa de máquinas', date: '19/12/2025', duration: '6h19min', important: true, frames: [
      { at: '22h04', caption: 'Mauro entra com uma lanterna.', scene: 'silhueta' },
      { at: '23h50', caption: 'Uma moça de uniforme entra correndo.', scene: 'silhueta' },
      { at: '23h59', caption: 'Clarão. Sem sinal.', scene: 'sem-sinal' },
    ] },
    { id: 'r5', cam: 'CAM 06', label: 'Construção interditada', date: '19/12/2025', duration: '6h19min', important: true, frames: [
      { at: '22h50', caption: 'Seis pessoas com lanternas diante de uma porta metálica no chão. Uma delas usa o uniforme da recepção.', scene: 'grupo-porta' },
      { at: '22h52', caption: 'A funcionária aponta para o painel ao lado da porta. Alguém tenta forçar a abertura.', scene: 'grupo-porta' },
      { at: '22h58', caption: 'A porta está entreaberta. Ninguém aparece no quadro.', scene: 'porta-aberta' },
    ] },
    { id: 'r6', cam: 'CAM 03', label: 'Corredor dos chalés', date: '19/12/2025', duration: '6h19min', frames: [
      { at: '21h07', caption: 'Um celular toca dentro de um chalé.', scene: 'vazio' },
      { at: '23h58', caption: 'Todas as portas abertas ao mesmo tempo.', scene: 'interferencia' },
    ] },
    { id: 'r7', cam: 'CAM 01', label: 'Recepção', date: '19/12/2025', duration: '6h19min', frames: [
      { at: '17h40', caption: 'A funcionária coloca a caixa no chão com cuidado. Ela olha para a câmera.', scene: 'pessoas' },
    ] },
    { id: 'r8', cam: 'CAM 06', label: 'Construção interditada', date: '19/12/2025', duration: '6h19min', frames: [
      { at: '23h06', caption: 'Ruído metálico. Poeira cai do teto.', scene: 'interferencia' },
    ] },
    { id: 'r9', cam: 'CAM 05', label: 'Casa de máquinas', date: '19/12/2025', duration: '6h19min', frames: [
      { at: '20h13', caption: 'O medidor gira rápido. Todos os disjuntores estão desligados.', scene: 'vazio' },
    ] },
  ],
  documents: [
    { id: 'adm-planta', category: 'adm', title: 'Planta da propriedade — 1974 (cópia)', date: '1974', body: 'Planta topográfica do terreno adquirido pela família Ribeiro em 1996. Há uma área hachurada sob a casa de máquinas com a anotação manuscrita: "NÃO ESCAVAR — estrutura antiga, laje de concreto". Uma linha tracejada liga a casa de máquinas à construção ao norte do lago, marcada como "galeria técnica P-2".' },
    { id: 'adm-energia', category: 'adm', title: 'Contas de energia — 2025', date: 'Jan–Nov/2025', body: 'Consumo médio mensal: 2.140 kWh.\nNovembro/2025: 9.870 kWh.\n\nNota de Beatriz, a caneta: "Mauro jura que desligou tudo. O medidor continua girando à noite. Pedir vistoria da Celesc."' },
    { id: 'adm-escritura', category: 'adm', title: 'Escritura do terreno', date: '1996', body: 'Compra e venda de imóvel rural em Urubici/SC. Vendedor: espólio de instituição de pesquisa desativada. Comprador: Osvaldo Ribeiro. Cláusula 7: "O comprador declara ciência da existência de estruturas subterrâneas pré-existentes, desativadas, cuja vistoria é de sua inteira responsabilidade."' },
    { id: 'adm-reserva', category: 'adm', title: 'Reserva — grupo Duarte', date: '02/12/2025', body: 'Reserva de 6 chalés para 19/12/2025. Responsável: Helena Duarte.\nDesconto aplicado: 70% (indicação).\nOrigem da indicação: e-mail sem remetente. Assunto: "Vocês precisam vir no dia 19".\nObservação do sistema: reserva criada 1.847 vezes.' },
    { id: 'adm-portal', category: 'adm', title: 'Log do portal da pousada', date: '19/12/2025', body: '17:40:00 sessão iniciada\n17:40:00 sessão iniciada\n17:40:00 sessão iniciada\n[...]\nERRO: data do servidor não avança após 23:59:59\nNota (B.R.): "Não mexer. Se o sistema reiniciar, eu perco ela de novo."' },
    { id: 'sci-pendulo', category: 'cientifico', title: 'Projeto Pêndulo — Relatório preliminar', date: '1979', body: 'Objetivo: investigar a interferência do elemento associado à Morte sobre a percepção e a passagem do tempo.\n\nO Regulador de Continuidade Temporal utiliza uma fonte paranormal de Morte estabilizada por bobinas de Energia. O dispositivo preserva um intervalo e permite repetir acontecimentos específicos.' },
    { id: 'sci-registro17', category: 'cientifico', title: 'Registro experimental nº 17', date: '1981', body: 'Intervalo estável: 6h19min.\nOs indivíduos submetidos ao fenômeno não reconhecem a repetição.\nExceção observada: registros magnéticos permanecem intactos após o reinício.\nRecomendação: manter fitas de referência dentro do perímetro.' },
    { id: 'sci-acumulo', category: 'cientifico', title: 'Nota sobre tempo potencial', date: '1982', body: 'Cada repetição produz um excedente — chamamos de tempo potencial. Ele não desaparece. Ele se acumula.\n\nAlgo foi atraído por esse acúmulo. A equipe noturna passou a chamá-lo de O Último Instante.' },
    { id: 'sci-emergencia', category: 'cientifico', title: 'Procedimento de emergência (incompleto)', date: 's/d', body: '1. Identificar o ponto de referência temporal.\n2. Romper a ligação entre o regulador e o ponto de referência.\n3. Somente então interromper a estabilização (bobinas).\n4. [página arrancada]\n\nAVISO: desligar a alimentação externa NÃO é suficiente.' },
    { id: 'sci-ponto', category: 'cientifico', title: 'Ponto de referência', date: 's/d', body: 'O regulador ancora o intervalo a um acontecimento de grande carga emocional — normalmente uma morte. Enquanto a ancoragem existir, o intervalo retorna a ele.\n\nNota recente, outra letra: "A âncora é a Lívia. 23h59. Casa de máquinas."' },
  ],
  tapes,
  outcomes: {
    A: { title: 'Bom dia', date: '20 de dezembro de 2025', lines: ['A tempestade passou.', 'Pela primeira vez, o relógio marcou meia-noite.', 'Obrigado por escolher a Pousada Vale do Cedro.'] },
    B: { title: 'Uma segunda chance', date: '20 de dezembro de 2025', lines: ['A recepção abre às 7h.', 'Lívia deixou um bilhete no seu chalé:', '"Eu lembro de tudo. Obrigada por me contarem a verdade dessa vez."'] },
    C: { title: 'Bem-vindo à Pousada Vale do Cedro', date: '19 de dezembro de 2025', lines: ['São 17h40.', 'Uma chuva fina escorre pelo para-brisa do carro.', 'Seu check-in foi realizado.'] },
    D: { title: 'Um lugar para esquecer o tempo', date: '20 de dezembro de 2025', lines: ['Sua reserva foi estendida por tempo indeterminado.', 'Um dos chalés permanece ocupado.', 'O relógio da recepção marca 23h59.'] },
  },
  electricalSecret: {
    combo: ['subsolo', 'cameras', 'radio'],
    requiresFlag: 'registro-subsolo',
    message: 'O monitor da CAM 06 acende sozinho. Um arquivo novo aparece: "P2_REGULADOR_19-12.rec". Na imagem, uma porta metálica no chão da construção interditada está aberta. Uma voz no rádio: "Ponto de referência estável. Ciclo mil oitocentos e quarenta e oito."',
  },
};
