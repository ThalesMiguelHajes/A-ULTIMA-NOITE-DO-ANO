# Configuração de conteúdo

Todo o conteúdo é editável em TypeScript, sem mexer nos componentes.

## Onde fica cada coisa

| Arquivo | O que contém | Visível para jogadores? |
|---|---|---|
| `src/content/shared/hotel.ts` | pousada, programação, cardápio, avisos iniciais | sim (público) |
| `src/content/shared/modules.ts` | lista e nomes das ferramentas do portal | sim |
| `src/content/shared/radio.ts` | frequências, larguras de faixa, potência por ciclo | sim (só dados técnicos) |
| `src/content/shared/map.ts` | locais 01–19 do mapa, câmeras, circuitos elétricos, amigo secreto | sim |
| `content-src/profiles.ts` | PINs e nomes dos perfis | não (vira hash) |
| `content-src/events.ts` | os 16 eventos e suas ações | não (cofre por código) |
| `content-src/hidden.ts` | ciclos, locais 20/21, registros do CFTV, documentos, desfechos | ofuscado no cofre oculto |
| `content-src/master/*.ts` | história, cenas, NPCs, linha do tempo, rádio, fitas, soundboard | não (cofre do mestre) |

Durante `npm run content` (chamado por `dev`, `build` e `test`), o script
`scripts/build-content.ts`:

1. valida referências (IDs duplicados, códigos inexistentes, NPCs, evidências,
   PINs repetidos, frequências);
2. gera em `src/generated/` (ignorado pelo git):
   - `profiles.json` — apenas hashes PBKDF2 dos PINs;
   - `master.vault.json` — conteúdo do mestre cifrado com AES-GCM (chave
     derivada do PIN do mestre, 250 mil iterações);
   - `events.vault.json` — cada evento cifrado com o próprio código;
   - `hidden.vault.json` — ciclos e textos de deterioração (ofuscação simples;
     dificulta spoilers acidentais, mas não é segredo forte).

Se a validação falhar, o build para com a lista de erros.

## Trocar PINs

Edite `content-src/profiles.ts`, rode `npm run build` e publique.
Jogadores precisarão entrar de novo; o progresso salvo no aparelho é mantido
(é guardado pelo ID interno `j1`…`j6`, nunca pelo PIN).

## Criar um evento novo

Adicione um objeto em `content-src/events.ts` com `id`, `code` (6 dígitos
únicos), `targets` (`'all'` ou lista de jogadores), `actions` e
`notification`. Ações disponíveis: `unlockModule`, `lockModule`, `setCycle`,
`message`, `document`, `unlockTape`, `setWeather`, `setTheme`, `setTime`,
`setOutcome`, `setFlag`. Use `perProfile` para mensagens diferentes por
jogador.

## Editar textos durante a sessão

No painel do mestre, todo bloco de texto tem um lápis: a edição fica salva no
navegador do mestre (marcada em roxo) e pode ser desfeita. Use
**Configurações → Exportar progresso (JSON)** para levar as edições a outro computador.
