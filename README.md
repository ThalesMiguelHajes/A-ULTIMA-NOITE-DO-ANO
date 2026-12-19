# A Última Noite do Ano — Pousada Vale do Cedro

Aplicação web para uma sessão de **Ordem Paranormal RPG 1.3** (6 jogadores +
mestre, NEX 20%, patente Operador). Para os jogadores é o portal de uma pousada comum na Serra
Catarinense, aberto no celular. Para o mestre, um painel completo de condução
no computador. Roda 100% no navegador e pode ser hospedado no GitHub Pages,
sem servidor.

## Acesso

| Perfil | PIN |
|---|---|
| Mestre | definido em `content-src/profiles.ts` |
| Hóspedes 01–06 | definidos em `content-src/profiles.ts` |

Os PINs não aparecem no site publicado: o build guarda apenas hashes.
Para trocar, veja [docs/CONFIGURACAO-DE-CONTEUDO.md](docs/CONFIGURACAO-DE-CONTEUDO.md).

## Funcionalidades

**Portal dos jogadores (celular)**
- Login por PIN com perfis isolados (dados salvos por ID interno, nunca pelo PIN).
- Páginas da pousada: início, reserva, mapa SVG interativo (zoom/arraste),
  cardápio, programação, previsão do tempo, mensagens, serviço de quarto.
- Ferramentas desbloqueáveis: rádio (14 frequências, estática procedural,
  sintonia por arraste), gravador (velocidade, reverso, canais, filtros,
  marcadores), CFTV ("Exibindo 9 de 1.847 registros."), painel elétrico
  (1000 W, sobrecarga, combinações), amigo secreto, arquivos, desfecho.
- Dados com parser seguro (sem `eval`), modo Ordem Paranormal, RNG
  criptográfico, histórico, favoritos e compartilhamento.
- 16 códigos de evento (digitados ou por link `#/evento/CODIGO`),
  idempotentes; links abertos antes do login são aplicados depois.
- Ciclos 1–5 + Final com deterioração visual progressiva; respeita
  "reduzir movimento" do sistema e tem opção própria de reduzir efeitos.

**Painel do mestre (computador)**
- **Conduzir sessão**: ambiente atual com narração por momento/ciclo
  (primeira visita, retorno, noite, apagão, ciclos 02–05, colapso), sentidos,
  objetos clicáveis (testes, achados, segredos, pistas, coletado por quem),
  NPCs presentes, acontecimentos próximos, saídas e Consulta rápida.
- **Tempo narrativo controlado pelo mestre** (17h40–23h59): ±5, +10, +15, +30,
  +1h, horário manual, próximo acontecimento, reiniciar/avançar ciclo. Antes de
  avançar, o painel lista os acontecimentos do intervalo para confirmar,
  alterar, impedir, adiar ou ignorar; irreversíveis nunca rodam sozinhos.
  Às 23h59 abre o modal de fim do intervalo.
- Linha do tempo base + variações dos ciclos 01–05 (e extras 06+), 29
  ambientes (os 25 do roteiro + áreas de passagem), rotinas dos 6 NPCs com
  mover/bloquear e alertas, grupos separados (avanço pelo maior tempo),
  pistas E01–E22 com árvore de mistérios, procedimento final e finais A–D,
  fichas dos 6 personagens, histórico e comparação de ciclos, segredos,
  **Modo narração** e **editor narrativo** (exportar/importar JSON, restaurar
  original por item).
- Módulos anteriores mantidos: visão geral, cena atual com blocos de narração/segredo/teste/
  evento/áudio, linha do tempo, ciclos, NPCs, locais, evidências, testes,
  anomalias, rádio, gravações, soundboard com sequência REINÍCIO, dados,
  combate e iniciativa, desfechos, anotações, checklist, configurações.
- **Liberação individual por jogador**: matriz ferramentas × jogadores,
  gerando QR Code, link e código curto válidos só para aquele perfil.
- Busca global (`/`), modo leitura, favoritos, edição de qualquer texto,
  exportar/importar progresso, visualização "como jogador" isolada.
- Conteúdo do mestre criptografado (AES-GCM, chave PBKDF2 do PIN do mestre).

## Comandos

```bash
npm install        # dependências
npm run dev        # desenvolvimento em http://localhost:5173
npm run build      # valida conteúdo, checa tipos e gera dist/
npm run preview    # serve dist/ localmente
npm run test       # testes (vitest)
npm run lint       # eslint + checagem de tipos
npm run validate   # só valida o conteúdo
```

## Publicar no GitHub Pages

1. No GitHub: **Settings → Pages → Source: GitHub Actions**.
2. Faça push na branch `main`. O workflow
   [.github/workflows/deploy.yml](.github/workflows/deploy.yml) roda lint,
   build e testes e publica `dist/`.
3. O site fica em `https://<usuário>.github.io/<repositório>/`. O build usa
   caminhos relativos (`base: './'`) e rotas com `#`, então funciona em
   subdiretório sem configuração extra.

O cache offline (service worker) é opcional: busca o HTML sempre na rede
primeiro, então uma nova publicação aparece ao recarregar a página.

## Estrutura

```
content-src/         conteúdo secreto (vira cofres criptografados no build)
  master/            história, cenas, NPCs, rádio, fitas, soundboard
scripts/             build-content.ts (validação + cofres), postbuild.ts (sw.js)
src/content/shared/  conteúdo público (pousada, mapa, rádio, módulos)
src/features/        dados, rádio, gravador, câmeras, painel elétrico, áudio, estado do jogador
src/pages/           login, portal do jogador, painel do mestre
src/services/        criptografia, cofres, armazenamento, sincronização, offline
public/assets/       áudios e imagens opcionais (placeholders quando ausentes)
docs/                documentação do mestre (não é publicada no site)
tests/               testes automatizados
```

## Documentação

- [Guia do mestre](docs/GUIA-DO-MESTRE.md)
- [Configuração de conteúdo](docs/CONFIGURACAO-DE-CONTEUDO.md)
- [Códigos de eventos](docs/CODIGOS-DE-EVENTOS.md)
- [Lista de áudios](docs/LISTA-DE-AUDIOS.md)
- [Lista de imagens](docs/LISTA-DE-IMAGENS.md)
- [Checklist da sessão](docs/CHECKLIST-DA-SESSAO.md)

## Limitações

- **Sem servidor**: o mestre não vê em tempo real o que cada celular tem; a
  aba Jogadores mostra o que foi planejado/enviado.
- **Repositório público = spoilers no código-fonte.** O site publicado não
  expõe a história (conteúdo cifrado), mas quem abrir o repositório no GitHub
  lê `content-src/` e `docs/`. Mantenha o repositório privado se o seu plano
  permitir Pages privado, ou peça aos jogadores que não olhem o repositório.
- Os textos de deterioração dos ciclos usam ofuscação simples (não é
  criptografia forte): impedem spoilers acidentais, não um jogador decidido
  a ler o código do site.
- Áudios reais não estão incluídos; o app usa sons procedurais até que os
  arquivos sejam adicionados ([lista](docs/LISTA-DE-AUDIOS.md)).
- Navegadores exigem um toque/clique antes de tocar som.
