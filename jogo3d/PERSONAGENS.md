# Personagens 3D

Pesquisa de 27/12/2026. **Recomendação:** usar a biblioteca Microsoft Rocketbox (MIT) como base de todo o elenco e
ajustar roupa, cabelo e objetos aqui; deixar a IA que gera 3D só para quem não tiver um corpo parecido.

O elenco inteiro está em `modelos/personagens/`. **Kaio, Leroy, Caio e Agnes são PROVISÓRIOS**: rosto, cabelo e roupa foram inventados
só para o jogo andar, até o dono descrever cada um. Origem e licença: `externos/personagens/ORIGEM.md`.

## 1. O que o site diz de cada um

Só o que está escrito. `CS` = `content-src/master/`.

| Pessoa | Idade | Aparência escrita | Fonte |
|---|---|---|---|
| Beatriz Ribeiro | 31 | "Olheiras fundas, suéter largo, notebook sempre aberto." | `CS/world.ts` |
| Lívia Martins | 24 | "Uniforme verde-musgo da pousada, crachá torto, cabelo preso com caneta." **Outra fonte:** "casaco amarelo mostarda" (caneta azul e crachá entre os objetos da cena) | `CS/world.ts`; `CS/narrative/timeline.ts` e `jogo/data/noite.json` |
| Osvaldo Ribeiro | 63 | "Poncho, boina, cuia de chimarrão sempre à mão." Também: usa chapéu (sacode ao entrar); "Chaves no cinto, botas sujas de barro." | `CS/world.ts`; `CS/narrative/timeline.ts`; `jogo/data/noite.json` |
| Mauro Becker | 47 | "Jaqueta jeans com graxa, receptor portátil modificado no cinto, caderno de frequências." **Outra fonte:** "homem de macacão azul" | `CS/world.ts`; `CS/narrative/timeline.ts` |
| Helena Duarte | 34 | "Cabelos castanhos presos, cicatriz na sobrancelha, câmera instantânea a tiracolo." | `CS/world.ts` |
| Gustavo Nogueira | 28 | "Alto, casaco grosso demais, gorro, sempre com a caixa de som." | `CS/world.ts` |
| Kim Min-ho | 27 | "Homem coreano, de porte esguio e atlético, cabelo preto desalinhado e brincos discretos. Usa uma faixa cobrindo um dos olhos, onde tem uma cicatriz. Na viagem: blusa escura de gola alta, jaqueta quente e impermeável, calça resistente e botas, com uma camada extra para o frio da noite." | `CS/narrative/characters.ts` |
| Kaio Alencar Salles | 22 | não descrito. Objeto: "Anel do falecido avô." | `CS/narrative/characters.ts` |
| Leroy Zuch | 23 | não descrito. Objeto: guitarra Stratocaster | `CS/narrative/characters.ts` |
| Caio Henrique Dos Santos | não descrito | não descrito. Objeto: Tamagotchi rosa | `CS/narrative/characters.ts` |
| Agnes Andrade | não descrito | não descrito. Objeto: "Amuleto sagrado." | `CS/narrative/characters.ts` |
| Renato Vilar, Cecília Brandão | não descrito | não descrito (só aparecem em foto antiga; há um macacão com o crachá "R. VILAR") | `CS/narrative/environments-b.ts` |
| O Último Instante (manifestação) | não se aplica | "Corpo com movimentos em velocidades diferentes, partes envelhecidas, sombras atrasadas e uma espiral escura no lugar do rosto." | `CS/session.ts` |

**Para o dono decidir**
- Lívia: uniforme verde-musgo ou casaco mostarda? Dá para usar os dois: casaco na chegada, uniforme lá dentro.
- Mauro: jaqueta jeans ou macacão azul? Também dá para usar os dois juntos.
- Kaio, Leroy, Caio e Agnes: cada amigo precisa dizer como o seu personagem é. Kim: qual olho a faixa cobre?
- Em Beatriz, a cor do suéter, a calça, o cabelo e a gola são escolha de produção, assim como as cores de Osvaldo.

## 2. Modelos prontos

"Repo" = pode ficar neste repositório público. "App" = pode ir no aplicativo grátis.

