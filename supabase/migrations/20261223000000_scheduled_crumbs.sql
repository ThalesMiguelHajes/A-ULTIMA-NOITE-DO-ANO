-- Migalhas agendadas: mensagens que o mestre programa para um horário REAL.
-- Entrega no servidor pelo pg_cron (a cada minuto), sem depender de navegador aberto.
-- Reserva: o painel do mestre no aparelho Principal entrega o que estiver vencido ao abrir.
-- Idempotente: cada mensagem usa idem = '<idem da migalha>:<jogador>' (ou ':grupo'); messages.idem é único.
-- Tudo aditivo: não altera nem apaga nada que já existe.

create table if not exists public.scheduled_crumbs (
  id uuid primary key default gen_random_uuid(),
  idem text not null unique check (length(idem) between 8 and 60),
  sender_kind text not null default 'npc' check (sender_kind in ('npc', 'sistema')),
  sender_name text not null check (length(sender_name) between 1 and 80),
  members text[] not null check (array_length(members, 1) >= 1),
  as_group boolean not null default false,
  group_title text not null default '' check (length(group_title) <= 80),
  allow_reply boolean not null default true,
  body text not null check (length(body) between 1 and 4000),
  effect text not null default 'normal' check (effect in ('normal', 'desconhecido', 'sistema', 'interferencia', 'corrompido', 'antiga', 'impossivel', 'ciclo-anterior')),
  fake_time text check (length(fake_time) <= 20),
  send_at timestamptz not null,
  status text not null default 'agendada' check (status in ('agendada', 'enviada', 'cancelada', 'erro')),
  note text not null default '' check (length(note) <= 400), -- anotação do mestre (nunca vai ao jogador)
  sent_at timestamptz,
  sent_by text, -- 'cron' ou 'painel'
  error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists scheduled_crumbs_due on public.scheduled_crumbs (status, send_at);
alter table public.scheduled_crumbs enable row level security;
drop policy if exists crumbs_master on public.scheduled_crumbs;
create policy crumbs_master on public.scheduled_crumbs for all to authenticated
  using (public.is_master()) with check (public.is_master());
grant select, insert, update on public.scheduled_crumbs to authenticated;

-- Batimento do cron: o painel mostra quando o servidor rodou pela última vez.
create table if not exists public.crumb_heartbeat (
  id int primary key default 1 check (id = 1),
  last_run timestamptz,
  last_sent int not null default 0
);
insert into public.crumb_heartbeat (id) values (1) on conflict (id) do nothing;
alter table public.crumb_heartbeat enable row level security;
drop policy if exists crumb_hb_master on public.crumb_heartbeat;
create policy crumb_hb_master on public.crumb_heartbeat for select to authenticated using (public.is_master());
grant select on public.crumb_heartbeat to authenticated;

-- Entrega uma migalha (uso interno). Mesma regra de conversa do open_conversation.
create or replace function public._deliver_crumb(c public.scheduled_crumbs, via text) returns void
language plpgsql security definer set search_path = public as $$
declare m text[]; cid uuid; k text; ttl text; npc text; suffix text; i int;
begin
  for i in 1 .. (case when c.as_group then 1 else array_length(c.members, 1) end) loop
    if c.as_group then
      m := (select array_agg(distinct x order by x) from unnest(c.members) x where x ~ '^j[1-6]$');
      k := 'grupo'; ttl := left(coalesce(nullif(c.group_title, ''), c.sender_name), 80); npc := null; suffix := 'grupo';
    else
      m := array[c.members[i]]; k := 'npc'; ttl := ''; npc := c.sender_name; suffix := c.members[i];
      if not (m[1] ~ '^j[1-6]$') then continue; end if;
    end if;
    if m is null then continue; end if;
    select id into cid from public.conversations x
     where x.kind = k and x.members = m and coalesce(x.npc_name, '') = coalesce(npc, '')
       and (k <> 'grupo' or x.title = ttl)
     limit 1;
    if cid is null then
      insert into public.conversations (kind, title, npc_name, members, allow_reply, created_by)
      values (k, ttl, npc, m, c.allow_reply, 'mestre') returning id into cid;
    else
      update public.conversations set allow_reply = c.allow_reply where id = cid;
    end if;
    insert into public.messages (conversation_id, idem, sender_kind, sender_id, sender_name, body, effect, fake_time, created_by)
    values (cid, c.idem || ':' || suffix, c.sender_kind, c.sender_name, c.sender_name, c.body, c.effect, c.fake_time, 'mestre')
    on conflict (idem) do nothing;
    update public.conversations set last_message_at = now() where id = cid;
  end loop;
  update public.scheduled_crumbs set status = 'enviada', sent_at = now(), sent_by = via, error = null, updated_at = now()
   where id = c.id and status = 'agendada';
end $$;
revoke all on function public._deliver_crumb(public.scheduled_crumbs, text) from public, anon, authenticated;

-- Rodado pelo pg_cron. Entrega tudo que venceu; um erro numa migalha não trava as outras.
create or replace function public.deliver_due_crumbs() returns int
language plpgsql security definer set search_path = public as $$
declare c public.scheduled_crumbs; n int := 0;
begin
  for c in select * from public.scheduled_crumbs where status = 'agendada' and send_at <= now()
           order by send_at for update skip locked loop
    begin
      perform public._deliver_crumb(c, 'cron');
      n := n + 1;
    exception when others then
      update public.scheduled_crumbs set status = 'erro', error = left(sqlerrm, 300), updated_at = now() where id = c.id;
    end;
  end loop;
  update public.crumb_heartbeat set last_run = now(), last_sent = n where id = 1;
  return n;
end $$;
revoke all on function public.deliver_due_crumbs() from public, anon, authenticated;

-- O mestre pode pedir a entrega agora ("Enviar agora" e reserva do painel Principal).
create or replace function public.deliver_crumb_now(crumb uuid) returns void
language plpgsql security definer set search_path = public as $$
declare c public.scheduled_crumbs;
begin
  if not public.is_master() then raise exception 'só o mestre'; end if;
  select * into c from public.scheduled_crumbs where id = crumb for update;
  if not found then raise exception 'migalha inexistente'; end if;
  if c.status <> 'agendada' then return; end if;
  perform public._deliver_crumb(c, 'painel');
end $$;
grant execute on function public.deliver_crumb_now(uuid) to authenticated;

-- Agenda no pg_cron (ative antes em Database → Extensions → pg_cron).
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'vdc-migalhas';
    perform cron.schedule('vdc-migalhas', '* * * * *', 'select public.deliver_due_crumbs()');
  else
    raise notice 'pg_cron não está ativo: ative a extensão e rode este arquivo de novo.';
  end if;
end $$;

do $$ begin
  alter publication supabase_realtime add table public.scheduled_crumbs;
exception when duplicate_object then null; end $$;
