# Origem dos personagens

**Licença: MIT**, diferente do resto de `externos/` (que é CC0). Pode modificar, redistribuir e usar em app,
grátis ou pago, desde que o texto de `LICENCA-ROCKETBOX.txt` vá junto. No jogo, ele precisa aparecer na tela
de créditos ou de licenças.

Fonte: [Microsoft Rocketbox Avatar Library](https://github.com/microsoft/Microsoft-Rocketbox), commit
`0943055db6ec570bcef9f2c8b41c9e5467c808f9`, baixado em 27/12/2026. Licença lida em `LICENSE.md` do próprio repositório.

| Arquivo | Corpo | Clipes de origem (`Assets/Animations`) |
|---|---|---|
| `beatriz.glb` | `Female_Adult_09` | `f_idle_breathe_01`, `f_walk_neutral_01`, `f_gestic_talk_neutral_01`, `f_sit_table_idle_neutral_01` (base de `digitar`) |
| `osvaldo.glb` | `Male_Adult_03` | `m_idle_breathe_01`, `m_walk_slow_01`, `m_gestic_talk_neutral_01`, `m_wave_01` |

Alterações (tudo em `preparar_personagens.py`): menos triângulos, três texturas 2048 em uma 1024, 80 ossos
em 57 com nomes em português, passo sem deslocamento, clipes em laço. Beatriz: casaco alargado e tingido,
gola alta pintada, colar e anel tirados, olheiras. Osvaldo: poncho, boina e cuia modelados aqui; paletó escurecido.

Para refazer: baixe o FBX e as texturas `*_color.tga` de cada corpo e os clipes para uma pasta e rode
`python -I preparar_personagens.py <pasta> <saida.glb> <beatriz|osvaldo>` (bpy 5.x, numpy, Pillow).
