import type { Scene } from '../../src/types';
import { narrations } from './story';

const N = (id: string) => narrations.find((n) => n.id === id)?.body ?? '';

export const scenes: Scene[] = [
  {
    id: 'cena-01', title: 'Chegada à pousada', time: '17h40', duration: '15 min', cycles: 'Todos', location: 'Portão principal',
    npcs: ['osvaldo'], goal: 'Estabelecer clima de descanso e os acontecimentos recorrentes.',
    blocks: [
      { kind: 'preparacao', text: 'Deixe chuva fina + motor do carro tocando antes de começar.' },
      { kind: 'audio', text: 'Chuva fina', ref: 'amb-chuva-fina' },
      { kind: 'audio', text: 'Motor de carro', ref: 'amb-motor' },
      { kind: 'narracao', text: N('abertura') },
      { kind: 'instrucao', text: 'Permita que os jogadores descrevam roupas, personagens, quem dirige e como se sentem. Repita a mesma narração nos reinícios.' },
      { kind: 'segredo', text: 'Acontecimentos recorrentes: pinha no teto, cachorro atravessa, rádio com 3 interferências, Lívia derruba a caixa, Osvaldo acena duas vezes, relógio da recepção 7 min atrasado.' },
      { kind: 'audio', text: 'Pinha caindo', ref: 'fx-pinha' },
    ],
    actions: ['Conversar no carro', 'Ligar o rádio do carro (91.70)', 'Observar a placa'],
    success: '—', failure: '—', evidence: ['ev-repeticoes'], audio: ['amb-chuva-fina', 'amb-motor', 'fx-pinha'], events: [], next: ['cena-02'], notes: '',
  },
  {
    id: 'cena-02', title: 'A caixa de taças e o check-in', time: '17h43–17h50', duration: '15 min', cycles: 'Todos', location: 'Recepção',
    npcs: ['livia', 'beatriz', 'helena', 'gustavo'], goal: 'Apresentar Lívia e Beatriz; entregar o acesso ao portal.',
    blocks: [
      { kind: 'audio', text: 'Taças quebrando', ref: 'fx-tacas' },
      { kind: 'narracao', text: 'A porta da recepção se abre com o sino. Uma moça de uniforme verde equilibra uma caixa de papelão maior do que ela. O barulho de vidro se espalha pelo piso de madeira.\n\n"Meu Deus, desculpa! Eu juro que normalmente sou mais cuidadosa."' },
      { kind: 'segredo', text: 'Progressão de Lívia por ciclo: ver ficha. No ciclo 05 ela espera na entrada e bate no vidro do carro.' },
      { kind: 'teste', text: 'Percepção DT 15: o relógio da recepção está 7 minutos atrasado (C2+).' },
      { kind: 'instrucao', text: 'Peça que cada jogador entre no portal com seu PIN. Beatriz: "O sistema anda apresentando alguns problemas. Se acontecer alguma coisa, me avisem."' },
    ],
    actions: ['Ajudar Lívia', 'Conversar com Beatriz', 'Observar o relógio'],
    success: 'Lívia simpatiza com quem ajudou — ela lembra disso primeiro nos ciclos seguintes.', failure: '—',
    evidence: ['ev-relogios'], audio: ['fx-tacas'], events: [], next: ['cena-03'], notes: '',
  },
  {
    id: 'cena-03', title: 'Fim de tarde na pousada', time: '18h10–19h40', duration: '20 min', cycles: 'Todos', location: 'Chalés / Sala de jogos / Sala de estar',
    npcs: ['gustavo', 'helena', 'mauro'], goal: 'Rotina, vínculos e primeiras pistas técnicas.',
    blocks: [
      { kind: 'narracao', text: 'O cheiro de lenha queimada se mistura ao do pinhão cozido. Na sala de jogos, Gustavo arruma as bolas de sinuca e anuncia, alto demais: "Quem perder lava a louça!"' },
      { kind: 'evento', text: 'Mauro reclama do rádio às 19h15. Se os jogadores se interessarem, entregue o rádio.', ref: '847291' },
      { kind: 'teste', text: 'Investigação DT 15: encontrar o caderno de frequências de Mauro.' },
      { kind: 'segredo', text: 'A foto de Helena às 18h50 muda entre ciclos.' },
    ],
    actions: ['Sinuca com Gustavo', 'Foto do grupo', 'Conversar com Mauro sobre o rádio'],
    success: 'Rádio liberado; caderno de frequências.', failure: 'Mauro fica desconfiado; rádio só depois do jantar.',
    evidence: ['ev-fotos', 'ev-caderno'], audio: ['amb-lareira', 'amb-conversas'], events: ['847291'], next: ['cena-04'], notes: '',
  },
  {
    id: 'cena-04', title: 'Jantar e amigo secreto', time: '19h40–21h07', duration: '20 min', cycles: 'Todos', location: 'Salão de refeições / Sala de estar',
    npcs: ['helena', 'gustavo', 'osvaldo', 'livia'], goal: 'Momento emocional; primeira oscilação elétrica.',
    blocks: [
      { kind: 'audio', text: 'Conversas de fundo', ref: 'amb-conversas' },
      { kind: 'narracao', text: 'A mesa longa do salão está coberta de travessas fumegantes: entrevero de pinhão, arroz carreteiro, polenta frita. Helena ergue a taça: "Gente, pelo amor de Deus, hoje ninguém vai falar de trabalho."' },
      { kind: 'segredo', text: '20h13: primeira oscilação elétrica. Gustavo pretende anunciar a saída da Ordem.' },
      { kind: 'evento', text: 'Amigo secreto às 20h30.', ref: '591326' },
      { kind: 'consequencia', text: 'Se os jogadores contarem a Gustavo sobre o loop, ele desiste de anunciar a saída.' },
    ],
    actions: ['Brindar', 'Abrir o amigo secreto', 'Perguntar a Osvaldo sobre a região'],
    success: 'Osvaldo conta histórias da "base dos militares" que existia ali.', failure: '—',
    evidence: [], audio: ['amb-conversas', 'fx-queda-energia'], events: ['591326'], next: ['cena-05'], notes: '',
  },
  {
    id: 'cena-05', title: 'A tempestade', time: '21h07–23h50', duration: '25 min', cycles: 'Todos', location: 'Toda a pousada',
    npcs: ['mauro', 'beatriz', 'livia'], goal: 'Escalada: ligação, árvore na estrada, queda de energia, ruído metálico.',
    blocks: [
      { kind: 'audio', text: 'Tempestade', ref: 'amb-tempestade' },
      { kind: 'narracao', text: 'O vento muda de direção de repente. As janelas tremem. Em algum lugar no escuro, um galho estala, e depois outro, e então o estrondo de uma árvore inteira tombando sobre a estrada.' },
      { kind: 'segredo', text: '22h04 Mauro desce à casa de máquinas. Se ninguém o acompanhar, Lívia vai atrás dele às 23h50 — e morre às 23h59.' },
      { kind: 'teste', text: 'Tecnologia DT 15: entender o gerador e o medidor que gira com tudo desligado.' },
      { kind: 'evento', text: 'Painel elétrico.', ref: '307184' },
      { kind: 'consequencia', text: 'Tentativas de fuga de carro: a estrada retorna ao portão (consome 30 min).' },
    ],
    actions: ['Acompanhar Mauro', 'Tentar fugir', 'Investigar o ruído metálico'],
    success: 'Descobrem o alçapão / consumo elétrico.', failure: 'Perdem tempo; anomalia.',
    evidence: ['ev-consumo', 'ev-entrada'], audio: ['amb-tempestade', 'fx-trovao', 'fx-queda-energia', 'fx-porta-metal'], events: ['307184'], next: ['cena-06'], notes: '',
  },
  {
    id: 'cena-06', title: 'A primeira morte', time: '23h50–23h59', duration: '10 min', cycles: 'Ciclo 01 (e demais, se não interrompido)', location: 'Sala de estar',
    npcs: ['livia', 'helena', 'gustavo'], goal: 'Choque. Morte coletiva e reinício.',
    blocks: [
      { kind: 'evento', text: '23h50: todos os rádios ligam em 106.66 (contagem).' },
      { kind: 'audio', text: 'Relógio', ref: 'fx-relogio' },
      { kind: 'narracao', text: N('morte-1') },
      { kind: 'instrucao', text: 'Interromper todos os sons ambientes. Aguardar alguns segundos em silêncio.' },
      { kind: 'audio', text: 'Grito', ref: 'fx-grito' },
      { kind: 'narracao', text: N('morte-2') },
      { kind: 'instrucao', text: 'Fazer uma pausa. Executar a sequência REINÍCIO. Repetir a narração das 17h40 palavra por palavra. Permitir que os jogadores interrompam.' },
    ],
    actions: [], success: '—', failure: '—', evidence: [], audio: ['fx-relogio', 'fx-grito', 'fx-lampadas', 'fx-reinicio'], events: ['175940'], next: ['cena-07'], notes: '',
  },
  {
    id: 'cena-07', title: 'Déjà-vu (ciclo 02)', time: '17h40', duration: '40 min', cycles: '02', location: 'Livre',
    npcs: ['livia', 'mauro'], goal: 'Os jogadores percebem o loop e começam a investigar.',
    blocks: [
      { kind: 'evento', text: 'Ativar ciclo 02 assim que a narração terminar.', ref: '175940' },
      { kind: 'evento', text: 'Primeira mensagem individual.', ref: '578231' },
      { kind: 'segredo', text: 'Lívia derruba a caixa e demonstra déjà-vu. 107.93 fica mais forte. Role 1 anomalia.' },
      { kind: 'evento', text: 'Gravador (fitas 01 e 02) — com Mauro ou na antena.', ref: '193704' },
    ],
    actions: ['Avisar Lívia', 'Procurar o rádio', 'Ouvir 101.37'], success: '—', failure: '—', evidence: ['ev-previsao', 'ev-fita-mauro'], audio: [], events: ['175940', '578231', '193704'], next: ['cena-08'], notes: '',
  },
  {
    id: 'cena-08', title: 'Inconsistência (ciclo 03)', time: '17h40', duration: '40 min', cycles: '03', location: 'Escritório / CFTV',
    npcs: ['beatriz', 'livia', 'helena'], goal: 'Câmeras, arquivos administrativos e Lívia reconhecendo.',
    blocks: [
      { kind: 'evento', text: 'Ciclo 03.', ref: '831572' },
      { kind: 'evento', text: 'Câmeras — 1.847 registros.', ref: '228461' },
      { kind: 'evento', text: 'Arquivos administrativos.', ref: '614820' },
      { kind: 'evento', text: 'Segunda mensagem individual.', ref: '904167' },
      { kind: 'teste', text: 'Tecnologia DT 20: recuperar o registro da CAM 06 (grupo + Lívia na porta metálica).' },
      { kind: 'segredo', text: 'Lívia para antes de derrubar a caixa e observa as mãos. Role 2 anomalias.' },
    ],
    actions: [], success: '—', failure: '—', evidence: ['ev-cameras', 'ev-planta', 'ev-log-portal'], audio: [], events: ['831572', '228461', '614820', '904167'], next: ['cena-09'], notes: '',
  },
  {
    id: 'cena-09', title: 'Deterioração e o subsolo (ciclo 04)', time: '17h40', duration: '35 min', cycles: '04', location: 'Casa de máquinas / Estação subterrânea',
    npcs: ['osvaldo', 'beatriz', 'mauro'], goal: 'Entrar na estação subterrânea e entender o regulador.',
    blocks: [
      { kind: 'evento', text: 'Ciclo 04.', ref: '492016' },
      { kind: 'teste', text: 'Diplomacia DT 15: Osvaldo revela a passagem (ou planta antiga).' },
      { kind: 'evento', text: 'Arquivos científicos.', ref: '441892' },
      { kind: 'teste', text: 'Investigação DT 20: interpretar os registros do Projeto Pêndulo.' },
      { kind: 'segredo', text: 'Lívia coloca a caixa no chão e chora. Role 3 anomalias.' },
      { kind: 'evento', text: 'Terceira mensagem individual.', ref: '362805' },
    ],
    actions: [], success: '—', failure: '—', evidence: ['ev-cientificos', 'ev-emergencia'], audio: ['amb-subterraneo'], events: ['492016', '441892', '362805'], next: ['cena-10'], notes: '',
  },
  {
    id: 'cena-10', title: 'Colapso e a câmara central', time: '17h40 → 23h59', duration: '45 min', cycles: '05 / Final', location: 'Câmara central',
    npcs: ['livia', 'beatriz'], goal: 'Confronto e decisão final.',
    blocks: [
      { kind: 'evento', text: 'Ciclo 05.', ref: '760328' },
      { kind: 'narracao', text: 'Ela está parada na entrada da pousada, na chuva, com as mãos vazias. Quando o carro para, ela se aproxima e bate no vidro duas vezes.\n\n"Quantas vezes vocês já me viram morrer?"' },
      { kind: 'evento', text: 'Manifestação final.', ref: '235959' },
      { kind: 'segredo', text: 'Use Desfechos → Objetivos do confronto. Não escolha o final automaticamente.' },
      { kind: 'evento', text: 'Liberar desfecho.', ref: '681307' },
    ],
    actions: [], success: '—', failure: '—', evidence: ['ev-morte-original', 'ev-manifestacao'], audio: ['amb-subterraneo', 'amb-zumbido', 'fx-coracao'], events: ['760328', '235959', '681307'], next: [], notes: '',
  },
];

