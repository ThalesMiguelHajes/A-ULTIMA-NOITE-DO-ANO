# Origem dos personagens

**Licença: MIT**, diferente do resto de `externos/` (que é CC0). Pode modificar, redistribuir e usar em app,
grátis ou pago, desde que o texto de `LICENCA-ROCKETBOX.txt` vá junto. No jogo, ele precisa aparecer na tela
de créditos ou de licenças.

Fonte: [Microsoft Rocketbox Avatar Library](https://github.com/microsoft/Microsoft-Rocketbox), commit
`0943055db6ec570bcef9f2c8b41c9e5467c808f9`, baixado em 27/12/2026. Licença lida em `LICENSE.md` do próprio repositório.

Os `.glb` ficam em `modelos/personagens/`. Aqui estão a licença, o script e o ajuste de código.

| Pessoa | Corpo (`Assets/Avatars`) | Feito aqui |
|---|---|---|
| `beatriz` | `Female_Adult_09` | casaco alargado e tingido, gola de lã modelada, olheiras; colar e anel tirados |
| `osvaldo` | `Male_Adult_03` | poncho, boina e cuia; paletó escurecido |
| `livia` | `Medical_Female_02` | jaleco vira casaco mostarda; caneta azul no cabelo, crachá torto; estetoscópio tirado |
| `livia_trabalho` | `Business_Female_04` (mesmo rosto) | conjunto verde-musgo sem risca, mesma caneta e crachá; colar tirado |
| `mauro` | `Construction_Male_02`, cabeça de `Gardener_Male_01` | jaqueta jeans com graxa sobre macacão azul, rádio no cinto; capacete e etiquetas tirados |
| `helena` | `Female_Adult_07` | cicatriz na sobrancelha, câmera instantânea a tiracolo |
| `gustavo` | `Male_Adult_07` | casaco acolchoado e alargado, gorro, caixa de som na mão |
| `kim` | `Male_Adult_10` | jaqueta lisa (listras apagadas), gola rolê, tapa-olho, brincos |
| `kaio` (provisório) | `Male_Adult_20` | moletom laranja, anel |
| `leroy` (provisório) | `Male_Adult_02` | suéter azul, gola larga de lã |
| `caio` (provisório) | `Male_Adult_04` | jaqueta verde; estampa da camiseta apagada |
| `agnes` (provisório) | `Female_Adult_15` | camisa lilás, meia escura; colar tirado |

`animacoes.glb` guarda os clipes de todos (`Assets/Animations`, pastas `all_animations_max_motextr_static` e `_xy`):
`idle_breathe_01/02`, `idle_neutral_02/05`, `idle_move_01`, `idle_look_around_01`, `walk_neutral_01/02`, `walk_slow_01`, `walk_cool_01`,
`gestic_talk_neutral_01`, `gestic_talk_relaxed_01`, `wave_01`, `sit_chair_idle_neutral_01`, `sit_chair_breathe_01`. A lista exata está
em `CLIPES`, no script. `digitar`, `dirigindo` e as mãos e pés dos clipes sentados foram ajustados aqui, assim como o piscar e a boca.

Alterações gerais: menos triângulos, três texturas 2048 em uma 1024, 80 ossos em 57 com nomes em português, passo sem
deslocamento, clipes em laço.

Para refazer: baixe o FBX e as texturas `*_color.tga` de cada corpo e os clipes para uma pasta e rode
`python -I preparar_personagens.py <pasta> <pasta de saída> <pessoa...|animacoes>` (bpy 5.x, numpy, Pillow).
Para mudar uma pessoa, edite a linha dela em `ELENCO`, no topo do script: corpo, cores, volume, peças e clipes.
