# A Última Noite do Ano — plano do jogo 3D

Exploração e investigação em primeira pessoa. Godot 4.5, celular **deitado** primeiro, depois PC.
O protótipo 2D em `jogo/` fica só como referência de textos.

## 1. Os pilares

1. **Mundo aberto e conectado, como em Hollow Knight.** Vá para onde quiser, na hora que quiser.
   Sem missão na tela, sem seta, sem "próximo objetivo", sem ajuda que aparece sozinha.
2. **O mundo é quem ensina.** Som, luz, portas entreabertas e gente conversando chamam atenção.
   A tela só mostra os controles, uma vez, até a pessoa usá-los.
3. **O celular é a sua voz.** Ninguém vê nem ouve você, mas o que é elétrico o sente:
   as mensagens chegam.
4. **As pistas são o progresso.** Quem entende a pousada vai mais longe nela.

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

A noite tem **duração fixa: das 17h40 às 23h59 em 28 minutos reais** (faixa pedida: 25 a 30).
Um minuto do jogo dura cerca de 4,4 segundos. O relógio **corre sempre**, igual para todos,
inclusive com o celular aberto. Só para no menu de pausa. Não dá para adiantar nem voltar.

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

## 5. Abertura: no carro (cerca de 1 minuto e meio)

Você está no **último banco** do carro dos agentes, na chuva. Pode olhar em volta desde o começo.
1. Cinco pessoas conversam na frente. "Essa pousada é no meio do nada." "Nem sinal pega aqui." E então o **seu**
   celular vibra: "Reserva confirmada: **6 hóspedes**".
2. O rádio falha três vezes. Uma pinha bate no teto. Um cachorro atravessa a estrada.
3. O portão com as duas lanternas. Osvaldo acena da varanda. Duas vezes.
4. O carro para. 17h40. Alguém pergunta: "Desceu todo mundo?" "**Cinco**. Todo mundo."
5. As portas batem e eles entram. Título. O controle é seu.

Ninguém nunca explica. Quem prestar atenção percebe que nenhum deles falou com você.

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
e 120 desenhos visíveis. 3 luzes em tempo real por ambiente, uma com sombra. A neblina limita a
visão a uns 45 m: é clima e é economia.

## 9. Quem faz o quê

Modelagem do ambiente, modelagem de objetos e personagens, modelagem do exterior, pesquisa de
modelos livres, celular (código) e Claude principal (mundo, abertura, integração, APK).
Você: direção, história, teste, gravações do Pixabay (`PEDIDOS-DE-AUDIO.md`).

## 10. Em aberto

Nome e passado do protagonista.
