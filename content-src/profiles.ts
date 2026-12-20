// PERFIS E PINs
// Os PINs ficam APENAS neste arquivo-fonte. No build, são convertidos em
// hashes (PBKDF2) em src/generated/profiles.json; o PIN do mestre também
// deriva a chave que descriptografa o cofre do mestre.
// Todos os agentes: NEX 20%, patente Operador.
// Sempre use exatamente 4 dígitos (zeros à esquerda são permitidos: "0420").
import type { ProfileSource } from '../src/types';

export const profiles: ProfileSource[] = [
  { id: 'mestre', pin: '8317', characterName: 'Mestre', displayName: 'Mestre', chalet: '—' },
  { id: 'j1', pin: '4926', characterName: 'Kaio Alencar Salles', displayName: 'Kaio Alencar Salles', chalet: 'Chalé 01' },
  { id: 'j2', pin: '1758', characterName: 'Leroy Zuch', displayName: 'Leroy Zuch', notes: 'NPC desde o ciclo 02 (controlado pelo mestre). Cadastro e PIN preservados.', chalet: 'Chalé 01' },
  { id: 'j3', pin: '6043', characterName: 'Caio Henrique Dos Santos', displayName: 'Caio Henrique Dos Santos', chalet: 'Chalé 02' },
  { id: 'j4', pin: '9271', characterName: 'Agnes Andrade', displayName: 'Agnes Andrade', chalet: 'Chalé 02' },
  { id: 'j5', pin: '3569', characterName: 'Kim Min-ho', displayName: 'Kim Min-ho', chalet: 'Chalé 03' },
  { id: 'j6', pin: '7482', characterName: 'Hóspede 06', displayName: 'Hóspede 06', chalet: 'Chalé 03', notes: 'Nome do personagem a definir.' },
];
