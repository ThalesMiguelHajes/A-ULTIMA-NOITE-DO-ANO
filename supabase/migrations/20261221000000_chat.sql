-- A Última Noite do Ano — 2.1: chat narrativo e salvamento da campanha.
-- Cole no SQL Editor e execute (ou npx supabase db push). Pode rodar de novo.

-- Configuração da mesa (uma linha)
create table if not exists public.campaign_settings (
  id integer primary key default 1 check (id = 1),
  chat_players boolean not null default true,
  chat_private boolean not null default true,
  chat_locked boolean not null default false,
  updated_at timestamptz not null default now()
);
insert into public.campaign_settings (id) values (1) on conflict do nothing;
alter table public.campaign_settings enable row level security;
drop policy if exists settings_read on public.campaign_settings;
create policy settings_read on public.campaign_settings for select to authenticated using (public.my_role() is not null);
drop policy if exists settings_write on public.campaign_settings;
create policy settings_write on public.campaign_settings for update to authenticated using (public.is_master()) with check (public.is_master());
grant select, update on public.campaign_settings to authenticated;

-- Conversas: members = perfis de jogador (j1…) que participam. O mestre vê todas.
create table if not exists public.conversations (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (kind in ('npc', 'privada', 'grupo', 'geral')),
  title text not null default '' check (length(title) <= 80),
  npc_name text check (length(npc_name) <= 80),
  members text[] not null default '{}',
  allow_reply boolean not null default true,
  created_by text not null,
  created_at timestamptz not null default now(),
  last_message_at timestamptz not null default now()
);
create index if not exists conversations_members on public.conversations using gin (members);
alter table public.conversations enable row level security;
drop policy if exists conv_read on public.conversations;
create policy conv_read on public.conversations for select to authenticated
  using (public.is_master() or public.my_role() = any (members) or kind = 'geral' and public.my_role() is not null);
grant select on public.conversations to authenticated;

insert into public.conversations (id, kind, title, members, created_by)
values ('00000000-0000-0000-0000-000000000001', 'geral', 'Mesa — chat geral', '{}', 'sistema')
on conflict (id) do nothing;

create table if not exists public.messages (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid not null references public.conversations on delete cascade,
  idem text not null unique check (length(idem) between 8 and 80),
  sender_kind text not null check (sender_kind in ('jogador', 'npc', 'mestre', 'sistema')),
  sender_id text not null,
  sender_name text not null check (length(sender_name) <= 80),
  body text not null check (length(body) between 1 and 4000),
  effect text not null default 'normal' check (effect in ('normal', 'desconhecido', 'sistema', 'interferencia', 'corrompido', 'antiga', 'impossivel', 'ciclo-anterior')),
  fake_time text check (length(fake_time) <= 20),
  reply_to uuid references public.messages on delete set null,
  created_by text not null, -- auditoria: quem escreveu de fato (ex.: "mestre" ao falar como NPC)
  created_at timestamptz not null default now()
);
create index if not exists messages_conv on public.messages (conversation_id, created_at);
alter table public.messages enable row level security;
drop policy if exists msg_read on public.messages;
create policy msg_read on public.messages for select to authenticated
  using (exists (select 1 from public.conversations c where c.id = conversation_id
    and (public.is_master() or public.my_role() = any (c.members) or c.kind = 'geral' and public.my_role() is not null)));
grant select on public.messages to authenticated;

-- Leituras (para "não lidas" e "lida")
create table if not exists public.message_reads (
  conversation_id uuid not null references public.conversations on delete cascade,
  reader text not null,
  last_read_at timestamptz not null default now(),
  primary key (conversation_id, reader)
);
alter table public.message_reads enable row level security;
drop policy if exists reads_read on public.message_reads;
create policy reads_read on public.message_reads for select to authenticated
  using (exists (select 1 from public.conversations c where c.id = conversation_id
    and (public.is_master() or public.my_role() = any (c.members) or c.kind = 'geral' and public.my_role() is not null)));
grant select on public.message_reads to authenticated;

-- Abre (ou reaproveita) uma conversa. Jogadores só abrem conversa privada com outro jogador.
create or replace function public.open_conversation(kind text, members text[], npc_name text default null, title text default '', allow_reply boolean default true)
returns uuid language plpgsql security definer set search_path = public as $$
declare me text := public.my_role(); s public.campaign_settings; cid uuid; m text[];
begin
  if me is null then raise exception 'entre na mesa primeiro'; end if;
  select * into s from public.campaign_settings where id = 1;
  m := (select array_agg(distinct x order by x) from unnest(members) x where x ~ '^j[1-6]$');
  if m is null then raise exception 'escolha ao menos um destinatário'; end if;
  if me <> 'mestre' then
    if kind <> 'privada' or not s.chat_players or not s.chat_private or s.chat_locked then raise exception 'conversas entre jogadores estão desativadas'; end if;
    if not me = any (m) then m := (select array_agg(distinct x order by x) from unnest(m || me) x); end if;
    if array_length(m, 1) <> 2 then raise exception 'conversa privada é entre dois jogadores'; end if;
    npc_name := null;
  end if;
  select id into cid from public.conversations c
   where c.kind = open_conversation.kind and c.members = m and coalesce(c.npc_name, '') = coalesce(open_conversation.npc_name, '')
     and (open_conversation.kind <> 'grupo' or c.title = coalesce(open_conversation.title, ''))
   limit 1;
  if cid is null then
    insert into public.conversations (kind, title, npc_name, members, allow_reply, created_by)
    values (kind, left(coalesce(title, ''), 80), left(npc_name, 80), m, coalesce(allow_reply, true), me) returning id into cid;
  elsif me = 'mestre' then
    update public.conversations set allow_reply = coalesce(open_conversation.allow_reply, true) where id = cid;
  end if;
  return cid;
