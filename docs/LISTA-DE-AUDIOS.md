# Lista de áudios

Todos os áudios são **opcionais**. Quando um arquivo não existe, o app gera um
*placeholder procedural* (estática, chuva, bipes etc.) e o build mostra apenas
um aviso. Para trocar, coloque o arquivo com **exatamente** o nome abaixo e
rode `npm run build` (ou só faça push — o workflow faz o build).

Formato recomendado: MP3 ou OGG, 128–192 kbps, mono para rádio/fitas,
estéreo para ambientes. Loops devem ter início e fim contínuos.
Os arquivos ficam em `public/assets/audio/<pasta>/`.

O mestre também pode importar um áudio local pelo Soundboard (vale só para
aquela aba do navegador, sem upload).

## Rádio (`public/assets/audio/radio/`)

| Frequência | Arquivo | Conteúdo |
|---|---|---|
| 87.90 | `radio-8790.mp3` | Música regional |
| 89.30 | `radio-8930.mp3` | Programa de rádio local |
| 91.70 | `radio-9170.mp3` | Previsão meteorológica repetida |
| 93.50 | `radio-9350.mp3` | Música instrumental antiga |
| 95.20 | `radio-9520.mp3` | Locutor esportivo |
| 96.45 | `radio-9645.mp3` | Comunicação da manutenção |
| 98.10 | `radio-9810.mp3` | Propaganda da pousada |
| 99.90 | `radio-9990.mp3` | Música com falhas |
| 101.37 | `radio-10137.mp3` | Registro científico |
| 102.60 | `radio-10260.mp3` | Sons da própria pousada |
| 105.50 | `radio-10550.mp3` | Música ambiente |
| 106.66 | `radio-10666.mp3` | Contagem regressiva |
| 107.93 | `radio-10793.mp3` | Pedido de socorro de Lívia |

## Fitas do gravador (`public/assets/audio/recordings/`)

| Fita | Arquivo | Título |
|---|---|---|
| fita-01 | `fita-01.mp3` | Teste de receptor |
| fita-02 | `fita-02.mp3` | Lívia — 19/12 |
| fita-03 | `fita-03.mp3` | Registro P-2 |
| fita-04 | `fita-04.mp3` | Sem etiqueta |
| fita-05 | `fita-05.mp3` | Emergência |
| fita-06 | `fita-06.mp3` | Lívia — para vocês |

Gravação anual de Lívia e Beatriz (dezembro de 2024), tocada pelo mestre na
biblioteca de efeitos e no acontecimento do ciclo 04: `recordings/memoria-2024.mp3`.

## Soundboard do mestre (`public/assets/audio/`)

| Som | Arquivo |
|---|---|
| Chuva fina | `ambience/chuva-fina.mp3` |
| Chuva forte | `ambience/chuva-forte.mp3` |
| Motor de carro | `ambience/motor-carro.mp3` |
| Limpador de para-brisa | `ambience/limpador.mp3` |
| Lareira | `ambience/lareira.mp3` |
| Conversas de fundo | `ambience/conversas.mp3` |
| Vento | `ambience/vento.mp3` |
| Floresta | `ambience/floresta.mp3` |
| Tempestade | `ambience/tempestade.mp3` |
| Instalação subterrânea | `ambience/subterraneo.mp3` |
| Gerador | `ambience/gerador.mp3` |
| Zumbido elétrico | `ambience/zumbido.mp3` |
| Pinha caindo sobre o carro | `effects/pinha.mp3` |
| Taças quebrando | `effects/tacas.mp3` |
| Telefone tocando | `effects/telefone.mp3` |
| Interferência de rádio | `effects/interferencia.mp3` |
| Queda de energia | `effects/queda-energia.mp3` |
| Trovão | `effects/trovao.mp3` |
| Passos | `effects/passos.mp3` |
| Porta metálica | `effects/porta-metalica.mp3` |
| Relógio | `effects/relogio.mp3` |
| Batimento cardíaco | `effects/coracao.mp3` |
| Grito | `effects/grito.mp3` |
| Lâmpadas estourando | `effects/lampadas.mp3` |
| Reinício temporal | `effects/reinicio.mp3` |
