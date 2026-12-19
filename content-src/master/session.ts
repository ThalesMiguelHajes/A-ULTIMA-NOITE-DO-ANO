import type { ChecklistItem, Outcome, RadioScript, SoundDef, ThreatSheet } from '../../src/types';

export const radio: RadioScript[] = [
  { freq: '87.90', title: 'Música regional', file: 'radio-8790.mp3', description: 'Rádio comunitária com música gaúcha/serrana.', clue: 'Ambientação. Nenhuma pista.', script: '—', cycles: 'Todos' },
  { freq: '89.30', title: 'Programa de rádio local', file: 'radio-8930.mp3', description: 'Locutor lê recados da comunidade.', clue: 'No ciclo 03+, um recado menciona "a moça da pousada".', script: '—', cycles: 'Todos' },
  { freq: '91.70', title: 'Previsão meteorológica repetida', file: 'radio-9170.mp3', description: 'Boletim do tempo em loop.', clue: 'Pergunta 01: a data nunca muda.', cycles: 'Todos', script: `"Boa tarde, Serra Catarinense! Agora são dezessete horas e quarenta minutos desta sexta-feira, dezenove de dezembro.

Uma frente fria avança pela região, trazendo chuvas e temperaturas abaixo da média para esta época do ano.

Para os moradores de Urubici, recomendamos atenção especial nas estradas durante a madrugada...

A previsão para amanhã é de..."

INTERFERÊNCIA.

"...dezenove de dezembro. Uma frente fria avança pela região."` },
  { freq: '93.50', title: 'Música instrumental antiga', file: 'radio-9350.mp3', description: 'Valsa instrumental gravada em fita.', clue: 'É a música que tocava no laboratório (fita 03 ao fundo).', script: '—', cycles: 'Todos' },
  { freq: '95.20', title: 'Locutor esportivo', file: 'radio-9520.mp3', description: 'Reprise de um jogo antigo.', clue: 'Sempre o mesmo lance aos 17h40.', script: '—', cycles: 'Todos' },
  { freq: '96.45', title: 'Comunicação da manutenção', file: 'radio-9645.mp3', description: 'Rádio de manutenção.', clue: 'Pergunta 03: energia puxada "lá debaixo".', cycles: 'Todos', script: `"Mauro? Tá me ouvindo?

O gerador auxiliar voltou a funcionar.

Mas tem alguma coisa puxando energia lá debaixo.

Eu já desliguei todos os disjuntores daqui.

Todos.

E o medidor continua rodando."` },
  { freq: '98.10', title: 'Propaganda da pousada', file: 'radio-9810.mp3', description: 'Jingle: "Pousada Vale do Cedro — um lugar para esquecer o tempo."', clue: 'Ironia. No ciclo 05 o jingle trava em "esquecer o tempo".', script: '—', cycles: 'Todos' },
  { freq: '99.90', title: 'Música com falhas', file: 'radio-9990.mp3', description: 'Música que pula e repete trechos.', clue: 'Reforça a repetição.', script: '—', cycles: 'Todos' },
  { freq: '101.37', title: 'Registro científico', file: 'radio-10137.mp3', description: 'Transmissão do núcleo experimental.', clue: 'Pergunta 02 e 04: registros magnéticos sobrevivem.', cycles: 'Todos', script: `"Registro experimental número dezessete.

O intervalo entre as repetições permanece estável.

Seis horas e dezenove minutos.

Os indivíduos submetidos ao fenômeno continuam incapazes de reconhecer a repetição.

Entretanto, observamos uma exceção.

Os registros magnéticos permanecem intactos após o reinício."` },
  { freq: '102.60', title: 'Sons da própria pousada', file: 'radio-10260.mp3', description: 'Captação ao vivo de sons da pousada (risos, taças, lareira).', clue: 'Às vezes toca o que vai acontecer em alguns minutos.', script: '—', cycles: 'Todos' },
  { freq: '104.73', title: 'Conversa de um ciclo anterior', file: 'radio-10473.mp3', description: 'Espaço para uma conversa fornecida pelo mestre (gravar os próprios jogadores!).', clue: 'Os personagens ouvem a si mesmos.', script: '[Preparar: conversa gravada pelo mestre — idealmente trechos dos próprios jogadores em sessão anterior.]', cycles: 'Ciclo 03+' },
  { freq: '105.50', title: 'Música ambiente', file: 'radio-10550.mp3', description: 'Lounge suave.', clue: 'Nenhuma.', script: '—', cycles: 'Todos' },
  { freq: '106.66', title: 'Contagem regressiva', file: 'radio-10666.mp3', description: 'Voz neutra conta de dez a um.', clue: 'Toca em todos os rádios às 23h50.', cycles: 'Todos', script: `"Dez. Nove. Oito. Sete. Seis. Cinco. Quatro. Três. Dois. Um."

Pausa.

"De novo."` },
  { freq: '107.93', title: 'Pedido de socorro de Lívia', file: 'radio-10793.mp3', description: 'Lívia pede ajuda.', clue: 'Pergunta 02 e 04. Ponto emocional.', cycles: 'Todos (mais forte a partir do ciclo 02)', script: `"Eu não sei quem vai ouvir isso.

Eu não sei nem se alguém consegue me ouvir.

Hoje é dia dezenove de dezembro.

Eu tenho certeza de que ontem também era.

E antes de ontem.

E antes disso.

Por favor...

Se vocês chegarem aqui de carro...

Não deixem eu derrubar aquela caixa."` },
];

