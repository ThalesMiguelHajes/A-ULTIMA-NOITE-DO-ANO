// Continuidade oficial da campanha (privado: só no cofre do mestre).
// "history" = o que foi efetivamente narrado nas sessões reais.
// Sugestões ficam separadas e marcadas como sugestão; nada aqui dispara sozinho.
import type { Campaign } from '../../../src/types/narrative';

export const campaign: Campaign = {
  history: [
    {
      cycle: 1, name: 'A Confraternização',
      sections: [
        { title: 'Chegada e noite', items: [
          'Chegada de carro às 17h40, sob chuva fina. Lívia derrubou uma caixa de taças; Osvaldo ajudou.',
          'Check-in; Helena chegou durante o check-in. Cada um foi para seu chalé.',
          'Anotações relacionadas ao rádio encontradas em um dos chalés.',
          'Campeonato de sinuca contra Helena e Gustavo.',
          'Gustavo confidenciou só a Caio Henrique que pretendia abandonar a Ordem.',
          'Os agentes ajudaram Mauro com o rádio; Mauro entregou a Kaio um rádio portátil com problemas.',
        ] },
        { title: 'Amigo secreto (sorteios fixos)', items: [
          'Leroy → Agnes · Agnes → Kim · Kim → Kaio · Kaio → Leroy',
          'Helena → Gustavo · Gustavo → Caio Henrique · Caio Henrique → Helena',
        ] },
        { title: 'Fim do ciclo', items: [
          'Oscilação elétrica; Mauro foi ao gerador, alguns agentes o acompanharam no início.',
          'Uma árvore caiu na estrada; Osvaldo e os agentes a removeram com a caminhonete.',
          'Na volta, Mauro havia sumido e o equipamento estava destruído de propósito.',
          'Verdade do mestre: Mauro destruiu o estabilizador e foi deslocado para a repetição de 43 s na sala de observação.',
          '23h59: um grito, a impressão de uma criatura, todos morreram de ataque cardíaco. Reinício às 17h40.',
        ] },
      ],
    },
    {
      cycle: 2, name: 'Déjà-vu',
      sections: [
        { title: 'Chegada', items: [
          'Lívia derrubou as taças de novo; Osvaldo ajudou. Leroy ficou com o check-in coletivo.',
          'Kaio foi para a casa de máquinas; Agnes e Caio diante do Chalé 02; Kim procurando Mauro; Leroy na recepção.',
          'Kaio desistiu de deixar o celular gravando: NÃO existe gravação de celular da casa de máquinas.',
        ] },
        { title: 'Quadro elétrico e rádio', items: [
          '~18h20 Kaio desligou Recepção, Iluminação e Aquecimento e ligou Câmeras, Rádio e Subsolo; logo religou o que desligou.',
          'Mauro foi atraído à casa de máquinas; Kaio conseguiu o rádio portátil antes (19h15 alterado). Depois usou o rádio do carro.',
        ] },
        { title: 'Helena', items: [
          '18h30 sinuca com Agnes, Helena e Gustavo; a fotografia aconteceu. Helena: "parece um déjà-vu".',
          'Caio derrubou panelas na cozinha, teve um surto e disse que não era só déjà-vu. Helena o acalmou e pediu para todos conversarem no jantar.',
        ] },
        { title: 'Kaio e Mauro', items: [
          '20h13 oscilação: Kaio e Mauro investigaram e decidiram procurar Osvaldo para achar o monitoramento das câmeras.',
          'A casa de máquinas foi trancada. As câmeras NÃO foram investigadas.',
          '22h36 aviso; Mauro voltou à casa de máquinas. Kaio deixou Leroy na construção interditada e não chegou a tempo.',
          '22h43 estabilizador destruído, apagão. 22h44 Mauro desapareceu (repetição de 43 s).',
          'Kaio conseguiu a cópia da chave com Osvaldo; os dois desceram pela passagem da casa de máquinas.',
          'Acharam Mauro preso na sala de observação; o vidro resistiu. Seguiram para a câmara central.',
        ] },
        { title: 'Agnes, fitas e Chalé 06', items: [
          'Agnes achou as gravações anuais (E13) no lago, molhadas: só confirmou que Lívia e Beatriz eram muito próximas (PARCIAL).',
          'No Chalé 06 achou o gravador portátil (E08) sob o assoalho e o destruiu sem querer com um disparo. Não achou a caixa de ferramentas.',
          'Quatro disparos no alçapão (um em cada ponta): não abriu; no quarto, fumaça preta (Morte) entrou pelas narinas de Agnes; ela fugiu.',
          'E08 (gravador) ≠ E20 (fita original das 17h40). A E20 NÃO foi destruída.',
        ] },
        { title: 'Leroy e Caio', items: [
          'Leroy abriu a escotilha da construção interditada e entrou no túnel com o rifle.',
          'Caio destruiu o alçapão do Chalé 06 a tiros, caiu, a névoa recuou, explorou o túnel com lanterna.',
          'Caio atirou antes de reconhecer Leroy: Leroy morreu. Caio entrou em colapso e se matou.',
          'Os outros não presenciaram essas mortes.',
        ] },
        { title: 'Agnes, Kim e Gustavo', items: [
          'Agnes expeliu uma substância negra que fugiu para dentro do solo; Kim e Gustavo viram. Gustavo passou a ter prova do paranormal.',
          'Kaio ligou para Kim: procurar Lívia e impedir que entrassem na casa de máquinas.',
          'Agnes e Gustavo desceram pelo Chalé 06; o túnel se encheu de lodo preto; saíram; o lodo pegou a perna de Gustavo.',
          'Agnes o levou para a chuva e tirou parte do lodo com faixas do kit (passou no teste): retardou, mas ele ficou preso ao solo.',
          'Gustavo chorou e implorou que ela ficasse. Agnes ficou. O lodo atravessou o peito dele.',
          'Última frase de Gustavo, sorrindo: "Vai ficar tudo bem."',
          '(Nunca narrado: filamentos presos aos pés de Agnes.)',
        ] },
        { title: 'Kim e Lívia', items: [
          'Conversa a sós na recepção: Lívia sente saudade de algo que ainda não aconteceu, fala da amizade com Beatriz e das gravações no lago.',
          'Mostra fragmentos de repetições, preocupação com Beatriz ("daquela vez daria certo"). Pede a Kim que cuide de Beatriz.',
          'Kim a acompanhou ao lago. No fim, Lívia reconheceu que já tinha morrido e pediu: encontre Beatriz quando voltar.',
        ] },
        { title: 'Encerramento', items: [
          '23h06 três impactos subterrâneos · 23h31 relógios em 17h40 · 23h50 "Quanto tempo ainda falta?" · 23h58 silêncio · 23h59 manifestação.',
          'Posições finais: Leroy e Caio mortos no túnel; Gustavo morto diante de Agnes; Mauro na repetição; Kim com Lívia no lago; Kaio e Osvaldo indo à câmara central.',
          'Acessos ao subsolo estabelecidos: alçapão do Chalé 06, escotilha da construção interditada, passagem da casa de máquinas (mesmo sistema).',
        ] },
      ],
    },
    {
      cycle: 3, name: 'Memórias Residuais',
      sections: [
        { title: 'Abertura já narrada', items: [
          'Os cinco agentes voltaram vivos ao carro às 17h40, com as memórias do que viveram.',
          '17h43 Lívia escorregou com as taças, recuperou o equilíbrio, olhou as mãos e disse a Kim: "Você voltou." (não repetir a queda)',
          'Iniciativa pedida para organizar as ações simultâneas.',
        ] },
      ],
    },
  ],
  agents: [
    { id: 'j2', name: 'Leroy', memory: ['Lembra de ter sido morto por Caio Henrique.', 'Está de novo ao lado de quem o matou.'] },
    { id: 'j3', name: 'Caio Henrique', memory: ['Lembra de ter matado Leroy e do próprio colapso.', 'Jogável: sem enlouquecimento permanente automático.'] },
    { id: 'j4', name: 'Agnes', memory: ['Lembra de Gustavo morrendo e da frase "Vai ficar tudo bem".', 'Sabe do alçapão do Chalé 06 e do gravador sob o assoalho.', 'Sequela física (decisão do mestre): a fumaça penetrou a garganta e lhe devolveu uma língua; aos poucos ela terá de reaprender a falar.'] },
    { id: 'j1', name: 'Kaio Salles', memory: ['Conhece o estabilizador, o circuito anormal do subsolo, a repetição de 43 s, a sala de observação, a câmara central e a passagem da casa de máquinas.', 'Sabe que Mauro desaparece.'] },
    { id: 'j5', name: 'Kim', memory: ['Vínculo e conversa com Lívia; pedido de encontrar Beatriz.', 'Sabe da amizade Lívia–Beatriz e que Beatriz é importante.'] },
  ],
  npcs: [
    { id: 'livia', name: 'Lívia Martins', level: 4, knows: 'Sente as repetições; reconheceu Kim ("Você voltou").', remembers: 'Ter morrido no ciclo 02 e o pedido a Kim.', hides: 'O medo do que Beatriz fez por ela.', wants: 'Proteger Beatriz; entender o que está errado.', fears: 'Perder Beatriz; morrer de novo.', bonds: 'Kim (confiança).', last: 'Ciclo 02: no lago com Kim, reconheceu a própria morte.', lines: ['"Eu lembro de você."', '"Parece saudade de uma coisa que ainda não aconteceu."', '"Encontra a Bia antes que seja tarde."'], onPast: 'Não nega: fica em silêncio, olha as mãos e pede detalhes.', onAnticipation: 'Se assusta, mas confia em Kim primeiro.' },
    { id: 'helena', name: 'Helena Duarte', level: 2, knows: 'Sensação de déjà-vu desde a fotografia.', remembers: 'Fragmentos: acalmou Caio na cozinha (ciclo 02).', hides: 'Que está com medo de estar enlouquecendo.', wants: 'Manter o grupo unido e conversar no jantar.', fears: 'Perder o controle da equipe.', bonds: 'Caio Henrique (o surto na cozinha).', last: 'Ciclo 02: pediu para todos se reunirem no jantar.', lines: ['"Eu já vi essa cena."', '"Caio… a gente já teve essa conversa?"'], onPast: 'Fica confusa, mas leva a sério; pede provas.', onAnticipation: 'Testa: "Então me diz o que acontece agora."' },
    { id: 'gustavo', name: 'Gustavo Nogueira', level: 1, knows: 'Nada consciente.', remembers: 'Familiaridade inexplicável com Agnes; não lembra da morte.', hides: 'Que vai sair da Ordem (Caio sabe).', wants: 'Uma noite tranquila; sair da Ordem.', fears: 'Ser visto como fraco.', bonds: 'Agnes (ela ficou com ele até o fim).', last: 'Ciclo 02: morreu diante de Agnes, sorrindo: "Vai ficar tudo bem."', lines: ['"A gente já se conhece de algum lugar?"', '"Vai ficar tudo bem." (usar com cuidado)'], onPast: 'Ri nervoso; se Agnes insistir, sente um aperto no peito.', onAnticipation: 'Desconfia, mas não foge de Agnes.' },
    { id: 'mauro', name: 'Mauro Becker', level: 1, knows: 'O sistema elétrico e o rádio.', remembers: 'Pode reconhecer a própria voz nas transmissões.', hides: 'O que sabe do estabilizador.', wants: 'Consertar a oscilação sozinho.', fears: 'A voz no rádio; a sala de observação.', bonds: 'Kaio (tentou salvá-lo).', last: 'Ciclo 02: preso na repetição de 43 s.', lines: ['"Essa voz… sou eu?"', '"Ninguém mexe nesse painel além de mim."'], onPast: 'Nega, irritado; se ouvir detalhes do estabilizador, hesita.', onAnticipation: 'Se Kaio acertar algo técnico, passa a ouvir.' },
    { id: 'osvaldo', name: 'Osvaldo Ribeiro', level: 0, knows: 'A propriedade, as chaves e a caminhonete.', remembers: 'Nada (salvo segredos da lore).', hides: '—', wants: 'Que a noite corra bem.', fears: 'Problemas com a pousada.', bonds: 'Kaio (desceram juntos no ciclo 02).', last: 'Ciclo 02: acompanhou Kaio até a câmara central.', lines: ['"A chave da casa de máquinas fica comigo."'], onPast: 'Não entende; acha brincadeira.', onAnticipation: 'Fica desconfiado, mas ajuda se houver urgência.' },
    { id: 'beatriz', name: 'Beatriz Ribeiro', level: 3, knows: 'SECRETO: usou o equipamento do laboratório na noite original para tentar impedir a morte de Lívia (ver História e E14).', remembers: 'Fragmentos; perdeu a compreensão completa do que fez.', hides: 'A responsabilidade pelo loop (nunca revelar cedo).', wants: 'Mais alguns minutos com Lívia; que "dessa vez dê certo".', fears: 'Que Lívia morra; que descubram.', bonds: 'Lívia; Kim (Lívia pediu que ele a encontrasse).', last: 'Ainda não encontrada pelos agentes.', lines: ['"Eu só precisava de mais alguns minutos."', 'Pode reconhecer um agente antes da apresentação (check-in).'], onPast: 'Recua, muda de assunto, protege Lívia.', onAnticipation: 'Fica pálida; tenta saber quanto eles sabem.' },
  ],
  bonds: [
    { title: 'Agnes e Gustavo', text: 'Gustavo morreu diante dela; implorou que ficasse e ela ficou. Última frase: "Vai ficar tudo bem." Ele pode sentir familiaridade; não lembra da morte.' },
    { title: 'Caio Henrique e Leroy', text: 'Caio matou Leroy sem querer. Ambos lembram. Não forçar reconciliação nem hostilidade.' },
    { title: 'Caio Henrique e Helena', text: 'Helena o acalmou no surto da cozinha e passou a desconfiar da repetição.' },
    { title: 'Kim e Lívia', text: 'Lívia confiou nele no fim do ciclo 02, pediu que encontrasse Beatriz e o reconheceu no começo do ciclo 03.' },
    { title: 'Kaio e Mauro', text: 'Kaio tentou impedir o desaparecimento e o viu preso na repetição; pode tentar convencê-lo antes.' },
  ],
  objects: [
    { id: 'E08', name: 'Gravador portátil (Chalé 06)', history: ['Ciclo 02: encontrado por Agnes; destruído por disparo.'], c3: 'Restaurado, sob o assoalho do Chalé 06. Agnes lembra onde está. Código 193704 só quando encontrado.', initial: 'nao-encontrado' },
    { id: 'E13', name: 'Gravações anuais (Lívia e Beatriz)', history: ['Ciclo 02: encontradas molhadas no lago; parcial — amizade Lívia–Beatriz.'], c3: 'Conhecimento mantido; físico volta ao início. Conteúdo integral não descoberto. Áudio: grav-2024.', initial: 'nao-encontrado', audio: 'grav-2024' },
    { id: 'E20', name: 'Fita original das 17h40', history: ['Nunca encontrada; não foi destruída.'], c3: 'Na câmara central, conectada ao regulador. Distinta de E08 e E13.', initial: 'nao-encontrado' },
    { id: 'radio', name: 'Rádio portátil de Mauro', history: ['Ciclo 01: entregue a Kaio.', 'Ciclo 02: Kaio o obteve cedo.'], c3: 'De volta ao local original. Kaio sabe dele, mas não o tem.', initial: 'nao-encontrado' },
    { id: 'estabilizador', name: 'Estabilizador', history: ['Ciclos 01 e 02: destruído por Mauro às 22h43.'], c3: 'Intacto, energia normal.', initial: 'restaurado' },
    { id: 'alcapao', name: 'Alçapão do Chalé 06', history: ['Ciclo 02: perfurado por 4 tiros (Agnes) e destruído por Caio.'], c3: 'Fechado, sem perfurações.', initial: 'restaurado' },
    { id: 'escotilha', name: 'Escotilha da construção interditada', history: ['Ciclo 02: aberta por Leroy.'], c3: 'Estado inicial.', initial: 'restaurado' },
    { id: 'chave-cm', name: 'Chave da casa de máquinas', history: ['Ciclo 02: cópia conseguida com Osvaldo.'], c3: 'Com os responsáveis originais (Osvaldo/Mauro).', initial: 'restaurado' },
    { id: 'celular', name: 'Celular de Kaio', history: ['Ciclo 02: não ficou gravando.'], c3: 'Com Kaio; não está gravando.', initial: 'posse' },
  ],
  chrono3: [
    { time: '17h40', text: 'Chegada — já realizada.' },
    { time: '17h43', text: 'Lívia impede a queda das taças e diz a Kim "Você voltou" — já realizada.' },
    { time: '17h50', text: 'Check-in: Beatriz pode reconhecer um agente antes da apresentação; mensagem registrada às 23h47.' },
    { time: '18h10', text: 'Chalé 06: gravador sob o assoalho (193704 quando encontrado).' },
    { time: '18h30', text: 'Sinuca (opcional): Helena com fragmentos de memória.' },
    { time: '18h50', text: 'Fotografia com os NPCs presentes.' },
    { time: '19h15', text: 'Rádio de Mauro: se já recuperado, marcar como alterado.' },
    { time: '19h40', text: 'Jantar: lugar adicional e anomalias.' },
    { time: '20h13', text: 'Oscilação elétrica, conforme o estado real das instalações.' },
    { time: '20h30', text: 'Amigo secreto (sorteios fixos) e câmeras: 1.847 noites (228461 quando encontrado).' },
    { time: '21h07', text: 'Ligação — variante oficial do ciclo 03.' },
    { time: '21h30', text: 'Tempestade e anomalia da estrada.' },
    { time: '22h04', text: 'Mauro considera verificar o gerador.' },
    { time: '22h12', text: 'Manifestação ligada à voz de Mauro.' },
    { time: '22h17', text: 'Queda da árvore.' },
    { time: '22h19', text: 'Investigação do estabilizador, se aplicável.' },
    { time: '22h36', text: 'Aviso temporal, se aplicável.' },
    { time: '22h43', text: 'Possível destruição do estabilizador e apagão.' },
    { time: '22h44', text: 'Possível deslocamento de Mauro (não automático).' },
    { time: '23h06', text: 'Impactos subterrâneos.' },
    { time: '23h31', text: 'Anomalia dos relógios.' },
    { time: '23h50', text: 'Transmissão.' },
    { time: '23h58', text: 'Silêncio.' },
    { time: '23h59', text: 'Manifestação final, se o fenômeno continuar. Código de encerramento: 492016 (não liberar automaticamente).' },
  ],
  suggestions: [
    'Agnes e a fumaça (decidido pelo mestre: a fumaça lhe devolveu uma língua): fala limitada no início (palavras soltas, frases curtas, voz que não parece dela); testes que dependem da fala (Diplomacia, Enganação, Intimidação) mais difíceis no começo, aliviando conforme ela reaprende, a critério do mestre. (sugestão)',
  ],
};
