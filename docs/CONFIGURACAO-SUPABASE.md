# Configuração do Supabase (mesa ao vivo)

Projeto: **A-ULTIMA-NOITE-DO-ANO** (`kzewdoggdnkmmpyrbqea`).
O site usa só a chave **publicável** (já está em `src/content/shared/supabase.ts`).
A chave secreta e a senha do banco **nunca** vão para o site nem para o repositório.

## 1. Ativar o login anônimo
Painel do Supabase → **Authentication → Sign In / Providers** → ative **Allow anonymous sign-ins** → Save.
(Cada celular ganha uma sessão anônima; o PIN é conferido no servidor e vincula essa sessão ao perfil.)

## 2. Criar as tabelas
Painel → **SQL Editor → New query** → cole todo o arquivo
`supabase/migrations/20261220000000_mesa.sql` → **Run**.
Pode rodar de novo sem duplicar nada.

## 3. Cadastrar os PINs (hash bcrypt)
No computador: `npm run supabase:pins` — gera `supabase/.pins.sql` (fora do git).
Cole esse arquivo no SQL Editor → **Run**.
j2 (Leroy, agora NPC) e j6 ficam de fora: não entram na mesa ao vivo.

## 4. Conferir
Entre no site com o PIN do mestre → **Mesa de dados**: deve aparecer **Online**.
Em outro aparelho, entre com o PIN de um jogador → aba **Mesa**: Online.

## O que fica no banco
- `campaign_members` — qual sessão é qual perfil (mestre, j1…).
- `player_sync` — a liberação mais recente de cada jogador (mesmo token cifrado do QR) e a confirmação de recebimento.
- `dice_rolls` — rolagens oficiais, geradas no servidor (`roll_dice`), sem edição nem exclusão.
- `private.pins`, `private.claim_attempts` — fora da API; limite de 8 tentativas de PIN a cada 10 min.

## Se o Supabase falhar
Nada quebra: o portal continua local, e o mestre usa QR, link ou código curto como antes.
As rolagens oficiais exigem conexão; os dados antigos (rolagem local) continuam no botão flutuante.
