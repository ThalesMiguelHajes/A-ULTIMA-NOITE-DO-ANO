# A Última Noite do Ano — Documento de design (v0)

> Jogo de celular, **na vertical**, feito em **Godot 4.5**. Presente para o grupo da mesa.
> Equipe: você + Claude. Este documento é vivo: tudo marcado com **[decidir]** está aberto.

---

## 1. Conceito em uma frase

Você é **a silhueta a mais na fotografia**: alguém que ficou preso na noite de
19 de dezembro muito antes de os agentes despertarem, fora de fase com o mundo,
e que só consegue tocar a realidade pelo que é **magnético ou elétrico**.

## 2. O protagonista

**Nome:** [decidir]. **Gênero e aparência:** [decidir], mas no jogo ele quase não aparece:
é uma silhueta.

**Quem é (proposta, compatível com o canônico):**
- Um hóspede que estava na pousada na **noite original** e foi pego pelo regulador
  no instante em que Beatriz o ligou. Ele não morreu nem reiniciou como os outros:
  ficou **sete minutos fora de fase**.
- Há **1.847 noites** ele vive o intervalo das 17h40 às 23h59. Quase ninguém o vê.
  Ele aparece em reflexos, fotos e gravações, e às vezes ocupa um **lugar extra à mesa**.
- Ele não lembra mais o próprio nome. Recuperá-lo é o fio pessoal do jogo. [decidir:
  ligação com Lívia, Beatriz ou o Projeto Pêndulo?]

**Por que a lore já comporta isso:**
| Já está na mesa | No jogo |
|---|---|
| E03: a foto ganha uma **silhueta distante, perto da janela** (ciclo 02) | É ele |
| Ciclo 02: **lugar extra à mesa** | É ele |
| E01: relógio da recepção **sete minutos atrasado** | É o "fuso" dele, e ele só ouve esse relógio direito |
| "Registros magnéticos sobrevivem" | É a única forma de ele agir no mundo, e o save do jogo |

> ⚠ Regra: o jogo **não contradiz** o que foi narrado (`campaign.ts`). O protagonista
> fica nas frestas: ele explica coisas estranhas, mas não muda o que os agentes viveram.

## 3. Os agentes como NPCs

Kaio, Leroy, Caio, Agnes e Kim chegam de carro às 17h40, toda noite. Para o
protagonista, são **os primeiros em 1.847 noites que começam a lembrar**. É a
esperança dele.
- Eles seguem as rotinas dos ciclos **narrados na mesa** (01, 02, 03…).
- O jogador pode **ajudá-los** com rastros: uma frequência no rádio, uma fita, uma mensagem no portal.
- Os ciclos 04 e 05 e o final canônico entram **depois** que a mesa jogar.
- Os momentos reais da mesa aparecem: as taças da Lívia, o amigo secreto verdadeiro,
  "Você voltou", o "Vai ficar tudo bem" do Gustavo.

## 4. Loop de jogo

```
17h40 ─ chega o carro ─ explorar/observar ─ deixar rastros ─ eventos ─ 23h59 ─ RECOMEÇA
                                     ↑                                          │
                                     └──── os REGISTROS (conhecimento) ficam ───┘
```

- **Tempo:** cada ação gasta minutos de jogo. Andar entre locais custa de 3 a 10 min, observar
  10 min e esperar 15 min. Uma noite dura de 15 a 25 minutos reais.
- **Onde e quando:** NPCs e agentes seguem as rotinas (`investigation.ts → routines`).
  Estar no lugar certo, na hora certa, é o puzzle principal.
- **Registros:** o que você descobre vai para o caderno magnético e **sobrevive** ao reinício.
  Saber algo destrava ações novas ("agora eu sei a frequência", "sei o horário do Mauro").
- **Rastros (o verbo central):** você não fala com ninguém. Você age pelo que é magnético e elétrico:
  | Ferramenta | O que faz | Já existe no app web? |
  |---|---|---|
  | **Rádio** | transmitir ou sintonizar uma frequência que alguém vai ouvir | sim (`features/radio`) |
  | **Gravador / fitas** | deixar uma fita gravada num lugar | sim (`features/recorder`) |
  | **Portal da pousada** | mandar uma mensagem que aparece no celular de alguém | sim (mensagens do jogador) |
  | **Painel elétrico** | piscar luzes, cortar um circuito, chamar atenção | sim (`features/electrical`) |
  | **CFTV** | ver os outros locais e as noites anteriores | sim (`features/cameras`) |
