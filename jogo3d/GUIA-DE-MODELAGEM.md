# Guia de modelagem

Tudo é gerado por **script** (`ferramentas/blender/*.py`, módulo `bpy`) para poder ser refeito.
Saída em GLB. Visual: pousada serrana de madeira, baixo polígono com proporções realistas,
cantos levemente chanfrados, um pouco gasta. Nada copiado de outro jogo.

## Convenções
- 1 unidade = 1 metro. Coordenadas abaixo são do **Godot** (X direita, Y cima, Z para o sul).
  No Blender: `x = X`, `y = -Z`, `z = Y`. Exportar com `export_yup=True, export_apply=True`.
- Frente do objeto olha para **+Z** no Godot (**-Y** no Blender).
- Origem: no chão, centro da base. Objetos de parede: centro da face de trás.
  Portas e gavetas: origem na dobradiça ou no trilho. Partes móveis são objetos separados.
- Nomes em minúsculas, sem acento nem espaço. Transformações aplicadas, normais para fora.
- Colisão: caixas simples com nome terminado em `-convcolonly`.
- UV em escala de metro (1 UV = 1 m) nas superfícies grandes, para as texturas se repetirem.

## Materiais (use exatamente estes nomes; o jogo troca pelo material final)
`mat_madeira_escura`, `mat_madeira_clara`, `mat_piso`, `mat_parede`, `mat_teto`, `mat_metal_escuro`,
`mat_latao`, `mat_vidro`, `mat_papel`, `mat_plastico_bege`, `mat_ceramica`, `mat_tecido`,
`mat_planta`, `mat_tela` (emissivo), `mat_lampada` (emissivo), `mat_preto`.
Cor própria de personagem ou objeto: `mat_cor_<nome>`. Dê sempre uma cor base plausível.

## Limites de triângulos
Casca inteira 15 mil · balcão 3 mil · objeto de destaque 5 mil · objeto pequeno 1,5 mil · personagem 3 mil.

## Recepção: 8 × 6 m, pé-direito 2,9 m
Interior: X de -4 a 4, Z de -3 (norte) a 3 (sul). Origem no centro do piso.

| Elemento | Posição (X, Y, Z) | Medida (L × A × P) |
|---|---|---|
| Porta da varanda (sul) | -2,2 · 0 · 3 | vão 1,0 × 2,15 |
| Janela (sul) | 1,4 · peitoril 0,9 · 3 | 2,2 × 1,2 |
| Porta dupla da sala de estar (oeste) | -4 · 0 · 0,4 | vão 1,4 × 2,2 |
| Porta do escritório (norte) | -3,1 · 0 · -3 | vão 0,9 × 2,1 |
| Porta do salão (leste) | 4 · 0 · 2,0 | vão 0,9 × 2,1 |
| Balcão (frente para o sul) | 0,4 · 0 · -1,1 | 3,6 × 1,08 × 0,65 |
| Lustre de ferro | 0 · 2,9 · 0,6 | diâmetro 0,8 |
| Relógio de pêndulo (parede norte) | 0,4 · centro 1,9 · -3 | 0,42 × 1,25 × 0,2 |
| Quadro de chaves (parede norte) | 1,75 · centro 1,65 · -3 | 0,8 × 0,6 × 0,05 |
| Mapa turístico (parede leste) | 4 · centro 1,55 · 0,2 | 0,9 × 0,65 |
| Banco (leste) | 3,65 · 0 · 0,2 | 1,4 × 0,85 × 0,5 |
| Sobre o balcão (Y = 1,08; Z ≈ -1,1) | luminária X -0,35 · telefone -0,85 · livro 0,35 · computador 1,25 · caneca 1,85 · flores -1,2 | |

Parede com 0,15 m para **fora** do interior.
