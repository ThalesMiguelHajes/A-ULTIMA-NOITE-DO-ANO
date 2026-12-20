import type { StorySection } from '../../src/types';

export const story: StorySection[] = [
  { id: 'mauro-verdade', title: 'Desaparecimento de Mauro — verdade oficial', body: `Existem três equipamentos diferentes:
1. Gerador auxiliar — alimentação elétrica convencional da pousada.
2. Estabilizador de tensão — na casa de máquinas; regula a alimentação da instalação subterrânea e restringe a influência da manifestação.
3. Regulador de Continuidade Temporal — máquina principal, na câmara central do Projeto Pêndulo.

Mauro começou a captar transmissões de versões anteriores de si mesmo. Acredita que algo usa a energia da propriedade e suspeita de uma instalação subterrânea, mas não entende o fenômeno.

No ciclo 01, enquanto os agentes ajudavam Osvaldo a remover a árvore, Mauro tentou desligar o estabilizador. Como ele continuou funcionando, destruiu-o fisicamente. Isso removeu parte da contenção: uma distorção temporal o atingiu e o levou à sala de observação do Projeto Pêndulo, onde ele está preso numa repetição de 43 segundos ligada ao experimento de 1991.

O desaparecimento NÃO é inevitável. Se os jogadores mudarem as condições (acompanhar Mauro, impedi-lo, proteger o equipamento), ele não acontece. Ao reiniciar o ciclo principal, Mauro volta à posição inicial, salvo decisão narrativa permanente.

Sequência sugerida (editável): 22h04 verifica o gerador · 22h12 recebe transmissão · 22h17 árvore cai · 22h19 examina o estabilizador · 22h36 recebe aviso de perigo · 22h43 pode destruir o estabilizador · 22h44 pode ser deslocado.` },
  { id: 'ciclo01-oficial', title: 'Ciclo 01 — como aconteceu na sessão real', body: `17h40 chegada de carro na chuva. Lívia derruba a caixa de taças; Osvaldo ajuda e convida todos a entrar. Check-in; Helena aparece durante o check-in (não chegou com os agentes). Os agentes exploram os chalés e encontram as anotações com frequências de rádio (conhecem as frequências; não ouviram todas).

Sinuca contra Helena e Gustavo. Gustavo conta SÓ para Caio Henrique que pretende sair da Ordem.

Os agentes ajudam Mauro a consertar um rádio. Mauro tem um segundo aparelho defeituoso e o entrega a Salles.

Amigo secreto (sorteio oficial): Leroy → Agnes · Agnes → Kim · Kim → Salles · Salles → Leroy · Helena → Gustavo · Gustavo → Caio Henrique · Caio Henrique → Helena. Os presentes foram comprados antes da viagem.

Depois, conversa; as luzes oscilam. Mauro vai verificar o gerador; quer ir sozinho, mas alguns agentes vão junto. Uma árvore cai na estrada; Osvaldo tenta tirá-la com a caminhonete; os agentes deixam Mauro para ajudar. A árvore é removida e a estrada fica livre. Ao voltar à casa de máquinas: Mauro sumiu e o estabilizador está destruído, aparentemente de propósito.

23h59: todos ouvem um grito e têm a impressão de ver alguma coisa, sem identificar. Todos os agentes morrem de ataque cardíaco. O intervalo reinicia; voltam às 17h40 com as memórias.

Horários intermediários exatos: reconcilie com suas anotações (não foram inventados aqui).

Progressão sugerida da manifestação (O Último Instante): C01 grito, vulto, morte cardíaca · C02 sombras independentes, reflexos, batimentos anormais · C03 fragmentos em registros · C04 manifestação física mais identificável · C05 manifestação completa e confronto.` },
  { id: 'verdade', title: 'Verdade oculta', body: `Décadas atrás, uma instalação de pesquisa clandestina foi construída nas montanhas da Serra Catarinense.

O projeto, conhecido como Projeto Pêndulo, investigava a capacidade de interferência do elemento de Morte sobre a percepção e passagem do tempo.

Os pesquisadores desenvolveram um dispositivo denominado Regulador de Continuidade Temporal.

O dispositivo utilizava uma fonte paranormal associada à Morte, estabilizada por equipamentos associados à Energia.

Seu objetivo era preservar um intervalo temporal e permitir que pesquisadores repetissem acontecimentos específicos.

Durante um experimento, a equipe descobriu que a repetição produzia uma concentração crescente de tempo potencial.

Essa concentração atraiu uma manifestação paranormal.

Os pesquisadores passaram a chamar a manifestação de O Último Instante.

A instalação foi abandonada e os equipamentos foram desativados.` },
  { id: 'pousada', title: 'A pousada e a família Ribeiro', body: `Décadas depois, a família Ribeiro adquiriu o terreno e construiu a Pousada Vale do Cedro sobre as antigas instalações.

Osvaldo Ribeiro conhecia a existência das estruturas subterrâneas, mas desconhecia seu propósito verdadeiro.

Beatriz Ribeiro encontrou o laboratório e seus registros.` },
  { id: 'origem', title: 'A noite original', body: `A versão inicial desta história estabelece que Lívia Martins e Beatriz Ribeiro são grandes amigas desde a adolescência.

No dia 19 de dezembro, durante uma tempestade, Lívia sofreu um acidente fatal às 23h59 na casa de máquinas, ao tentar ajudar Mauro.

Desesperada, Beatriz utilizou o equipamento seguindo instruções incompletas encontradas nos registros.

O dispositivo recuperou um intervalo de seis horas e dezenove minutos, retornando às 17h40.

Beatriz acreditou que poderia impedir a morte de Lívia.

Entretanto, o fenômeno passou a se alimentar das decisões tomadas dentro dos ciclos.

A manifestação denominada O Último Instante despertou.

A morte original de Lívia tornou-se o ponto de referência do fenômeno.

Desde então, a noite se repete.` },
  { id: 'registros', title: 'Os 1.847 registros', body: `O sistema possui 1.847 registros anteriores ao despertar consciente dos personagens.

Os jogadores inicialmente não sabem quantas vezes já viveram aquela noite.

Sua exposição paranormal anterior, combinada com a deterioração do fenômeno, finalmente permite preservar memórias entre determinados ciclos.

Beatriz possui fragmentos de lembranças, mas perdeu a compreensão completa do que fez.

Lívia gradualmente recupera suas memórias através de uma gravação magnética que resiste aos reinícios.

A criatura cresce conforme novas experiências são produzidas dentro da repetição.

Encerrar o fenômeno requer investigar sua origem, interromper a alimentação paranormal e decidir o destino da pessoa que motivou a repetição.` },
];

