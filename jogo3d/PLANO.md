# A Última Noite do Ano — plano do jogo 3D em primeira pessoa

Investigação em primeira pessoa, Godot 4.5. **Primeiro o celular, depois o PC**, com o
mesmo projeto. O protótipo 2D continua em `jogo/` só como referência de regras e textos.

## 1. O que deu errado no protótipo 2D

| Problema | Regra no jogo novo |
|---|---|
| Abria com rádio, mapa, mural, espera e 7 locais de uma vez | **Uma novidade por vez.** Ferramenta só aparece na tela depois de encontrada no mundo |
| Não dizia o que fazer | Sempre há **uma intenção atual**, curta, na voz do protagonista |
| Tempo gasto em botões, com regras invisíveis | Na Parte 1 o tempo só anda com a história. Pressão de relógio entra depois |
| Nove personagens em cena no início | Começa com **uma** pessoa: Beatriz |
| Muito texto | No máximo duas linhas por vez. Mostrar antes de escrever |

**Regra de ouro: o mistério é sobre a história, nunca sobre os controles.**
O jogador pode não saber quem é, onde está nem por que ninguém o vê. Mas sempre sabe
como andar, no que pode tocar e o que está tentando fazer agora.

## 2. Como se joga

| Ação | Celular (deitado) | PC |
|---|---|---|
| Olhar | polegar direito arrasta | mouse |
| Andar | polegar esquerdo, direcional que surge onde ele toca | WASD |
| Tocar/examinar | tocar no objeto, ou no botão que aparece | E ou clique |

- O que dá para usar ganha contorno e nome quando está no centro da visão e perto.
- Quem fica parado uns 20 s recebe uma ajuda; ela fica mais direta a cada vez.
- Mecânicas aprovadas continuam: rotinas (The Sexy Brutale), objetos de perto (Rusty Lake),
  planta com vozes (Unheard), mural que libera diálogos (Obra Dinn). Entram **uma por parte**.

## 3. Parte 1 — a recepção (5 a 8 minutos)

Objetivo que o jogador entende: **fazer Beatriz notar você.**

| # | O que acontece | O que ensina |
|---|---|---|
| 1 | Escuro. Um tique-taque. A sala aparece. "Esse relógio…" | olhar |
| 2 | Chegar perto do relógio atrás do balcão. Ele marca 17h33 | andar |
| 3 | O computador marca 17h40. "Sete minutos." Faróis passam na janela | examinar e comparar |
| 4 | Falar com Beatriz. Ela não reage | ninguém vê você |
| 5 | Tocar na luminária. Ela pisca, e Beatriz levanta os olhos | **só o que é elétrico responde** |
| 6 | Fazer o telefone tocar. Ela atende e ouve chiado. "…De novo, não." | usar a regra de propósito |
| 7 | Vidro quebrando lá fora (17h43). A porta destranca | a Parte 2 começa |

Não revela: quem ligou o regulador, o número 1.847, nem o socorro na 107.93 (ciclo 03).

## 4. Mapa por partes

| Parte | Lugares | Mecânica nova | História |
|---|---|---|---|
| **1** | Recepção | olhar, andar, corrente elétrica | Beatriz sente alguém |
| 2 | Varanda, estacionamento | rotinas e horários | os agentes chegam; as taças |
| 3 | Sala de estar | mural de pistas | a foto e a silhueta a mais |
| 4 | Área de serviço, casa de máquinas | rádio, tempo correndo | Mauro, 22h44, primeiro reinício |
| 5 | Chalé 06 e área dos chalés | planta com vozes | marcas de contagem |
| 6+ | Subsolo | tudo junto | só depois que a mesa jogar |

Cada parte só começa quando a anterior estiver **jogada no celular e aprovada**.

## 5. Desempenho (celular)

- Renderizador Compatibility. Meta: 60 fps em aparelho médio, 30 no mínimo.
- Por ambiente visível: até 120 mil triângulos e 120 chamadas de desenho.
- No máximo 3 luzes em tempo real por ambiente, uma com sombra.
- Texturas até 1024 px, materiais compartilhados. Só o ambiente atual e os vizinhos carregados.

## 6. Quem faz o quê

| Quem | Entrega |
|---|---|
| Modelador 1 | casca do ambiente: paredes, piso, portas, janelas, balcão, luminárias fixas |
| Modelador 2 | objetos que contam a história e personagens provisórios (bola e elipse) |
| Pesquisador | modelos e texturas prontos com licença livre, com registro de origem |
| Som | chuva, motor, zumbidos e chiado por código; prepara as gravações |
| Claude (principal) | controle em 1ª pessoa, interação, roteiro, iluminação, integração, APK |
| Você | direção, história, teste no celular, gravações do Pixabay (`PEDIDOS-DE-AUDIO.md`) |

## 7. Em aberto

1. Nome e passado do protagonista.

Decidido: celular **deitado** (horizontal).
