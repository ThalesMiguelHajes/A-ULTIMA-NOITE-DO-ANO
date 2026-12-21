# Prompt para a nova sessão — A Última Noite do Ano

Cole tudo abaixo na nova sessão do Claude Code, aberta na pasta do projeto.

---

Você vai continuar o desenvolvimento e a preparação da campanha de RPG **"A Última Noite do Ano"** (Ordem Paranormal RPG 1.3), neste repositório. Eu sou o mestre. A campanha está em andamento: já fizemos os ciclos 01 e 02 e só o começo do ciclo 03, que está pausado. A próxima sessão ainda não tem data.

## Projeto

- App React + TypeScript + Vite, publicado no GitHub Pages: https://thalesmiguelhajes.github.io/A-ULTIMA-NOITE-DO-ANO/
- Repositório: ThalesMiguelHajes/A-ULTIMA-NOITE-DO-ANO, branch `main`. Publicar = `git push origin main`; o GitHub Actions faz o deploy (acompanhe pela API pública de Actions; o `gh` não está instalado).
- Supabase (projeto `kzewdoggdnkmmpyrbqea`):
  - login anônimo + `claim_role` com PIN; RLS com `is_master()` e `my_role()`;
  - tabelas: chat (`conversations`, `messages`), `player_saves`, `player_sync`, `campaign_snapshots`, `master_live`, `map_tokens`;
  - migrações em `supabase/migrations/`; eu mesmo rodo o SQL no SQL Editor.
- Conteúdo:
  - a lore privada fica em `content-src/` e é compilada em cofres criptografados por `scripts/build-content.ts`;
  - cada build troca o sal do cofre: depois de publicar, o mestre faz login de novo e recarrega.
- Scripts: `npm run validate`, `npm run lint`, `npm test` (69 testes passando), `npm run build`.
- Commits terminam com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

### Arquivos principais

- `content-src/master/story.ts`: verdade oculta, Projeto Pêndulo, noite original, 1.847 registros, regras do loop.
- `content-src/master/narrative/campaign.ts`: histórico **efetivamente narrado** dos ciclos 01–03, memórias dos agentes, NPCs (memória 0–5, o que sabem/escondem/frases), vínculos, objetos E08/E13/E20, cronologia base do ciclo 03.
- Outros arquivos de narrativa:
  - `content-src/master/narrative/`: `timeline.ts`, `cycles.ts`, `investigation.ts` (pistas E01–E21, mistérios, procedimento P1–P6, finais), `environments-a/b.ts`, `retomada.ts` (roteiro do loop de 43 s);
  - `content-src/events.ts`: códigos de liberação;
  - `content-src/hidden.ts`;
  - `content-src/master/session.ts`: áudios e rádio;
  - `content-src/master/tapes.ts`: fitas.
- Painel do mestre:
  - `src/pages/master/MasterRoot.tsx`;
  - telas em `src/pages/master/modules/`:
    - `aovivo.tsx` — **Conduzir ao vivo**, a tela principal;
    - `livemap.tsx`, `cycleEvents.tsx`, `continue.tsx`, `comms.tsx`, `control.tsx` (liberações e envio do relógio), `power.tsx`, `mesa.tsx`.
- Jogador: `src/pages/player/`.
- Serviços em `src/services/`: `chat.ts`, `mesa.ts`, `maptokens.ts`, `masterlive.ts`, `backup.ts`, `cloudsave.ts`.

## Participantes

- 5 jogadores ativos:
  - j1 Kaio Salles
  - j2 Leroy Zuch (voltou a ser jogador)
  - j3 Caio Henrique
  - j4 Agnes Andrade
  - j5 Kim Min-ho
- j6 inativo.
- NPCs: Lívia Martins, Beatriz Ribeiro, Helena Duarte (PRE 4), Gustavo Nogueira, Mauro Becker, Osvaldo Ribeiro.
- Amigo secreto fixo:
  - Leroy → Agnes → Kim → Kaio → Leroy
  - Helena → Gustavo → Caio → Helena

## Regras que você deve seguir sempre