export const finalAct = {
  narration: `Os personagens descobrem a entrada da instalação subterrânea.

Encontram corredores antigos, equipamentos abandonados, registros de pesquisadores e sinais de deterioração temporal.

A câmara central contém o Regulador de Continuidade Temporal.

Um relógio mecânico permanece marcando 23h59.

Cabos alimentam um conjunto de bobinas, componentes elétricos e uma massa escura que se move em espiral.

Beatriz começa a recordar o que aconteceu.

Lívia compreende que sua morte motivou o fenômeno.

A manifestação denominada O Último Instante começa a assumir forma.`,
  objectives: [
    'Identificar a ligação temporal.',
    'Interromper a alimentação paranormal.',
    'Impedir que a manifestação complete seu crescimento.',
    'Decidir como lidar com o ponto de referência de Lívia.',
    'Desativar ou estabilizar o regulador.',
  ],
};

export const outcomes: Outcome[] = [
  { id: 'A', title: 'O amanhã', requirements: 'Encerrar a repetição aceitando a morte original de Lívia.', notes: 'Portal do jogador: data 20 de dezembro de 2025.', narration: `Os personagens encerram a repetição e aceitam a morte original de Lívia.

A tempestade termina.

Pela primeira vez, o relógio marca meia-noite.

O portal da pousada apresenta a data: 20 de dezembro de 2025.` },
  { id: 'B', title: 'Uma segunda chance', requirements: 'Evidências suficientes (fitas de Lívia + procedimento de emergência + ponto de referência identificado) e romper a ligação ANTES de destruir o regulador.', notes: 'Lívia sobrevive e guarda as memórias de todos os ciclos.', narration: `Os personagens descobrem uma maneira de separar Lívia da manifestação antes de destruir o regulador.

Lívia sobrevive.

As memórias de todos os ciclos permanecem com ela.` },
  { id: 'C', title: 'Mais uma vez', requirements: 'Falha em interromper a manifestação.', notes: 'Executar REINÍCIO e retornar à narração de abertura.', narration: `Os personagens falham em interromper a manifestação.

Tudo desaparece.

São cinco e quarenta da tarde.

Uma chuva fina escorre pelo para-brisa do carro.` },
  { id: 'D', title: 'A troca', requirements: 'Um personagem decide ocupar voluntariamente o lugar do ponto de referência temporal.', notes: 'O personagem permanece preso ao intervalo.', narration: `Um personagem decide ocupar voluntariamente o lugar do ponto de referência temporal.

Os demais conseguem escapar.

O personagem permanece preso ao intervalo.` },
];

