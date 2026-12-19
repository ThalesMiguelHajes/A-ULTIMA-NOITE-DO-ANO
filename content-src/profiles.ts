// PERFIS E PINs
// Os PINs ficam APENAS neste arquivo-fonte. No build, são convertidos em
// hashes (PBKDF2) em src/generated/profiles.json; o PIN do mestre também
// deriva a chave que descriptografa o cofre do mestre.
// Todos os agentes: NEX 20%, patente Operador.
// Sempre use exatamente 4 dígitos (zeros à esquerda são permitidos: "0420").
import type { ProfileSource } from '../src/types';

export const profiles: ProfileSource[] = [
  { id: 'mestre', pin: '8317', characterName: 'Mestre', displayName: 'Mestre', chalet: '—' },
  { id: 'j1', pin: '4926', characterName: 'Hóspede 01', displayName: 'Hóspede 01', chalet: 'Chalé 01', notes: 'Nome do personagem a definir.' },
  { id: 'j2', pin: '1758', characterName: 'Hóspede 02', displayName: 'Hóspede 02', chalet: 'Chalé 01', notes: 'Nome do personagem a definir.' },
  { id: 'j3', pin: '6043', characterName: 'Hóspede 03', displayName: 'Hóspede 03', chalet: 'Chalé 02', notes: 'Nome do personagem a definir.' },
  { id: 'j4', pin: '9271', characterName: 'Hóspede 04', displayName: 'Hóspede 04', chalet: 'Chalé 02', notes: 'Nome do personagem a definir.' },
  { id: 'j5', pin: '3569', characterName: 'Hóspede 05', displayName: 'Hóspede 05', chalet: 'Chalé 03', notes: 'Nome do personagem a definir.' },
  { id: 'j6', pin: '7482', characterName: 'Hóspede 06', displayName: 'Hóspede 06', chalet: 'Chalé 03', notes: 'Nome do personagem a definir.' },
];