export const rules: StorySection[] = [
  { id: 'regras', title: 'Regras do loop', body: `Todos os ciclos começam às 17h40.
Todos os ciclos terminam às 23h59 enquanto o fenômeno permanecer ativo.
Os personagens preservam as memórias dos ciclos conscientes.
NPCs inicialmente não preservam suas memórias.
Objetos comuns retornam às posições originais.
Ferimentos e mortes são reiniciados.
Consequências psicológicas podem permanecer conforme decisão do mestre.
Registros magnéticos especiais sobrevivem ao reinício.
Os registros de segurança foram conectados ao núcleo experimental e também podem apresentar arquivos anteriores.
A estrada de saída retorna ao portão da pousada.
Tentativas de fuga consomem tempo.
A cada reinício, a estabilidade da realidade diminui.
Os jogadores podem antecipar acontecimentos e mudar a rotina dos NPCs.
Nenhuma pista essencial deverá depender de uma única rolagem bem-sucedida.` },
  { id: 'recuperacao', title: 'Recuperação entre ciclos (regra da aventura)', body: `As regras de recuperação de PV, PE e Sanidade são regras DESTA AVENTURA, não regras oficiais do livro, e permanecem configuráveis pelo mestre.

Configuração inicial sugerida:
• PV recuperados no reinício.
• PE recuperados no reinício.
• Sanidade preservada entre os ciclos, com perdas moderadas e possibilidade de ajustes pelo mestre.` },
];