end $$;

-- Envia mensagem. O servidor decide o remetente: jogador = ele mesmo; só o mestre fala como NPC.
create or replace function public.send_message(conv uuid, body text, idem text, as_kind text default null, as_name text default null,
  effect text default 'normal', fake_time text default null, reply_to uuid default null)
returns public.messages language plpgsql security definer set search_path = public as $$
declare me text := public.my_role(); c public.conversations; s public.campaign_settings; row public.messages; pname text;
begin
  if me is null then raise exception 'entre na mesa primeiro'; end if;
  select * into row from public.messages m where m.idem = send_message.idem;
  if found then return row; end if;
  select * into c from public.conversations where id = conv;
  if not found then raise exception 'conversa inexistente'; end if;
  if me = 'mestre' then
    insert into public.messages (conversation_id, idem, sender_kind, sender_id, sender_name, body, effect, fake_time, reply_to, created_by)
    values (conv, idem, coalesce(as_kind, 'mestre'), coalesce(nullif(as_name, ''), 'Mestre'), left(coalesce(nullif(as_name, ''), 'Mestre'), 80),
            body, coalesce(effect, 'normal'), fake_time, reply_to, 'mestre')
    returning * into row;
  else
    if not (me = any (c.members) or c.kind = 'geral') then raise exception 'sem acesso a esta conversa'; end if;
    if not c.allow_reply then raise exception 'esta conversa não aceita respostas'; end if;
    select * into s from public.campaign_settings where id = 1;
    if s.chat_locked and c.kind <> 'npc' then raise exception 'a comunicação está bloqueada agora'; end if;
    if c.kind in ('geral', 'privada') and not s.chat_players then raise exception 'chat entre jogadores desativado'; end if;
    pname := coalesce(nullif(as_name, ''), me);
    insert into public.messages (conversation_id, idem, sender_kind, sender_id, sender_name, body, effect, reply_to, created_by)
    values (conv, idem, 'jogador', me, left(pname, 80), body, 'normal', reply_to, me)
    returning * into row;
  end if;
  update public.conversations set last_message_at = now() where id = conv;
  insert into public.message_reads (conversation_id, reader, last_read_at) values (conv, me, now())
    on conflict (conversation_id, reader) do update set last_read_at = now();
  return row;
end $$;

create or replace function public.mark_read(conv uuid) returns void
language plpgsql security definer set search_path = public as $$
declare me text := public.my_role();
begin
  if me is null then return; end if;
  if not exists (select 1 from public.conversations c where c.id = conv and (me = 'mestre' or me = any (c.members) or c.kind = 'geral')) then return; end if;
  insert into public.message_reads (conversation_id, reader, last_read_at) values (conv, me, now())
    on conflict (conversation_id, reader) do update set last_read_at = now();
end $$;

-- Salvamento da campanha do mestre (versões; só o mestre lê e grava)
create table if not exists public.campaign_snapshots (
  id bigint generated always as identity primary key,
  data jsonb not null,
  summary text not null default '',
  created_at timestamptz not null default now()
);
alter table public.campaign_snapshots enable row level security;
drop policy if exists snap_master on public.campaign_snapshots;
create policy snap_master on public.campaign_snapshots for all to authenticated using (public.is_master()) with check (public.is_master());
grant select, insert, delete on public.campaign_snapshots to authenticated;

-- Progresso individual de cada jogador (para trocar de aparelho)
create table if not exists public.player_saves (
  player_id text primary key check (player_id ~ '^j[1-6]$'),
  data jsonb not null,
  updated_at timestamptz not null default now()
);
alter table public.player_saves enable row level security;
drop policy if exists psave_rw on public.player_saves;
create policy psave_rw on public.player_saves for all to authenticated
  using (public.is_master() or public.my_role() = player_id) with check (public.is_master() or public.my_role() = player_id);
grant select, insert, update on public.player_saves to authenticated;

grant execute on function public.open_conversation(text, text[], text, text, boolean) to authenticated;
grant execute on function public.send_message(uuid, text, text, text, text, text, text, uuid) to authenticated;
grant execute on function public.mark_read(uuid) to authenticated;

do $$ begin
  begin alter publication supabase_realtime add table public.messages; exception when duplicate_object then null; end;
  begin alter publication supabase_realtime add table public.conversations; exception when duplicate_object then null; end;
  begin alter publication supabase_realtime add table public.message_reads; exception when duplicate_object then null; end;
  begin alter publication supabase_realtime add table public.campaign_settings; exception when duplicate_object then null; end;
end $$;