export const threats: ThreatSheet[] = [
  {
    id: 'ultimo-instante', name: 'O Último Instante', type: 'Criatura paranormal', element: 'Morte (secundário: Energia)', vd: 'PENDENTE',
    pvMax: null, defense: null, speed: 'PENDENTE', resistances: 'PENDENTE', vulnerabilities: 'PENDENTE', skills: 'PENDENTE', attributes: 'PENDENTE',
    attacks: [{ name: 'Toque do instante (exemplo, não oficial)', test: '', damage: '' }],
    abilities: [
      { name: 'Repetir um movimento', text: 'Narrativa: repete a última ação executada.' },
      { name: 'Distorcer a ordem dos acontecimentos', text: 'Narrativa: altera a ordem de iniciativa.' },
      { name: 'Ecos de vítimas', text: 'Narrativa: vozes de ciclos anteriores.' },
      { name: 'Envelhecer área', text: 'Narrativa: objetos e superfícies envelhecem rapidamente.' },
      { name: 'Recuperação', text: 'Narrativa: recupera-se enquanto o regulador permanecer ativo.' },
    ],
    disturbingPresence: 'PENDENTE',
    fearRiddle: 'PENDENTE — sugestão: "O que termina sem nunca acabar?"',
    notes: `Uma manifestação formada pelo acúmulo de tempo potencial produzido durante as repetições. Corpo com movimentos em velocidades diferentes, partes envelhecidas, sombras atrasadas e uma espiral escura no lugar do rosto. Sua presença interfere na percepção do tempo.

⚠ FICHA MECÂNICA PENDENTE DE BALANCEAMENTO para cinco personagens NEX 20%. Nenhum número aqui é oficial.`,
    pending: true,
  },
];

const s = (id: string, name: string, category: SoundDef['category'], file: string, loop: boolean, recipe: string, volume = 0.8): SoundDef => ({ id, name, category, file, loop, volume, recipe });

export const sounds: SoundDef[] = [
  s('amb-chuva-fina', 'Chuva fina', 'ambiente', 'ambience/chuva-fina.mp3', true, 'rain-light'),
  s('amb-chuva-forte', 'Chuva forte', 'ambiente', 'ambience/chuva-forte.mp3', true, 'rain-heavy'),
  s('amb-motor', 'Motor de carro', 'ambiente', 'ambience/motor-carro.mp3', true, 'engine'),
  s('amb-limpador', 'Limpador de para-brisa', 'ambiente', 'ambience/limpador.mp3', true, 'wiper'),
  s('amb-lareira', 'Lareira', 'ambiente', 'ambience/lareira.mp3', true, 'fire'),
  s('amb-conversas', 'Conversas de fundo', 'ambiente', 'ambience/conversas.mp3', true, 'murmur'),
  s('amb-vento', 'Vento', 'ambiente', 'ambience/vento.mp3', true, 'wind'),
  s('amb-floresta', 'Floresta', 'ambiente', 'ambience/floresta.mp3', true, 'forest'),
  s('amb-tempestade', 'Tempestade', 'ambiente', 'ambience/tempestade.mp3', true, 'storm'),
  s('amb-subterraneo', 'Instalação subterrânea', 'ambiente', 'ambience/subterraneo.mp3', true, 'drone'),
  s('amb-gerador', 'Gerador', 'ambiente', 'ambience/gerador.mp3', true, 'generator'),
  s('amb-zumbido', 'Zumbido elétrico', 'ambiente', 'ambience/zumbido.mp3', true, 'hum'),
  s('fx-pinha', 'Pinha caindo sobre o carro', 'efeito', 'effects/pinha.mp3', false, 'thud'),
  s('fx-tacas', 'Taças quebrando', 'efeito', 'effects/tacas.mp3', false, 'glass'),
  s('fx-telefone', 'Telefone tocando', 'efeito', 'effects/telefone.mp3', false, 'phone'),
  s('fx-interferencia', 'Interferência de rádio', 'efeito', 'effects/interferencia.mp3', false, 'static'),
  s('fx-queda-energia', 'Queda de energia', 'efeito', 'effects/queda-energia.mp3', false, 'powerdown'),
  s('fx-trovao', 'Trovão', 'efeito', 'effects/trovao.mp3', false, 'thunder'),
  s('fx-passos', 'Passos', 'efeito', 'effects/passos.mp3', false, 'steps'),
  s('fx-porta-metal', 'Porta metálica', 'efeito', 'effects/porta-metalica.mp3', false, 'metal'),
  s('fx-relogio', 'Relógio', 'efeito', 'effects/relogio.mp3', true, 'clock'),
  s('fx-coracao', 'Batimento cardíaco', 'efeito', 'effects/coracao.mp3', true, 'heart'),
  s('fx-grito', 'Grito', 'efeito', 'effects/grito.mp3', false, 'scream'),
  s('fx-lampadas', 'Lâmpadas estourando', 'efeito', 'effects/lampadas.mp3', false, 'pop'),
  s('fx-reinicio', 'Reinício temporal', 'efeito', 'effects/reinicio.mp3', false, 'rewind'),
];

