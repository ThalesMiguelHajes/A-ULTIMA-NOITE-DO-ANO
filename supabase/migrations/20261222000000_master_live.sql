-- Espelho ao vivo do painel do mestre: o aparelho Principal grava, os Auxiliares só leem.
-- Somente o mestre (is_master) lê ou escreve. Uma única linha (id = 1).
create table if not exists public.master_live (
  id int primary key default 1 check (id = 1),
  keys jsonb not null,
  device text not null,
  rev bigint not null default 0,
  updated_at timestamptz not null default now()
);
alter table public.master_live enable row level security;
drop policy if exists master_live_rw on public.master_live;
create policy master_live_rw on public.master_live for all to authenticated
  using (public.is_master()) with check (public.is_master());
grant select, insert, update on public.master_live to authenticated;
do $$ begin
  alter publication supabase_realtime add table public.master_live;
exception when duplicate_object then null; end $$;
alter table public.master_live replica identity full;
