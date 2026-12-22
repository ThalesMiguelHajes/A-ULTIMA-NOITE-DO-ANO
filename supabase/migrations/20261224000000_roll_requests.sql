-- Pedidos de teste do mestre para um, vários ou todos os jogadores.
-- Aditivo: só cria tabelas novas. Nada é apagado.
create table if not exists public.roll_requests (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (length(kind) between 1 and 40),          -- perícia, "attr:AGI" ou "livre"
  expr text not null default '' check (length(expr) <= 60),          -- só para "livre"
  detail text not null default '' check (length(detail) <= 80),
  dt integer,                                                         -- só quando a DT é pública
  dt_public boolean not null default true,
  members text[] not null check (cardinality(members) between 1 and 12),
  status text not null default 'aberto' check (status in ('aberto', 'encerrado')),
  created_at timestamptz not null default now()
);
alter table public.roll_requests enable row level security;
drop policy if exists rq_master on public.roll_requests;
create policy rq_master on public.roll_requests for all to authenticated
  using (public.is_master()) with check (public.is_master());
drop policy if exists rq_player_read on public.roll_requests;
create policy rq_player_read on public.roll_requests for select to authenticated
  using (public.my_role() = any (members));
grant select, insert, update on public.roll_requests to authenticated;

-- DT oculta: fica numa tabela que só o mestre lê.
create table if not exists public.roll_request_dt (
  request_id uuid primary key references public.roll_requests (id),
  dt integer not null
);
alter table public.roll_request_dt enable row level security;
drop policy if exists rqdt_master on public.roll_request_dt;
create policy rqdt_master on public.roll_request_dt for all to authenticated
  using (public.is_master()) with check (public.is_master());
grant select, insert, update on public.roll_request_dt to authenticated;

do $$ begin
  begin alter publication supabase_realtime add table public.roll_requests; exception when duplicate_object then null; end;
end $$;
