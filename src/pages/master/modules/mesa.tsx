import type { MasterCtx } from '../MasterRoot';
import { DiceTable, type Actor } from '../../../features/mesa/DiceTable';
import { PLAYER_IDS } from '../../../types';
import { profilesBundle } from '../../../services/vault';
import { INACTIVE } from '../../../content/shared/participants';
import { RollRequestPanel } from './rollRequests';
import { parseSheet, type SheetDice } from '../../../content/shared/pericias';

const NPCS = ['Helena Duarte', 'Gustavo Nogueira', 'Lívia Martins', 'Osvaldo Ribeiro', 'Mauro Becker', 'Beatriz Ribeiro'];

export function MesaModule(ctx: MasterCtx) {
  const seeds = ctx.vault.narrative.characters ?? {};
  const sheetOf = (p: string) => {
    const st = ctx.ms.nar.characters[p] as unknown as Record<string, string> | undefined;
    const sd = seeds[p] ?? {};
    return parseSheet(sd.notes, sd.skills, st?.notes, st?.skills);
  };
  const sheets: Record<string, SheetDice> = Object.fromEntries(PLAYER_IDS.map((p) => [p, sheetOf(p)]));
  sheets['npc:Helena Duarte'] = { attrs: { PRE: 4 }, bonus: {} };
  const actors: Actor[] = [
    ...NPCS.map((n) => ({ id: `npc:${n}`, name: n, npc: true })),
    { id: 'npc-livre', name: 'Outro NPC / ameaça…', npc: true },
    ...PLAYER_IDS.filter((p) => !INACTIVE.includes(p)).map((p) => ({ id: p, name: profilesBundle.profiles.find((x) => x.id === p)?.characterName ?? p })),
  ];
  return (
    <div className="m-page">
      <h1 className="m-h1">Mesa de dados</h1>
      <p className="muted">Rolagens oficiais, públicas para todos os participantes conectados. O mestre pode rolar por NPCs ou por um jogador. O horário narrativo nunca aparece aqui.</p>
      <RollRequestPanel players={actors.filter((a) => !a.npc)} log={ctx.log} />
      <DiceTable me="mestre" actors={actors} master sheets={sheets} />
    </div>
  );
}
