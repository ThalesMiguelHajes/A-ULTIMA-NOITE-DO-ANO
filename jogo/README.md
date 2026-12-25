# Jogo — A Última Noite do Ano (Godot 4.5, celular na vertical)

Protótipo do jogo de celular. O design está em [DESIGN.md](DESIGN.md).
Esta pasta **não faz parte do site**: o GitHub Pages continua publicando só o
portal da mesa (o workflow roda apenas na `main` e ignora `jogo/`).

## Abrir e jogar

1. Instale o [Godot 4.5](https://godotengine.org/download) (versão padrão, não a .NET).
2. No Godot: **Importar** → escolha `jogo/project.godot` → **Executar** (F5).
   A janela abre em formato de celular em pé.

## O que já funciona (tudo com placeholder)

- Relógio de 17h40 a 23h59. Cada ação gasta minutos; às 23h59 a noite recomeça.
- 7 locais, rotinas dos NPCs e dos agentes, eventos com horário.
- **Registros**: o que você descobre sobrevive ao reinício (save em `user://registros.json`).
- **Rastros**: luz (disjuntores) e rádio (96.45). Duas rotas para salvar o Mauro às 22h44.
- **Rádio** (botão na barra de baixo): dial FM de 88.00 a 108.00, girado arrastando o dedo
  na régua (com inércia) ou nos botões −0.1 / −0.01 / +0.01 / +0.1. Fora de estação, chiado;
  a ~0.05 de uma estação, a transcrição (com letras faltando nas bordas da faixa). Girar não
  custa tempo; parar numa estação faz você **escutar**, e a primeira escuta de cada estação
  na noite custa 2 min e pode dar registros. Nenhuma estação aparece marcada no dial: o
  segredo é descobrir o número (o caderno de Mauro dá a 96.45; a voz na 96.45 dá a 101.37).
  "Transmitir" só aparece quando há algo a transmitir naquela frequência, hora e local.
- **Mapa** (botão na barra de baixo): os locais e as ligações; tocar num vizinho viaja até
  ele (o custo em minutos aparece na linha). Os outros ficam esmaecidos.
- Personagens são bola (cabeça) + elipse (corpo), desenhados em código.

## Onde mexer

| Quero mudar… | Arquivo |
|---|---|
| Textos, locais, horários, rotinas, pistas, ações | `data/noite.json` |
| Regras do loop (tempo, eventos, save) | `scripts/game.gd` |
| Tela e botões | `scripts/main.gd` |
| Tela do rádio (dial, sinal, transmitir) | `scripts/radio.gd` |
| Tela do mapa | `scripts/mapa.gd` |
| Desenho da cena e dos personagens | `scripts/scene_view.gd` |

### Formato de `data/noite.json`
- `acoes[]`: `local`, `rotulo`, `custo` (min), `de`/`ate` (janela), `requer` (registros),
  `npc_presente`/`npc_ausente`, `texto`, `da` (registros ganhos), `define` (flags da noite).
  Com `ferramenta` (hoje só `"radio"`, junto de `frequencia`, ex. `"96.45"`), a ação **não**
  vira botão no local: só a ferramenta a dispara (`Game.radio_transmit(freq)`).
- `radio`: `faixa` ([mín, máx] em MHz), `inicio`, `tolerancia` (MHz), `custo` (min da 1ª
  escuta de cada estação na noite), `quase` (texto quando se está perto de uma estação),
  `estatica[]` (textos de chiado) e `estacoes[]`: `id`, `frequencia`, `local` (`*` = em todo
  lugar), `de`/`ate` opcionais, `requer` opcional, `titulo`, `texto`, `da`. Se duas estações
  têm a mesma frequência, vale a primeira cujas condições batem (ponha a mais específica antes).
- `mapa`: posição de cada local no quadro do mapa, `[x, y]` de 0 a 1.
- `eventos[]`: `hora`, `local` (`*` = em todo lugar), `texto`, `longe` (o que se ouve de longe),
  `da`, `define`, `fim`, e `variantes[]` com `se: <flag>`, que substituem o texto e os efeitos.

## Testes

```bash
godot --headless --path jogo -s res://tests/simular.gd
```
Joga várias noites sozinho (aprender e ouvir o rádio → salvar Mauro pela luz → salvar pelo
rádio, transmitindo na 96.45 → frequência errada → sem `r-caderno`/`r-aviso`) e confere as regras.

API do rádio em `scripts/game.gd`: `radio_peek(freq)` (o que se ouve, sem efeito),
`radio_tune(freq)` (escuta: custo e registros na 1ª vez), `radio_transmit_action(freq)` e
`radio_transmit(freq) -> bool`.

Prints de tela (precisa de tela ou Xvfb):
```bash
godot --path jogo -- --captura=/pasta/de/saida
```

## Celular

- **Android:** Editor → *Gerenciar modelos de exportação* → baixar; configurar o SDK Android
  em *Configurações do editor*; *Projeto → Exportar → Android*. Para o presente, um APK de debug serve.
- **iPhone:** só com Mac e conta de desenvolvedor da Apple.