export const cycles = [
  { cycle: 1, name: 'Normalidade', code: '', anomalies: 0, summary: 'Portal totalmente normal. Clima frio e chuva fina. Nenhuma referência explícita ao paranormal.' },
  { cycle: 2, name: 'Déjà-vu', code: '175940', anomalies: 1, summary: 'Mensagens discretamente repetidas. Relógio da pousada sete minutos atrasado. Uma reserva duplicada. Pequenas interferências visuais.' },
  { cycle: 3, name: 'Inconsistência', code: '831572', anomalies: 2, summary: 'Fotografias alteradas. Mensagens de horários futuros. Informações conflitantes. Temperaturas impossíveis. Lívia começa a demonstrar reconhecimento.' },
  { cycle: 4, name: 'Deterioração', code: '492016', anomalies: 3, summary: 'Sinais de abandono. Datas repetidas. Avisos antigos reaparecem. O mapa apresenta caminhos adicionais. Lívia começa a recordar ciclos anteriores.' },
  { cycle: 5, name: 'Colapso', code: '760328', anomalies: 0, summary: 'Portal parcialmente corrompido. Mensagens sobre mortes anteriores. Relógios presos em 23h59. Lívia reconhece os personagens.' },
  { cycle: 6, name: 'Final — Manifestação', code: '235959', anomalies: 0, summary: 'Interface paranormal mais intensa. Elementos de Morte e Energia. Acesso aos acontecimentos finais.' },
];
