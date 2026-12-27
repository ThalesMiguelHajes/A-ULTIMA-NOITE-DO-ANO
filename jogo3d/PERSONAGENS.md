# Personagens 3D

Pesquisa de 27/12/2026. **Recomendação:** usar a biblioteca Microsoft Rocketbox (MIT) como base de todo o elenco e
ajustar roupa, cabelo e objetos aqui; deixar a IA que gera 3D só para quem não tiver um corpo parecido.

Prontos em `externos/personagens/`: `beatriz.glb` e `osvaldo.glb`. Origem e licença: `externos/personagens/ORIGEM.md`.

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

## 5. Candidatos na Rocketbox para os próximos

Escolhidos pelas miniaturas, ainda não preparados.

| Pessoa | Corpo | Falta fazer |
|---|---|---|
| Lívia | `Medical_Female_02` | jaleco vira casaco mostarda; tirar o estetoscópio; caneta no cabelo; crachá |
| Helena | `Female_Adult_07` | cicatriz; câmera |
| Mauro | `Construction_Male_02` | tirar o capacete; graxa; rádio no cinto |
| Gustavo | `Male_Adult_07` | engrossar o casaco; gorro; caixa de som |
| Kim | `Male_Adult_09` | encurtar o cabelo; faixa no olho; trocar camiseta por jaqueta, apagar a estampa |
| Agentes sem descrição | esperar a descrição | |

## 6. O que os dois GLB têm

| | Beatriz | Osvaldo |
|---|---|---|
| Triângulos | 5.628 | 5.532 |
| Altura | 1,73 m | 1,82 m com a boina |
| Superfícies / textura | 2 / uma 1024 | 2 / uma 1024 |
| Ossos | 57 | 57 |
| Clipes | `parado` `andar` `falar` `digitar` | `parado` `andar` `falar` `acenar` |
| Passo do clipe `andar` | 1,22 m/s | 0,82 m/s |

Chão em y = 0, frente para +Z. Nó da malha: `corpo`. **`braco` e `cabeca` deixaram de ser nós e viraram ossos**
(`braco_d`, `braco_e`, `cabeca`, `queixo`, `palpebra_d`…), porque agora a malha é uma só. Por isso, trocar o GLB sem
mexer no código deixa Osvaldo sem acenar e Beatriz sem virar o rosto. O ajuste, testado numa cópia do jogo, está em
`externos/personagens/integracao.patch` (`pessoa.gd` e `abertura.gd`).

Limites conhecidos:
- `digitar` foi montado aqui (a biblioteca não tem). As mãos ficam centradas no corpo: mova Beatriz ou o teclado para casarem.
- Na varanda, a barra do poncho ainda deixa ver um pouco da manga quando Osvaldo anda ou fala.
- O passo do jogo é 1,15 m/s; para Osvaldo não patinar, acelere o clipe cerca de 1,4 vez.
- De muito perto, a gola de Beatriz tem uma borda serrilhada e os ombros mostram as arestas.
- Desempenho em celular de verdade não foi medido.
