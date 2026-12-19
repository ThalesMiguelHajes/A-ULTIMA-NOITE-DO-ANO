// AMBIENTES 14–25 + área de serviço.
import type { Environment } from '../../../src/types/narrative';
import { o } from './environments-a';

export const environmentsB: Environment[] = [
  {
    id: 'lago',
    number: 14,
    name: 'Lago',
    category: 'exterior',
    mapId: 'L14',
    short: 'Água quase imóvel, o deque com as inscrições de Lívia e Beatriz.',
    narration: {
      first: `A superfície do lago reflete a silhueta das araucárias.

A água permanece quase imóvel, apesar do vento forte.

Um pequeno deque de madeira avança alguns metros sobre a margem.`,
      return: 'O deque range sob os pés no mesmo ponto de antes. A neblina chega até a metade do lago e para.',
      night: 'À noite o lago não reflete as luzes da pousada. Só escuridão, e o som da chuva caindo na água.',
      blackout: 'Sem as luzes da pousada, o lago parece não ter outra margem. A lanterna se perde na neblina a poucos metros.',
      c2: 'Uma pedra jogada na água faz os mesmos círculos, que param no mesmo lugar.',
      c3: 'O reflexo na água mostra a pousada com as luzes apagadas, embora estejam acesas.',
      c4: 'A margem está coberta de peixes mortos que ninguém viu chegar. Lívia está sentada no banco, esperando.',
      c5: `A superfície do lago está completamente imóvel.

O vento movimenta as árvores e as roupas de vocês, mas a água não reage.

O reflexo apresenta um céu claro.

Do lado de fora, continua chovendo.`,
      collapse: 'O lago está seco. No fundo, centenas de gravadores de fita, cobertos de lodo.',
    },
    sounds: ['amb-chuva-fina', 'amb-vento', 'amb-floresta'],
    smell: 'Água parada, musgo, terra fria.',
    temperature: '10 °C.',
    lighting: 'Natural; à noite, nenhuma.',
    objects: [
      o('la-deque', 'Deque', 'Deque de madeira gasta sobre a água.', { found: 'Inscrições antigas de Lívia e Beatriz entalhadas a canivete: "L + B — pra sempre", com datas de vários dezembros.', time: 2 }),
      o('la-banco', 'Banco de madeira', 'Banco na ponta do deque.', { found: 'Local onde as duas costumam gravar mensagens anuais. Há marcas de fita adesiva onde um gravador foi preso.', evidence: ['E13'], time: 2 }),
      o('la-pesca', 'Caixa de pesca', 'Caixa de metal enferrujada.', { found: 'Linha de pesca e uma lanterna antiga que ainda funciona.', collectable: true, time: 2 }),
      o('la-reflexo', 'Reflexo na água', 'O reflexo das araucárias e da pousada.', { minCycle: 3, found: 'A partir do terceiro ciclo, o reflexo apresenta acontecimentos que ainda não ocorreram (ex.: a árvore caindo antes das 22h17).', time: 2 }),
      o('la-placa', 'Placa de advertência', 'Placa: "Proibido nadar".', { found: 'No verso existe uma indicação desbotada: "Estação → 400 m".', time: 2 }),
    ],
    tests: [],
    secrets: [],
    connections: ['trilha', 'area-chales', 'construcao'],
    investigationTime: 'Observação rápida: 2 min',
    events: [],
    specialScene: 'Ciclo 04 (21h30): conversa emocional com Lívia na margem sobre o desejo de ver amanhã.',
  },
  {
    id: 'trilha',
    number: 15,
    name: 'Trilha',
    category: 'exterior',
    mapId: 'L15',
    short: 'Raízes expostas, cabos enterrados e a placa da estação meteorológica.',
    narration: {
      first: `A trilha desaparece entre árvores altas e raízes expostas.

O chão úmido dificulta cada passo.

Mesmo durante o dia, pouca luz atravessa a vegetação.`,
      return: 'A fita de demarcação continua amarrada no mesmo tronco. O barulho da pousada some depois da primeira curva.',
      night: 'À noite, a trilha é só o círculo da lanterna. Galhos estalam fora dele.',
      blackout: 'Sem as luzes da pousada atrás, não há como saber para que lado é a volta.',
      c2: 'Vocês reconhecem a raiz em que alguém tropeçou da outra vez. Alguém tropeça de novo.',
      c3: 'Os cabos parcialmente enterrados vibram levemente, como se algo passasse por eles.',
      c4: 'O caminho apresenta distâncias inconsistentes: o mesmo trecho leva dois minutos para ir e dez para voltar.',
      c5: 'As árvores mudaram de lugar. A trilha agora termina direto na porta da construção interditada.',
      collapse: 'A trilha é um círculo. Vocês passam pela mesma mochila abandonada três vezes.',
    },
    sounds: ['amb-floresta', 'amb-chuva-fina'],
    smell: 'Folhas apodrecendo, terra, resina.',
    temperature: '9 °C.',
    lighting: 'Pouca luz mesmo de dia.',
    objects: [
      o('tr-pegadas', 'Pegadas', 'Pegadas de bota indo e voltando.', { tests: ['Sobrevivência DT 15'], found: 'Pegadas de várias pessoas, de tamanhos iguais aos dos agentes.', time: 2 }),
      o('tr-fita', 'Fita de demarcação', 'Fita zebrada amarrada em troncos.', { found: 'Marca um caminho até a construção interditada.', time: 2 }),
      o('tr-poste', 'Poste de energia', 'Poste de madeira antigo, sem fiação aérea.', { found: 'Os cabos descem pelo poste e entram no chão.', time: 2 }),
      o('tr-cabos', 'Cabos parcialmente enterrados', 'Cabos grossos, emborrachados, saindo da terra.', { tests: ['Sobrevivência DT 15 — seguir os cabos até a instalação antiga'], found: 'Seguem até a antena e a construção interditada.', time: 10 }),
      o('tr-mochila', 'Mochila abandonada', 'Mochila coberta de folhas.', { tests: ['Investigação DT 15'], found: 'Um documento de manutenção da estação com o carimbo P-2.', evidence: ['E12'], time: 5 }),
      o('tr-placa', 'Placa enferrujada', 'Placa de metal presa numa árvore.', { found: '"Estação Meteorológica Experimental — Área Restrita".', time: 2 }),
    ],
    tests: ['Sobrevivência DT 15 — seguir os cabos.', 'Investigação DT 15 — mochila.'],
    secrets: [],
    connections: ['lago', 'antena', 'construcao', 'estrada'],
    investigationTime: 'Busca detalhada: 10 min',
    events: [],
  },
  {
    id: 'area-servico',
    number: 29,
    name: 'Área de serviço',
    category: 'servico',
    mapId: 'L19',
    short: 'Corredor de funcionários entre a cozinha, o depósito e a casa de máquinas.',
    narration: {
      first: 'Um corredor estreito de piso cimentado, com um varal de panos de prato e botas de borracha enfileiradas. Uma porta leva ao depósito, outra ao pátio da casa de máquinas.',
      return: 'As botas continuam enfileiradas. Uma está virada.',
      night: 'Uma lâmpada nua no teto ilumina mal o corredor. Mariposas mortas no chão.',
      blackout: 'O corredor de funcionários fica completamente escuro. É por aqui que Lívia passa no apagão.',
      c2: 'As mesmas botas, os mesmos panos no varal, pingando nas mesmas poças.',
      c3: 'Há pegadas de lodo indo do pátio até a porta da cozinha.',
      c4: 'A tinta das paredes está descascando em placas.',
      c5: 'O corredor parece mais comprido. A porta da casa de máquinas está aberta, batendo com o vento.',
      collapse: 'O varal está cheio de capas de chuva amarelas.',
    },
    sounds: ['amb-chuva-fina', 'amb-gerador'],
    smell: 'Sabão em pó e graxa.',
    temperature: '14 °C.',
    lighting: 'Lâmpada nua.',
    objects: [
      o('as-botas', 'Botas de borracha', 'Botas dos funcionários.', { found: 'Uma bota de Lívia tem lodo escuro seco na sola.', time: 2 }),
    ],
    tests: [],
    secrets: [],
    connections: ['cozinha', 'deposito', 'casa-maquinas', 'escritorio', 'estacionamento'],
    investigationTime: 'Observação rápida: 2 min',
    events: [],
  },
  {
    id: 'casa-maquinas',
    number: 16,
    name: 'Casa de máquinas',
    category: 'servico',
    mapId: 'L16',
    short: 'Gerador antigo, painel de disjuntores e a mancha escura: onde Lívia morreu.',
    narration: {
      first: `O cheiro de combustível é percebido antes mesmo de vocês abrirem a porta.

Um gerador antigo ocupa o centro da construção.

Cabos grossos atravessam as paredes e desaparecem embaixo de uma estrutura metálica.

O motor produz uma vibração constante.`,
      return: 'A vibração do gerador entra pelos pés. O caderno de Mauro continua aberto na bancada.',
      night: 'Uma lâmpada de grade no teto balança com a vibração. As sombras dos cabos se mexem nas paredes.',
      blackout: 'O gerador está desligado, e mesmo assim o medidor de consumo continua girando.',
      c2: 'O medidor gira com o circuito principal desligado. Mauro bate nele com o nó dos dedos, como se fosse resolver.',
      c3: 'Há uma planta antiga presa com fita na parede, que Mauro diz nunca ter visto.',
      c4: 'O gerador liga sozinho às 22h43. O alçapão no chão vibra.',
      c5: 'O piso em volta da mancha escura afundou. O relógio destruído ainda está parado em 23h59.',
      collapse: 'A mancha no piso se espalhou pela parede e forma o desenho de uma espiral.',
    },
    sounds: ['amb-gerador', 'amb-zumbido'],
    smell: 'Combustível, óleo queimado, ferrugem.',
    temperature: '15 °C perto do gerador.',
    lighting: 'Lâmpada de grade.',
    objects: [
      o('cm-gerador', 'Gerador', 'Gerador a diesel dos anos 80.', { found: 'Permite restaurar parte da energia.', tests: ['Tecnologia DT 15 — religar com segurança'], time: 10 }),
      o('cm-painel', 'Painel de disjuntores', 'Painel cinza com sete disjuntores.', { found: 'Controle de 1000 W de circuitos.', events: ['307184'], time: 5 }),
      o('cm-medidor', 'Medidor de consumo', 'Relógio de luz antigo com disco giratório.', { tests: ['Tecnologia DT 15'], found: 'Consumo elétrico sem origem aparente: o disco gira com tudo desligado.', time: 5 }),
      o('cm-caderno', 'Caderno de Mauro', 'Caderno espiral cheio de anotações a lápis.', { found: 'Frequências, horários e anotações. 101.37, 104.73, 106.66 e 107.93 estão circuladas.', evidence: ['E04', 'E05', 'E06', 'E07'], collectable: true, time: 5 }),
      o('cm-ferramentas', 'Armário de ferramentas', 'Armário de metal com cadeado aberto.', { found: 'Ferramentas comuns, luvas e equipamentos de manutenção.', collectable: true, time: 2 }),
      o('cm-radio', 'Rádio portátil', 'O receptor de Mauro.', { found: 'Se ainda não foi entregue, está aqui.', events: ['847291'], collectable: true, time: 2 }),
      o('cm-viga', 'Viga estrutural', 'Viga de metal que sustenta o teto.', { found: 'Apresenta marcas de impacto e uma solda recente.', secret: 'Relacionada ao acidente original: a viga caiu sobre Lívia.', evidence: ['E15'], time: 5 }),
      o('cm-relogio', 'Relógio destruído', 'Relógio de parede quebrado no chão.', { found: 'Permanece parado às 23h59.', time: 2 }),
      o('cm-mancha', 'Mancha escura no piso', 'Mancha grande, que não sai com água.', { tests: ['Medicina DT 15 ou Ocultismo DT 15'], found: 'Vestígios anormais ligados ao acidente: sangue antigo misturado a algo que não é deste lado.', evidence: ['E15'], time: 5 }),
    ],
    tests: ['Tecnologia DT 15 — medidor de consumo.', 'Medicina/Ocultismo DT 15 — mancha escura.'],
    secrets: ['Este é o local original da morte de Lívia.'],
    connections: ['area-servico', 'antena', 'corredor'],
    investigationTime: 'Busca detalhada: 10 min',
    events: ['307184', '847291'],
  },
  {
    id: 'antena',
    number: 17,
    name: 'Antena de comunicação',
    category: 'exterior',
    mapId: 'L17',
    short: 'Torre metálica com luz vermelha; primeira etapa do procedimento final.',
    narration: {
      first: `Uma estrutura metálica se eleva acima das árvores.

Cabos antigos balançam ao vento.

Uma pequena luz vermelha pisca no topo da antena, desaparecendo ocasionalmente na neblina.`,
      return: 'A luz vermelha pisca no mesmo ritmo. Vocês contam: sete segundos entre cada piscada.',
      night: 'À noite, a luz vermelha é a única coisa visível acima das árvores. Ela parece mais próxima do que está.',
      blackout: 'Toda a pousada apagou, mas a luz vermelha da antena continua piscando.',
      c2: 'A luz vermelha pisca exatamente no mesmo intervalo. A caixa de controle está quente ao toque.',
      c3: 'Os cabos zumbem. Encostar a mão na estrutura faz o rádio de quem estiver perto chiar.',
      c4: 'A antena está inclinada alguns graus. Ninguém ouviu ela entortar.',
      c5: 'A luz vermelha não pisca mais: fica acesa direto, pulsando como um coração.',
      collapse: 'Pendurados nos cabos, gravadores portáteis balançam ao vento, dezenas deles.',
    },
    sounds: ['amb-vento', 'amb-zumbido'],
    smell: 'Ozônio, metal molhado.',
    temperature: '8 °C.',
    lighting: 'Luz vermelha no topo.',
    objects: [
      o('an-caixa', 'Caixa de controle', 'Caixa de metal com tampa parafusada.', { tests: ['Tecnologia DT 15 — reconhecer que o sistema transmite sinais locais'], found: 'Chaves seletoras e um disjuntor de transmissão.', time: 10 }),
      o('an-placa', 'Placa de identificação', 'Placa rebitada na base da torre.', { found: '"PROJETO PÊNDULO — TRANSMISSOR P-2 — 1987".', evidence: ['E16'], time: 2 }),
      o('an-cabos', 'Cabos de transmissão', 'Cabos grossos que descem até o chão.', { found: 'Seguem pelo solo até a casa de máquinas e o subsolo.', time: 2 }),
      o('an-receptor', 'Receptor de manutenção', 'Receptor preso à torre.', { found: 'Sintonizado em 101.37.', evidence: ['E05'], time: 2 }),
      o('an-sinc', 'Painel de sincronização', 'Painel com mostradores analógicos.', { tests: ['Tecnologia DT 20 — identificar a ligação com o regulador'], found: 'Os ponteiros sincronizam com o relógio da recepção.', time: 10 }),
      o('an-registro', 'Registro técnico', 'Folha plastificada presa à torre.', { found: 'Procedimento de desligamento manual da transmissão.', evidence: ['E19'], time: 5 }),
    ],
    tests: ['Tecnologia DT 15 — transmissão local.', 'Tecnologia DT 20 — ligação com o regulador.'],
    secrets: ['O controle da antena é a primeira etapa do procedimento final. Solução alternativa: Mauro, documentação ou painel do laboratório.', 'Após desligar a transmissão, arquivos já recuperados continuam disponíveis para os jogadores.'],
    connections: ['trilha', 'casa-maquinas'],
    investigationTime: 'Procedimento complexo: 15 min ou mais',
    events: [],
  },
  {
    id: 'construcao',
    number: 18,
    name: 'Construção interditada',
    category: 'exterior',
    mapId: 'L18',
    short: 'Estação Meteorológica Experimental, 1987: porta metálica e escada subterrânea.',
    narration: {
      first: `Uma construção de concreto emerge entre as árvores.

A vegetação tomou conta das paredes e parte do telhado desabou.

Uma placa enferrujada ainda permite identificar algumas palavras.

Estação Meteorológica Experimental.

1987.`,
      return: 'A corrente da porta está como deixaram. O musgo na placa parece ter crescido.',
      night: 'À noite, a construção é só uma forma mais escura entre as árvores. De dentro vem um zumbido baixo.',
      blackout: 'Quando a pousada apaga, uma luz fraca aparece por baixo da porta metálica.',
      c2: 'Tico, o cachorro, segue vocês até aqui e para a vinte metros, latindo.',
      c3: 'A corrente da porta foi cortada e recolocada. Há pegadas de lodo na entrada.',
      c4: 'A porta metálica está entreaberta. O ar que sai dela é quente.',
      c5: 'A construção está inteira, como nova, com a placa limpa. Lá dentro, tudo está apodrecido.',
      collapse: 'Não há mais construção: só a escada, descendo do meio do mato.',
    },
    sounds: ['amb-floresta', 'amb-zumbido'],
    smell: 'Concreto úmido, mofo, metal.',
    temperature: '8 °C.',
    lighting: 'Nenhuma.',
    objects: [
      o('cs-porta', 'Porta metálica', 'Porta de aço com fechadura industrial.', { tests: ['Força DT 20 (arrombar)', 'Tecnologia DT 15 (fechadura)'], found: 'Pode ser aberta com a chave de Osvaldo, por ferramentas adequadas ou pelo acesso alternativo do Chalé 06.', time: 10 }),
      o('cs-corrente', 'Corrente antiga', 'Corrente com cadeado.', { found: 'O cadeado é do mesmo modelo do portão da pousada.', time: 2 }),
      o('cs-mapa', 'Mapa técnico', 'Mapa pregado na parede.', { found: 'Mostra a galeria P-2 sob a propriedade.', evidence: ['E12'], time: 5 }),
      o('cs-mesa', 'Mesa de pesquisa', 'Mesa de metal com papéis molhados.', { tests: ['Investigação DT 15'], found: 'Um registro que relaciona a estação a um projeto chamado Pêndulo.', evidence: ['E16'], time: 5 }),
      o('cs-armario', 'Armário enferrujado', 'Armário de arquivo de aço.', { found: 'Capacetes, uma lanterna sem pilha e um macacão com o crachá "R. VILAR".', time: 2 }),
      o('cs-foto', 'Fotografia dos pesquisadores', 'Foto em preto e branco em moldura quebrada.', { found: 'Cinco pesquisadores diante da torre. Nomes no verso: Renato Vilar, Cecília Brandão e outros três.', time: 2 }),
      o('cs-escada', 'Escada subterrânea', 'Escada de concreto descendo para o escuro.', { found: 'Leva ao corredor subterrâneo.', time: 2 }),
      o('cs-diario', 'Diário de manutenção', 'Caderno de capa dura.', { found: 'Registros de manutenção até novembro de 1991, quando param.', time: 5 }),
    ],
    tests: ['Investigação DT 15 — registro do Projeto Pêndulo.', 'Força DT 20 / Tecnologia DT 15 — porta.'],
    secrets: ['Entrada secundária da instalação P-2.'],
    connections: ['trilha', 'antena', 'corredor', 'lago'],
    investigationTime: 'Busca detalhada: 10 min',
    events: [],
  },
  {
    id: 'deposito',
    number: 19,
    name: 'Depósito',
    category: 'servico',
    mapId: 'L19',
    short: 'Prateleiras de suprimentos e a planta antiga com a galeria técnica.',
    narration: {
      first: `Prateleiras metálicas ocupam praticamente todas as paredes.

Caixas de produtos de limpeza dividem espaço com roupas de cama, lâmpadas e equipamentos de manutenção.`,
      return: 'As caixas estão onde estavam. A lâmpada pisca uma vez quando a porta fecha.',
      night: 'A única lâmpada do depósito deixa os cantos no escuro. Algo pequeno corre atrás das caixas.',
      blackout: 'No escuro, o depósito cheira mais forte a umidade e a papelão molhado.',
      c2: 'As mesmas lanternas, as mesmas pilhas. Uma das lanternas já está ligada.',
      c3: 'A caixa da antiga estação está aberta. Alguém mexeu nos relatórios.',
      c4: 'As prateleiras estão enferrujadas. Os lençóis dobrados estão amarelados.',
      c5: 'Metade das prateleiras caiu. A planta antiga está pregada na porta, com um X vermelho sobre a câmara central.',
      collapse: 'O depósito está cheio de cópias do mesmo objeto: a caixa de taças, dezenas delas.',
    },
    sounds: ['amb-chuva-fina'],
    smell: 'Papelão úmido, produtos de limpeza.',
    temperature: '13 °C.',
    lighting: 'Lâmpada única.',
    items: ['Lanternas', 'Pilhas', 'Velas', 'Cobertores', 'Cordas', 'Mochila', 'Fita adesiva', 'Luvas', 'Ferramentas', 'Extintor', 'Kit de primeiros socorros'],
    objects: [
      o('dp-planta', 'Planta antiga da pousada', 'Planta enrolada num tubo de papelão.', { found: 'Mostra uma galeria técnica ausente no mapa atual.', evidence: ['E12'], collectable: true, time: 5 }),
      o('dp-caixa', 'Caixa de materiais da antiga estação', 'Caixa de madeira com o carimbo P-2.', { found: 'Fragmentos de relatórios e peças eletrônicas.', time: 10 }),
      o('dp-porta', 'Porta dos fundos', 'Porta com tranca de ferro.', { found: 'Permite acesso rápido à casa de máquinas.', time: 2 }),
    ],
    tests: [],
    secrets: [],
    connections: ['cozinha', 'area-servico', 'casa-maquinas'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'escritorio',
    number: 20,
    name: 'Escritório administrativo',
    category: 'pousada',
    mapId: 'L03',
    short: 'Computador de Beatriz, gravações anuais e o estojo vazio de 19/12/2025.',
    narration: {
      first: `O escritório é pequeno e cuidadosamente organizado.

Uma mesa de madeira sustenta um computador, uma coleção de documentos e uma fotografia de duas garotas sorrindo na margem de um lago.`,
      return: 'Beatriz deixou o computador desbloqueado. A fotografia das duas garotas está virada para baixo.',
      night: 'A luz azul do monitor é a única do escritório. Nos papéis sobre a mesa, a mesma frase repetida à mão.',
      blackout: 'O computador apagou. O monitor de segurança, ligado a uma bateria, continua mostrando a casa de máquinas.',
      c2: 'Os papéis estão na mesma ordem. Beatriz entra, vê vocês e por um segundo parece aliviada, antes de ficar brava.',
      c3: 'A tela do computador mostra arquivos antigos abertos sozinhos: logs de reinício do portal.',
      c4: 'As gavetas estão abertas e reviradas. Beatriz está sentada no chão, lendo o próprio caderno como se fosse de outra pessoa.',
      c5: 'O escritório está empoeirado. A fotografia das duas garotas está de pé, limpa, como se alguém a limpasse todos os dias.',
      collapse: 'O caderno de Beatriz está aberto sobre a mesa, e a frase continua sendo escrita, sozinha, linha após linha.',
    },
    sounds: [],
    smell: 'Papel, café frio, perfume de Beatriz.',
    temperature: '20 °C.',
    lighting: 'Luminária de mesa e monitor.',
    objects: [
      o('es-computador', 'Computador de Beatriz', 'Computador com o sistema administrativo e o portal.', { found: 'Arquivos administrativos: planta antiga, contas de energia, escritura do terreno, logs do portal.', events: ['614820'], tests: ['Tecnologia DT 15 (sem Beatriz)'], time: 10 }),
      o('es-gaveta', 'Gaveta trancada', 'Gaveta com fechadura pequena.', { found: 'Pode ser aberta com a chave da sala de estar ou por Beatriz. Contém anotações sobre o Projeto Pêndulo.', evidence: ['E16'], time: 5 }),
      o('es-caixa', 'Caixa de madeira', 'Caixa com fitas cassete etiquetadas por ano.', { found: 'As gravações anuais de Lívia e Beatriz. A de dezembro de 2024 pode ser reproduzida.', evidence: ['E13'], collectable: true, time: 10 }),
      o('es-foto', 'Fotografia', 'Duas garotas na margem do lago.', { found: 'Lívia e Beatriz durante a infância, no mesmo deque que ainda existe.', time: 2 }),
      o('es-caderno', 'Caderno de Beatriz', 'Caderno de capa preta.', { found: 'A frase repetida diversas vezes: "Eu só precisava de mais alguns minutos."', evidence: ['E14'], time: 5 }),
      o('es-pasta', 'Pasta de documentos', 'Pasta sanfonada.', { found: 'Informações sobre a aquisição do terreno: comprado de um órgão federal em 1998, "sem uso desde 1991".', time: 5 }),
      o('es-monitor', 'Monitor de segurança', 'Monitor pequeno com imagens do CFTV.', { found: 'Acesso aos registros das câmeras.', events: ['228461'], evidence: ['E09', 'E10'], time: 10 }),
      o('es-estojo', 'Fita com etiqueta 19/12/2025', 'Estojo de fita cassete com etiqueta escrita à mão.', { found: 'O estojo está vazio.', secret: 'A fita original está inserida no regulador temporal. Esta é uma pista importante sobre a verdadeira solução.', evidence: ['E20'], time: 2 }),
    ],
    tests: ['Tecnologia DT 15 — computador sem Beatriz.'],
    secrets: ['Beatriz ativou o regulador para ganhar "mais alguns minutos" com Lívia.'],
    connections: ['recepcao', 'area-servico'],
    investigationTime: 'Busca detalhada: 10 min',
    events: ['614820', '228461'],
  },
  {
    id: 'corredor',
    number: 21,
    name: 'Corredor subterrâneo',
    category: 'subterraneo',
    mapId: 'L20',
    short: 'Concreto frio, lâmpadas fluorescentes, portas que se repetem.',
    hiddenUntil: 'Acesso pela construção interditada, pelo alçapão do Chalé 06 ou pela casa de máquinas.',
    narration: {
      first: `O primeiro degrau range sob o peso de vocês.

O ar torna-se progressivamente mais frio.

As paredes de concreto estão tomadas por manchas escuras.

Uma sequência de lâmpadas fluorescentes ilumina um corredor que parece se estender além do comprimento da construção na superfície.`,
      return: 'As lâmpadas acendem uma a uma, à frente de vocês, como se soubessem que estão chegando.',
      night: 'Aqui embaixo não existe noite. A luz fluorescente é a mesma a qualquer hora.',
      blackout: 'As fluorescentes piscam e se apagam em sequência, do fundo para a entrada.',
      c2: 'As manchas escuras nas paredes formam desenhos que vocês já viram.',
      c3: 'A mesma porta aparece duas vezes ao longo do corredor, com a mesma placa.',
      c4: 'O corredor está mais comprido. No chão, marcas de arrasto até a sala de observação.',
      c5: 'O lodo escuro cobre o piso até os tornozelos e se move devagar, em direção à câmara central.',
      collapse: 'O corredor não termina. Há uma porta a cada dez metros, todas com a mesma placa: LABORATÓRIO.',
    },
    sounds: ['amb-subterraneo', 'amb-zumbido'],
    smell: 'Concreto molhado, ozônio, algo orgânico apodrecendo.',
    temperature: '6 °C.',
    lighting: 'Fluorescentes que piscam.',
    objects: [
      o('cr-placa', 'Placa de identificação', 'Placa esmaltada.', { found: '"INSTALAÇÃO P-2 — ACESSO RESTRITO — PROJETO PÊNDULO".', time: 2 }),
      o('cr-armario', 'Armário de segurança', 'Armário de aço com visor quebrado.', { found: 'Máscaras de gás antigas e um extintor vencido.', collectable: true, time: 2 }),
      o('cr-fusiveis', 'Caixa de fusíveis', 'Caixa de fusíveis industrial.', { tests: ['Tecnologia DT 15'], found: 'Permite estabilizar a iluminação do corredor.', time: 5 }),
      o('cr-maca', 'Maca hospitalar', 'Maca com correias de couro.', { found: 'Lençol manchado e uma pulseira de identificação: "VOLUNTÁRIO 07".', time: 2 }),
      o('cr-relogios', 'Relógios sincronizados', 'Fileira de relógios na parede.', { found: 'Todos marcam o mesmo horário, sete minutos atrasados em relação ao celular de vocês.', evidence: ['E01'], time: 2 }),
      o('cr-cracha', 'Crachá de pesquisador', 'Crachá plastificado no chão.', { found: '"Dra. Cecília Brandão — Nível 3".', collectable: true, time: 2 }),
    ],
    tests: [],
    secrets: ['Em determinados ciclos, uma mesma porta pode aparecer mais de uma vez ao longo do corredor.'],
    connections: ['construcao', 'chale-06', 'casa-maquinas', 'arquivo', 'laboratorio', 'observacao'],
    investigationTime: 'Busca simples: 5 min',
    events: [],
  },
  {
    id: 'arquivo',
    number: 22,
    name: 'Arquivo científico',
    category: 'subterraneo',
    mapId: 'L20',
    short: 'Pastas numeradas do Projeto Pêndulo; a pista essencial da referência magnética.',
    narration: {
      first: `Estantes metálicas formam corredores estreitos.

Centenas de pastas numeradas ocupam as prateleiras.

O cheiro de papel antigo é acompanhado por um odor semelhante ao de matéria orgânica em decomposição.`,
      return: 'As pastas que vocês tiraram do lugar voltaram para as prateleiras, na ordem certa.',
      night: 'O arquivo tem o mesmo zumbido do resto da instalação, mais baixo, como uma respiração.',
      blackout: 'Sem as fluorescentes, as estantes viram paredes. A lanterna mostra só lombadas numeradas.',
      c2: 'Uma pasta está fora do lugar, aberta no chão, na página que vocês precisam.',
      c3: 'Algumas pastas têm anotações nas margens com a letra de vocês.',
      c4: 'O cheiro de decomposição ficou mais forte. Uma das estantes está coberta de lodo.',
      c5: 'Metade das pastas está em branco. As outras estão completas e organizadas, como se alguém tivesse separado só o que importa.',
      collapse: 'Todas as pastas contêm o mesmo documento: o registro de emergência.',
    },
    sounds: ['amb-subterraneo'],
    smell: 'Papel antigo e matéria orgânica em decomposição.',
    temperature: '7 °C.',
    lighting: 'Fluorescentes.',
    objects: [
      o('ar-1987', 'Relatório de 1987', 'Pasta 001.', { found: 'Origem do Projeto Pêndulo: estudo de um ponto de "tempo potencial" sob o vale.', evidence: ['E16'], time: 10 }),
      o('ar-1991', 'Relatório de 1991', 'Pasta 214.', { found: 'Primeiro experimento de repetição temporal: 43 segundos.', evidence: ['E16'], time: 10 }),
      o('ar-cecilia', 'Estudos de Cecília Brandão', 'Caderno de capa verde.', { found: 'Memória residual e substituição de referência temporal: o vínculo pode ser transferido para um registro magnético estável.', evidence: ['E18'], time: 10 }),
      o('ar-renato', 'Diário de Renato Vilar', 'Diário pessoal.', { found: 'As primeiras observações sobre a manifestação: "algo atravessa junto com o tempo".', evidence: ['E17', 'E22'], time: 10 }),
      o('ar-emergencia', 'Registro de emergência', 'Folha plastificada vermelha.', { found: 'Explica as três etapas de encerramento: interromper a transmissão, romper a ligação com a referência, desativar o núcleo.', evidence: ['E19'], time: 5 }),
      o('ar-fita', 'Fita de observação científica', 'Fita de rolo etiquetada "EXP-43".', { found: 'Gravação do experimento de quarenta e três segundos.', time: 5 }),
      o('ar-queimados', 'Caixa de documentos queimados', 'Caixa de papelão chamuscada.', { found: 'Menciona a tragédia de novembro de 1991.', time: 5 }),
    ],
    tests: [],
    secrets: ['Pista essencial: uma impressão temporal magnética suficientemente estável pode substituir uma referência biológica. Não bloqueie esta informação atrás de uma única rolagem.'],
    connections: ['corredor', 'laboratorio'],
    investigationTime: 'Busca detalhada: 10 min',
    events: ['441892'],
  },
  {
    id: 'laboratorio',
    number: 23,
    name: 'Laboratório',
    category: 'subterraneo',
    mapId: 'L20',
    short: 'Relógios que discordam, o quadro do intervalo de 06:19 e o nome de Lívia no monitor.',
    narration: {
      first: `Bancadas de metal ocupam o centro da sala.

Monitores antigos exibem gráficos impossíveis de compreender à primeira vista.

Existem relógios espalhados por todos os lados.

Nenhum deles marca o mesmo horário.`,
      return: 'Os relógios continuam discordando, mas agora vocês percebem: cada um está atrasado em relação ao anterior.',
      night: 'Os monitores iluminam o laboratório de verde. As linhas dos gráficos sobem e descem no ritmo de uma respiração.',
      blackout: 'Os monitores continuam ligados no apagão. A energia aqui não vem da pousada.',
      c2: 'Um dos gráficos mostra um pico às 23h59, e uma linha reta depois dele.',
      c3: 'O computador experimental mostra o contador: 1.847.',
      c4: 'As bancadas estão cobertas de poeira, exceto pelos lugares onde vocês apoiaram as mãos da última vez.',
      c5: 'O laboratório apresenta falhas de estabilização: faíscas nos painéis, monitores piscando, um alarme baixo e contínuo.',
      collapse: 'Todos os relógios do laboratório marcam 17h40.',
    },
    sounds: ['amb-subterraneo', 'fx-relogio', 'amb-zumbido'],
    smell: 'Poeira queimada, ozônio.',
    temperature: '12 °C.',
    lighting: 'Monitores e fluorescentes.',
    objects: [
      o('lb-computador', 'Computador experimental', 'Terminal de fósforo verde.', { found: 'Registra os 1.847 intervalos anteriores, cada um com 06h19min.', evidence: ['E10'], time: 10 }),
      o('lb-gravador', 'Gravador de mesa', 'Gravador de rolo.', { found: 'Permite reproduzir as fitas científicas.', time: 5 }),
      o('lb-osciloscopio', 'Osciloscópio', 'Osciloscópio de tubo.', { found: 'Mostra atividade anormal do núcleo: uma onda em espiral.', time: 2 }),
      o('lb-planta', 'Planta do regulador', 'Desenho técnico em papel vegetal.', { found: 'Identifica os sistemas de transmissão e estabilização.', evidence: ['E12'], time: 5 }),
      o('lb-quadro', 'Quadro branco', 'Quadro com cálculos apagados pela metade.', { found: 'A fórmula: INTERVALO = 23:59 − 17:40 = 06:19.', time: 2 }),
      o('lb-ferramentas', 'Caixa de ferramentas', 'Caixa de ferramentas de precisão.', { found: 'Componentes para reparar o sistema.', collectable: true, time: 2 }),
      o('lb-monitor', 'Monitor de referência', 'Monitor menor, separado dos outros.', { found: 'Mostra o nome de Lívia Martins e a identificação da fita registrada às 17h40.', evidence: ['E20'], time: 2 }),
    ],
    tests: [],
    secrets: ['Lívia é a referência temporal atual do regulador.'],
    connections: ['arquivo', 'observacao', 'camara', 'corredor'],
    investigationTime: 'Busca detalhada: 10 min',
    events: [],
  },
  {
    id: 'observacao',
    number: 24,
    name: 'Sala de observação',
    category: 'subterraneo',
    mapId: 'L20',
    short: 'Vidro reforçado, cadeira que ainda balança; o painel de transferência.',
    narration: {
      first: `Uma grande janela de vidro reforçado ocupa toda a parede.

Do outro lado existe uma sala vazia, contendo apenas uma cadeira, uma planta completamente seca e um relógio enferrujado.

A cadeira ainda se movimenta lentamente.`,
      return: 'A cadeira continua balançando, embora ninguém tenha entrado na sala do outro lado.',
      night: 'A sala do outro lado do vidro fica escura. Só o relógio enferrujado, iluminado por dentro, aparece.',
      blackout: 'A luz da sala do outro lado continua acesa, mesmo com tudo apagado deste lado.',
      c2: 'A planta seca tem uma folha verde.',
      c3: 'No vidro, do lado de dentro, há marcas de mão.',
      c4: 'A cadeira está virada para vocês.',
      c5: 'Há alguém sentado na cadeira. É um de vocês, de um ciclo anterior, imóvel, olhando para o relógio.',
      collapse: 'O vidro está rachado de dentro para fora.',
    },
    sounds: ['amb-subterraneo'],
    smell: 'Ar parado, poeira.',
    temperature: '9 °C.',
    lighting: 'Luz branca da sala do outro lado.',
    objects: [
      o('ob-relatorio', 'Relatório do experimento de 43 segundos', 'Pasta presa a uma prancheta.', { found: 'O voluntário viveu 43 segundos repetidos 112 vezes e lembrou de todas.', time: 5 }),
      o('ob-microfone', 'Microfone de observação', 'Microfone de mesa com botão de pressão.', { found: 'Falar no microfone faz a voz sair do relógio enferrujado do outro lado.', time: 2 }),
      o('ob-diario', 'Diário de Cecília', 'Diário de capa dura.', { found: 'Cecília relaciona a preservação da memória aos registros magnéticos.', evidence: ['E18'], time: 5 }),
      o('ob-respostas', 'Registro de respostas emocionais', 'Fichas com gráficos.', { found: 'As memórias se fixam melhor quando há vínculo emocional com quem está fora do loop.', time: 5 }),
      o('ob-fotos', 'Fotografias de voluntários', 'Mural de fotos 3x4.', { found: 'Rostos de voluntários. Uma das fotos tem o rosto de Lívia, com data de 2025.', time: 2 }),
      o('ob-painel', 'Painel de transferência de referência', 'Painel com dois soquetes e uma chave rotativa.', { tests: ['Investigação DT 15 — relacionar a preservação da memória aos registros magnéticos'], found: 'Controla a transferência de referência entre um soquete "BIOLÓGICO" e um soquete "MAGNÉTICO".', evidence: ['E21'], time: 10 }),
    ],
    tests: ['Investigação DT 15 — memória e registros magnéticos.'],
    secrets: ['É possível usar este painel para transferir o vínculo de Lívia para a fita original.'],
    connections: ['corredor', 'laboratorio', 'camara'],
    investigationTime: 'Busca detalhada: 10 min',
    events: [],
  },
  {
    id: 'camara',
    number: 25,
    name: 'Câmara central',
    category: 'subterraneo',
    mapId: 'L21',
    short: 'O Regulador de Continuidade Temporal, o núcleo e a fita original das 17h40.',
    narration: {
      first: `A porta metálica se abre lentamente.

O primeiro som que vocês reconhecem é o de centenas de relógios funcionando ao mesmo tempo.

Uma estrutura gigantesca ocupa o centro da câmara.

Bobinas, cabos e engrenagens cercam um recipiente de vidro preenchido por uma substância negra.

O lodo se movimenta em forma de espiral.

No centro da estrutura, conectado por fios e componentes improvisados, existe um pequeno gravador de fita.

Sobre ele, uma etiqueta escrita à mão.

Dezenove de dezembro.

Dezessete e quarenta.`,
      return: 'Os relógios aceleram quando vocês entram. O lodo no recipiente para de girar por um instante, como se olhasse.',
      night: 'Aqui embaixo o horário é marcado só pelos relógios, e eles não concordam com nada lá de cima.',
      blackout: 'O apagão não chega até aqui. As bobinas brilham em laranja.',
      c2: 'O gravador no centro da estrutura está gravando. A luz vermelha está acesa.',
      c3: 'O lodo no recipiente forma, por um segundo, o contorno de um rosto.',
      c4: 'As bobinas estão quentes demais para tocar. O tique-taque dos relógios ficou irregular.',
      c5: 'A estrutura envelhece diante dos olhos de vocês: ferrugem subindo pelas engrenagens, vidro rachando. O Último Instante está aqui.',
      collapse: 'O recipiente está vazio. O lodo está em todo lugar.',
    },
    sounds: ['amb-subterraneo', 'fx-relogio', 'fx-coracao'],
    smell: 'Ozônio, metal quente, terra revirada.',
    temperature: '18 °C, calor seco anormal.',
    lighting: 'Brilho laranja das bobinas.',
    objects: [
      o('cc-nucleo', 'Núcleo paranormal', 'Recipiente de vidro com lodo negro em espiral.', { tests: ['Ocultismo DT 20'], found: 'Uma concentração de Morte alimentada pela repetição.', time: 5 }),
      o('cc-regulador', 'Regulador de Continuidade Temporal', 'A estrutura de bobinas e engrenagens.', { found: 'Mantém o intervalo de 06h19min ancorado em uma referência.', time: 5 }),
      o('cc-fita', 'Fita original de Lívia', 'Pequeno gravador de fita conectado ao regulador.', { found: 'A fita gravada às 17h40 de 19/12. Pode substituir Lívia como referência temporal, desde que os agentes tenham compreendido o procedimento.', secret: 'Não confundir com o gravador portátil do Chalé 06: um é o aparelho de investigação; o outro está conectado ao regulador desde a ativação original.', evidence: ['E20'], time: 2 }),
      o('cc-estab', 'Painel de estabilização', 'Painel com alavancas e manômetros.', { tests: ['Tecnologia DT 20'], found: 'Controla a estabilização do intervalo.', time: 10 }),
      o('cc-transmissao', 'Controle da transmissão', 'Chave de transmissão ligada à antena.', { found: 'Alternativa para interromper a transmissão de dentro da câmara.', time: 5 }),
      o('cc-relogio', 'Relógio central', 'Relógio enorme no teto.', { found: 'Marca o horário do intervalo; às 23h59 ele volta sozinho.', time: 2 }),
      o('cc-beatriz', 'Anotações de Beatriz', 'Folhas presas com fita na estrutura.', { found: 'Instruções de Beatriz para si mesma: "se esquecer, ligue de novo".', evidence: ['E14'], time: 5 }),
      o('cc-emergencia', 'Sistema de emergência', 'Botão vermelho sob tampa de vidro.', { found: 'Desativa o núcleo, mas só deve ser acionado depois de romper o vínculo com a referência.', time: 2 }),
      o('cc-cecilia', 'Registro final de Cecília', 'Envelope lacrado.', { found: 'Cecília explica que uma pessoa pode aceitar voluntariamente se tornar a referência.', evidence: ['E18'], time: 5 }),
    ],
    tests: ['Ocultismo DT 20 — núcleo.', 'Tecnologia DT 20 — estabilização.'],
    secrets: ['A fita original está aqui e pode substituir Lívia como referência temporal.'],
    connections: ['laboratorio', 'observacao', 'corredor'],
    investigationTime: 'Procedimento complexo: 15 min ou mais',
    events: ['235959'],
  },
];
