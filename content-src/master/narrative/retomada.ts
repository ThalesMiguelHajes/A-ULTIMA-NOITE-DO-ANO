// Retomada do ciclo 02 a partir da sessão real (privado: só no cofre do mestre).
// Nada aqui dispara sozinho: são cenas e sugestões para o mestre conduzir.
import type { Retomada } from '../../../src/types/narrative';

export const retomada: Retomada = {
  positions: [
    { who: 'Salles (Kaio)', where: 'Casa de máquinas', doing: 'Posicionando o celular para gravar vídeo e áudio. Mauro não estava lá quando ele chegou.' },
    { who: 'Agnes', where: 'Diante do Chalé 02', doing: 'O chalé está fechado; ela ainda não recebeu a chave.' },
    { who: 'Caio Henrique', where: 'Diante do Chalé 02', doing: 'Acompanhando Agnes.' },
    { who: 'Kim', where: 'Pela propriedade (local a definir)', doing: 'Procurando Mauro.' },
    { who: 'Leroy (NPC)', where: 'Recepção', doing: 'Fazendo o check-in coletivo; a entrega das chaves ainda não foi narrada.' },
    { who: 'Lívia', where: 'Recepção', doing: 'Check-in.' },
    { who: 'Osvaldo', where: 'Entrada / recepção', doing: 'Acabou de ajudar Lívia com as taças.' },
    { who: 'Helena', where: 'A caminho', doing: 'Chegada prevista durante o check-in.' },
    { who: 'Mauro', where: 'Fora da casa de máquinas', doing: 'Pode voltar em breve (sugestão: 17h55), só se você decidir.' },
  ],
  scenes: [
    {
      id: 'A', title: 'Cena A — Salles na casa de máquinas', who: 'Salles', place: 'Casa de máquinas',
      narration: `Salles, o cheiro de combustível e madeira úmida invade suas narinas assim que você entra na construção.

O funcionamento constante do gerador provoca uma leve vibração no chão.

Você reconhece aquele ambiente. A posição das ferramentas, os cabos que atravessam as paredes, o painel de distribuição elétrica.

E principalmente aquele equipamento. O mesmo que, algumas horas atrás, você encontrou completamente destruído.

Agora ele está intacto.

Mauro não está aqui.

Você pega o celular.`,
      actions: ['Pergunte onde ele posiciona o celular e o que fica no campo de visão: prateleira, caixa de ferramentas, atrás do gerador, perto da entrada, perto do painel (ou outro lugar).', 'Registre a posição no “Celular de Salles” abaixo.'],
      secrets: ['O equipamento intacto é o estabilizador de tensão (não o gerador).', 'O retorno de Mauro é opcional: nada acontece sozinho.'],
      previous: ['Mauro entregou a Salles um segundo rádio defeituoso.', 'Mauro sumiu enquanto os agentes ajudavam Osvaldo; o estabilizador estava destruído de propósito.'],
      now: ['O rádio ainda não foi entregue (Salles lembra das frequências, mas não tem o aparelho).', 'Salles está instalando um celular para gravar.'],
      optional: ['Mauro volta enquanto Salles ainda está lá (sugestão 17h55).'],
    },
    {
      id: 'B', title: 'Cena B — Agnes e Caio no Chalé 02', who: 'Agnes e Caio Henrique', place: 'Chalé 02',
      narration: `A chuva escorre lentamente pelas telhas de madeira.

Vocês reconhecem aquela porta. Reconhecem a janela, a pequena varanda e as marcas na madeira próximas à fechadura.

Vocês estiveram naquele lugar.

Entretanto, quando tentam abrir a porta, percebem que ela está trancada.

A chave ainda não foi entregue.`,
      actions: ['Examinar a fechadura', 'Espiar pela janela', 'Procurar outra entrada', 'Tentar abrir a porta', 'Esperar Leroy', 'Mandar mensagem a Leroy', 'Investigar manifestações'],
      tests: ['Investigação DT 10', 'Percepção DT 10', 'Crime DT 15 (abrir a porta)', 'Ocultismo DT 15'],
      secrets: ['Caio lembra, em particular, que Gustavo vai sair da Ordem (só ele sabe).'],
      optional: ['Anomalia: o rádio-relógio do chalé mostra 23h59 (não ativar sem decidir).'],
    },
    {
      id: 'C', title: 'Cena C — Kim procurando Mauro', who: 'Kim', place: 'Propriedade',
      actions: ['Locais possíveis: depósito, área de serviço, antena, casa de máquinas, varanda.', 'Se encontrar Mauro: interrompa a rotina dele e conduza a conversa.', 'Kim pode convencer Mauro a acompanhá-lo — isso muda o retorno de Mauro à casa de máquinas (e protege o celular de Salles de ser descoberto, ou não).'],
      tests: ['Percepção / Investigação para achar Mauro (DT a sua escolha)', 'Diplomacia para convencê-lo a acompanhar'],
      secrets: ['Rotina sugerida do ciclo 02 está logo abaixo (“Mauro — rotina sugerida”).'],
    },
    {
      id: 'D', title: 'Cena D — Leroy na recepção', who: 'Leroy (NPC)', place: 'Recepção',
      dialogues: [
        { who: 'Lívia', line: 'Seus amigos vão voltar? Eu precisava entregar as chaves dos chalés pra vocês.' },
        { who: 'Leroy', line: 'Pode deixar comigo. O pessoal resolveu conhecer o lugar antes de terminar o check-in.' },
        { who: 'Lívia', line: 'Tá bom. Chalés um, dois e três. O quatro e o cinco já estão reservados pros outros dois amigos de vocês.' },
      ],
      options: ['Confirmar recebimento das chaves', 'Permanecer na recepção', 'Procurar os agentes', 'Levar a chave para Agnes', 'Conversar com Helena', 'Mandar mensagem ao grupo'],
      optional: ['Mensagem como Leroy: “Tô com as chaves dos quartos. Onde vocês se enfiaram?”'],
    },
  ],
  mauroRoutine: [
    { time: '17h40', place: 'Depósito' },
    { time: '17h45', place: 'Área de serviço' },
    { time: '17h50', place: 'Depósito' },
    { time: '17h55', place: 'Casa de máquinas?', note: 'Retorno possível — só se você decidir.' },
    { time: '18h10', place: 'Depósito' },
    { time: '19h15', place: 'Varanda' },
    { time: '20h13', place: 'Casa de máquinas' },
    { time: '21h30', place: 'Antena' },
    { time: '22h04', place: 'Casa de máquinas', note: 'Início da sequência do estabilizador (22h12 transmissão · 22h17 árvore · 22h19 estabilizador · 22h36 aviso · 22h43 pode destruir · 22h44 deslocamento).' },
  ],
  branches: [
    { id: 'A', title: 'Mauro sozinho', text: 'Segue a investigação; pode repetir o ciclo 01 (destrói o estabilizador às 22h43 e some às 22h44).' },
    { id: 'B', title: 'Um agente acompanha Mauro', text: 'O agente presencia as transmissões, pode conversar e impedir a destruição.' },
    { id: 'C', title: 'Mauro foi impedido de sair', text: 'A rotina original não acontece; o equipamento fica intacto enquanto ninguém mexer nele.' },
    { id: 'D', title: 'Os agentes destroem o estabilizador antes', text: 'Consequências paranormais: dê testes e chance de reação.' },
    { id: 'E', title: 'Mauro aceita colaborar', text: 'Ajuda técnica: explica o sistema elétrico e os três equipamentos.' },
    { id: 'F', title: 'Celular monitorando', text: 'Registre no “Celular de Salles” só o que de fato acontecer na frente dele.' },
    { id: 'G', title: 'Agentes divididos (árvore × casa de máquinas)', text: 'Conduza as duas cenas em paralelo; o que um grupo faz afeta o outro.' },
  ],
  loop: [
    { s: 0, text: 'Mauro aparece caído no chão.' },
    { s: 5, text: 'Levanta-se, desesperado.' },
    { s: 12, text: 'Procura o rádio.' },
    { s: 18, text: 'Percebe a janela de observação.' },
    { s: 24, text: 'Corre em direção ao vidro.' },
    { s: 30, text: 'Começa a bater desesperadamente no vidro.' },
    { s: 37, text: 'Grita pedindo ajuda.' },
    { s: 42, text: 'Olha para algo atrás dele.' },
    { s: 43, text: 'Volta à posição inicial — a repetição recomeça.' },
  ],
  loopActions: ['Observar a repetição', 'Registrar a repetição', 'Tentar se comunicar', 'Examinar o vidro', 'Investigar os equipamentos', 'Tentar interromper a repetição', 'Resgatar Mauro (procedimento a definir)'],
  possession: [
    { who: 'Salles', item: 'Frequências de rádio', knowledge: 'Conhece (ciclo 01)', possession: '—', status: 'Preservado entre ciclos' },
    { who: 'Salles', item: 'Segundo rádio de Mauro', knowledge: 'Lembra que existe', possession: 'Não tem (ciclo reiniciou)', status: 'Reiniciado' },
    { who: 'Salles', item: 'Celular pessoal', knowledge: '—', possession: 'Deixando na casa de máquinas', status: 'Preparando gravação' },
    { who: 'Agnes / Caio', item: 'Chave do Chalé 02', knowledge: 'Sabem que existe', possession: 'Não entregue', status: 'Com Leroy/Lívia' },
    { who: 'Caio', item: 'Segredo de Gustavo', knowledge: 'Só Caio sabe', possession: '—', status: 'Memória individual' },
  ],
  phoneLog: [],
};
