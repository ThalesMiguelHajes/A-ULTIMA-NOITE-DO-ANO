// Fichas dos personagens (privadas: vão apenas para o cofre cifrado do mestre).
export const characterSeeds: Record<string, Record<string, string>> = {
  j1: {
    character: 'Kaio Alencar Salles', age: '22', klass: 'Especialista', trail: 'Técnico', nex: '20%', patente: 'Operador',
    object: 'Anel do falecido avô.',
    happyMemory: 'Cantar músicas antigas com a equipe no carro.',
    forget: 'Um erro em um laudo quase matou um colega.',
    couldntLose: 'A avó, Dona Helena.',
    gift: 'Prensa francesa portátil e café artesanal da serra.',
    notes: 'Origem: Investigador.',
  },
  j2: {
    character: 'Leroy Pinheiro Zuch', age: '23', klass: 'Combatente', trail: 'Comandante de Campo', nex: '20%', patente: 'Operador',
    object: 'Guitarra Stratocaster da falecida mãe.',
    happyMemory: 'A missão em que conheceu melhor Agnes.',
    forget: 'Presenciou a morte da mãe por um zumbi de sangue.',
    gift: 'Qualquer artigo relacionado a metal ou nu-metal.',
    notes: 'Medo: presenciar outra morte.',
  },
  j3: {
    character: 'Caio Henrique Dos Santos', klass: 'Combatente', nex: '20%', patente: 'Operador',
    pv: '40', pvMax: '40', san: '21', sanMax: '21', pe: '8', peMax: '8', defense: '15',
    object: 'Tamagotchi rosa da irmã falecida — seu talismã.',
    happyMemory: 'A melhora da mãe, que estava em coma no hospital.',
    forget: 'Não deseja esquecer nenhuma experiência.',
    couldntLose: 'A mãe.',
    gift: 'Um livro, de qualquer gênero.',
    notes: 'Origem: Militar. AGI 3, FOR 3, INT 2, PRE 0, VIG 2. Personalidade extremamente carinhosa.',
  },
  j4: {
    player: 'Rapayo/Moon', character: 'Agnes Andrade', klass: 'Ocultista', nex: '20%', patente: 'Operador',
    pv: '22', pvMax: '22', san: '35', sanMax: '35', pe: '28', peMax: '28',
    object: 'Amuleto sagrado.',
    notes: 'Origem: Cultista Arrependido. AGI 1, FOR 2, INT 3, PRE 3, VIG 1. Limite de PE por turno: 4. Deslocamento: 9 m.',
  },
};
