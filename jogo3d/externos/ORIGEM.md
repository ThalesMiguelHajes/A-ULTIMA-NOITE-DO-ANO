# Origem dos arquivos externos

Tudo aqui e em `jogo3d/texturas/`, menos a pasta `personagens/` (**MIT**, veja `personagens/ORIGEM.md`), é **CC0 1.0** (domínio público): pode modificar, redistribuir e usar
comercialmente, sem crédito obrigatório. Licenças lidas nas páginas das fontes em 27/12/2026:
[Poly Haven](https://polyhaven.com/license) (vale para todo o acervo, e cada página repete CC0) e
OpenGameArt (campo "License(s)" de cada página). Todos os arquivos foram baixados em 27/12/2026.

Os GLB são refeitos por `preparar_externos.py` e as texturas por `preparar_texturas.py`, a partir dos originais.
Alterações comuns a todos os modelos: menos triângulos, texturas reduzidas, origem e escala ajustadas,
caixa de colisão (`-convcolonly`) nos que ficam no chão e atrapalham a passagem.

## Texturas

`cor.jpg`, `normal.jpg` (OpenGL, Y+), `rugosidade.jpg`, 1024 px. O veio e as tábuas correm no sentido **U**.
Como a UV do guia é 1 UV = 1 m, no Godot use `uv1_scale = 1 / metros`.

| Material | Original | Autor | Cobre (real) | Escala `uv1` | Alteração |
|---|---|---|---|---|---|
| `mat_madeira_escura` | [Dark Wood](https://polyhaven.com/a/dark_wood) | Dario Barresi, Dimitrios Savva, Rico Cilliers | 2,0 m | 0,5 | menos vermelha |
| `mat_madeira_clara` | [Plywood](https://polyhaven.com/a/plywood) | Rob Tuytel | 0,5 m | 2 (ou 1 em peça grande) | mais clara e quente |
| `mat_piso` | [Wood Floor Worn](https://polyhaven.com/a/wood_floor_worn) | Dimitrios Savva | 2,0 m | 0,5 | mais escura, menos saturada |
| `mat_parede` | [Plastered Wall](https://polyhaven.com/a/plastered_wall) | Amal Kumar | 2,0 m | 0,5 | mais clara e quente |
| `mat_teto` | [Hinoki Planks](https://polyhaven.com/a/hinoki_planks) | Charlotte Baglioni | 1,89 m | 0,53 | mais escura |
| `mat_tecido` | [Poly Wool Herringbone](https://polyhaven.com/a/poly_wool_herringbone) | colormass, Rico Cilliers | 0,27 m | 3,7 (ou 1,85 se cintilar) | cinza tingido de vinho; esticada 2% para ficar quadrada |
| `mat_cascalho` | [Floor Pebbles 01](https://polyhaven.com/a/floor_pebbles_01) | Rob Tuytel | 2,4 m | — | mais escura e cinza |
| `mat_terra` | [Brown Mud 03](https://polyhaven.com/a/brown_mud_03) | Rob Tuytel | 2,2 m | — | mais quente |
| `mat_grama` | [Forrest Ground 01](https://polyhaven.com/a/forrest_ground_01) | Rob Tuytel | 2,6 m | — | cor ajustada |
| `mat_cor_telha` | [Ceramic Roof 01](https://polyhaven.com/a/ceramic_roof_01) | Rob Tuytel | 3,5 m | — | cor ajustada |

`folhagem.png` (1024 px, com recorte) é o atlas de folhas da mata, das araucárias, do capim e das hortênsias. É montado por
`ferramentas/blender/obj_folhagem_textura.py` com ramos tirados das texturas CC0 já listadas abaixo em `arbustos` (Yughues),
`samambaias_chao` (Fern 02) e `araucaria` (Fir Tree 01), recoloridos; capim, flor e folha de hortênsia são desenho nosso.

## Modelos

| Arquivo | Original | Autor | Alteração específica |
|---|---|---|---|
| `poltrona` | [Modern Arm Chair 01](https://polyhaven.com/a/modern_arm_chair_01) | Vibrant Nordic | couro preto virou marrom gasto |
| `cadeira_balanco` | [Rockingchair 01](https://polyhaven.com/a/Rockingchair_01) | Jorge Camacho | |
| `mesa_canto` | [Side Table 01](https://polyhaven.com/a/side_table_01) | James Ray Cock | material trocado por `mat_madeira_escura` |
| `bau` | [Wooden Crate 01](https://polyhaven.com/a/wooden_crate_01) | James Ray Cock | |
| `mala` | [Vintage Suitcase](https://polyhaven.com/a/vintage_suitcase) | Maximilian Schuster | só a mala sem adesivos |
| `caixa_papelao` | [Cardboard Box 01](https://polyhaven.com/a/cardboard_box_01) | Rahul Chaudhary | |
| `livros` | [Book Encyclopedia Set 01](https://polyhaven.com/a/book_encyclopedia_set_01) | John Malcolm | 9 volumes; a lombada diz "Encyclopedia" |
| `cesto_vime` | [Wicker Basket 01](https://polyhaven.com/a/wicker_basket_01) | Kuutti Siitonen | |
| `galochas` | [Rubber Boots](https://polyhaven.com/a/rubber_boots) | L | só o par limpo; etiqueta fictícia apagada |
| `quadro_paisagem` | [Fancy Picture Frame 01](https://polyhaven.com/a/fancy_picture_frame_01) | Rob Tuytel, Rico Cilliers | |
| `moldura` | [Hanging Picture Frame 02](https://polyhaven.com/a/hanging_picture_frame_02) | James Ray Cock | sem foto nem vidro; a imagem vai em `mat_papel`, UV de 0 a 1 |
| `vaso_samambaia` | [Planter Pot Clay](https://polyhaven.com/a/planter_pot_clay) + [Fern 02](https://polyhaven.com/a/fern_02) | Amal Kumar; Rob Tuytel, Rico Cilliers | montagem e tampa de terra |
| `vaso_folhagem` | [Planter Pot Clay](https://polyhaven.com/a/planter_pot_clay) + [Anthurium Botany 01](https://polyhaven.com/a/anthurium_botany_01) | Amal Kumar; Rob Tuytel, Rico Cilliers | montagem e tampa de terra |
| `cabideiro` | `coatRackStanding`, do [Furniture Kit](https://opengameart.org/content/furniture-kit) | Kenney | proporção, cantos chanfrados, `mat_madeira_escura` |
| `tapete` | `rugRectangle`, do [Furniture Kit](https://opengameart.org/content/furniture-kit) | Kenney | 2,2 × 1,4 m, `mat_tecido` |
| `guarda_chuva_fechado`, `guarda_chuva_aberto` | [Umbrella](https://opengameart.org/content/umbrella-1) (`Umbrella_Big`) | loafbrr_1 | cores lisas no lugar das texturas de 2K |
| `luminaria_tartaruga` | [Industrial Wall Lamp](https://polyhaven.com/a/industrial_wall_lamp) | Kuutti Siitonen | vidro virou `mat_lampada` |
| `arandela_ferro` | [Street Lamp 02](https://polyhaven.com/a/street_lamp_02) | Josh Dean | reduzida a 60% (1 m de altura) |
| `poste_ferro` | [Street Lamp 01](https://polyhaven.com/a/street_lamp_01) | Josh Dean | |
| `carro` | `car_02`, do [3D Vehicles Pack](https://opengameart.org/content/3d-vehicles-pack) | mehrasaur | o original não tem material; proporção e pintura novas |
| `caminhonete` | `pickup truck`, de [Vehicles](https://opengameart.org/content/vehicles-0) | RayB2 | proporção, chanfros, cor vermelha, grade e faróis redondos |
| `carro_coberto` | [Covered Car](https://polyhaven.com/a/covered_car) | MP | |
| `cerca` | [Basic Wooden Fence](https://opengameart.org/content/basic-wooden-fence), textura [Weathered Planks](https://polyhaven.com/a/weathered_planks) | WeaponGuy; Dimitrios Savva, Dario Barresi | altura, chanfros e textura nova; módulo de 4 m |
| `pedras` | [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) | Kless Gyzen | 6 pedras separadas (`pedra_a` a `pedra_f`) |
| `arbustos` | [Bushes](https://opengameart.org/content/bushes), 01 e 05 | Yughues | 2 objetos; o primeiro foi clareado |
| `samambaias_chao` | [Fern 02](https://polyhaven.com/a/fern_02) | Rob Tuytel, Rico Cilliers | 4 objetos separados |
| `araucaria`, `pinheiro` | texturas de [Fir Tree 01](https://polyhaven.com/a/fir_tree_01) (galhos) e [Pine Tree 01](https://polyhaven.com/a/pine_tree_01) (casca) | Rob Tuytel, Rico Cilliers | **geometria nossa**, gerada pelo script; do original só as texturas |

### Uso no Godot
- `mat_ext_*` tem textura própria e não deve ser trocado. Os outros nomes seguem o guia.
- `mat_farol`, `mat_lanterna` e `mat_lampada` são separados para poderem acender.
- `pedras`, `arbustos` e `samambaias_chao` trazem vários objetos lado a lado: use cada nó separadamente.
- `quadro_paisagem`, `moldura`, `luminaria_tartaruga` e `arandela_ferro` têm origem no centro da face de trás.

## Lista para as partes 3 a 5 (nada baixado)

| Para | Página | Licença | Observação |
|---|---|---|---|
| Lareira | [Fireplace (WeaponGuy)](https://opengameart.org/content/fireplace-0) | CC0 | pedra, simples; melhor só como base |
| Lareira | [Fireplace (Gladius)](https://opengameart.org/content/fireplace) | **CC-BY 3.0** | 370 triângulos; crédito exigido: "Fireplace, de Gladius (gladius.s), opengameart.org/content/fireplace, CC-BY 3.0", com aviso das mudanças |
| Aquecedor a lenha | [Scandinavian Masonry Heater](https://polyhaven.com/a/scandinavian_masonry_heater) | CC0 | 9,3 mil; alternativa à lareira |
| Sofá | [Sofa 01](https://polyhaven.com/a/Sofa_01) | CC0 | 4,1 mil; tecido claro, madeira entalhada |
| Sofá | [Sofa 02](https://polyhaven.com/a/sofa_02) | CC0 | 2,7 mil; couro preto capitonê, recolorir como a poltrona |
| Sofá | [Sofa 03](https://polyhaven.com/a/sofa_03) | CC0 | 8 mil; o mais "casa de avó", reduzir |
| Espelho | [Ornate Mirror 01](https://polyhaven.com/a/ornate_mirror_01) | CC0 | 14 mil; reduzir. O reflexo é outro problema no celular |
| Gerador | [Portable Generator](https://polyhaven.com/a/portable_generator) | CC0 | 26 mil; reduzir e apagar o texto "EN2500" |
| Quadro elétrico | [Power Box 01](https://polyhaven.com/a/power_box_01) | CC0 | 21 mil; porta abre, disjuntores visíveis |
| Quadro elétrico externo | [Utility Box 01](https://polyhaven.com/a/utility_box_01) | CC0 | 4,4 mil; avisos em inglês |
| Móveis com lençol | não encontrado em CC0 | | fazer no Blender: simular um pano sobre `poltrona`, `mesa_canto` e um sofá |

A lareira de pedra que melhor combina ([Fieldstone Fireplace](https://opengameart.org/content/fieldstone-fireplace), de ulf) é
CC-BY-SA 3.0: obriga a manter a mesma licença no que derivar dela. Melhor não usar.

As texturas `mat_madeira_escura`, `mat_madeira_clara`, `mat_piso` e `mat_teto` foram giradas 90° (`ferramentas/girar_veio.py`).
