-- Posições no mapa: o mestre arrasta; cada jogador vê só o próprio marcador.
create table if not exists public.map_tokens (
  id text primary key,          -- 'j1'… ou 'npc:Nome'
  x real not null,
  y real not null,
  visible boolean not null default true,
  updated_at timestamptz not null default now()
);
alter table public.map_tokens enable row level security;
drop policy if exists map_tokens_master on public.map_tokens;
create policy map_tokens_master on public.map_tokens for all to authenticated
  using (public.is_master()) with check (public.is_master());
drop policy if exists map_tokens_self on public.map_tokens;
create policy map_tokens_self on public.map_tokens for select to authenticated
  using (id = public.my_role() and visible);
grant select, insert, update, delete on public.map_tokens to authenticated;
do $$ begin
  alter publication supabase_realtime add table public.map_tokens;
exception when duplicate_object then null; end $$;
alter table public.map_tokens replica identity full;
