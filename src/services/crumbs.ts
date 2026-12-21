// Migalhas agendadas (Supabase). A entrega real é feita no servidor pelo pg_cron (deliver_due_crumbs).
// Reserva: o painel do mestre no aparelho Principal pede a entrega do que já venceu (deliver_crumb_now).
import { mesaClient, mesaEnabled, resumeMesa, watchTable } from './mesa';
import type { Effect } from './chat';
import type { DeviceRole } from './masterlive';

export type CrumbStatus = 'agendada' | 'enviada' | 'cancelada' | 'erro';
export interface Crumb {
  id: string; idem: string; sender_kind: 'npc' | 'sistema'; sender_name: string; members: string[];
  as_group: boolean; group_title: string; allow_reply: boolean; body: string; effect: Effect; fake_time: string | null;
  send_at: string; status: CrumbStatus; note: string; sent_at: string | null; sent_by: string | null; error: string | null;
}
export type CrumbDraft = Pick<Crumb, 'sender_name' | 'members' | 'as_group' | 'group_title' | 'allow_reply' | 'body' | 'effect' | 'fake_time' | 'send_at' | 'note'>;
export interface Heartbeat { last_run: string | null; last_sent: number }

// ---- lógica pura (testada) ----

export const senderKindOf = (name: string): 'npc' | 'sistema' => (name === 'Sistema da pousada' ? 'sistema' : 'npc');

export function newCrumbIdem(uuid: string = crypto.randomUUID()): string {
  return `mg-${uuid}`;
}

/** idem de cada mensagem gerada pela migalha (igual ao do servidor). */
export function messageIdems(c: Pick<Crumb, 'idem' | 'members' | 'as_group'>): string[] {
  return c.as_group ? [`${c.idem}:grupo`] : c.members.map((p) => `${c.idem}:${p}`);
}

export function isDue(c: Pick<Crumb, 'status' | 'send_at'>, now: number): boolean {
  return c.status === 'agendada' && Date.parse(c.send_at) <= now;
}

/** O painel só entrega como reserva no aparelho Principal. */
export function shouldDeliverFromPanel(role: DeviceRole | null): boolean {
  return role === 'principal';
}

/** Cron saudável = rodou nos últimos 3 minutos. */
export function cronHealthy(hb: Heartbeat | null, now: number): boolean {
  return !!hb?.last_run && now - Date.parse(hb.last_run) < 3 * 60_000;
}

export function validateDraft(d: CrumbDraft, now: number, allowPast = false): string | null {
  if (!d.sender_name.trim()) return 'Escolha o remetente.';
  if (!d.members.length) return 'Escolha ao menos um destinatário.';
  if (d.members.some((p) => !/^j[1-6]$/.test(p))) return 'Destinatário inválido.';
  if (!d.body.trim()) return 'Escreva a mensagem.';
  if (d.body.length > 4000) return 'Mensagem longa demais (máx. 4000).';
  if ((d.fake_time ?? '').length > 20) return 'Horário falso longo demais.';
  const t = Date.parse(d.send_at);
  if (Number.isNaN(t)) return 'Escolha dia e hora de envio.';
  if (!allowPast && t < now - 60_000) return 'O horário de envio já passou.';
  return null;
}

/** "2026-12-22T23:47" (input datetime-local, horário local) → ISO UTC. */
export function localInputToIso(v: string): string {
  const d = new Date(v);
  return Number.isNaN(d.getTime()) ? '' : d.toISOString();
}
export function isoToLocalInput(iso: string): string {
  const d = new Date(iso);
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`;
}

export function countdown(iso: string, now: number): string {
  let s = Math.round((Date.parse(iso) - now) / 1000);
  if (s <= 0) return 'vencida';
  const d = Math.floor(s / 86400); s -= d * 86400;
  const h = Math.floor(s / 3600); s -= h * 3600;
  const m = Math.ceil(s / 60);
  return d ? `em ${d}d ${h}h` : h ? `em ${h}h ${m}min` : `em ${m}min`;
}

// ---- Supabase ----

const COLS = 'id, idem, sender_kind, sender_name, members, as_group, group_title, allow_reply, body, effect, fake_time, send_at, status, note, sent_at, sent_by, error';
const missing = (m: string) => (/scheduled_crumbs|crumb_heartbeat|deliver_crumb_now/.test(m) ? 'falta rodar a migração de migalhas no Supabase' : m);

async function client() {
  if (!(await resumeMesa('mestre'))) throw new Error('Sem conexão com a mesa.');
  return mesaClient();
}

export function subscribeCrumbs(cb: (rows: Crumb[], hb: Heartbeat | null, err?: string) => void): () => void {
  if (!mesaEnabled) return () => {};
  const load = async () => {
    try {
      const sb = await client();
      const [a, b] = await Promise.all([
        sb.from('scheduled_crumbs').select(COLS).order('send_at'),
        sb.from('crumb_heartbeat').select('last_run, last_sent').eq('id', 1).maybeSingle(),
      ]);
      if (a.error) return cb([], null, missing(a.error.message));
      cb((a.data ?? []) as Crumb[], (b.data ?? null) as Heartbeat | null);
    } catch (e) {
      cb([], null, e instanceof Error ? e.message : String(e));
    }
  };
  void load();
  const stop = watchTable('scheduled_crumbs', undefined, () => void load());
  const poll = setInterval(() => void load(), 30_000);
  return () => { stop(); clearInterval(poll); };
}

export async function createCrumb(d: CrumbDraft): Promise<void> {
  const sb = await client();
  const { error } = await sb.from('scheduled_crumbs').insert({ ...d, idem: newCrumbIdem(), sender_kind: senderKindOf(d.sender_name) });
  if (error) throw new Error(missing(error.message));
}

/** Só edita o que ainda está agendado (ou com erro, para tentar de novo). */
export async function updateCrumb(id: string, d: CrumbDraft): Promise<void> {
  const sb = await client();
  const { error } = await sb.from('scheduled_crumbs')
    .update({ ...d, sender_kind: senderKindOf(d.sender_name), status: 'agendada', error: null, updated_at: new Date().toISOString() })
    .eq('id', id).in('status', ['agendada', 'erro']);
  if (error) throw new Error(missing(error.message));
}

export async function cancelCrumb(id: string): Promise<void> {
  const sb = await client();
  const { error } = await sb.from('scheduled_crumbs').update({ status: 'cancelada', updated_at: new Date().toISOString() }).eq('id', id).eq('status', 'agendada');
  if (error) throw new Error(missing(error.message));
}

export async function deliverNow(id: string): Promise<void> {
  const sb = await client();
  const { error } = await sb.rpc('deliver_crumb_now', { crumb: id });
  if (error) throw new Error(missing(error.message));
}

/** Reserva: entrega pelo painel o que já venceu (só no Principal). Devolve quantas foram pedidas. */
export async function deliverOverdue(rows: Crumb[], role: DeviceRole | null, now = Date.now()): Promise<number> {
  if (!shouldDeliverFromPanel(role)) return 0;
  const due = rows.filter((c) => isDue(c, now));
  for (const c of due) await deliverNow(c.id);
  return due.length;
}