export const checklist: ChecklistItem[] = [
  { id: 'c1', group: 'Técnico', text: 'Publicar a versão mais recente no GitHub Pages e abrir em todos os celulares.' },
  { id: 'c2', group: 'Técnico', text: 'Testar login dos 6 jogadores e do mestre.' },
  { id: 'c3', group: 'Técnico', text: 'Clicar em "Testar som" na Biblioteca de efeitos (desbloqueia o áudio).' },
  { id: 'c4', group: 'Técnico', text: 'Conferir volume da caixa de som / fones.' },
  { id: 'c5', group: 'Técnico', text: 'Celulares dos jogadores carregados e com o portal salvo na tela inicial.' },
  { id: 'c6', group: 'Conteúdo', text: 'Definir nomes dos personagens (content-src/profiles.ts).' },
  { id: 'c7', group: 'Conteúdo', text: 'Gravar ou escolher os áudios das frequências e fitas (docs/LISTA-DE-AUDIOS.md).' },
  { id: 'c8', group: 'Conteúdo', text: 'Preparar a conversa de 104.73 MHz.' },
  { id: 'c9', group: 'Conteúdo', text: 'Revisar ficha de O Último Instante (pendente de balanceamento).' },
  { id: 'c10', group: 'Mesa', text: 'Fichas dos personagens NEX 20% prontas.' },
  { id: 'c11', group: 'Mesa', text: 'Imprimir QR Codes dos eventos (opcional).' },
  { id: 'c12', group: 'Mesa', text: 'Iluminação baixa / ambiente preparado.' },
];

export const electricalCombos = [
  { circuits: ['Recepção', 'Iluminação', 'Aquecimento'], watts: 850, result: 'Estado inicial. Tudo normal.' },
  { circuits: ['Subsolo', 'Câmeras', 'Rádio'], watts: 950, result: 'Combinação de investigação: se o evento 441892 (arquivos científicos) estiver ativo, o jogador recebe o registro P2_REGULADOR. Caso contrário, apenas estática e um zumbido grave.' },
  { circuits: ['Subsolo', 'Iluminação', 'Recepção'], watts: 950, result: 'O alçapão da casa de máquinas se ilumina por baixo.' },
  { circuits: ['Portão', 'Câmeras', 'Recepção', 'Rádio'], watts: 950, result: 'Portão destravado, mas a estrada continua voltando.' },
  { circuits: ['Subsolo', 'Aquecimento'], watts: 900, result: 'Cheiro de ozônio. Relógios avançam 1 minuto.' },
  { circuits: ['Qualquer combinação > 1000 W'], watts: 1001, result: 'Sobrecarga: disjuntor geral desarma. Exige reinicialização. Narre a pousada no escuro por alguns segundos.' },
];
