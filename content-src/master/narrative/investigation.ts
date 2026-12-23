// Rotinas de NPCs, pistas (E01–E22), mistérios, procedimento e finais.
import type { ClueDef, FinalCondition, Mystery, NpcRoutine, ProcedureObjective } from '../../../src/types/narrative';
import { t } from './time';

const r = (npc: string, stops: [string, string, string?][]): NpcRoutine => ({
  npc,
  stops: stops.map(([time, location, note]) => ({ time: t(time), location, note })),
});

export const routines: NpcRoutine[] = [
  r('helena', [['17h40', 'sala-estar'], ['17h50', 'recepcao'], ['18h10', 'area-chales'], ['18h30', 'sala-jogos'], ['18h50', 'sala-estar'], ['19h15', 'cozinha'], ['19h40', 'salao'], ['20h30', 'sala-estar'], ['21h30', 'varanda'], ['22h43', 'sala-estar'], ['23h50', 'sala-estar']]),
  r('gustavo', [['17h40', 'estacionamento'], ['17h50', 'recepcao'], ['18h10', 'chale-05'], ['18h30', 'sala-jogos'], ['18h50', 'sala-estar'], ['19h40', 'salao'], ['20h30', 'sala-estar'], ['21h30', 'varanda'], ['22h43', 'area-chales', 'Corredor externo'], ['23h50', 'sala-estar']]),
  r('livia', [['17h40', 'varanda', 'Entrada'], ['17h43', 'varanda'], ['17h50', 'recepcao'], ['18h10', 'area-chales'], ['18h30', 'recepcao'], ['19h15', 'varanda'], ['19h40', 'cozinha'], ['20h30', 'recepcao'], ['21h07', 'escritorio'], ['21h30', 'recepcao', 'Recepção ou lago'], ['22h04', 'recepcao'], ['22h43', 'area-servico'], ['23h06', 'casa-maquinas', 'Caso não seja impedida']]),
  r('beatriz', [['17h40', 'recepcao'], ['18h10', 'escritorio'], ['19h15', 'casa-maquinas'], ['19h40', 'salao'], ['20h13', 'escritorio'], ['21h07', 'escritorio'], ['21h30', 'recepcao'], ['22h04', 'escritorio'], ['22h43', 'recepcao'], ['23h06', 'area-servico']]),
  r('mauro', [['17h40', 'casa-maquinas'], ['18h10', 'deposito'], ['19h15', 'varanda'], ['19h40', 'cozinha'], ['20h13', 'casa-maquinas'], ['20h30', 'area-servico'], ['21h30', 'antena'], ['22h04', 'casa-maquinas'], ['22h43', 'casa-maquinas']]),
  r('osvaldo', [['17h40', 'varanda'], ['17h50', 'recepcao'], ['18h30', 'sala-estar'], ['19h40', 'salao'], ['20h30', 'varanda'], ['21h30', 'recepcao'], ['22h17', 'estrada'], ['22h43', 'recepcao'], ['23h50', 'sala-estar']]),
];

export const mysteries: Mystery[] = [
  { id: 'M1', title: 'Estamos presos em uma repetição temporal?', needed: 2 },
  { id: 'M2', title: 'O que permanece entre as repetições?', needed: 2 },
  { id: 'M3', title: 'De onde vem o fenômeno?', needed: 3 },
  { id: 'M4', title: 'O que aconteceu com Lívia e Beatriz?', needed: 3 },
  { id: 'M5', title: 'Como interromper o fenômeno sem perder Lívia?', needed: 4 },
];

const c = (id: string, name: string, location: string, cycle: string, description: string, reveals: string, alternatives: string[], related: string[], masterOnly: string, finals: string, mysteries: string[]): ClueDef => ({
  id, name, location, cycle, description, reveals, alternatives, related, masterOnly, finals, mysteries,
});

