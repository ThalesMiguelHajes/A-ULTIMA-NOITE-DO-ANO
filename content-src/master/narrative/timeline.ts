// LINHA DO TEMPO BASE — Ciclo 01, "A Confraternização".
// Os ciclos seguintes aplicam substituições sobre esta base (cycles.ts).
import type { Happening } from '../../../src/types/narrative';
import { t } from './time';

export const baseTimeline: Happening[] = [
  {
    id: 'h-chegada',
    time: t('17h40'),
    title: 'A chegada',
    location: 'estrada',
    npcs: ['osvaldo'],
    narration: `São cinco e quarenta da tarde.

Uma chuva fina escorre pelo para-brisa do carro, formando pequenos caminhos tortuosos pelo vidro, até serem interrompidos pelo movimento repetitivo dos limpadores.

Do lado de fora, a neblina cobre boa parte das montanhas.

As araucárias se estendem pelos dois lados da estrada.

O painel do carro marca onze graus.

O rádio apresenta três pequenas interferências.

À frente, uma placa de madeira surge entre a vegetação.

Pousada Vale do Cedro.`,
    details: ['Uma pinha cai sobre o teto do carro.', 'Um cachorro atravessa a estrada (Tico, o cachorro de Osvaldo).', 'Osvaldo acena duas vezes da varanda.'],
    questions: ['Quem está dirigindo?', 'Como vocês estão vestidos?', 'O que trouxeram para a viagem?', 'Quem estava escolhendo a música?', 'Como se sentem após o último ano?'],
    secret: 'Os três pequenos detalhes (pinha, cachorro, aceno duplo) são as âncoras de repetição: acontecerão no mesmo segundo em todos os ciclos. Anote mentalmente onde a pinha cai.',
    audio: ['amb-chuva-fina', 'amb-motor', 'amb-limpador', 'fx-pinha'],
  },
  {
    id: 'h-tacas',
    time: t('17h43'),
    title: 'A caixa de taças',
    location: 'varanda',
    npcs: ['livia'],
    narration: `Uma jovem utilizando um casaco amarelo mostarda atravessa a varanda carregando uma caixa de papelão.

Ela tenta equilibrar a caixa enquanto utiliza o ombro para empurrar uma porta.

Por um instante, consegue.

Então vocês escutam o som de vidro se quebrando.`,
    lines: [{ npc: 'livia', text: 'Meu Deus! Desculpa! Eu juro que normalmente sou mais cuidadosa.' }],
    details: ['Permita que os jogadores ajudem a recolher os cacos.'],
    objects: ['Caixa de papelão', 'Taças quebradas', 'Caneta azul', 'Crachá da recepção'],
    secret: 'Este acontecimento será a principal referência dos próximos ciclos: a forma como Lívia reage à caixa mede o quanto ela se lembra.',
    audio: ['fx-tacas'],
  },
  {
    id: 'h-checkin',
    time: t('17h50'),
    title: 'Check-in',
    location: 'recepcao',
    npcs: ['livia', 'beatriz'],
    narration: `O interior da pousada é consideravelmente mais quente.

O cheiro de madeira, café recém-passado e alguma coisa assando na cozinha preenche o ambiente.

Uma pequena lareira estala ao fundo.

Atrás do balcão, um relógio de parede marca cinco e quarenta e três.`,
    lines: [{ npc: 'livia', text: 'Vocês trabalham juntos, né? Eu tava tentando descobrir com o que vocês trabalham desde que a Helena fez a reserva.' }],
    details: ['O relógio está sete minutos atrasado.', 'Lívia entrega os códigos individuais do portal (PINs).'],
    secret: 'O relógio da recepção foi ligado ao sistema de sincronização da antiga estação. O atraso de sete minutos é constante em todos os ciclos.',
    consequences: 'Evento digital: orientar os jogadores a acessarem o site com seus PINs.',
    audio: ['amb-lareira', 'amb-conversas'],
  },
  {
    id: 'h-chales',
    time: t('18h10'),
    title: 'Distribuição dos chalés',
    location: 'area-chales',
    npcs: ['livia'],
    narration: `Lívia conduz o grupo pelo caminho de pedras molhadas até os chalés. As lanternas de ferro do corredor externo acendem uma a uma, com um pequeno atraso entre elas.

Chalé 01, Chalé 02 e Chalé 03 ficam para vocês. Helena fica no 04. Gustavo, no 05.

O último chalé, mais afastado, tem uma fita zebrada atravessada na porta.`,
    lines: [{ npc: 'livia', text: 'Aquele ali tá com um problema de infiltração. O seu Osvaldo tá esperando a chuva passar pra consertar.' }],
    details: ['Permita a exploração dos chalés.', 'Apresente o Chalé 06 como interditado.'],
    secret: 'O Chalé 06 possui vestígios de ciclos anteriores e uma antiga passagem de manutenção (alçapão sob o tapete).',
  },
  {
    id: 'h-sinuca',
    time: t('18h30'),
    title: 'Campeonato de sinuca',
    location: 'sala-jogos',
    npcs: ['gustavo', 'helena'],
    narration: `Gustavo já está com o taco na mão quando vocês entram, passando giz na ponta com uma seriedade exagerada.

O tecido verde da mesa está gasto no centro. No quadro de pontuação, nomes de hóspedes antigos foram apagados pela metade.`,
    lines: [{ npc: 'gustavo', text: 'Quem perder vai ter que lavar a louça do jantar. E eu já aviso que tô invicto desde que cheguei.' }],
    details: ['Permita brincadeiras e apostas narrativas.'],
    tests: ['Agilidade (teste de atributo) — o mestre pode aceitar Profissão ou outra perícia adequada à abordagem do jogador. Não usar Pontaria ou Adestramento automaticamente.'],
  },
  {
    id: 'h-foto',
    time: t('18h50'),
    title: 'A fotografia',
    location: 'sala-estar',
    npcs: ['helena', 'gustavo', 'osvaldo'],
    narration: `Helena aparece com uma câmera instantânea pendurada no pescoço e começa a empurrar todo mundo para perto da lareira.

Alguém reclama da luz. Ela não aceita reclamações.

O flash estoura uma vez. A fotografia desliza para fora da câmera, ainda branca, e Helena a sacode no ar enquanto a imagem aparece devagar.`,
    lines: [{ npc: 'helena', text: 'Vamos tirar uma foto. Todo mundo junto. Vai que ano que vem a gente não consegue reunir todo mundo de novo.' }],
    consequences: 'Cria a evidência FOTOGRAFIA 01 — CONFRATERNIZAÇÃO (E03). Na primeira versão, a fotografia parece comum.',
    secret: 'Nos ciclos seguintes a mesma fotografia muda: silhueta, figura de proporções impossíveis, posições trocadas, pousada abandonada.',
  },
  {
    id: 'h-radio-mauro',
    time: t('19h15'),
    title: 'O rádio de Mauro',
    location: 'varanda',
    npcs: ['mauro'],
    narration: `Na varanda, um homem de macacão azul está sentado num banquinho com um receptor portátil no colo. A antena telescópica está toda esticada e ele gira o botão de sintonia com o polegar, devagar, como quem procura alguma coisa específica.

O aparelho chia.`,
    lines: [{ npc: 'mauro', text: 'Essa porcaria vive pegando coisa que nem deveria estar transmitindo por aqui.' }],
    details: ['O aparelho emite uma sequência de três interferências.', 'Mauro guarda o rádio.'],
    consequences: 'Se os jogadores demonstrarem interesse e conseguirem convencê-lo, permita a entrega antecipada do aparelho.',
    events: ['847291'],
    audio: ['fx-interferencia'],
  },
  {
    id: 'h-jantar',
    time: t('19h40'),
    title: 'Jantar',
    location: 'salao',
    npcs: ['helena', 'gustavo', 'osvaldo', 'livia', 'beatriz', 'mauro'],
    narration: `A mesa comprida está posta para a confraternização.

Pinhão cozido em uma tigela de barro. Entrevero ainda chiando na panela de ferro. Polenta frita, carne assada, vinho da serra. Para depois: chocolate quente e uma torta de maçã com canela que Lívia jura ter sido feita pela avó.

As janelas estão embaçadas. Lá fora, a chuva não dá trégua.`,
    lines: [{ npc: 'helena', text: 'Rodada obrigatória: cada um conta a melhor lembrança do ano. Sem trabalho. Sem missão. Lembrança de gente.' }],
    details: ['Permita interpretação livre.', 'Helena pergunta a melhor lembrança de cada personagem.', 'Gustavo demonstra desconforto quando alguém menciona planos profissionais para o próximo ano.'],
    audio: ['amb-conversas'],
  },
  {
    id: 'h-oscilacao',
    time: t('20h13'),
    title: 'Primeira oscilação',
    location: 'salao',
    npcs: ['mauro', 'beatriz'],
    narration: `Todas as luzes enfraquecem ao mesmo tempo.

Um, dois, três segundos.

E voltam, como se nada tivesse acontecido.

Na recepção, o tique-taque do relógio de parede para.`,
    lines: [{ npc: 'mauro', text: 'Essa instalação elétrica ainda vai matar alguém.' }],
    details: ['Beatriz verifica o celular.'],
    tests: ['Percepção DT 15 — durante a oscilação, um som metálico parece ter vindo debaixo do piso.'],
    audio: ['fx-lampadas'],
  },
  {
    id: 'h-amigo',
    time: t('20h30'),
    title: 'Amigo secreto',
    location: 'sala-estar',
    npcs: ['helena', 'gustavo', 'osvaldo', 'livia'],
    narration: `A caixa de presentes é arrastada para o meio da sala. Papel de presente reaproveitado, fitas mal amarradas, um embrulho claramente feito no posto de gasolina.

Helena bate com a colher na taça.`,
    lines: [{ npc: 'helena', text: 'Antes de abrir qualquer coisa: discurso. Não adianta revirar os olhos, é tradição.' }],
    details: ['Permita que todos revelem os sorteados.', 'Gustavo entrega um presente ridículo.', 'Helena insiste em discursos de agradecimento.', 'Crie oportunidades para os personagens desenvolverem suas relações.'],
    events: ['591326'],
  },
  {
    id: 'h-ligacao',
    time: t('21h07'),
    title: 'A ligação',
    location: 'recepcao',
    npcs: [],
    narration: `O celular de um de vocês vibra sobre a mesa. Número desconhecido. Sem DDD.

"Alô?"

Interferência.

"Você consegue me ouvir?"

Uma pausa longa demais.

"Não deixa ela descer."

A ligação termina. Quando vocês procuram, o número não aparece no histórico.`,
    details: ['Escolha um jogador para receber a ligação.'],
    secret: 'É uma transmissão residual de um ciclo anterior.',
    audio: ['fx-telefone', 'fx-interferencia'],
  },
  {
    id: 'h-tempestade',
    time: t('21h30'),
    title: 'A tempestade',
    location: 'varanda',
    npcs: ['osvaldo', 'gustavo'],
    narration: `A chuva engrossa de uma vez. O vento empurra as janelas contra os batentes e as lanternas da varanda balançam, jogando sombras compridas sobre o gramado.

Osvaldo entra sacudindo o chapéu.`,
    lines: [
      { npc: 'osvaldo', text: 'Se alguém pensava em descer pra cidade, esquece. Com essa água a estrada vira sabão.' },
      { npc: 'gustavo', text: 'Ei... tem um minuto? Queria falar uma coisa com você. Só com você.' },
    ],
    details: ['Gustavo pode pedir para conversar em particular com um personagem e revela que pretende abandonar a Ordem.'],
    audio: ['amb-tempestade', 'fx-trovao'],
  },
  {
    id: 'h-mauro-desce',
    time: t('22h04'),
    title: 'Mauro desce',
    location: 'casa-maquinas',
    npcs: ['mauro', 'livia', 'beatriz'],
    narration: `Mauro passa pela recepção com uma lanterna, um molho de chaves tilintando no cinto e o rádio pendurado no ombro.

Não diz para onde vai. Ninguém pergunta.

Lívia acompanha ele com os olhos até a porta de serviço fechar.`,
    details: ['Mauro se dirige à casa de máquinas.', 'Lívia observa preocupada.', 'Beatriz começa a demonstrar ansiedade.'],
    secret: 'Se ninguém acompanhar Mauro, ele estará na casa de máquinas quando a energia cair às 22h43.',
  },
  {
    id: 'h-arvore',
    time: t('22h17'),
    title: 'A árvore',
    location: 'estrada',
    npcs: ['osvaldo'],
    narration: `Um estrondo atravessa a chuva. Grave, comprido, como madeira sendo partida por dentro.

Vem da estrada.

Osvaldo pega uma lanterna e sai sem fechar a porta.`,
    details: ['Uma árvore caiu bloqueando parte do acesso.', 'Osvaldo verifica a situação.', 'A saída permanece comprometida.'],
    irreversible: true,
    audio: ['fx-trovao'],
  },
  {
    id: 'h-apagao',
    time: t('22h43'),
    title: 'Queda de energia',
    location: 'recepcao',
    npcs: ['livia', 'beatriz', 'mauro'],
    narration: `Tudo apaga.

Não é uma oscilação. É o silêncio inteiro da pousada de uma vez: a geladeira, o aquecedor, o zumbido baixo das lâmpadas que vocês nem tinham percebido que existia.

Só a chuva continua.`,
    lines: [{ npc: 'beatriz', text: 'Lívia, fica aqui. Na recepção. Não sai daqui, tá me ouvindo?' }],
    details: ['Interrompa sons elétricos e iluminação narrativa.', 'Lívia procura uma lanterna.', 'Mauro não responde pelo rádio.'],
    irreversible: true,
    audio: ['fx-queda-energia'],
  },
  {
    id: 'h-som',
    time: t('23h06'),
    title: 'O som subterrâneo',
    location: 'salao',
    npcs: [],
    narration: `Um impacto metálico atravessa o piso.

Os copos na mesa vibram e se encostam uns nos outros com um tilintar fino.

Depois, nada.`,
    tests: ['Percepção DT 15 — o som apresenta uma cadência semelhante a um relógio.', 'Ocultismo DT 20 — a sensação possui características associadas ao elemento de Morte.'],
    audio: ['fx-porta-metal'],
  },
  {
    id: 'h-relogios',
    time: t('23h31'),
    title: 'Os relógios',
    location: 'recepcao',
    npcs: [],
    narration: `Os relógios da pousada param de concordar entre si.

O digital do micro-ondas mostra um horário. O do celular, outro. O relógio mecânico da recepção volta a funcionar sozinho, devagar demais, como se cada segundo custasse esforço.`,
    details: ['O celular de um personagem apresenta temporariamente a data de 20 de dezembro.'],
    audio: ['fx-relogio'],
  },
  {
    id: 'h-transmissao',
    time: t('23h50'),
    title: 'A transmissão',
    location: 'sala-estar',
    npcs: [],
    narration: `Todos os rádios ligam ao mesmo tempo. O da cozinha. O rádio-relógio do chalé. O receptor de Mauro, onde quer que ele esteja.

Uma voz extremamente distorcida repete:

"Seis horas. Dezenove minutos."

Depois:

"De novo."`,
    audio: ['fx-interferencia'],
  },
  {
    id: 'h-silencio',
    time: t('23h58'),
    title: 'O silêncio',
    location: 'sala-estar',
    npcs: [],
    narration: 'Leia a narração "Primeira morte — 23h58" (História → Narrações). Interrompa todos os sons ambientes e aguarde alguns segundos em silêncio.',
    narrationRef: 'morte-1',
  },
  {
    id: 'h-morte',
    time: t('23h59'),
    title: 'Primeira morte',
    location: 'sala-estar',
    npcs: [],
    narration: 'Leia a narração "Primeira morte — 23h59". Todos os personagens morrem. Execute a sequência sonora de reinício e entregue o código do segundo ciclo.',
    narrationRef: 'morte-2',
    consequences: 'Esta primeira morte estabelece a regra sobrenatural da aventura. Código do próximo ciclo: 175940.',
    events: ['175940'],
    audio: ['fx-grito', 'fx-reinicio'],
    irreversible: true,
  },
];
