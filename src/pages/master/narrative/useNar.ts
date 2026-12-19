import { useMemo } from 'react';
import type { MasterCtx } from '../MasterRoot';
import type { NarrativeState } from '../masterState';
import type { Environment, HappeningStatus, ResolvedHappening } from '../../../types/narrative';
import {
  applyPatch, autoVariant, cycleDef, MAIN_CYCLES, npcLocation, resolveCycle, statusKey, type CycleSnapshot,
} from '../../../features/narrative/engine';
import { uid } from '../../../utils/random';
import { PLAYER_IDS } from '../../../types';

export const STATUS_LABEL: Record<HappeningStatus, string> = {
  pendente: 'Pendente',
  acontecendo: 'Acontecendo',
  concluido: 'Concluído',
  impedido: 'Impedido pelos jogadores',
  alterado: 'Alterado pelos jogadores',
  ignorado: 'Ignorado',
  adiado: 'Adiado',
};

export type Nar = ReturnType<typeof useNar>;

/** Acesso ao conteúdo narrativo (com edições do mestre) e ao estado da sessão. */
export function useNar(ctx: MasterCtx) {
  const { vault, ms, setMs } = ctx;
  const n = ms.nar;
  const nv = useMemo(() => applyPatch(vault.narrative, n.patch, n.customCycles), [vault.narrative, n.patch, n.customCycles]);
  const list = useMemo(() => resolveCycle(nv, ms.cycle), [nv, ms.cycle]);
  const envMap = useMemo(() => new Map(nv.environments.map((e) => [e.id, e])), [nv.environments]);
  const def = cycleDef(nv, ms.cycle);

  const setNar = (fn: (x: NarrativeState) => NarrativeState) => setMs((s) => ({ ...s, nar: fn(s.nar) }));
  const status = (h: { id: string; cycle?: number }, cycle = ms.cycle): HappeningStatus => n.status[statusKey(h.cycle ?? cycle, h.id)] ?? 'pendente';
  const setStatus = (h: ResolvedHappening, st: HappeningStatus) => {
    setNar((x) => ({ ...x, status: { ...x.status, [statusKey(h.cycle, h.id)]: st } }));
    ctx.log(`${h.title} (${String(Math.floor(h.time / 60)).padStart(2, '0')}h${String(h.time % 60).padStart(2, '0')}): ${STATUS_LABEL[st]}`);
  };
  const envName = (id: string) => envMap.get(id)?.name ?? id;
  const npcName = (id: string) => ctx.txt(`npc:${id}:name`, vault.npcs.find((x) => x.id === id)?.name ?? n.patch.newNpcs.find((x) => x.id === id)?.name ?? id);
  const allNpcIds = [...vault.npcs.map((x) => x.id), ...n.patch.newNpcs.map((x) => x.id)];
  const routine = (npc: string) => nv.routines.find((r) => r.npc === npc);
  const locate = (npc: string) => {
    const l = npcLocation(routine(npc), ms.time, n.npcManual[npc]);
    if (ms.npcStatus[npc] === 'morto' && !l.lock) return { ...l, lock: 'morto' as const };
    return l;
  };
  const npcsAt = (envId: string) => allNpcIds.filter((id) => locate(id).location === envId);

  const apagao = list.find((h) => h.id === 'h-apagao');
  const blackout = n.blackout === 'on' || (n.blackout === 'auto' && !!apagao && ms.time >= apagao.time && !['impedido', 'ignorado', 'adiado'].includes(status(apagao)));
  const visitedNow = new Set(n.visited[ms.cycle] ?? []);
  const variantFor = (e: Environment) => n.variant[e.id] ?? autoVariant(e, { cycle: ms.cycle, time: ms.time, blackout, visitedThisCycle: visitedNow.has(e.id) });

  const objKey = (objId: string) => `${ms.cycle}:${objId}`;
  const objState = (objId: string) => n.objects[objKey(objId)] ?? {};
  const setObj = (objId: string, patch: { investigated?: boolean; collected?: boolean; by?: string }) => setNar((x) => ({ ...x, objects: { ...x.objects, [objKey(objId)]: { ...(x.objects[objKey(objId)] ?? {}), ...patch } } }));

  const clueFound = (id: string) => (n.clues[id]?.status ?? 'nao') !== 'nao';
  const markClue = (id: string, by?: string) => {
    if (clueFound(id)) return;
    const order = nv.clues.map((c) => c.id);
    const idx = order.indexOf(id);
    const outOfOrder = idx > 0 && order.slice(0, idx).some((prev) => {
      const c = nv.clues.find((x) => x.id === prev);
      return c && Number(c.cycle.replace(/\D.*/, '')) < Number(nv.clues[idx].cycle.replace(/\D.*/, '')) && !clueFound(prev);
    });
    setNar((x) => ({ ...x, clues: { ...x.clues, [id]: { status: 'descoberta', by, cycle: ms.cycle, outOfOrder } } }));
    ctx.log(`Pista ${id} descoberta${by ? ` por ${by}` : ''}`);
  };

  /** Move a cena para outro ambiente (marca o anterior como visitado neste ciclo). */
  const enter = (envId: string) =>
    setNar((x) => {
      const v = new Set(x.visited[ms.cycle] ?? []);
      v.add(x.currentEnv);
      return { ...x, currentEnv: envId, visited: { ...x.visited, [ms.cycle]: [...v] }, everVisited: [...new Set([...x.everVisited, x.currentEnv, envId])] };
    });

  const snapshot = (reason: string): CycleSnapshot => {
    const sinceIso = n.cycleStartedAt;
    const visited = [...new Set([...(n.visited[ms.cycle] ?? []), n.currentEnv])];
    const deaths = allNpcIds.filter((id) => locate(id).lock === 'morto' || ms.npcStatus[id] === 'morto').map(npcName);
    const chars = PLAYER_IDS.map((p) => n.characters[p]).filter((c) => c?.character);
    return {
      id: uid('cy'),
      cycle: ms.cycle,
      endedAt: ms.time,
      savedAt: new Date().toISOString(),
      reason,
      visited,
      clues: Object.entries(n.clues).filter(([, c]) => c.status !== 'nao' && c.cycle === ms.cycle).map(([id]) => id),
      deaths: deaths.join(', '),
      npcsAffected: allNpcIds.filter((id) => n.npcManual[id]?.lock).map((id) => `${npcName(id)}: ${n.npcManual[id].lock}`).join(', '),
      decisions: '',
      anomalies: ms.anomalyHistory.filter((a) => a.cycle === ms.cycle).map((a) => `Anomalia ${a.n}`),
      actions: chars.length ? chars.map((c) => `${c.character}: ${c.location || '—'}`).join(' · ') : '',
      notes: n.quickNotes,
      events: Object.entries(ms.sentEvents).filter(([, e]) => e.at >= sinceIso).map(([code]) => code),
      happenings: list.map((h) => ({ id: h.id, title: h.title, status: status(h) })),
    };
  };

  const maxCycle = Math.max(MAIN_CYCLES, ms.cycle, ...n.customCycles.map((c) => c.cycle));

  return {
    nv, list, def, n, setNar, status, setStatus, env: (id: string) => envMap.get(id), envName, npcName, allNpcIds, routine, locate, npcsAt,
    blackout, variantFor, visitedNow, objState, setObj, clueFound, markClue, enter, snapshot, maxCycle,
  };
}
