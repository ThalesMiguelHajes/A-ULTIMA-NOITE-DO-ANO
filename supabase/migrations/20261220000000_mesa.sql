-- A Última Noite do Ano — mesa em tempo real (versão 2.0, parte 1)
-- Cole este arquivo inteiro no SQL Editor do Supabase e execute uma vez.
-- Pode ser executado de novo sem duplicar nada.

create extension if not exists pgcrypto with schema extensions;
create schema if not exists private;
revoke all on schema private from anon, authenticated;

-- PINs (hash bcrypt). Preenchidos pelo arquivo gerado com: npm run supabase:pins
create table if not exists private.pins (
  player_id text primary key check (player_id ~ '^(mestre|j[1-6])$'),
  pin_hash text not null
);
create table if not exists private.claim_attempts (
  user_id uuid not null,
  at timestamptz not null default now()
);
create index if not exists claim_attempts_user on private.claim_attempts (user_id, at);

-- Quem é quem na mesa (um aparelho autenticado = uma linha)
create table if not exists public.campaign_members (
  user_id uuid primary key references auth.users on delete cascade,
  player_id text not null check (player_id ~ '^(mestre|j[1-6])$'),
  joined_at timestamptz not null default now()
);
alter table public.campaign_members enable row level security;

create or replace function public.my_role() returns text
language sql stable security definer set search_path = public as $$
  select player_id from public.campaign_members where user_id = auth.uid()
$$;
create or replace function public.is_master() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce(public.my_role() = 'mestre', false)
$$;

drop policy if exists members_read on public.campaign_members;
create policy members_read on public.campaign_members for select to authenticated
  using (public.my_role() is not null);

-- Liberações do mestre para cada jogador (mesmo token cifrado do link/QR)
create table if not exists public.player_sync (
  player_id text primary key check (player_id ~ '^j[1-6]$'),
  token text not null check (length(token) < 8000),
  seq integer not null,
  updated_at timestamptz not null default now(),
  received_seq integer,
  received_at timestamptz
);
alter table public.player_sync enable row level security;
drop policy if exists sync_read on public.player_sync;
create policy sync_read on public.player_sync for select to authenticated
  using (public.is_master() or public.my_role() = player_id);
drop policy if exists sync_write on public.player_sync;
create policy sync_write on public.player_sync for insert to authenticated with check (public.is_master());
drop policy if exists sync_update on public.player_sync;
create policy sync_update on public.player_sync for update to authenticated using (public.is_master()) with check (public.is_master());

-- Rolagens oficiais (geradas só no servidor; ninguém edita nem apaga)
create table if not exists public.dice_rolls (
  id uuid primary key default gen_random_uuid(),
  idem text not null unique check (length(idem) between 8 and 80),
  actor_id text not null check (length(actor_id) <= 40),
  actor_name text not null check (length(actor_name) <= 80),
  is_npc boolean not null default false,
  label text not null default '' check (length(label) <= 120),
  expression text not null,
  dice jsonb not null,
  modifier integer not null,
  total integer not null,
  dt integer,
  dt_public boolean not null default true,
  created_by text not null,
  created_at timestamptz not null default now()
);
create index if not exists dice_rolls_created on public.dice_rolls (created_at desc);
alter table public.dice_rolls enable row level security;
drop policy if exists rolls_read on public.dice_rolls;
create policy rolls_read on public.dice_rolls for select to authenticated
  using (public.my_role() is not null);

-- Vincula o aparelho (sessão anônima) a um perfil, conferindo o PIN no servidor.
create or replace function public.claim_role(pid text, pin text) returns text
language plpgsql security definer set search_path = public, private, extensions as $$
declare h text;
begin
  if auth.uid() is null then raise exception 'sem sessão'; end if;
  if (select count(*) from private.claim_attempts where user_id = auth.uid() and at > now() - interval '10 minutes') >= 8 then
    raise exception 'muitas tentativas; aguarde alguns minutos';
  end if;
  insert into private.claim_attempts (user_id) values (auth.uid());
  select pin_hash into h from private.pins where player_id = pid;
  if h is null or crypt(pin, h) <> h then raise exception 'acesso negado'; end if;
  insert into public.campaign_members (user_id, player_id) values (auth.uid(), pid)
    on conflict (user_id) do update set player_id = excluded.player_id, joined_at = now();
  delete from private.claim_attempts where user_id = auth.uid();
  return pid;