export const narrations: StorySection[] = [
  { id: 'abertura', title: 'Narração de abertura (17h40)', body: `São cinco e quarenta da tarde.

Uma chuva fina escorre pelo para-brisa do carro, formando pequenos caminhos tortuosos pelo vidro, até serem interrompidos pelo movimento repetitivo dos limpadores.

Do lado de fora, a neblina cobre boa parte das montanhas. As araucárias se estendem pelos dois lados da estrada, desaparecendo gradualmente em meio à paisagem acinzentada.

O painel do carro marca onze graus.

O rádio, que até alguns segundos atrás reproduzia uma música qualquer, começa a apresentar uma leve interferência.

À frente, uma placa de madeira surge entre a vegetação.

Pousada Vale do Cedro.

Depois de um ano particularmente cansativo, vocês finalmente terão alguns dias de descanso.

Nenhuma missão. Nenhum relatório. Nenhuma ligação de emergência.

Apenas uma pequena confraternização entre amigos.

Pelo menos, foi isso que disseram a vocês.` },
  { id: 'morte-1', title: 'Primeira morte — 23h58', body: `Em determinado momento, vocês percebem que a chuva parou.

O som da madeira queimando na lareira também desapareceu.

O vento já não toca as janelas.

Por um instante, parece que o mundo inteiro está prendendo a respiração.

O relógio na parede marca onze e cinquenta e oito da noite.

O ponteiro dos segundos continua se movendo.

Mas, a cada movimento, ele parece fazer um barulho mais alto.

Tic.

Tac.

Tic.

Tac.` },
  { id: 'morte-2', title: 'Primeira morte — 23h59', body: `Um grito.

Um grito tão alto e tão desesperado que vocês sentem os próprios dentes vibrarem.

Lívia leva as mãos aos ouvidos.

As lâmpadas estouram.

Por uma fração de segundo, vocês conseguem enxergar todos naquela sala.

Desesperados.

Imóveis.

E, atrás deles, alguma coisa que definitivamente não estava ali antes.

Então vocês sentem uma dor.

Uma dor profunda, impossível de localizar.

O coração para.

A visão desaparece.

Vocês morrem.` },
];

export const guide: StorySection[] = [
  { id: 'antes', title: 'Antes da sessão', body: `1. Abra o painel do mestre no computador e confira o Checklist de preparação.
2. Teste o som (Biblioteca de efeitos) — o navegador só libera áudio após um clique.
3. Peça que cada jogador abra o portal no celular e entre com seu PIN de 4 dígitos.
4. Na aba Jogadores, revise quais ferramentas cada um começa tendo. Gere o QR de sincronização se mudar algo.
5. Deixe a narração de abertura aberta no Modo leitura.` },
  { id: 'liberar', title: 'Como liberar ferramentas para cada jogador', body: `Não há servidor: o celular de cada jogador só muda quando ele recebe um código.

• Código de evento (6 dígitos): vale para todos que o digitarem. Bom para descobertas coletivas.
• Sincronização individual (aba Jogadores): marque as ferramentas de cada jogador e mostre o QR Code da linha dele, envie o link ou dite o código curto (XXXX-XXXX-XXXX). Só funciona no perfil daquele jogador. O link também pode levar ciclo, horário, mensagens (eventos), fitas e desfecho.

A matriz mostra o estado PLANEJADO/ENVIADO — não o estado confirmado do aparelho.` },
  { id: 'ritmo', title: 'Ritmo sugerido', body: `Ciclo 01 (≈ 60 min): apresentação, NPCs, rotina normal, primeira morte.
Ciclo 02 (≈ 40 min): déjà-vu, rádio e primeiras mensagens.
Ciclo 03 (≈ 40 min): câmeras, arquivos, Lívia reconhece.
Ciclo 04 (≈ 35 min): deterioração, subsolo, arquivos científicos.
Ciclo 05 / Final (≈ 45 min): confronto e desfecho.

Se o grupo estiver rápido, pule ciclos — nenhuma pista essencial exige os cinco.` },
  { id: 'reinicio', title: 'Conduzindo um reinício', body: `1. Biblioteca de efeitos → Sequência REINÍCIO (manual ou automática).
2. Silêncio. Pausa.
3. Chuva fina + motor do carro.
4. Leia a narração de abertura palavra por palavra — permita interrupções.
5. Envie o código do próximo ciclo para os jogadores.
6. Registre o reinício no Gerenciador de ciclos.` },
];
