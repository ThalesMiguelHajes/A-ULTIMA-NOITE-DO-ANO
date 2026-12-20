// Participantes desta campanha. Perfis inativos continuam cadastrados
// (PIN, dados e histórico preservados), mas saem das liberações coletivas.
// j2 (Leroy Zuch) passou a ser NPC controlado pelo mestre; j6 não joga.
import type { PlayerId } from '../../types';

export const INACTIVE: PlayerId[] = ['j2', 'j6'];
export const NPC_PROFILES: PlayerId[] = ['j2'];
