// AMBIENTES 01–13 + ambientes de passagem.
import type { EnvObject, Environment } from '../../../src/types/narrative';

export const o = (id: string, name: string, description: string, extra: Partial<EnvObject> = {}): EnvObject => ({ id, name, description, ...extra });

export const environmentsA: Environment[] = [
  {
    id: 'estrada',
    number: 1,
    name: 'Estrada de acesso',
    category: 'exterior',
    mapId: 'L01',
    short: 'Estrada de terra entre araucárias; o caminho que sempre volta.',
    narration: {
      first: `A estrada de terra serpenteia entre araucárias altas e silenciosas.

A chuva transforma pequenos buracos em poças escuras.

De ambos os lados, a neblina esconde qualquer coisa que esteja além de alguns metros.`,
      return: 'As mesmas poças, nos mesmos lugares. A marca dos pneus de vocês ainda está ali, só que agora parece mais antiga do que deveria.',
      night: 'À noite, a estrada é só o alcance dos faróis. As araucárias viram colunas pretas contra um céu um pouco menos preto. Os olhos de algum bicho refletem a luz e somem.',
      blackout: 'Sem as luzes da pousada atrás de vocês, não há referência nenhuma. A lanterna ilumina chuva caindo e mais nada. O barulho da água esconde o dos passos.',
      c2: 'Vocês reconhecem cada curva antes dela aparecer. A pinha bate no teto do carro exatamente onde bateu da outra vez.',
      c3: 'A pinha cai antes do lugar de sempre. No meio da estrada, o cachorro para e fica olhando para dentro do carro, sem medo nenhum.',
      c4: 'Algumas araucárias estão completamente secas, os galhos cinzentos como se tivessem morrido há anos. A placa da pousada está desbotada e torta.',
      c5: 'A chuva para no ar. Gotas suspensas, imóveis, refletindo os faróis por alguns segundos, antes de voltarem a cair todas de uma vez.',
      collapse: 'A estrada termina em lodo escuro a poucos metros do portão. Do outro lado, a mesma placa, repetida três vezes ao longo do caminho.',
    },
    sounds: ['amb-chuva-fina', 'amb-motor', 'amb-limpador', 'amb-floresta'],
    smell: 'Terra molhada, resina de araucária, gasolina do escapamento.',
    temperature: '11 °C, umidade alta.',
    lighting: 'Cinza do fim de tarde; à noite, apenas faróis e lanternas.',
    objects: [
      o('estrada-placa', 'Placa da pousada', 'Placa de madeira entalhada com o nome Pousada Vale do Cedro e o desenho de uma araucária.', {
        actions: ['Olhar o verso', 'Limpar o musgo'],
        found: 'No verso, gravada na madeira, uma marca semelhante a uma espiral.',
        secret: 'A espiral é o mesmo símbolo do núcleo da câmara central: foi riscada por alguém de um ciclo anterior.',
        time: 2,
      }),
      o('estrada-pegadas', 'Pegadas na lama', 'Pegadas de bota na lateral da estrada, já se enchendo de água.', {
        tests: ['Sobrevivência DT 15'],
        found: 'Algumas pegadas começam e terminam no mesmo ponto, como se alguém tivesse aparecido ali e desaparecido.',
        failure: 'Parecem só pegadas de algum funcionário da pousada.',
        secret: 'São pegadas dos próprios agentes em um ciclo anterior.',
        time: 5,
      }),
      o('estrada-arvore', 'Árvore inclinada', 'Uma araucária enorme, inclinada sobre a estrada, com as raízes parcialmente expostas pela chuva.', {
        actions: ['Escorar', 'Cortar com ferramentas da caminhonete', 'Avisar Osvaldo'],
        found: 'Pode cair às 22h17. Os personagens podem intervir.',
        failure: 'Se ninguém intervier, ela cai às 22h17 e bloqueia parte do acesso.',
        secret: 'Mesmo removida, o fenômeno produz outra consequência ambiental: a estrada nunca deixa de estar comprometida.',
        time: 10,
      }),
      o('estrada-cachorro', 'Cachorro', 'Vira-lata caramelo, molhado, com uma coleira de couro.', {
        actions: ['Chamar', 'Ler a coleira', 'Seguir'],
        found: 'A coleira tem o nome Tico. Pertence a Osvaldo. Se levado para perto da construção interditada, ele recua e choraminga.',
        time: 2,
      }),
      o('estrada-marco', 'Marco quilométrico', 'Um pequeno marco de concreto pintado de branco: KM 7.', {
        found: 'O marco continua com o mesmo número mesmo depois de vários minutos de viagem.',
        secret: 'Prova física de que a estrada é um laço: útil para convencer jogadores céticos.',
        evidence: [],
        time: 2,
      }),
    ],
    tests: ['Sobrevivência DT 15 — pegadas que começam do nada.', 'Percepção DT 15 — o cachorro passa sempre no mesmo segundo.'],
    secrets: ['A estrada sempre retorna ao portão (a partir do ciclo 02, tentativas de fuga levam ~10 minutos narrativos).'],
    connections: ['portao', 'trilha', 'estacionamento'],
    investigationTime: 'Observação rápida: 2 min · Busca simples: 5 min',
    events: [],
  },
  {
    id: 'portao',
    number: 26,
    name: 'Portão principal',
    category: 'exterior',
    mapId: 'L01',
    short: 'Portão de ferro com duas lanternas e a araucária entalhada.',
    narration: {
      first: 'Duas lanternas de ferro marcam a entrada. O portão está aberto, preso por uma corrente enrolada no pilar. A araucária entalhada na madeira escorre água.',
      return: 'O portão continua aberto. Vocês não lembram de ter visto a corrente tão enferrujada.',
      night: 'As lanternas acesas criam duas ilhas de luz amarela. Fora delas, a neblina parece mais espessa.',
      blackout: 'As lanternas apagaram junto com a pousada. O portão range sozinho com o vento.',
      c2: 'Vocês reconhecem as duas lanternas de ferro antes de chegar. O mesmo rangido do portão, no mesmo tom.',
      c3: 'Na madeira do pilar há riscos verticais, como alguém contando dias. Vocês não os viram da outra vez.',
      c4: 'Uma das lanternas está quebrada, o vidro no chão já coberto de musgo.',
      c5: 'O portão está fechado e trancado por dentro. A corrente é nova. O cadeado é o mesmo da construção interditada.',
      collapse: 'Há três portões, um atrás do outro, idênticos.',
    },
    sounds: ['amb-chuva-fina', 'amb-vento'],
    smell: 'Ferro molhado.',
    temperature: '11 °C.',
    lighting: 'Lanternas de ferro amareladas.',
    objects: [
      o('portao-riscos', 'Riscos no pilar', 'Marcas verticais agrupadas de cinco em cinco, riscadas com algo metálico.', { minCycle: 3, found: 'Contam centenas de noites. Os riscos mais recentes estão na altura da mão de um dos agentes.', time: 2 }),
    ],
    tests: [],
    secrets: ['Ponto de retorno de todas as tentativas de fuga.'],
    connections: ['estrada', 'estacionamento', 'varanda'],
    investigationTime: 'Observação rápida: 2 min',
    events: [],
  },
  {
    id: 'estacionamento',
    number: 2,
    name: 'Estacionamento',
    category: 'exterior',
    mapId: 'L02',
    short: 'Cascalho, luminárias de ferro e a caminhonete vermelha de Osvaldo.',
    narration: {
      first: `O estacionamento é formado por uma área de cascalho cercada por pequenas luminárias de ferro.

A água escorre pela lataria dos veículos estacionados.

Uma velha caminhonete vermelha ocupa o espaço mais próximo da entrada de serviço.`,
      return: 'O cascalho range do mesmo jeito. O carro de vocês está onde deixaram, os vidros embaçados por dentro.',
      night: 'As luminárias de ferro iluminam círculos pequenos no cascalho. Entre eles, os carros são só formas escuras com gotas brilhando.',
      blackout: 'Sem as luminárias, só o reflexo da lanterna na lataria molhada. O alarme de algum carro pisca uma luz vermelha, em silêncio.',
      c2: 'O carro de vocês está estacionado exatamente na mesma vaga, mas vocês chegaram agora. O motor ainda está quente.',
      c3: 'As marcas de pneu no cascalho dão voltas e voltas ao redor da propriedade, sobrepostas.',
      c4: 'A caminhonete vermelha está coberta de folhas secas, como se não saísse dali há meses. Um dos pneus está murcho.',
      c5: 'Há mais carros do que deveria. Todos iguais ao de vocês. Todos com a mesma placa.',
      collapse: 'O cascalho está coberto por uma camada fina de lodo escuro que não escorre com a chuva.',
    },
    sounds: ['amb-chuva-fina'],
    smell: 'Óleo, borracha molhada, pinho.',
    temperature: '11 °C.',
    lighting: 'Luminárias de ferro baixas.',
    objects: [
      o('est-carro', 'Veículo dos agentes', 'O carro em que vocês chegaram.', { found: 'Contém bagagens e equipamentos que tenham sido declarados pelos jogadores.', actions: ['Abrir porta-malas', 'Ligar o rádio do carro'], time: 2 }),
      o('est-caminhonete', 'Caminhonete de Osvaldo', 'Caminhonete vermelha antiga com a caçamba coberta.', { found: 'Ferramentas, uma corda e uma lona.', collectable: true, time: 5 }),
      o('est-moto', 'Motocicleta de Mauro', 'Moto de baixa cilindrada com um baú traseiro trancado com arame.', { found: 'Compartimento com fusíveis e uma pequena lanterna.', collectable: true, time: 2 }),
      o('est-bicicleta', 'Bicicleta de Lívia', 'Bicicleta com cesta de vime, encostada na parede da entrada de serviço.', { found: 'Na cesta, uma capa de chuva amarela dobrada.', secret: 'A mesma capa aparece nas imagens das câmeras ao lado da porta metálica.', time: 2 }),
      o('est-pneus', 'Marcas de pneus', 'Sulcos profundos no cascalho.', { tests: ['Investigação DT 15'], found: 'Algumas marcas circulam repetidamente a propriedade, como se um carro tivesse dado a volta dezenas de vezes.', failure: 'Só marcas de carros chegando e saindo.', time: 5 }),
    ],
    tests: ['Investigação DT 15 — marcas de pneus circulando a propriedade.'],
    secrets: ['As marcas circulares são de tentativas de fuga dos próprios agentes em ciclos anteriores.'],
    connections: ['portao', 'recepcao', 'area-chales', 'area-servico'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'varanda',
    number: 27,
    name: 'Varanda e entrada',
    category: 'pousada',
    mapId: 'L03',
    short: 'Varanda de madeira coberta; onde Osvaldo acena e Mauro ajusta o rádio.',
    narration: {
      first: 'Uma varanda comprida de madeira contorna a frente da pousada. Cadeiras de balanço, um capacho escrito "Bem-vindos" e vasos de hortênsias encharcadas.',
      return: 'As cadeiras de balanço se mexem devagar com o vento. Uma delas balança mais que as outras.',
      night: 'As luzes da varanda atraem mariposas que batem nas lâmpadas. Do lado de fora do alcance delas, a escuridão é total.',
      blackout: 'A varanda é a fronteira entre a escuridão de dentro e a de fora. A chuva bate no telhado de zinco com força.',
      c2: 'Osvaldo acena duas vezes. Vocês sabiam que ele ia acenar duas vezes.',
      c3: 'Há pegadas molhadas no assoalho que vão da porta até a beirada e param no ar.',
      c4: 'Uma das tábuas está podre e afunda quando alguém pisa. As hortênsias estão secas.',
      c5: 'A varanda está coberta de folhas mortas. Uma das cadeiras de balanço está virada para a parede.',
      collapse: 'Do teto escorre lodo escuro, em fios lentos, que não chegam ao chão.',
    },
    sounds: ['amb-chuva-fina', 'amb-vento'],
    smell: 'Madeira molhada e terra.',
    temperature: '12 °C.',
    lighting: 'Lâmpadas amareladas sob o beiral.',
    objects: [
      o('var-banco', 'Banquinho de Mauro', 'Banquinho de madeira com um rolo de fita isolante esquecido.', { found: 'Sob o banco, um papel com frequências anotadas a lápis: 96.45 e 101.37.', evidence: ['E05'], time: 2 }),
    ],
    tests: [],
    secrets: [],
    connections: ['portao', 'recepcao', 'sala-estar', 'salao'],
    investigationTime: 'Observação rápida: 2 min',
    events: ['847291'],
  },
  {
    id: 'recepcao',
    number: 3,
    name: 'Recepção',
    category: 'pousada',
    mapId: 'L03',
    short: 'Balcão de madeira, relógio sete minutos atrasado, computador do portal.',
    narration: {
      first: `O ambiente é acolhedor.

Um balcão de madeira ocupa a parede oposta à entrada, decorado com pequenos vasos de flores secas e uma placa de boas-vindas.

Atrás dele, um relógio mecânico marca as horas com um tique-taque constante.

O cheiro de café recém-passado se mistura ao da madeira aquecida pela lareira.`,
      return: 'O tique-taque do relógio é a primeira coisa que vocês escutam ao entrar. Lívia levanta os olhos do computador e sorri.',
      night: 'Só a luminária do balcão está acesa. O resto da recepção fica em penumbra, e o relógio parece mais alto no silêncio.',
      blackout: 'O monitor apagado reflete a lanterna. O relógio mecânico continua andando, alheio à falta de energia. É o único som.',
      c2: `O mesmo cheiro de café ocupa a recepção.

As mesmas flores secas estão posicionadas sobre o balcão.

Desta vez, entretanto, vocês reconhecem cada pequeno detalhe antes mesmo de olhar para ele.`,
      c3: 'O monitor da recepção reinicia sozinho e mostra uma lista de arquivos com datas idênticas. Beatriz fecha a janela rápido demais.',
      c4: `O balcão apresenta pequenas rachaduras.

Uma camada de poeira cobre objetos que vocês lembram ter visto perfeitamente limpos há poucos minutos.

O relógio continua marcando o mesmo horário.`,
      c5: `O ambiente parece ter sido abandonado há décadas.

O papel de parede se desprende em pequenas tiras.

A madeira está escurecida.

No centro do balcão, uma caneca permanece cheia de café.

O café ainda está quente.`,
      collapse: 'O relógio da recepção está no chão, aberto, e o mecanismo continua girando ao contrário.',
    },
    sounds: ['amb-lareira', 'fx-relogio', 'amb-conversas'],
    smell: 'Café recém-passado, madeira aquecida, cera de assoalho.',
    temperature: '21 °C.',
    lighting: 'Lustre de ferro e luminária de balcão.',
    objects: [
      o('rec-relogio', 'Relógio de parede', 'Relógio mecânico de pêndulo, de madeira escura.', {
        tests: ['Investigação DT 15 — marcas de manutenção na parte traseira', 'Tecnologia DT 20 — o mecanismo recebe interferências periódicas'],
        found: 'Está sete minutos atrasado. Atrás dele, marcas recentes de chave de fenda e um fio fino que entra na parede.',
        secret: 'O relógio foi ligado ao sistema de sincronização da antiga estação durante reformas realizadas na propriedade.',
        evidence: ['E01'],
        time: 5,
      }),
      o('rec-computador', 'Computador da recepção', 'PC antigo com o sistema de reservas e o portal dos hóspedes.', {
        tests: ['Tecnologia DT 15 — recuperar registros disponíveis'],
        actions: ['Pedir acesso a Beatriz', 'Acessar escondido'],
        found: 'Reservas e acesso ao sistema administrativo. A partir do ciclo 02, a reserva do grupo aparece duplicada.',
        evidence: ['E02'],
        events: ['614820'],
        time: 10,
      }),
      o('rec-perdidos', 'Gaveta de objetos perdidos', 'Gaveta funda sob o balcão, com etiqueta escrita à mão.', {
        found: 'Guarda-chuva, óculos, chaveiro antigo, carregador, uma pilha AA e uma fotografia de 1991 mostrando a velha estação meteorológica.',
        collectable: true,
        time: 5,
      }),
      o('rec-livro', 'Livro de hóspedes', 'Livro de capa de couro com assinaturas de anos de hóspedes.', {
        tests: ['Investigação DT 15'],
        found: 'Assinaturas idênticas aparecem em registros repetidos da mesma data: 19/12/2025, página após página.',
        failure: 'Um livro de hóspedes comum, com muitas assinaturas de dezembro.',
        time: 5,
      }),
      o('rec-chaves', 'Quadro de chaves', 'Quadro de madeira com ganchos numerados.', { found: 'Chaves dos chalés e espaços de serviço. A chave do Chalé 06 está ausente.', time: 2 }),
      o('rec-telefone', 'Telefone fixo', 'Telefone bege de disco, com fio enrolado.', { found: 'Às 21h07 pode transmitir uma ligação residual.', time: 2 }),
      o('rec-caneca', 'Caneca de Lívia', 'Caneca de cerâmica amarela com uma frase escrita.', {
        found: 'A inscrição diz: "Hoje vai ser um bom dia."',
        cycleNotes: { 4: 'A inscrição agora diz: "Hoje vai ser o mesmo dia."', 5: 'A inscrição foi raspada. Por baixo, à caneta: "Me contem a verdade."' },
        time: 2,
      }),
      o('rec-mapa', 'Mapa turístico', 'Mapa ilustrado da região, preso na parede com tachinhas.', {
        actions: ['Retirar a etiqueta'],
        found: 'Uma região próxima ao lago foi coberta com uma etiqueta. Retirá-la revela a marcação do acesso à estação antiga.',
        evidence: ['E12'],
        time: 2,
      }),
    ],
    tests: ['Tecnologia DT 15 — computador.', 'Investigação DT 15 — relógio e livro de hóspedes.'],
    secrets: ['O relógio está ligado à sincronização da estação.', 'Beatriz mantém registros do sistema que mostram reinícios.'],
    connections: ['salao', 'escritorio', 'sala-estar', 'varanda'],
    investigationTime: 'Busca detalhada: 10 min',
    events: ['614820'],
  },
  {
    id: 'sala-estar',
    number: 4,
    name: 'Sala de estar',
    category: 'pousada',
    mapId: 'L04',
    short: 'Lareira de pedra, sofás de couro, a fotografia de Helena.',
    narration: {
      first: `Uma lareira de pedras ocupa quase toda a parede central.

Sofás de couro e poltronas antigas estão distribuídos ao redor de um tapete espesso.

Sobre a mesa de centro existem livros, revistas e algumas canecas de chocolate quente.

O som da chuva contra as janelas parece distante.`,
      return: 'O fogo baixou um pouco. Alguém deixou uma caneca pela metade sobre o braço do sofá.',
      night: 'A lareira é a única luz da sala. As sombras das poltronas se esticam no teto e mexem quando a chama mexe.',
      blackout: 'A lareira ainda arde, e de repente é a coisa mais importante da pousada. Todo mundo acaba se reunindo perto dela sem combinar.',
      c2: 'As mesmas canecas, as mesmas revistas abertas na mesma página. A lenha estala no mesmo ritmo.',
      c3: 'No reflexo da janela principal, um de vocês demora três segundos para se mexer.',
      c4: 'O couro dos sofás está rachado. As fotos nas molduras estão amareladas, e em algumas os rostos estão borrados.',
      c5: 'A lareira está apagada há tanto tempo que há um ninho de passarinho dentro. Mesmo assim, a sala está quente.',
      collapse: 'O tapete está encharcado de lodo. A lareira acende sozinha e queima sem lenha.',
    },
    sounds: ['amb-lareira', 'amb-conversas'],
    smell: 'Fumaça de lenha, chocolate quente, couro velho.',
    temperature: '23 °C perto da lareira.',
    lighting: 'Lareira e abajures de pano.',
    objects: [
      o('se-lareira', 'Lareira', 'Lareira de pedra com grade de ferro.', { tests: ['Investigação DT 15'], found: 'Entre as cinzas, fragmentos de papel queimado. Um deles menciona o nome "Pêndulo".', failure: 'Só cinzas e lenha.', evidence: ['E16'], time: 5 }),
      o('se-estante', 'Estante de livros', 'Livros regionais, romances, revistas antigas.', { found: 'Um manual antigo de eletrônica com anotações de Mauro nas margens (frequências e horários).', evidence: ['E04'], time: 5 }),
      o('se-molduras', 'Molduras fotográficas', 'Fotografias em preto e branco da construção da pousada.', { found: 'Uma delas mostra a entrada original da estação, antes de ser coberta pela construção interditada.', evidence: ['E12'], time: 2 }),
      o('se-janela', 'Janela principal', 'Janela grande voltada para o lago.', { minCycle: 3, found: 'A partir do terceiro ciclo, o reflexo pode apresentar um atraso.', time: 2 }),
      o('se-sofa', 'Sofá', 'Sofá de couro de três lugares.', { found: 'Uma chave pequena presa entre as almofadas. Abre a gaveta trancada do escritório.', collectable: true, time: 2 }),
      o('se-presentes', 'Caixa de presentes', 'Caixa de papelão decorada para o amigo secreto.', { events: ['591326'], found: 'Os presentes da confraternização.', time: 2 }),
      o('se-tv', 'Televisão', 'TV de tubo sobre um rack de madeira, sem cabo de antena.', { found: 'Pode apresentar imagens das câmeras sem estar conectada ao sistema de segurança.', secret: 'A TV capta o sinal residual do CFTV através da rede da estação.', time: 2 }),
    ],
    tests: ['Investigação DT 15 — papel queimado na lareira.'],
    secrets: ['Ponto de encontro da morte às 23h59 nos primeiros ciclos.'],
    connections: ['recepcao', 'sala-jogos', 'salao', 'varanda'],
    investigationTime: 'Busca simples: 5 min',
    events: ['591326'],
  },
  {
    id: 'salao',
    number: 5,
    name: 'Salão de refeições',
    category: 'pousada',
    mapId: 'L05',
    short: 'Mesa comprida, lustres amarelados, o lugar extra que aparece.',
    narration: {
      first: `Uma mesa comprida ocupa o centro do salão.

Pratos de cerâmica, taças e talheres cuidadosamente organizados refletem a iluminação amarelada dos lustres.

O cheiro de carne assada e especiarias torna o ambiente particularmente confortável.`,
      return: 'Os guardanapos de pano continuam dobrados em leque. Alguém já abriu uma garrafa de vinho.',
      night: 'Os lustres foram reduzidos à metade. As taças vazias refletem as chamas das velas do aparador.',
      blackout: 'Na escuridão, a mesa parece não ter fim. A lanterna corre pelos pratos e para em uma cadeira puxada para trás que ninguém puxou.',
      c2: 'Há um lugar a mais posto à mesa. Prato, talheres, taça. Ninguém sabe para quem.',
      c3: 'No quadro de avisos, entre a programação, um papel escrito à mão: "Não permita que o jantar termine."',
      c4: 'A toalha de mesa tem manchas de vinho antigas, secas. Os lustres têm teias de aranha.',
      c5: 'A mesa está posta para dezenas de pessoas. Os pratos estão cobertos de poeira, menos oito.',
      collapse: 'Todos os pratos estão servidos com a mesma refeição, em estágios diferentes de apodrecimento.',
    },
    sounds: ['amb-conversas', 'amb-chuva-fina'],
    smell: 'Carne assada, especiarias, vinho tinto.',
    temperature: '22 °C.',
    lighting: 'Lustres de ferro com lâmpadas amareladas; velas no aparador.',
    objects: [
      o('sa-mesa', 'Mesa principal', 'Mesa comprida de madeira maciça.', { found: 'Preparada para os oito integrantes da confraternização.', cycleNotes: { 2: 'Surge um lugar adicional.' }, time: 2 }),
      o('sa-vinho', 'Garrafas de vinho', 'Vinhos da serra catarinense sobre o aparador.', { found: 'Uma das garrafas pode estar congelada (anomalia opcional), apesar do salão quente.', time: 2 }),
      o('sa-relogio', 'Relógio decorativo', 'Relógio de parede com algarismos romanos.', { found: 'Marca horários diferentes do relógio da recepção.', evidence: ['E01'], time: 2 }),
      o('sa-aparador', 'Aparador', 'Móvel de madeira com gavetas.', { found: 'Velas, fósforos e panos de mesa.', collectable: true, time: 2 }),
      o('sa-avisos', 'Quadro de avisos', 'Quadro de cortiça com a programação da confraternização.', { cycleNotes: { 3: 'Aparece um aviso escrito à mão: "Não permita que o jantar termine."' }, found: 'Programação da confraternização.', time: 2 }),
      o('sa-retrato', 'Porta-retratos antigo', 'Fotografia do vale antes da pousada.', { found: 'Mostra a região antes da construção da pousada: no lugar dos chalés, uma torre metálica.', time: 2 }),
    ],
    tests: [],
    secrets: ['O lugar extra é para Lívia, que morreu antes do primeiro jantar da noite original.'],
    connections: ['sala-estar', 'cozinha', 'varanda'],
    investigationTime: 'Observação rápida: 2 min',
    events: [],
  },
  {
    id: 'cozinha',
    number: 6,
    name: 'Cozinha',
    category: 'pousada',
    mapId: 'L06',
    short: 'Fogão quente, rádio branco antigo, torneira que recolhe as gotas.',
    narration: {
      first: `O calor do fogão torna a cozinha consideravelmente mais quente que o restante da pousada.

Panelas penduradas refletem a luz das lâmpadas.

O cheiro de alho, cebola e manteiga permanece no ar.

Uma torneira pinga lentamente sobre a pia de metal.`,
      return: 'A panela do entrevero continua no fogo baixo. A torneira continua pingando.',
      night: 'A cozinha fica sem ninguém depois do jantar. Só a luz de dentro da geladeira quando alguém abre, e o pinga-pinga da torneira.',
      blackout: `Sem as luzes e o som dos equipamentos, a cozinha parece consideravelmente maior.

A luz da lanterna se reflete nas panelas penduradas.

Uma única gota cai sobre a pia.

Depois outra.

Sempre no mesmo intervalo.`,
      c2: 'Os mesmos temperos nos mesmos potes. A mesma colher de pau esquecida dentro da panela.',
      c3: 'A torneira começa a recolher as próprias gotas: elas sobem da pia de volta para dentro do metal.',
      c4: 'O quadro de funcionários mostra turnos repetidos para a mesma data, escritos com letras diferentes.',
      c5: 'As panelas estão enferrujadas. O fogão está frio. Mesmo assim, o cheiro de alho e manteiga continua.',
      collapse: 'O rádio branco toca sozinho a contagem regressiva de 106.66, alto demais.',
    },
    sounds: ['amb-conversas'],
    smell: 'Alho, cebola, manteiga, pinhão cozido.',
    temperature: '26 °C.',
    lighting: 'Lâmpadas fluorescentes brancas.',
    objects: [
      o('co-geladeira', 'Geladeira industrial', 'Geladeira de inox de duas portas.', { tests: ['Medicina ou Ciências DT 15'], found: 'Alimentos, gelo e sobremesas.', cycleNotes: { 3: 'Alimentos iguais apresentam estágios diferentes de decomposição; o teste permite reconhecer a inconsistência.' }, time: 5 }),
      o('co-radio', 'Rádio de cozinha', 'Aparelho antigo de plástico branco.', { tests: ['Percepção DT 15 — funciona ocasionalmente sem energia', 'Tecnologia DT 20 — interferência em 101.37 MHz'], found: 'Fica ligado em 87.90 tocando música regional.', evidence: ['E05'], time: 5 }),
      o('co-gaveta', 'Gaveta de utensílios', 'Gaveta larga ao lado do fogão.', { found: 'Facas, tesouras, abridores e utensílios comuns.', collectable: true, time: 2 }),
      o('co-limpeza', 'Armário de limpeza', 'Armário estreito embaixo da pia.', { found: 'Produtos domésticos, panos e luvas.', collectable: true, time: 2 }),
      o('co-quadro', 'Quadro de funcionários', 'Quadro branco com escala de turnos.', { found: 'Horários de Lívia, Mauro e Beatriz.', cycleNotes: { 4: 'Apresenta turnos repetidos para a mesma data.' }, time: 2 }),
      o('co-torneira', 'Torneira', 'Torneira de metal pingando sobre a pia.', { cycleNotes: { 3: 'As gotas retornam à torneira.' }, found: 'Uma torneira com defeito.', time: 2 }),
      o('co-porta', 'Porta de serviço', 'Porta pesada com mola.', { found: 'Permite chegar rapidamente ao depósito e à casa de máquinas.', time: 2 }),
    ],
    tests: ['Medicina/Ciências DT 15 — decomposição inconsistente (ciclo 03+).'],
    secrets: ['O rádio branco capta 101.37 mesmo sem energia: está na linha da antena.'],
    connections: ['salao', 'deposito', 'area-servico'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'sala-jogos',
    number: 7,
    name: 'Sala de jogos',
    category: 'pousada',
    mapId: 'L07',
    short: 'Sinuca de tecido verde, alvo de dardos, a caixa de som de Gustavo.',
    narration: {
      first: `Uma mesa de sinuca de tecido verde ocupa o centro da sala.

Há um alvo de dardos, uma estante de jogos de tabuleiro e uma pequena caixa de som.

A parede apresenta marcas de partidas anteriores e fotografias de hóspedes comemorando vitórias.`,
      return: 'As bolas continuam espalhadas na mesa da última jogada. Alguém deixou o giz na beirada.',
      night: 'Só a luminária baixa sobre a sinuca está acesa. O resto da sala é sombra, e o verde da mesa parece quase preto.',
      blackout: 'A caixa de som de Gustavo, com bateria, é a única coisa ligada: um LED azul piscando no escuro.',
      c2: 'Gustavo está de costas, passando giz no taco. Vocês sabem exatamente o que ele vai dizer.',
      c3: 'Depois de uma tacada, as bolas rolam devagar de volta para a posição anterior.',
      c4: 'O quadro de pontuação já tem os nomes de vocês, com resultados de partidas que ainda não jogaram.',
      c5: 'O tecido da mesa está rasgado no meio. Por baixo, a madeira está molhada de lodo.',
      collapse: 'Todas as bolas estão na caçapa do canto. A bola 8 está no centro da mesa, girando sem parar.',
    },
    sounds: ['amb-conversas'],
    smell: 'Giz azul, madeira encerada, cerveja.',
    temperature: '20 °C.',
    lighting: 'Luminária baixa sobre a mesa de sinuca.',
    objects: [
      o('sj-sinuca', 'Mesa de sinuca', 'Mesa oficial com tecido verde gasto.', { found: 'Permite interação recreativa.', cycleNotes: { 3: 'As bolas podem retornar à posição anterior após uma jogada.' }, time: 5 }),
      o('sj-placar', 'Quadro de pontuação', 'Lousa pequena com nomes e pontos.', { found: 'Nomes de hóspedes antigos.', cycleNotes: { 3: 'Apresenta nomes dos agentes antes de eles jogarem.' }, time: 2 }),
      o('sj-alvo', 'Alvo de dardos', 'Alvo de cortiça preso na parede.', { actions: ['Retirar o alvo'], found: 'Atrás do alvo existe uma antiga passagem de cabos que desce pela parede.', time: 2 }),
      o('sj-jogos', 'Jogos de tabuleiro', 'Estante com caixas gastas.', { found: 'Um jogo da memória possui cartas adicionais com fotografias da própria pousada, inclusive do Chalé 06 por dentro.', time: 5 }),
      o('sj-som', 'Caixa de som de Gustavo', 'Caixa bluetooth com bateria.', { found: 'Pode reproduzir uma gravação da conversa dele sobre abandonar a Ordem.', time: 2 }),
      o('sj-armario', 'Armário inferior', 'Armário embaixo da estante.', { found: 'Lanterna e pilhas.', collectable: true, time: 2 }),
    ],
    tests: [],
    secrets: [],
    connections: ['sala-estar', 'area-chales'],
    investigationTime: 'Observação rápida: 2 min',
    events: [],
  },
  {
    id: 'area-chales',
    number: 28,
    name: 'Área dos chalés e corredor externo',
    category: 'exterior',
    mapId: 'L08',
    short: 'Caminho de pedras com lanternas que acendem com atraso.',
    narration: {
      first: 'Um caminho de pedras molhadas liga a pousada aos seis chalés, sob uma cobertura de madeira estreita. As lanternas de ferro acendem uma a uma, com um pequeno atraso entre elas.',
      return: 'As lanternas acendem de novo, na mesma ordem, com o mesmo atraso.',
      night: 'Entre uma lanterna e outra, trechos de escuridão completa. A chuva escorre da cobertura em cortinas finas.',
      blackout: 'O corredor externo está totalmente escuro. A lanterna mostra a fita zebrada do Chalé 06 balançando ao vento.',
      c2: 'A porta do Chalé 06 está entreaberta.',
      c3: 'Pegadas molhadas saem do Chalé 06 e vão até a porta do chalé de vocês.',
      c4: 'Um dos chalés parece mais afastado do que estava. Ninguém consegue dizer qual.',
      c5: 'Duas lanternas não acendem mais. A cobertura de madeira cedeu em um trecho.',
      collapse: 'O caminho de pedras termina no meio da grama, antes do Chalé 06, que agora está do outro lado do lago.',
    },
    sounds: ['amb-chuva-fina', 'amb-vento'],
    smell: 'Pedra molhada, grama.',
    temperature: '12 °C.',
    lighting: 'Lanternas de ferro ao longo do caminho.',
    objects: [],
    tests: [],
    secrets: [],
    connections: ['chale-01', 'chale-02', 'chale-03', 'chale-04', 'chale-05', 'chale-06', 'sala-jogos', 'estacionamento', 'lago'],
    investigationTime: 'Observação rápida: 2 min',
    events: [],
  },
  {
    id: 'chale-01',
    number: 8,
    name: 'Chalé 01',
    category: 'chale',
    mapId: 'L08',
    occupants: 'Jogadores 01 e 02',
    short: 'Duas camas, janela para a entrada da pousada.',
    narration: {
      first: `O primeiro chalé possui duas camas de madeira separadas por uma pequena mesa de cabeceira.

Uma janela ampla permite observar a entrada da pousada.

Sobre as camas, cobertores grossos foram cuidadosamente dobrados.`,
      return: 'As bagagens estão onde ficaram. O aquecedor estala enquanto esquenta.',
      night: 'Pela janela, a varanda da pousada iluminada parece distante. As cobertas guardam o frio.',
      blackout: 'O aquecedor desliga com um último estalo. Em poucos minutos, a respiração começa a fazer vapor.',
      c2: 'Os cobertores estão dobrados exatamente do mesmo jeito. Uma das malas está aberta, mas vocês não abriram.',
      c3: 'Pela janela, às vezes, vocês veem alguém parado na varanda olhando para o chalé. Quando olham de novo, não há ninguém.',
      c4: 'A madeira das paredes está escurecida pela umidade. O espelho do banheiro está manchado por dentro.',
      c5: 'As camas estão sem colchão. As bagagens de vocês estão cobertas de poeira, como se tivessem sido esquecidas aqui há anos.',
      collapse: 'Na parede, riscos de unha formando a mesma frase, repetida: "você já tentou sair pela estrada?"',
    },
    sounds: ['amb-chuva-fina'],
    smell: 'Lavanda, madeira, lã.',
    temperature: '18 °C com o aquecedor.',
    lighting: 'Abajures de cabeceira.',
    objects: [
      o('c1-mesa', 'Mesa de cabeceira', 'Mesinha de madeira com gaveta.', { minCycle: 2, found: 'Dentro da gaveta, uma anotação com a frase: "Você já tentou sair pela estrada?"', secret: 'A letra é de um dos jogadores 01 ou 02.', time: 2 }),
      o('c1-aquecedor', 'Aquecedor', 'Aquecedor elétrico de óleo.', { found: 'Esquenta devagar. Desliga no apagão.', time: 2 }),
      o('c1-guarda-roupa', 'Guarda-roupa', 'Guarda-roupa de duas portas.', { found: 'Cabides, cobertores extras e um secador de cabelo.', time: 2 }),
      o('c1-banheiro', 'Banheiro', 'Banheiro pequeno com chuveiro a gás.', { found: 'Toalhas e sabonete de lavanda.', time: 2 }),
      o('c1-bagagens', 'Bagagens dos personagens', 'As malas dos jogadores 01 e 02.', { found: 'O que os jogadores declararem.', time: 2 }),
      o('c1-janela', 'Janela', 'Janela para o estacionamento e a entrada.', { found: 'Vista da varanda e do estacionamento.', time: 2 }),
    ],
    tests: [],
    secrets: [],
    connections: ['area-chales'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'chale-02',
    number: 9,
    name: 'Chalé 02',
    category: 'chale',
    mapId: 'L09',
    occupants: 'Jogadores 03 e 04',
    short: 'Varanda para o lago, rádio-relógio que desperta às 21h07.',
    narration: {
      first: `O ambiente cheira a madeira úmida e sabonete de lavanda.

Duas camas estão posicionadas próximas à parede.

Uma pequena varanda voltada para o lago permite observar as montanhas cobertas pela neblina.`,
      return: 'O rádio-relógio pisca 17:40 até alguém acertar. Lá fora, a neblina cobre o lago.',
      night: 'Da varanda, o lago é uma mancha preta sem reflexo. Na margem oposta, uma luz fraca pisca entre as árvores.',
      blackout: 'O rádio-relógio apagou, mas o mostrador continua levemente iluminado, como se tivesse luz própria.',
      c2: 'O rádio-relógio já está marcando a hora certa quando vocês chegam.',
      c3: 'Às 21h07 o rádio-relógio desperta. Não toca música: toca um pedido de ajuda.',
      c4: 'A varanda está coberta de folhas secas de araucária, embora não haja nenhuma árvore em cima dela.',
      c5: 'O lago, visto da varanda, não reage à chuva. Parece vidro.',
      collapse: 'O rádio-relógio está derretido sobre a mesa, e ainda marca 23:59.',
    },
    sounds: ['amb-chuva-fina'],
    smell: 'Madeira úmida e sabonete de lavanda.',
    temperature: '17 °C.',
    lighting: 'Luz quente do teto.',
    objects: [
      o('c2-camas', 'Camas', 'Duas camas de solteiro de madeira.', { found: 'Lençóis limpos, cheirando a lavanda.', time: 2 }),
      o('c2-aquecedor', 'Aquecedor', 'Aquecedor elétrico.', { found: 'Funciona normalmente.', time: 2 }),
      o('c2-armario', 'Armário', 'Armário embutido.', { found: 'Cobertores e um guarda-chuva da pousada.', time: 2 }),
      o('c2-radio', 'Rádio-relógio', 'Rádio-relógio digital de mostrador vermelho.', { minCycle: 3, found: 'A partir do ciclo 03, desperta às 21h07 e reproduz um pedido de ajuda em vez de música.', evidence: ['E07'], time: 2 }),
      o('c2-banheiro', 'Banheiro', 'Banheiro com box de vidro.', { found: 'Toalhas e um secador.', time: 2 }),
      o('c2-varanda', 'Varanda', 'Pequena varanda voltada para o lago.', { tests: ['Percepção DT 15'], found: 'Permite observar movimento próximo à construção interditada.', time: 2 }),
      o('c2-bagagens', 'Bagagens', 'Malas dos jogadores 03 e 04.', { found: 'O que os jogadores declararem.', time: 2 }),
    ],
    tests: ['Percepção DT 15 — movimento perto da construção interditada.'],
    secrets: ['O pedido de ajuda é a voz de Lívia na noite original.'],
    connections: ['area-chales', 'lago'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'chale-03',
    number: 10,
    name: 'Chalé 03',
    category: 'chale',
    mapId: 'L10',
    occupants: 'Jogadores 05 e 06',
    short: 'Escrivaninha com escrita impressa na madeira, espelho atrasado.',
    narration: {
      first: `O terceiro chalé é um pouco mais afastado dos demais.

O vento faz os galhos de uma araucária arranharem suavemente a janela.

Existe uma escrivaninha antiga próxima à porta.`,
      return: 'O galho continua arranhando o vidro, no mesmo ritmo, como se estivesse batendo.',
      night: 'O arranhar do galho fica mais alto à noite. A luminária da escrivaninha deixa o resto do quarto em sombra.',
      blackout: 'No escuro, o arranhado na janela para. O silêncio é pior.',
      c2: 'Na madeira da escrivaninha há marcas de escrita que vocês não fizeram. Ainda.',
      c3: 'No espelho, vocês se movem um instante depois de se moverem.',
      c4: 'A araucária do lado de fora está seca. O galho que arranhava a janela quebrou e está no chão.',
      c5: 'A escrivaninha está coberta de papéis com a letra de vocês, todos com as mesmas três frequências.',
      collapse: 'O espelho mostra o quarto vazio, mesmo com vocês na frente dele.',
    },
    sounds: ['amb-vento', 'amb-chuva-fina'],
    smell: 'Papel velho e resina.',
    temperature: '17 °C.',
    lighting: 'Luminária de escrivaninha.',
    objects: [
      o('c3-escrivaninha', 'Escrivaninha', 'Escrivaninha antiga de madeira clara.', {
        tests: ['Investigação DT 15'],
        actions: ['Passar grafite sobre papel na madeira'],
        found: 'Marcas de escrita impressas na madeira. Com papel e grafite, recupera-se: "101.37 / 104.73 / 107.93".',
        failure: 'Riscos sem sentido na madeira.',
        evidence: ['E05', 'E06', 'E07'],
        time: 5,
      }),
      o('c3-envelopes', 'Gaveta com envelopes', 'Gaveta com envelopes e papel de carta da pousada.', { found: 'Envelopes em branco e papel timbrado.', collectable: true, time: 2 }),
      o('c3-camas', 'Duas camas', 'Camas de solteiro.', { found: 'Nada além de travesseiros e cobertores.', time: 2 }),
      o('c3-espelho', 'Espelho', 'Espelho de corpo inteiro com moldura de madeira.', { minCycle: 3, found: 'A partir do terceiro ciclo, apresenta reflexos atrasados.', time: 2 }),
      o('c3-aquecedor', 'Aquecedor', 'Aquecedor elétrico.', { found: 'Funciona normalmente.', time: 2 }),
      o('c3-banheiro', 'Banheiro', 'Banheiro pequeno.', { found: 'Toalhas e sabonete.', time: 2 }),
      o('c3-bagagens', 'Bagagens', 'Malas dos jogadores 05 e 06.', { found: 'O que os jogadores declararem.', time: 2 }),
    ],
    tests: ['Investigação DT 15 — escrita impressa na escrivaninha.'],
    secrets: ['Quem escreveu as frequências foi o jogador 05 ou 06 em um ciclo anterior.'],
    connections: ['area-chales'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'chale-04',
    number: 11,
    name: 'Chalé 04',
    category: 'chale',
    mapId: 'L11',
    occupants: 'Helena Duarte',
    short: 'Presentes, fitas, a câmera instantânea e a reserva com recomendação anônima.',
    narration: {
      first: `A cama está coberta por embalagens de presente, fitas coloridas e pequenos cartões escritos à mão.

Uma câmera fotográfica instantânea repousa sobre uma mochila aberta.`,
      return: 'Helena reorganizou os presentes por ordem alfabética. Um dos cartões caiu no chão.',
      night: 'Fotos instantâneas estão presas no espelho com fita adesiva. À meia-luz, os rostos nelas parecem olhar para a porta.',
      blackout: 'Helena acende uma vela aromática. O cheiro de canela enche o chalé.',
      c2: 'As mesmas fitas, os mesmos cartões. Um deles tem o nome de vocês escrito com uma letra que não é a de Helena.',
      c3: 'As fotos presas no espelho mudaram. Em uma, há uma figura alta atrás da janela.',
      c4: 'As fotos mostram vocês e os NPCs em lugares onde não estavam.',
      c5: 'Todas as fotos mostram a pousada abandonada. Em uma, Helena está sozinha, envelhecida, sorrindo.',
      collapse: 'A câmera dispara sozinha a cada minuto. As fotos saem pretas.',
    },
    sounds: ['amb-chuva-fina'],
    smell: 'Papel de presente e perfume floral.',
    temperature: '18 °C.',
    lighting: 'Luz quente e uma vela.',
    objects: [
      o('c4-camera', 'Câmera instantânea', 'Câmera de filme instantâneo, com o contador de fotos quase no fim.', { found: 'Tira as fotografias da confraternização.', time: 2 }),
      o('c4-fotos', 'Fotografias da viagem', 'Fotos instantâneas da chegada e da confraternização.', { found: 'Apresentam alterações conforme os ciclos.', evidence: ['E03'], time: 2 }),
      o('c4-lista', 'Lista de convidados', 'Lista escrita à mão com os nomes da confraternização.', { found: 'Oito nomes. Em alguns ciclos, um nono nome aparece riscado: Lívia.', time: 2 }),
      o('c4-reserva', 'Reserva impressa', 'Confirmação impressa da reserva, com anotações de Helena.', { found: 'Contém uma recomendação anônima: "Tenho certeza de que esse é exatamente o lugar onde vocês precisam estar."', secret: 'O remetente está associado a um endereço antigo da Ordem.', time: 5 }),
      o('c4-presentes', 'Presentes', 'Pilha de presentes embrulhados.', { found: 'Presentes do amigo secreto.', time: 2 }),
      o('c4-carta', 'Carta pessoal', 'Envelope aberto sobre a mesa.', { found: 'Carta de Helena para si mesma, sobre o quanto este grupo importa para ela.', time: 2 }),
      o('c4-equip', 'Equipamentos de Helena', 'Mochila com equipamento de campo.', { found: 'Lanterna tática, kit de primeiros socorros e um caderno de campo.', time: 2 }),
    ],
    tests: [],
    secrets: ['A recomendação anônima veio de um endereço antigo da Ordem: alguém queria o grupo aqui.'],
    connections: ['area-chales'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'chale-05',
    number: 12,
    name: 'Chalé 05',
    category: 'chale',
    mapId: 'L12',
    occupants: 'Gustavo Nogueira',
    short: 'Mala aberta e um envelope branco: a carta de afastamento.',
    narration: {
      first: `Uma mala aberta ocupa metade da cama.

Roupas foram jogadas sobre uma cadeira e uma caixa de som está carregando próxima à tomada.

Sobre a mesa existe um envelope branco cuidadosamente fechado.`,
      return: 'O envelope continua fechado. Gustavo virou ele de face para baixo.',
      night: 'A luz do carregador da caixa de som pisca verde no escuro. O envelope é o único objeto arrumado do quarto.',
      blackout: 'O carregador apagou. A caixa de som está com a bateria cheia.',
      c2: 'O envelope está no mesmo lugar. Gustavo nem percebe que vocês olharam para ele.',
      c3: 'Há uma gota de sangue seco na pia. Gustavo tem uma cicatriz superficial no braço que não sabe explicar.',
      c4: 'O envelope está aberto. A carta foi lida tantas vezes que o papel está mole.',
      c5: 'A mala está fechada e pronta, perto da porta, coberta de poeira.',
      collapse: 'Há dezenas de envelopes brancos sobre a mesa, todos iguais, todos fechados.',
    },
    sounds: ['amb-chuva-fina'],
    smell: 'Desodorante, roupas molhadas.',
    temperature: '18 °C.',
    lighting: 'Luz do teto.',
    objects: [
      o('c5-carta', 'Carta de afastamento da Ordem', 'Envelope branco cuidadosamente fechado.', { found: 'Gustavo decidiu abandonar a Ordem. A carta explica o cansaço e o medo de perder mais alguém.', secret: 'Uma conversa respeitosa permite aprofundar a relação com ele.', time: 5 }),
      o('c5-som', 'Caixa de som', 'Caixa bluetooth carregando.', { found: 'Playlists de música alta. Uma gravação de voz no celular pareado.', time: 2 }),
      o('c5-presente', 'Presente do amigo secreto', 'Embrulho de posto de gasolina.', { found: 'Um presente ridículo, claramente comprado no caminho.', time: 2 }),
      o('c5-kit', 'Kit de primeiros socorros', 'Kit completo e bem cuidado.', { found: 'Ataduras, antisséptico, analgésicos.', collectable: true, time: 2 }),
      o('c5-foto', 'Fotografia de um antigo companheiro', 'Foto dobrada na carteira.', { found: 'Um agente que Gustavo perdeu em missão.', time: 2 }),
      o('c5-mochila', 'Mochila pessoal', 'Mochila de trilha.', { found: 'Roupas, carregadores e uma faca de campo.', time: 2 }),
      o('c5-equip', 'Equipamentos de Gustavo', 'Bolsa de equipamento declarado.', { found: 'O equipamento de combate que ele trouxe por hábito.', time: 2 }),
    ],
    tests: [],
    secrets: ['Gustavo decidiu abandonar a Ordem.'],
    connections: ['area-chales'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'chale-06',
    number: 13,
    name: 'Chalé 06',
    category: 'chale',
    mapId: 'L13',
    occupants: 'Interditado',
    short: 'Interditado: lençóis, pegadas recentes, marcas de contagem e o alçapão.',
    narration: {
      first: `A porta oferece resistência antes de finalmente ceder.

O ar no interior é frio e possui um cheiro intenso de madeira molhada.

Os móveis estão cobertos por lençóis esbranquiçados.

No chão, entretanto, existem pegadas recentes.`,
      return: 'As pegadas de vocês agora se misturam às outras. São do mesmo tamanho.',
      night: 'Os lençóis brancos sobre os móveis parecem formas sentadas no escuro.',
      blackout: 'No apagão, uma luz fraca aparece pelas frestas do assoalho, vinda de baixo.',
      c2: 'A porta está entreaberta. Há pegadas. Se vocês marcaram o batente da última vez, a marca está lá, do lado de dentro.',
      c3: 'Há sinais de uso recente: um lençol foi puxado, uma caneca está no chão. Uma das tábuas do assoalho está solta.',
      c4: 'Sobre a cama, um mapa desenhado à mão. A letra é de vocês.',
      c5: 'Marcas recentes de uma tentativa de fuga: unhas na porta, lodo escuro subindo pelas paredes.',
      collapse: 'As marcas de contagem cobrem as quatro paredes e o teto.',
    },
    sounds: ['amb-vento', 'amb-zumbido'],
    smell: 'Madeira molhada, mofo, e algo metálico.',
    temperature: '9 °C.',
    lighting: 'Nenhuma; só lanternas.',
    objects: [
      o('c6-cama', 'Cama coberta', 'Cama de casal sob um lençol.', { found: 'Debaixo dela há caixas de ferramentas antigas.', collectable: true, time: 2 }),
      o('c6-assoalho', 'Assoalho solto', 'Tábua que balança sob o pé.', {
        tests: ['Investigação DT 15'],
        found: 'Um compartimento protegido por componentes magnéticos ligados ao laboratório. A partir do ciclo 03, contém o gravador portátil.',
        failure: 'Só terra e umidade sob a tábua.',
        evidence: ['E08'],
        events: ['193704'],
        time: 10,
      }),
      o('c6-parede', 'Parede atrás do armário', 'Parede de madeira escondida pelo armário.', { found: 'Dezenas de marcas verticais agrupadas de cinco em cinco.', time: 5 }),
      o('c6-espelho', 'Espelho rachado', 'Espelho de parede rachado em diagonal.', { actions: ['Virar o espelho'], found: 'No verso, uma frase: "A máquina não é o monstro."', time: 2 }),
      o('c6-envelope', 'Envelope', 'Envelope pardo pregado na parte de dentro da porta.', { found: 'Contém o documento deixado pelos próprios personagens.', evidence: ['E11'], time: 5 }),
      o('c6-tapete', 'Tapete', 'Tapete grosso, úmido.', { found: 'Debaixo existe um alçapão de manutenção que dá acesso alternativo à instalação.', time: 5 }),
      o('c6-caixa', 'Pequena caixa metálica', 'Caixa de ferro com fecho de mola.', { found: 'Contém uma chave do corredor subterrâneo.', secret: 'Não essencial: a passagem também abre com a chave de Osvaldo ou à força. Para orientar o grupo, o quadro da recepção mostra que falta a chave do Chalé 06; Osvaldo ou Lívia podem comentar que "aquele chalé devia estar vazio".', collectable: true, time: 2 }),
    ],
    tests: ['Investigação DT 15 — assoalho solto.'],
    secrets: ['Vestígios de ciclos anteriores e passagem de manutenção para a instalação subterrânea.'],
    connections: ['area-chales', 'corredor'],
    investigationTime: 'Busca detalhada: 10 min',
    events: ['193704'],
  },
];