export const clues: ClueDef[] = [
  c('E01', 'Relógio sete minutos atrasado', 'recepcao', '01+', 'O relógio mecânico da recepção marca 17h43 quando são 17h50, em todos os ciclos.', 'O tempo da pousada está sincronizado com outra coisa.', ['Relógios do corredor subterrâneo', 'Relógio decorativo do salão'], ['E12', 'E19'], 'O relógio foi ligado à sincronização da estação durante as reformas.', 'Ajuda a entender a etapa de estabilização.', ['M1', 'M3']),
  c('E02', 'Reserva duplicada', 'recepcao', '02+', 'O sistema mostra a mesma reserva do grupo duas vezes, com o mesmo horário de criação.', 'O portal registra as noites anteriores.', ['Computador de Beatriz', 'Log do portal'], ['E10', 'E14'], 'Beatriz programou o portal para guardar registros entre reinícios.', '—', ['M1']),
  c('E03', 'Fotografia de Helena', 'sala-estar', '01+', 'FOTOGRAFIA 01 — CONFRATERNIZAÇÃO. A mesma foto muda a cada ciclo.', 'Algo observa o grupo; a pousada envelhece entre as repetições.', ['Fotos presas no espelho do Chalé 04'], ['E22'], 'A figura de proporções impossíveis é o Último Instante.', '—', ['M1', 'M2']),
  c('E04', 'Caderno de Mauro', 'casa-maquinas', '03', 'Caderno de frequências com estações circuladas e horários anotados.', 'Há transmissões que não deveriam existir.', ['Manual de eletrônica da sala de estar', 'Entrega de Mauro às 19h15 do ciclo 03'], ['E05', 'E06', 'E07'], 'Mauro ouve a própria voz há mais tempo do que admite.', '—', ['M2', 'M3']),
  c('E05', 'Frequência 101.37 MHz', 'casa-maquinas', '02+', 'Registro científico transmitido em loop.', 'Existe uma instalação científica ligada à antena.', ['Rádio da cozinha (Tecnologia DT 20)', 'Escrivaninha do Chalé 03', 'Receptor da antena'], ['E16', 'E19'], 'É a transmissão de estabilização do regulador.', 'Necessária para entender o objetivo 01.', ['M3']),
  c('E06', 'Frequência 104.73 MHz', 'chale-03', '03+', 'Conversa de um ciclo anterior, com a voz dos próprios agentes.', 'Os agentes já estiveram aqui antes e se lembram de algo.', ['Escrivaninha do Chalé 03', 'Caderno de Mauro'], ['E11'], 'Sem áudio no rádio dos jogadores: a partir do ciclo 03, narre a conversa (transmissão apenas textual).', '—', ['M1', 'M2']),
  c('E07', 'Frequência 107.93 MHz', 'chale-02', '03+', 'Pedido de socorro de Lívia.', 'Lívia está presa no centro de tudo.', ['Rádio-relógio do Chalé 02', 'Escrivaninha do Chalé 03', 'Caderno de Mauro'], ['E13', 'E15'], 'É a voz de Lívia na noite original, gravada pela fita do regulador.', 'Fortalece o vínculo emocional para o Final B.', ['M4']),
  c('E08', 'Gravador portátil', 'chale-06', '03', 'Gravador escondido sob o assoalho do Chalé 06, protegido por componentes magnéticos.', 'Registros magnéticos sobrevivem ao reinício.', ['Desbloqueio 193704'], ['E11', 'E18', 'E20'], 'Não é a fita original: é o aparelho de investigação.', 'Essencial para compreender a transferência (Final B).', ['M2', 'M5']),
  c('E09', 'Arquivos das câmeras', 'escritorio', '03', 'Registros do CFTV com imagens impossíveis.', 'As câmeras gravaram noites que não aconteceram ainda.', ['Monitor de segurança', 'TV da sala de estar', 'Desbloqueio 228461'], ['E10'], 'Uma gravação mostra os agentes com Lívia diante da porta metálica.', '—', ['M1', 'M2']),
  c('E10', 'Os 1.847 registros anteriores', 'laboratorio', '03+', '1.847 registros da mesma noite, cada um com 06h19min.', 'Isto já aconteceu 1.847 vezes.', ['Câmeras ("Exibindo 9 de 1.847 registros")', 'Computador experimental'], ['E09', 'E16'], 'O contador do laboratório é a mesma fonte das câmeras.', '—', ['M1']),
  c('E11', 'Documento escrito pelos agentes', 'chale-06', '02+', 'Envelope deixado pelos próprios personagens em um ciclo anterior; no ciclo 04, um mapa feito por eles.', 'Os agentes já chegaram longe antes, e falharam.', ['Envelope na porta do Chalé 06', 'Mapa sobre a cama (ciclo 04)'], ['E08', 'E12'], 'Use para economizar tempo de mesa: o documento pode apontar a passagem do Chalé 06. INTENÇÃO DO MESTRE: passar a impressão de que eles estão no loop há muito mais tempo do que imaginam. Papel amarelado e quebradiço, como se tivesse anos; a letra de cada agente, reconhecível, mas mais cansada; camadas de anotações por cima de anotações, várias riscadas; a lista dos cinco nomes repetida muitas vezes com marcas de contagem, as últimas quase ilegíveis. Não escrever o número 1.847 (é a revelação das câmeras).', '—', ['M2']),
  c('E12', 'Planta da instalação', 'deposito', '03+', 'Planta antiga mostrando a galeria técnica P-2 sob a propriedade.', 'Existe uma instalação subterrânea.', ['Depósito', 'Mapa turístico da recepção', 'Mochila da trilha', 'Mauro às 22h04 do ciclo 03', 'Construção interditada'], ['E16'], '—', 'Necessária para chegar à câmara central.', ['M3']),
  c('E13', 'Gravações anuais', 'escritorio', '04', 'Fitas que Lívia e Beatriz gravam todo dezembro no deque do lago.', 'As duas são inseparáveis desde a infância; a gravação de 2024 fala de "ano que vem".', ['Caixa de madeira do escritório', 'Banco do deque'], ['E07', 'E14'], 'A gravação de 2025 é a fita original no regulador.', 'Pista direta para a fita original (Final B).', ['M4']),
  c('E14', 'Caderno de Beatriz', 'escritorio', '04', '"Eu só precisava de mais alguns minutos", repetido.', 'Beatriz está envolvida na origem do loop.', ['Escritório', 'Anotações de Beatriz na câmara central'], ['E15', 'E20'], 'Beatriz ativou o regulador para salvar Lívia no acidente.', 'Beatriz pode ajudar no procedimento se confrontada com empatia.', ['M4']),
  c('E15', 'Registros do acidente original', 'casa-maquinas', '04', 'Viga caída e mancha no piso da casa de máquinas.', 'Lívia morreu às 23h59 na casa de máquinas, na noite original.', ['Viga estrutural', 'Mancha escura (Medicina/Ocultismo DT 15)', 'Memória de Beatriz às 20h13 do ciclo 04'], ['E14', 'E07'], '—', 'Define o Final A (Lívia morre) como "voltar ao original".', ['M4']),
  c('E16', 'Relatório do Projeto Pêndulo', 'arquivo', '04', 'Documentos de 1987 e 1991 sobre o tempo potencial e a repetição.', 'O loop é um experimento científico reativado.', ['Arquivo científico (441892)', 'Lareira da sala de estar', 'Placa da antena', 'Gaveta trancada do escritório'], ['E17', 'E18', 'E19'], '—', 'Contexto obrigatório para o procedimento.', ['M3', 'M5']),
  c('E17', 'Diário de Renato', 'arquivo', '05', 'Diário de Renato Vilar com as primeiras observações da manifestação.', 'Algo atravessa junto com o tempo e se alimenta dele.', ['Arquivo científico'], ['E22'], '—', 'Prepara o confronto.', ['M3']),
  c('E18', 'Estudos de Cecília', 'arquivo', '05', 'Memória residual e substituição de referência temporal.', 'Uma impressão magnética estável pode substituir uma referência biológica.', ['Arquivo científico', 'Diário de Cecília na sala de observação', 'Registro final na câmara central'], ['E08', 'E20', 'E21'], 'Não bloqueie atrás de uma única rolagem.', 'Essencial para o Final B; o registro final abre o Final D.', ['M5']),
  c('E19', 'Protocolo de emergência', 'arquivo', '05', 'As três etapas de encerramento.', 'Interromper a transmissão, romper o vínculo, desativar o núcleo — nessa ordem.', ['Arquivo científico', 'Fita 05 do gravador', 'Registro técnico da antena', 'Transmissão científica (21h07, ciclo 05)'], ['E05', 'E21'], '—', 'Necessário para qualquer final que encerre o loop (A, B ou D).', ['M5']),
  c('E20', 'Fita original das 17h40', 'camara', '05', 'A fita gravada por Lívia às 17h40, conectada ao regulador; o estojo vazio está no escritório.', 'A referência do loop está em uma fita.', ['Estojo vazio no escritório', 'Monitor de referência do laboratório', 'Câmara central'], ['E13', 'E18', 'E21'], 'Não confundir com o gravador do Chalé 06.', 'Indispensável para o Final B.', ['M5']),
  c('E21', 'Painel de transferência', 'observacao', '05', 'Painel com soquetes BIOLÓGICO e MAGNÉTICO.', 'É possível transferir o vínculo de Lívia para a fita.', ['Sala de observação'], ['E18', 'E20'], '—', 'Indispensável para o Final B.', ['M5']),
  c('E22', 'Identificação do Último Instante', 'arquivo', '05', 'A manifestação que circula a instalação.', 'O Último Instante é uma criatura de Morte nascida do intervalo.', ['Diário de Renato', 'Fotografias de Helena', 'Ocultismo DT 20 no núcleo'], ['E03', 'E17'], 'Ficha em Ameaças e combate.', 'Necessária para conter ou derrotar a manifestação.', ['M3', 'M5']),
];