| Fonte | Licença | Repo | App | O que tem | Conta |
|---|---|---|---|---|---|
| **Microsoft Rocketbox** | MIT, lida no repositório | sim, com o texto da licença | sim, com o texto nos créditos | 115 pessoas realistas de roupa comum; 7 a 9 mil triângulos nos que medi; 80 ossos, rosto incluído; cerca de 470 clipes (parado, andar, sentar, falar, acenar, porta, guarda-chuva) | não |
| MakeHuman / MPFB2 | corpo e peles CC0; programa GPL; pacotes de roupa CC0 ou CC-BY, um a um | sim | sim | gera qualquer pessoa: 13 mil faces no corpo e 53 ossos no teste; sem clipes; roupa e cabelo em pacotes | não |
| Quaternius (Universal Base, Women, Men, Animation Library) | CC0 | sim | sim | estilizado; cerca de 13 mil triângulos no Universal Base; mais de 120 clipes na Library | não |
| Kenney | CC0 | sim | sim | bonecos simples; não é realista | não |
| Mixamo | grátis em jogos, mas não se podem distribuir os arquivos soltos | **não** | sim | cerca de 65 ossos, muitos clipes, rig automático | Adobe |
| Fab | varia; a licença padrão proíbe redistribuir o arquivo solto | **não** | sim | muito realista, pesado | Epic |
| Sketchfab | por modelo | só CC0 ou CC-BY | idem | qualidade irregular | sim |
| Blender Studio | CC-BY 4.0 salvo aviso | sim, com crédito | sim, com crédito | personagens de filme, pesados e estilizados | varia |
| Ready Player Me | fechado em 31/01/2026 | não | não | | |
| Poly Haven | CC0 | | | não tem pessoas | |

Mixamo, Fab, Ready Player Me: vi por busca e fóruns, porque as páginas oficiais recusaram o acesso ou estão fora do ar.
Poly Pizza e itch.io recusam acesso automático: não consultados. No OpenGameArt e no Sketchfab a busca não devolveu nada útil.

## 3. IA grátis: de imagem para 3D

| Serviço | Grátis | Licença do resultado grátis | Esqueleto | Celular |
|---|---|---|---|---|
| **TRELLIS.2** (Microsoft, no Hugging Face) | 5 min de GPU por dia com conta grátis, 2 min sem conta | código e modelo MIT; melhor licença do grupo | não | navegador |
| **Meshy** | 100 créditos por mês, até 10 downloads, só do modelo 6 Lite (10 créditos cada) | CC-BY 4.0: precisa de crédito; o modelo é público | sim, para humanoides, sem custo | app e navegador |
| Tripo | cerca de 200 créditos por mês | os textos deles se contradizem: termos dizem domínio público, blog diz CC-BY, tabela de preços diz "sem uso comercial" | existe; não confirmei no plano grátis | app e navegador |
| Hunyuan3D (Tencent) | 20 por dia no site (notícias de 2025) | **evitar**: a licença do modelo 2.1 não vale na União Europeia, no Reino Unido e na Coreia do Sul, e um app de loja chega lá | não confirmei | navegador |
| Rodin / Hyper3D | prévia grátis; baixar custa créditos | "uso livre" só nos planos pagos | não consta | navegador |
| Stable Fast 3D | Hugging Face, mesma cota | grátis até US$ 1 milhão de receita por ano | não | navegador |
| InstantMesh | Hugging Face, mesma cota | Apache 2.0; mais antigo e menos detalhado | não | navegador |
| Copilot 3D | encerrado em 29/09/2026, segundo um concorrente | | | |

Nenhum foi testado: todos pedem conta ou envio de imagem. O rosto e as mãos são o ponto fraco habitual desse tipo de
ferramenta. Caminho sugerido, se for preciso: imagem, depois TRELLIS.2, e o GLB volta para cá para
reduzir e receber o esqueleto e os clipes da Rocketbox (ainda não testado).

## 4. Textos para gerar imagem

Só com o que está descrito. O que está entre colchetes é livre: escolha ou apague. Acrescente ao fim de cada um:

> Corpo inteiro, em pé, de frente, braços um pouco abertos e afastados do corpo, mãos vazias e visíveis, expressão
> neutra. Fundo cinza liso, luz suave e uniforme, sem sombra no chão. Personagem fictício, semirrealista, para
> jogo. Sem texto, sem logotipo.

