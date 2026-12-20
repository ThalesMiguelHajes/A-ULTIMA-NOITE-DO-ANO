// Chat narrativo (Supabase). O servidor valida remetentes: só o mestre fala como NPC.
import { mesaClient, mesaEnabled, resumeMesa, watchTable } from './mesa';
import type { ProfileId } from '../types';

export type Effect = 'normal' | 'desconhecido' | 'sistema' | 'interferencia' | 'corrompido' | 'antiga' | 'impossivel' | 'ciclo-anterior';
export const EFFECTS: { id: Effect; label: string }[] = [
  { id: 'normal', label: 'Normal' },
  { id: 'desconhecido', label: 'Número desconhecido' },
  { id: 'sistema', label: 'Sistema' },
  { id: 'interferencia', label: 'Interferência' },
  { id: 'corrompido', label: 'Texto corrompido' },
  { id: 'antiga', label: 'Mensagem antiga' },
  { id: 'impossivel', label: 'Horário impossível' },
  { id: 'ciclo-anterior', label: 'De um ciclo anterior' },
];

export interface Conversation { id: string; kind: 'npc' | 'privada' | 'grupo' | 'geral'; title: string; npc_name: string | null; members: string[]; allow_reply: boolean; created_at: string; last_message_at: string }
export interface Message {
  id: string; conversation_id: string; idem: string; sender_kind: 'jogador' | 'npc' | 'mestre' | 'sistema'; sender_id: string; sender_name: string;
  body: string; effect: Effect; fake_time: string | null; reply_to: string | null; created_by: string; created_at: string;
}
export interface Read { conversation_id: string; reader: string; last_read_at: string }
export interface Settings { chat_players: boolean; chat_private: boolean; chat_locked: boolean }
export interface ChatData { conversations: Conversation[]; messages: Message[]; reads: Read[]; settings: Settings | null }

export async function loadChat(): Promise<ChatData> {
  const sb = await mesaClient();
  const [c, m, r, s] = await Promise.all([
    sb.from('conversations').select('*').order('last_message_at', { ascending: false }),
    sb.from('messages').select('*').order('created_at', { ascending: true }).limit(2000),
    sb.from('message_reads').select('*'),
    sb.from('campaign_settings').select('*').maybeSingle(),
  ]);
  if (c.error) throw c.error;
  if (m.error) throw m.error;
  return { conversations: (c.data ?? []) as Conversation[], messages: (m.data ?? []) as Message[], reads: (r.data ?? []) as Read[], settings: (s.data ?? null) as Settings | null };
}

/** Assina o chat: recarrega ao receber mudanças, ao voltar para a aba e ao reconectar. */
export function subscribeChat(pid: ProfileId, cb: (d: ChatData) => void): () => void {
  if (!mesaEnabled) return () => {};
  let t: ReturnType<typeof setTimeout> | null = null;
  const reload = () => {
    if (t) clearTimeout(t);
    t = setTimeout(() => void resumeMesa(pid).then((ok) => ok && loadChat().then(cb, () => {})), 150);
  };
  const stops = ['messages', 'conversations', 'message_reads', 'campaign_settings'].map((tb) => watchTable(tb, undefined, reload));
  const poll = setInterval(reload, 60_000); // rede de segurança se o websocket cair sem aviso
  return () => { stops.forEach((s) => s()); clearInterval(poll); if (t) clearTimeout(t); };
}

export async function openConversation(kind: Conversation['kind'], members: string[], npcName?: string | null, title = '', allowReply = true): Promise<string> {
  const sb = await mesaClient();
  const { data, error } = await sb.rpc('open_conversation', { kind, members, npc_name: npcName ?? null, title, allow_reply: allowReply });
  if (error) throw error;
  return data as string;
}

export async function sendMessage(conv: string, body: string, opts: { asKind?: 'npc' | 'mestre' | 'sistema'; asName?: string; effect?: Effect; fakeTime?: string | null; replyTo?: string | null; idem?: string } = {}): Promise<Message> {
  const sb = await mesaClient();
  const { data, error } = await sb.rpc('send_message', {
    conv, body, idem: opts.idem ?? crypto.randomUUID(), as_kind: opts.asKind ?? null, as_name: opts.asName ?? null,
    effect: opts.effect ?? 'normal', fake_time: opts.fakeTime ?? null, reply_to: opts.replyTo ?? null,
  });
  if (error) throw error;
  return data as Message;
}

export async function markRead(conv: string) {
  const sb = await mesaClient();
  await sb.rpc('mark_read', { conv });
}

export async function saveSettings(s: Partial<Settings>) {
  const sb = await mesaClient();
  const { error } = await sb.from('campaign_settings').update({ ...s, updated_at: new Date().toISOString() }).eq('id', 1);
  if (error) throw error;
}

/** Quantas mensagens de outras pessoas chegaram depois da minha última leitura. */
export function unreadCount(d: ChatData, convId: string, me: string): number {
  const r = d.reads.find((x) => x.conversation_id === convId && x.reader === me)?.last_read_at ?? '';
  return d.messages.filter((m) => m.conversation_id === convId && m.created_at > r && !(m.created_by === me)).length;
}

/** Nome que o jogador vê para a conversa. */
export function convTitle(c: Conversation, me: string, nameOf: (id: string) => string): string {
  if (c.kind === 'npc') return c.npc_name || 'Desconhecido';
  if (c.kind === 'geral') return c.title || 'Chat geral';
  if (c.kind === 'grupo') return c.title || c.members.map(nameOf).join(', ');
  return c.members.filter((x) => x !== me).map(nameOf).join(', ') || nameOf(me);
}

/** Aplica efeitos paranormais só na exibição (o texto original fica no banco). */
export function displayBody(m: Message): string {
  if (m.effect !== 'corrompido') return m.body;
  return m.body.replace(/[aeiou]/gi, (ch, i: number) => (i % 4 === 0 ? '▒' : ch));
}