end $$;

-- Jogador confirma que aplicou a liberação (estado de entrega real)
create or replace function public.ack_sync(s integer) returns void
language sql security definer set search_path = public as $$
  update public.player_sync set received_seq = s, received_at = now()
  where player_id = public.my_role() and seq >= s
$$;

-- Rolagem segura: NdX, NdXkhK / NdXklK e constantes, somados ou subtraídos.
create or replace function public.roll_dice(
  expr text, label text, actor_id text, actor_name text, is_npc boolean,
  dt integer, dt_public boolean, idem text
) returns public.dice_rolls
language plpgsql security definer set search_path = public, extensions as $$
declare
  me text := public.my_role();
  e text := lower(regexp_replace(coalesce(expr, ''), '\s', '', 'g'));
  m text[];
  sign int; n int; sides int; keep_mode text; keep_n int;
  rolls int[]; kept int[]; sorted int[];
  groups jsonb := '[]'::jsonb;
  modsum int := 0; total int := 0; dice_count int := 0; i int; r int;
  row public.dice_rolls;
begin
  if me is null then raise exception 'entre na mesa primeiro'; end if;
  if me <> 'mestre' and actor_id <> me then raise exception 'você só rola pelo seu personagem'; end if;
  select * into row from public.dice_rolls d where d.idem = roll_dice.idem;
  if found then return row; end if;
  if e !~ '^([+-]?(\d*d\d+(k[hl]\d+)?|\d+))+$' or length(e) > 60 then raise exception 'expressão inválida'; end if;
  for m in select regexp_matches(e, '([+-]?)(?:(\d*)d(\d+)(?:(kh|kl)(\d+))?|(\d+))', 'g') loop
    sign := case when m[1] = '-' then -1 else 1 end;
    if m[6] is not null then
      modsum := modsum + sign * m[6]::int;
      continue;
    end if;
    n := coalesce(nullif(m[2], '')::int, 1);
    sides := m[3]::int;
    if sides not in (2, 3, 4, 6, 8, 10, 12, 20, 100) then raise exception 'dado d% não suportado', sides; end if;
    dice_count := dice_count + n;
    if n < 1 or dice_count > 30 then raise exception 'dados demais'; end if;
    rolls := '{}';
    for i in 1..n loop
      r := (('x' || encode(gen_random_bytes(4), 'hex'))::bit(32)::bigint % sides) + 1;
      rolls := rolls || r;
    end loop;
    keep_mode := m[4];
    if keep_mode is not null then
      keep_n := least(greatest(m[5]::int, 1), n);
      select array_agg(v order by v desc) into sorted from unnest(rolls) v;
      if keep_mode = 'kh' then kept := sorted[1:keep_n];
      else kept := (select array_agg(v order by v) from unnest(rolls) v)[1:keep_n]; end if;
    else
      kept := rolls;
    end if;
    total := total + sign * (select coalesce(sum(v), 0) from unnest(kept) v);
    groups := groups || jsonb_build_object('sides', sides, 'sign', sign, 'rolls', to_jsonb(rolls), 'kept', to_jsonb(kept), 'keep', keep_mode);
  end loop;
  total := total + modsum;
  insert into public.dice_rolls (idem, actor_id, actor_name, is_npc, label, expression, dice, modifier, total, dt, dt_public, created_by)
  values (roll_dice.idem, actor_id, left(actor_name, 80), coalesce(is_npc, false) and me = 'mestre', left(coalesce(label, ''), 120), e, groups, modsum, total, dt, coalesce(dt_public, true), me)
  returning * into row;
  return row;
end $$;

revoke all on function public.claim_role(text, text) from public, anon;
grant execute on function public.claim_role(text, text) to authenticated;
grant execute on function public.ack_sync(integer) to authenticated;
grant execute on function public.roll_dice(text, text, text, text, boolean, integer, boolean, text) to authenticated;

-- Tempo real
do $$ begin
  begin alter publication supabase_realtime add table public.player_sync; exception when duplicate_object then null; end;
  begin alter publication supabase_realtime add table public.dice_rolls; exception when duplicate_object then null; end;
end $$;