export const procedure: ProcedureObjective[] = [
  { id: 'P1', title: 'Interromper a transmissão da antena', description: 'Desligar a transmissão local que sincroniza a pousada com o regulador.', test: 'Tecnologia DT 15 (DT 20 sem o registro técnico). Alternativas: Mauro, documentação, controle na câmara central.', consequence: 'Falha: o regulador continua sincronizado; as etapas seguintes ficam mais difíceis (+5 DT) ou exigem outra rota.', location: 'antena' },
  { id: 'P2', title: 'Identificar o ponto de referência temporal', description: 'Descobrir que Lívia (e a fita das 17h40) é a referência do loop.', test: 'Sem teste se houver evidências (E13, E18, E20). Caso contrário, Investigação ou Ocultismo DT 20.', consequence: 'Falha: os agentes não sabem o que transferir; só o Final A ou C ficam disponíveis.', location: 'laboratorio' },
  { id: 'P3', title: 'Desvincular Lívia ou transferir o vínculo para a fita', description: 'Decisão dos jogadores: desvincular diretamente (Lívia morre) ou transferir para a fita original (Lívia sobrevive).', test: 'Transferência: Tecnologia DT 20 ou Ciências DT 20 no painel da sala de observação (com E21).', consequence: 'Falha na transferência: o vínculo se rompe sem substituição (caminha para o Final A) ou o loop reinicia (Final C).', location: 'observacao' },
  { id: 'P4', title: 'Operar o sistema de estabilização', description: 'Manter o intervalo estável enquanto o vínculo é transferido.', test: 'Tecnologia DT 20 (Mauro concede +5 se estiver ajudando).', consequence: 'Falha: a estrutura envelhece; cada falha adianta o relógio central em 5 minutos.', location: 'camara' },
  { id: 'P5', title: 'Desativar o núcleo', description: 'Acionar o sistema de emergência depois de romper o vínculo.', test: 'Sem teste se P1–P4 concluídos. Antes disso: Ocultismo DT 25.', consequence: 'Acionar antes de romper o vínculo: Lívia morre com o núcleo.', location: 'camara' },
  { id: 'P6', title: 'Conter ou derrotar a manifestação', description: 'O Último Instante tenta impedir qualquer procedimento em andamento.', test: 'Conforme as regras mecânicas da ameaça (Ameaças e combate).', consequence: 'Falha: o intervalo termina com a manifestação ativa — novo reinício.', location: 'camara' },
];

export const finals: FinalCondition[] = [
  { id: 'A', title: 'O amanhã', conditions: ['Fenômeno encerrado sem substituição da referência', 'Lívia morre'], clues: ['E19'], objectives: ['P1', 'P5', 'P6'] },
  { id: 'B', title: 'Uma segunda chance', conditions: ['Fita original localizada', 'Transferência compreendida', 'Vínculo transferido', 'Núcleo desativado', 'Lívia sobrevive'], clues: ['E18', 'E20', 'E21'], objectives: ['P1', 'P2', 'P3', 'P4', 'P5'] },
  { id: 'C', title: 'Mais uma vez', conditions: ['Fenômeno permanece ativo', 'Novo reinício'], clues: [], objectives: [] },
  { id: 'D', title: 'A troca', conditions: ['Uma pessoa aceita voluntariamente tornar-se a referência'], clues: ['E18'], objectives: ['P2', 'P4'] },
];

export const timeCosts = [
  { label: 'Observação rápida', minutes: 2 },
  { label: 'Busca simples', minutes: 5 },
  { label: 'Busca detalhada', minutes: 10 },
  { label: 'Procedimento complexo', minutes: 15 },
];
