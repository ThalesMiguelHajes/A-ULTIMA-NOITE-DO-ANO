# A Última Noite do Ano — plano do jogo 3D

História com escolhas, ações rápidas e exploração em primeira pessoa. Godot 4.8, celular **deitado**
primeiro, depois PC. O protótipo 2D em `jogo/` fica só como referência de textos.

## 1. Os pilares

1. **O que você faz muda a noite.** Escolhas na fala, ações rápidas e onde você está na hora certa.
   As pessoas lembram, e a noite tem vários finais (referência: Detroit: Become Human).
2. **Sensação de mundo aberto.** Entre as cenas você anda por onde quiser. As cenas acontecem com ou
   sem você: não há seta nem lista de objetivos, só gente chamando e mensagens no grupo.
3. **Na primeira noite você é a sexta pessoa do grupo. Depois, não.** Às 23h59 todos morrem, a noite
   recomeça, e ninguém mais sabe quem você é. Só você lembra.
4. **As pistas são o progresso.** O que você descobriu numa noite serve na seguinte.

### Como a primeira noite é feita

- `dados/noite1.txt` é o roteiro inteiro, com as escolhas. Dá para editar em qualquer editor de texto;
  as regras de escrita estão no começo do arquivo.
- `scripts/cenas.gd` mostra falas, escolhas e ações rápidas. `scripts/noite1.gd` diz quando cada cena
  começa, onde as pessoas ficam e o que cada `@ ação` faz. `scripts/fluxo.gd` é o diagrama do fim.
- Você digita o nome no celular, no carro. Ele só aparece escrito: numa dublagem, as falas usam "você".
- Quem joga nunca é tratado como homem nem como mulher.

## 2. O que Hollow Knight empresta

| Lá | Aqui |
|---|---|
| Mapa em branco; só preenche o que se explorou | O app Mapa mostra só lugares visitados. A planta de cada área é achada no mundo |
| Bancos salvam | **Tomadas:** carregar o celular salva o jogo, com a hora. O recomeço também salva |
| Habilidades abrem caminhos já vistos | Ver a tabela abaixo |
| Atalhos abertos pelo outro lado | Portas destrancadas por dentro ficam abertas para sempre |
| Personagens contam pouco, espalhados | Contatos: para falar com alguém, é preciso **achar o número** |
| Ninguém explica a história | Nem aqui. Ela está nos objetos, nas conversas e nas mensagens |

| Habilidade | Onde se ganha | O que abre |
|---|---|---|
| **Faísca** | primeira coisa elétrica que você toca | luzes, telefones, campainhas; chamar a atenção de alguém |
| **Lanterna** | bateria nova, na recepção (gaveta de perdidos) | trilha, depósito, subsolo |
| **Sintonia** | rádio de Mauro | ouvir vozes por frequência; portas com trava de sinal |
| **Eco** | sala de estar, depois da foto | ver o que aconteceu num lugar em outra noite |

## 3. O tempo

A noite vai **das 17h40 às 23h59 em 28 minutos reais** de relógio (faixa pedida: 25 a 30).
Um minuto do jogo dura cerca de 4,4 segundos. O relógio espera durante as conversas com escolha, e
algumas cenas (jantar, árvore) adiantam a hora. Com o celular aberto ele continua correndo.

- As pessoas seguem suas rotinas e os acontecimentos têm hora: estar no lugar certo é escolha sua.
- Luz e clima mudam aos poucos: entardecer, noite, tempestade (21h30), sem energia (22h43).
- **Às 23h59 a noite recomeça** e você está de novo no último banco do carro. A partir da segunda
  vez, a abertura é curta e pode ser pulada.

| Fica entre as noites | Volta ao início |
|---|---|
| pistas, conclusões, contatos, mapa, habilidades, atalhos, seu histórico de mensagens | pessoas, objetos, portas comuns, e o que as pessoas acreditam sobre você |

## 4. O celular

Abre a qualquer momento, por cima do jogo. O tempo continua correndo.
- **Mensagens:** contatos e grupos. Você escolhe o que mandar entre assuntos que **conhece**;
  pista nova vira assunto novo. Se a pessoa estiver por perto, dá para vê-la ler.
- **Pistas:** o que você examinou. Ligue duas para tirar uma conclusão; conclusão abre assunto,
  caminho ou lugar. O app nunca diz quantas faltam.
- **Mapa:** só o que você já andou.
- **Lanterna.** Depois: rádio e câmera.

## 5. Abertura: no carro (cerca de 2 minutos e meio)

Você está no **último banco** do carro dos agentes, na chuva. Pode olhar em volta desde o começo.
1. Os cinco conversam. Kim vira para trás e fala com você. O seu celular toca: Helena pergunta o
   nome para a lista da reserva.
2. Uma pinha bate no teto. Um cachorro atravessa a estrada, e o isqueiro de Kim voa.
3. O portão, Osvaldo acenando, 17h40. O controle é seu.

Da segunda noite em diante é curta, pode ser pulada, e termina em "Desceu todo mundo?" "**Cinco**.
Todo mundo."

## 6. Mapa do mundo

Medidas em `MUNDO.md`. Construção por trechos, e cada trecho entra jogável:

| Trecho | Lugares | Novidade |
|---|---|---|
| **1** | carro, portão, estacionamento, varanda, recepção | celular, pistas, primeira tomada, a noite que recomeça |
| 2 | sala de estar, salão, cozinha, escritório | Eco; as pessoas e suas rotinas |
| 3 | área de serviço, depósito, casa de máquinas | Sintonia; Mauro |
| 4 | área dos chalés, chalés 01 a 06, sala de jogos | histórias pessoais |
| 5 | trilha, lago, antena, construção interditada | noite fechada; atalhos entre pontas do mapa |
| 6+ | subsolo | só depois que a mesa jogar |

Lugar ainda não construído fica fechado por algo do mundo (trancado, alagado, escuro), nunca por
parede invisível com aviso.

## 7. Regras com a mesa

- Não contradizer o que foi narrado (`content-src/master/narrative/`).
- Não revelar antes de a mesa jogar: quem ligou o regulador, os 1.847, o socorro na 107.93.

## 8. Desempenho (celular)

Renderizador Compatibility. Meta 60 fps em aparelho médio, 30 no mínimo. Até 120 mil triângulos
e 120 desenhos visíveis. 3 luzes em tempo real por ambiente. Sombra das luzes internas só no PC. A neblina limita a
visão a uns 45 m: é clima e é economia.

## 9. Quem faz o quê

Modelagem do ambiente, modelagem de objetos e personagens, modelagem do exterior, pesquisa de
modelos livres, celular (código) e Claude principal (mundo, abertura, integração, APK).
Você: direção, história, teste, gravações do Pixabay (`PEDIDOS-DE-AUDIO.md`).

## 10. Em aberto

O passado do protagonista. O que as escolhas mudam da segunda noite em diante.