- **Beatriz:** mulher de 31 anos, olheiras fundas, ar cansado e reservado, suéter largo [ameixa], [calça escura].
- **Lívia (chegada):** mulher de 24 anos, cabelo preso com uma caneta azul, casaco amarelo-mostarda, crachá torto.
- **Lívia (trabalho):** mulher de 24 anos, cabelo preso com uma caneta azul, uniforme verde-musgo de recepcionista, crachá torto sem texto legível.
- **Osvaldo:** homem de 63 anos, tranquilo e gentil, poncho de lã, boina, molho de chaves no cinto, botas sujas de barro. (A cuia entra depois, como peça separada.)
- **Mauro:** homem de 47 anos, desconfiado, jaqueta jeans manchada de graxa [sobre macacão azul], receptor de rádio portátil preso no cinto.
- **Helena:** mulher de 34 anos, extrovertida, cabelos castanhos presos, cicatriz na sobrancelha, [roupa de frio]. (Câmera instantânea: peça separada.)
- **Gustavo:** homem de 28 anos, alto, brincalhão, casaco grosso demais, gorro. (Caixa de som: peça separada.)
- **Kim:** homem coreano de 27 anos, esguio e atlético, cabelo preto desalinhado, brincos discretos, faixa cobrindo um dos olhos, blusa escura de gola alta, jaqueta quente impermeável, calça resistente e botas.
- **Kaio (22), Leroy (23), Caio, Agnes:** sem descrição; não gerar antes de perguntar a eles.

## 5. O elenco no jogo

| Pessoa | Altura | Triângulos (perto) | a 7 m | a 20 m | GLB | Como reconhecer de longe |
|---|---|---|---|---|---|---|
| `beatriz` | 1,74 m | 4.867 | 2.335 | 1.161 | 1,6 MB | casaco cor de ameixa |
| `osvaldo` | 1,82 m com a boina | 4.371 | 2.111 | 1.055 | 1,7 MB | poncho marrom, boina |
| `livia` | 1,68 m | 4.909 | 2.891 | 1.391 | 1,5 MB | casaco mostarda |
| `livia_trabalho` | 1,68 m | 4.860 | 2.656 | 1.244 | 1,3 MB | conjunto verde-musgo |
| `mauro` | 1,76 m | 4.430 | 2.192 | 1.046 | 1,7 MB | jeans claro sobre azul |
| `helena` | 1,71 m | 4.937 | 3.055 | 1.531 | 1,6 MB | jaqueta cor de couro, câmera |
| `gustavo` | 1,92 m | 4.471 | 2.631 | 1.315 | 1,5 MB | casaco azul acolchoado, gorro |
| `kim` | 1,79 m | 4.644 | 2.556 | 1.428 | 1,0 MB | jaqueta escura, tapa-olho |
| `kaio` **provisório** | 1,79 m | 4.681 | 3.023 | 1.511 | 1,2 MB | moletom laranja |
| `leroy` **provisório** | 1,86 m | 4.732 | 2.632 | 1.224 | 1,4 MB | suéter azul, gola de lã |
| `caio` **provisório** | 1,79 m | 4.736 | 3.152 | 1.510 | 1,5 MB | jaqueta verde, cabelo volumoso |
| `agnes` **provisória** | 1,65 m | 4.681 | 2.643 | 1.187 | 1,6 MB | camisa lilás, cabelo comprido |

As contagens a distância são do LOD automático do Godot (tela 1280×720, câmera de 70 graus): ele funciona com esqueleto, então não há
versões `_longe`. Cada pessoa tem uma textura 1024 e duas superfícies (Kaio, uma). Contagens já com cabelo e objetos.

**Clipes.** Estão só em `animacoes.glb`; `scripts/elenco.gd` diz qual cada pessoa usa. Todos têm `parado` (sete versões), `andar`, `falar` e
`sentado`; os agentes têm também `sentado_carro`; Kaio, `dirigindo`; Osvaldo, `acenar`; Beatriz, `digitar`.
- Sentados: origem no chão, sob o centro do assento, olhando +Z, com o assento a 0,45 m. No carro o piso é quase na altura do banco, por
  isso há `sentado_carro`: mesma origem, joelhos no alto. Posição: ponto do lugar menos 0,45 m em Y.
- `digitar`: teclado 0,36 m à frente da pessoa, com o topo das teclas a 1,11 m do chão. Com o computador em (1,25; -1,12) girado 155 graus,
  Beatriz fica em (1,53; 0; -1,61) olhando para (1,107; 0; -0,70).

**Trocar uma pessoa.** Edite a linha dela na tabela `ELENCO`, no topo de `externos/personagens/preparar_personagens.py`. O olho do Kim muda
em `('tapa_olho', dict(lado='d'))`: `'d'` ou `'e'`.

Limites conhecidos:
- Escolhas de produção, não do site: todas as cores que a tabela da seção 1 não cita, os sapatos e a barba do Mauro.
- O Kim ainda não mostra a cicatriz (fica sob o tapa-olho) e o Mauro não leva o caderno de frequências.
- De muito perto, os ombros do poncho e o alto da cabeça mostram arestas, e o punho de Beatriz tem uma falha pequena.
- Gustavo segura a caixa de som em todos os clipes, inclusive sentado.
- Desempenho em celular de verdade não foi medido.
