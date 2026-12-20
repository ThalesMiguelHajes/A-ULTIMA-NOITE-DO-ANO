import type { MasterCtx } from '../MasterRoot';
import { DiceTable, type Actor } from '../../../features/mesa/DiceTable';
import { PLAYER_IDS } from '../../../types';
import { profilesBundle } from '../../../services/vault';
import { INACTIVE } from '../../../content/shared/participants';

const NPCS = ['Leroy Zuch', 'Helena Duarte', 'Gustavo Nogueira', 'Lívia Martins', 'Osvaldo Ribeiro', 'Mauro Becker', 'Beatriz Ribeiro'];

export function MesaModule(ctx: MasterCtx) {
  void ctx;
  const actors: Actor[] = [
    ...NPCS.map((n) => ({ id: `npc:${n}`, name: n, npc: true })),
    { id: 'npc-livre', name: 'Outro NPC / ameaça…', npc: true },
    ...PLAYER_IDS.filter((p) => !INACTIVE.includes(p)).map((p) => ({ id: p, name: profilesBundle.profiles.find((x) => x.id === p)?.characterName ?? p })),
  ];
  return (
    <div className="m-page">
      <h1 className="m-h1">Mesa de dados</h1>
      <p className="muted">Rolagens oficiais, públicas para todos os participantes conectados. O mestre pode rolar por NPCs ou por um jogador. O horário narrativo nunca aparece aqui.</p>
      <DiceTable me="mestre" actors={actors} master />
    </div>
  );
}
