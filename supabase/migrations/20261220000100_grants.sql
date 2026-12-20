-- Permissões de tabela para usuários logados (as regras RLS continuam
-- decidindo QUAIS linhas cada um vê). Projetos novos do Supabase não
-- concedem isso automaticamente.
grant usage on schema public to authenticated;
grant select on public.campaign_members, public.player_sync, public.dice_rolls to authenticated;
grant insert, update on public.player_sync to authenticated;
grant execute on function public.my_role(), public.is_master() to authenticated;
