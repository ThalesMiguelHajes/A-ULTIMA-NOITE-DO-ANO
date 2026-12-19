# Guia do mestre

> Spoilers. Este documento é só para o mestre e não vai para o site publicado.

## Visão geral

- **Painel do mestre**: feito para o computador (funciona em tela de 1280 px ou
  maior; abaixo de 960 px o menu vira gaveta). Entre com o PIN do mestre.
- **Portal dos jogadores**: feito para celular. Parece o site comum da Pousada
  Vale do Cedro; as ferramentas aparecem conforme você libera.
- **Não há servidor.** Cada celular guarda o próprio progresso. Tudo que muda
  nos celulares chega por **código de evento** ou por **sincronização** gerada
  no painel. O painel mostra o que você *planejou/enviou*, não o que o aparelho
  confirmou.

## Liberar ferramentas individualmente (aba Jogadores)

1. Abra **Controle → Jogadores**. É uma matriz: linhas são ferramentas,
   colunas são os Hóspedes 01–05. A coluna *Todos* marca/desmarca a linha inteira.
2. Abaixo das ferramentas há linhas especiais por jogador: incluir ciclo,
   incluir horário, fitas do gravador, eventos a aplicar, desfecho e modo:
   - **definir** — o celular fica exatamente como a coluna (desmarcado = bloqueado);
   - **somente adicionar** — só libera; nunca remove nada.
3. Clique em **Sincronizar** na coluna do jogador e depois em **Gerar QR, link
   e código**. Entregue de uma destas formas:
   - mostre o **QR** na tela para o jogador apontar a câmera;
   - **copie o link** e mande no grupo/privado (só funciona no perfil dele);
   - **dite o código curto** (`XXXX-XXXX-XXXX`) para ele digitar em *Inserir código*.
4. A coluna passa a mostrar "enviado". Links antigos daquele jogador deixam de
   ter efeito depois que um mais novo é aplicado.

O código curto leva ferramentas e ciclo; o QR/link leva também horário,
fitas, eventos e desfecho.

## Módulos do painel

| Grupo | Módulos |
|---|---|
| Sessão | Visão geral, Cena atual, Linha do tempo, Ciclos |
| Controle | Jogadores, Eventos, Mensagens individuais, Ver como jogador |
| Consulta | História completa, Guia de condução, NPCs, Locais, Evidências, Testes, Anomalias |
| Áudio | Rádio, Gravações, Biblioteca de efeitos (soundboard + sequência REINÍCIO) |
| Mesa | Rolagem de dados, Ameaças e combate, Desfechos, Anotações, Checklist, Configurações |

Barra superior (sempre visível): ciclo, horário narrativo (±5/15/30/60 min),
cena atual, busca (`/`), dados (`Alt+D`) e eventos.

## Fluxo sugerido

1. **Ciclo 01** — chegada às 17h40. Narração da cena *Chegada à pousada*.
   Libere o amigo secreto (`591326`) no jantar.
2. Ao longo dos ciclos, entregue rádio, gravador, câmeras, painel elétrico e
   arquivos conforme as pistas forem encontradas (ver `CODIGOS-DE-EVENTOS.md`).
3. Às 23h59 de cada ciclo, toque a sequência **REINÍCIO** e passe o código do
   próximo ciclo. O portal muda de aparência (deterioração progressiva) e
   mantém ferramentas, fitas e evidências; o temporário (pedidos de serviço de
   quarto, disjuntores, clima) volta ao início.
4. **Final** — código `235959`. Depois de decidido o final, escolha o desfecho
   (A–D) em Jogadores e sincronize, ou libere com `681307`.

## Ver como jogador

Simula um celular dentro do painel, isolado em memória (não altera nada real).
Útil para conferir o que cada jogador vê antes de sincronizar. O botão
*Aplicar planejamento da aba Jogadores* mostra o resultado da sua matriz.

## Rolagens dos jogadores

Os jogadores rolam no próprio celular (gerador criptográfico). Ao usar
*Compartilhar*, o texto contém um marcador que o painel reconhece: cole em
**Rolagem de dados → Importar** para registrar no histórico do mestre.

## Edições e backup

Qualquer texto do painel pode ser editado (lápis). As edições ficam no
navegador do mestre. Faça **Configurações → Exportar progresso (JSON)** antes e
depois da sessão. O PIN do mestre descriptografa o conteúdo no seu navegador;
sem ele, o conteúdo do mestre não é legível no site publicado.

## Problemas comuns

| Sintoma | Solução |
|---|---|
| Som não toca | Clique em qualquer botão do soundboard primeiro (regra dos navegadores). |
| Jogador diz que "não apareceu" | Gere de novo em Jogadores → Sincronizar. Confira se está no perfil certo. |
| "Este código pertence a outro hóspede" | O link/código foi gerado para outra coluna. |
| Celular trocado no meio da sessão | Entrar com o PIN e sincronizar de novo em modo *definir*. |
| Site desatualizado após publicar | Recarregar a página. O cache offline nunca impede atualização do HTML. |
