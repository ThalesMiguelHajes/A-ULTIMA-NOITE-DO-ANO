// Pedidos de teste: o mestre pede a mesma rolagem a um, vários ou todos os jogadores.
// Cada jogador rola uma vez (idem fixo por pedido + jogador), pela rolagem oficial do servidor.
import { mesaClient, mesaEnabled, resumeMesa, watchTable, type RollRow } from './mesa';
import type { ProfileId } from '../types';

export interface RollReq {
  id: string; kind: string; expr: string; detail: string; dt: number | null; dt_public: boolean;
  members: string[]; status: 'aberto' | 'encerrado'; created_at: string;
}
export interface RollReqDraft { kind: string; expr: string; detail: string; dt: number | null; dtPublic: boolean; members: string[] }

// ---- lógica pura (testada) ----

/** idem da rolagem de um jogador para um pedido: reenviar nunca duplica. */
export const requestRollIdem = (reqId: string, pid: string) => `rq:${reqId}:${pid}`;

/** Rolagem que respondeu o pedido, por jogador. */
export function answersOf(req: Pick<RollReq, 'id' | 'members'>, rolls: Pick<RollRow, 'idem'>[]): Record<string, RollRow | undefined> {
  const out: Record<string, RollRow | undefined> = {};
  for (const m of req.members) out[m] = rolls.find((r) => r.idem === requestRollIdem(req.id, m)) as RollRow | undefined;
  return out;
}

/** Pedidos abertos para este jogador que ele ainda não rolou. */
export function pendingFor(pid: string, reqs: RollReq[], rolls: Pick<RollRow, 'idem'>[]): RollReq[] {
  return reqs.filter((q) => q.status === 'aberto' && q.members.includes(pid) && !rolls.some((r) => r.idem === requestRollIdem(q.id, pid)));
}

export function validateReq(d: RollReqDraft): string | null {
  if (d.members.length === 0) return 'Escolha ao menos um jogador.';
  if (!d.kind) return 'Escolha o teste.';
  if (d.kind === 'livre' && !d.expr.trim()) return 'Informe a fórmula.';
  if (d.dt != null && (!Number.isInteger(d.dt) || d.dt < 1 || d.dt > 99)) return 'DT inválida.';
  return null;
}

/** Texto do pedido para o jogador (sem DT oculta). */
export function reqTitle(q: Pick<RollReq, 'kind' | 'detail' | 'dt' | 'dt_public'>): string {
  const base = q.kind === 'livre' ? 'Rolagem' : q.kind.startsWith('attr:') ? `Atributo ${q.kind.slice(5)}` : q.kind;
  return `${base}${q.detail ? ` — ${q.detail}` : ''}${q.dt_public && q.dt != null ? ` (DT ${q.dt})` : ''}`;
}

// ---- Supabase ----

const missing = (m: string) => (/roll_request/.test(m) ? 'falta rodar a migração de pedidos de teste no Supabase' : m);

async function client(pid: ProfileId) {
  if (!(await resumeMesa(pid))) throw new Error('Sem conexão com a mesa.');
  return mesaClient();
}

export function subscribeRequests(pid: ProfileId, cb: (rows: RollReq[], hidden: Record<string, number>, err?: string) => void): () => void {
  if (!mesaEnabled) return () => {};
  const load = async () => {
    try {
      const sb = await client(pid);
      const a = await sb.from('roll_requests').select('*').order('created_at', { ascending: false }).limit(30);
      if (a.error) return cb([], {}, missing(a.error.message));
      let hidden: Record<string, number> = {};
      if (pid === 'mestre') {
        const b = await sb.from('roll_request_dt').select('request_id, dt');
        hidden = Object.fromEntries((b.data ?? []).map((x: { request_id: string; dt: number }) => [x.request_id, x.dt]));
      }
      cb((a.data ?? []) as RollReq[], hidden);
    } catch (e) {
      cb([], {}, e instanceof Error ? e.message : String(e));
    }
  };
  void load();
  const stop = watchTable('roll_requests', undefined, () => void load());
  const poll = setInterval(() => void load(), 30_000);
  return () => { stop(); clearInterval(poll); };
}

export async function createRequest(d: RollReqDraft): Promise<void> {
  const sb = await client('mestre');
  const { data, error } = await sb.from('roll_requests').insert({
    kind: d.kind, expr: d.kind === 'livre' ? d.expr.trim() : '', detail: d.detail.trim(),
    dt: d.dtPublic ? d.dt : null, dt_public: d.dtPublic, members: d.members,
  }).select('id').single();
  if (error) throw new Error(missing(error.message));
  if (!d.dtPublic && d.dt != null) {
    const r = await sb.from('roll_request_dt').insert({ request_id: data.id, dt: d.dt });
    if (r.error) throw new Error(missing(r.error.message));
  }
}

export async function closeRequest(id: string): Promise<void> {
  const sb = await client('mestre');
  const { error } = await sb.from('roll_requests').update({ status: 'encerrado' }).eq('id', id);
  if (error) throw new Error(missing(error.message));
}