- **Ameaça:** o Último Instante também está fora do tempo, e é o único que **vê você**.
  Às 23h06, 23h31 e 23h50, os eventos viram tensão: ficar na luz (a névoa recua com luz),
  esconder-se ou correr. Ele não mata; ele **apaga registros**.

## 5. Estrutura

| Ato | Noites do protagonista | O que acontece |
|---|---|---|
| Prólogo | noite 1.847 | Tutorial. Tudo igual a sempre, até o carro dos agentes chegar |
| Ato 1 | ciclo 01 dos agentes | Aprender os rastros. Objetivo: alguém notar você |
| Ato 2 | ciclo 02 | A foto, o lugar à mesa. Tentar salvar o Mauro (22h43–22h44) |
| Ato 3 | ciclo 03 | "Exibindo 9 de 1.847 registros." Lívia sente você |
| Ato 4–5 | depois da mesa | Arquivo científico, a fita E20 e o final |

**Finais:** os quatro da mesa (A, B, C e D) vistos de fora, mais um do protagonista:
ele recupera o nome e sai do tempo… ou fica. [decidir]

## 6. Tela (vertical, 1080 × 1920 de referência)

```
┌──────────────────────────┐
│ 21h07   ciclo 02   ▮▮▮▯  │  ← relógio, ciclo, deterioração
├──────────────────────────┤
│                          │
│     CENA 2D DO LOCAL     │  ← ilustração + pontos tocáveis
│   (silhuetas dos NPCs)   │
│                          │
├──────────────────────────┤
│ texto / narração         │
│ [Observar] [Esperar]     │  ← ações do local
│ [Ir para…]               │
├──────────────────────────┤
│ Mapa Rádio Fita Registros│  ← barra de ferramentas
└──────────────────────────┘
```
Tudo cabe no polegar. Toque simples, sem gestos difíceis.

## 7. Estilo

- **2D minimalista e sombrio:** fundos em poucas cores (azul-noite, âmbar das luzes,
  verde do CFTV), personagens como **silhuetas**, chuva constante e granulação de fita VHS.
- A pousada **envelhece** a cada ciclo, como no portal web.
- Fontes do portal: EB Garamond, Special Elite e Caveat.
- **Áudio:** chuva, estática e relógio. As fitas e o rádio reaproveitam os áudios do repositório.

## 8. Tecnologia

- **Godot 4.5**, GDScript, exportação para **Android** (APK e AAB) e iOS se der.
- Retrato travado (`window/handheld/orientation = portrait`).
- **Conteúdo em JSON** (`jogo/data/`), gerado a partir de `content-src/` sempre que possível,
  para a mesa e o jogo não divergirem.
- **Save local** (`user://registros.json`): os registros e o número da noite.
- O site (GitHub Pages) **não é tocado**: o jogo vive só em `jogo/`, na branch `jogo-mobile`.

## 9. Primeiro marco: fatia vertical

Uma noite completa, jogável do começo ao fim:
- [ ] 6 locais: estacionamento, recepção, sala de estar, casa de máquinas, área de serviço e Chalé 06
- [ ] Lívia, Beatriz, Mauro e Osvaldo com rotinas, e os agentes chegando
- [ ] Rádio e portal como rastros
- [ ] Objetivo: avisar alguém a tempo e **evitar o sumiço do Mauro às 22h44**
- [ ] 23h59: reinício com os registros guardados
- [ ] Rodando num celular Android de verdade

**Protótipo atual** (`jogo/`): o loop de tempo, os locais, as rotinas, os registros persistentes e o reinício.
Arte e rastros ainda são provisórios.

## 10. Decisões em aberto

1. Nome e passado do protagonista
2. Data de entrega do presente
3. Final próprio do protagonista
4. Se cada amigo ganha uma cena dedicada ao personagem dele (sugestão: sim)
5. Arte: só SVG/código, ou você vai desenhar ou gerar algumas imagens?
