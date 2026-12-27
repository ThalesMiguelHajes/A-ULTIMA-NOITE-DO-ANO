# Origem dos sons

Todos em OGG Vorbis, 44,1 kHz. **Ninguém ouviu estes arquivos ainda**: foram conferidos só por
medição e espectrograma (`ferramentas/som/conferir.py`).

## Definitivos, sintetizados para o jogo

Feitos do zero por `ferramentas/som/sintetizar.py`, com semente fixa. Sem material de terceiros.

| Arquivo | O que é |
|---|---|
| `ambiente_sala.ogg` | laço, estéreo. Ar grave, vento na estrutura, seis estalos fracos de madeira |
| `chuva_interior.ogg` | laço, estéreo. Chuva no telhado de madeira, gotas próximas, calha pingando à direita |
| `carro_chega.ogg` | mono. Diesel no cascalho: reduz aos 3,0 s, para aos 7,6 s, desliga aos 10,2 s |
| `corrente_zumbido.ogg` | laço, mono. Rede de 60 Hz com latejar lento |
| `luminaria_falha.ogg` | mono. Luz acesa em: 0,00–0,07 · 0,13–0,17 · 0,31–0,58 · 0,63–0,66 · 0,70–0,74 · 0,97–1,42 s |
| `telefone_chiado.ogg` | laço, mono. Estática com voz sem palavras, mais perto aos 5 s e aos 12 s |
| `examinar.ogg` | mono. Toque curto na madeira |
| `ideia.ogg` | mono. Duas notas abafadas |

## Provisórios: serão trocados por gravações escolhidas no Pixabay

Feitos por `ferramentas/som/provisorios.py PASTA_DAS_FONTES`. Tudo CC0, com a licença lida na página de origem.

| Arquivo | Fonte | Autor | Licença | Alterações |
|---|---|---|---|---|
| `relogio_tique.ogg` **provisório, será trocado** | [Ticking clock.](https://opengameart.org/content/ticking-clock), `ticks.zip`, tick1 | bart | CC0 | corte, menos agudos, ressonância de caixa |
| `relogio_taque.ogg` **provisório, será trocado** | o mesmo arquivo | bart | CC0 | idem, mais lento e grave |
| `telefone_toque.ogg` **provisório, será trocado** | sintetizado | — | — | toca 1 s e ressoa; repetir a cada 5 s |
| `telefone_atende.ogg` **provisório, será trocado** | sintetizado | — | — | — |
| `telefone_desliga.ogg` **provisório, será trocado** | sintetizado | — | — | — |
| `vidro_quebra.ogg` **provisório, será trocado** | [75 CC0 breaking / falling / hit sfx](https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx) (`breaking_06`, `falling_02`) e [Glass Break](https://opengameart.org/content/glass-break) | rubberduck; Till Behrend, enviado por TinyWorlds | CC0 | três quedas somadas, abafadas, com eco |
| `porta_destranca.ogg` **provisório, será trocado** | [100 CC0 metal and wood SFX](https://opengameart.org/content/100-cc0-metal-and-wood-sfx), `lock_open_01` | rubberduck | CC0 | corte, mono, volume |
| `porta_abre.ogg` **provisório, será trocado** | [100 CC0 SFX](https://opengameart.org/content/100-cc0-sfx), `door_01` | rubberduck | CC0 | corte, mono, volume |
| `passos_madeira_1.ogg` a `_4.ogg` **provisórios, serão trocados** | [100 CC0 SFX #2](https://opengameart.org/content/100-cc0-sfx-2), `footstep_wood_01` a `_04` | rubberduck | CC0 | corte, mono, abafados |

Para refazer, cada pacote precisa estar extraído na pasta que `provisorios.py` procura:
`relogio_bart/x`, `quebra75/x`, `vidro_tiny`, `madeira100/x`, `rubber100/x`, `rubber100b/x`.

## Trocar um provisório

Rode em `ferramentas/som/`, com os pacotes de `requisitos.txt`. Mantenha o nome do arquivo e o volume:

| Arquivo | Opções |
|---|---|
| `relogio_tique`, `relogio_taque` | `--mono --lufs -30`, uma batida em cada arquivo |
| `telefone_toque` | `--mono --lufs -18 --fade 250` |
| `telefone_atende` / `telefone_desliga` | `--mono --lufs -26` / `--mono --lufs -24` |
| `vidro_quebra` | `--mono --lufs -23 --abafar 1900 --fade 250` |
| `porta_destranca` / `porta_abre` | `--mono --lufs -23` / `--mono --lufs -24 --fade 150` |
| `passos_madeira_N` | `--mono --lufs -33 --abafar 1400 --fade 80` |

    python preparar.py baixado.mp3 ../../sons/porta_abre.ogg --inicio 1.2 --fim 4 --mono --lufs -24 --fade 150

Depois, troque a linha da tabela pelo link da página, autor e licença do Pixabay (que não é CC0).

## No Godot

O laço não vem ligado do arquivo. Ligue no código, `stream.loop = true`, em `ambiente_sala`,
`chuva_interior`, `corrente_zumbido` e `telefone_chiado`.