1. **Nunca** peça, use, digite ou grave PINs, senhas, tokens ou chaves do Supabase. Para ver o site como mestre ou jogador, eu faço o login no painel do navegador.
2. Não publique (push) sem eu dizer "pode publicar". Commits locais podem.
3. Nada destrutivo: nada de DROP, TRUNCATE ou apagar mensagens; não apagar localStorage; não resetar a campanha; não sobrescrever o progresso do ciclo 03. Mudanças sempre aditivas e compatíveis com estados salvos antigos.
4. Não envie mensagens aos jogadores nem libere nada pelo app sem a minha confirmação de cada envio.
5. O que foi **narrado** (`campaign.ts`) prevalece sobre a lore original quando houver contradição. Separe sempre:
   - verdade secreta do mestre;
   - fatos narrados;
   - o que os personagens sabem;
   - possibilidades;
   - sugestões.
6. Nunca revele cedo aos jogadores a responsabilidade da Beatriz nem a solução.
7. O horário narrativo é do mestre; os jogadores só veem o relógio quando eu envio (botão OK ao lado do relógio).
8. Sem dados inventados nas fichas: use só o que está cadastrado.

## Onde paramos

- Ciclo 03 ("Memórias Residuais"), por volta de 17h43. Os cinco agentes estão vivos no carro.
- Lívia segurou as taças e disse a Kim "Você voltou".
- A iniciativa foi pedida e a sessão pausou.

## O que eu quero nesta sessão (nesta ordem)

### 1. Migalhas entre sessões

Quero soltar pistas pelo app enquanto a próxima sessão não chega.

- **a)** Crie um **agendador de migalhas** no painel do mestre:
  - eu escrevo mensagens (remetente NPC, "Número desconhecido" ou "Sistema da pousada", destinatário, texto, efeito, horário falso) e escolho dia e hora **reais** de envio;
  - mostra a fila, permite editar, cancelar e "enviar agora";
  - o envio usa `openConversation` + `sendMessage` existentes, só no aparelho Principal, sem duplicar (use `idem`);
  - se o envio depender do navegador do mestre aberto, diga isso claramente e proponha a alternativa (por exemplo, uma tabela no Supabase + o mestre envia o que estiver vencido ao abrir).
- **b)** Proponha um roteiro de migalhas por jogador, ligado à lore e às memórias de cada um, sem entregar a solução. Ideias já discutidas:
  - Kim: Lívia às "23h47", "Encontra a Bia antes da tempestade".
  - Agnes: "vai ficar tudo bem" corrompido.
  - Kaio: 101.37 "Projeto Pêndulo, registro 1.848".
  - Caio e Leroy: a mesma ocorrência do túnel para os dois.
  - Todos: "reserva renovada, check-out —".
- Eu aprovo cada uma antes de agendar.

### 2. Guia de estudo da lore para o mestre

Gere um documento claro (no projeto, em `docs/`, ou como página para eu ler) com:
- a verdade completa em ordem cronológica;
- o que cada NPC sabe e esconde;
- o que cada agente já sabe;
- pistas encontradas e faltantes por final (A e B), com P1–P6;
- as perguntas que os jogadores provavelmente vão fazer, com respostas prontas;
- os caminhos prováveis do ciclo 03 a partir das 17h43;
- riscos de contradição na lore.

### 3. Revisão completa do site

Eu faço login no painel do navegador como mestre e depois como jogador; você navega tela por tela, no desktop e no celular (375 px), e lista problemas e melhorias por prioridade. Já sabemos destes:
- falta o mapa do subsolo (superfície/subsolo, portas, lodo, áreas reveladas por jogador);
- ambientes clicáveis no mapa abrindo um painel lateral;
- pedir teste a um grupo ou a todos;
- iniciativa puxando as rolagens públicas automaticamente;
- 34 áudios com som substituto, inclusive a FITA 06 (lista em `docs/LISTA-DE-AUDIOS.md`).

### 4. Implementação

Só depois de eu escolher o que entra. Em cada mudança:
- rode `validate`, `lint`, `test` e `build`;
- adicione testes;
- me mostre o resumo;
- pergunte antes de publicar.

Comece lendo os arquivos citados e me apresente um plano curto para o item 1.
