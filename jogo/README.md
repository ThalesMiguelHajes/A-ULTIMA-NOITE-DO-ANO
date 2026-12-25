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
- Personagens são bola (cabeça) + elipse (corpo), desenhados em código.

## Onde mexer

| Quero mudar… | Arquivo |
|---|---|
| Textos, locais, horários, rotinas, pistas, ações | `data/noite.json` |
| Regras do loop (tempo, eventos, save) | `scripts/game.gd` |
| Tela e botões | `scripts/main.gd` |
| Desenho da cena e dos personagens | `scripts/scene_view.gd` |

### Formato de `data/noite.json`
- `acoes[]`: `local`, `rotulo`, `custo` (min), `de`/`ate` (janela), `requer` (registros),
  `npc_presente`/`npc_ausente`, `texto`, `da` (registros ganhos), `define` (flags da noite).
- `eventos[]`: `hora`, `local` (`*` = em todo lugar), `texto`, `longe` (o que se ouve de longe),
  `da`, `define`, `fim`, e `variantes[]` com `se: <flag>`, que substituem o texto e os efeitos.

## Testes

```bash
godot --headless --path jogo -s res://tests/simular.gd
```
Joga três noites sozinho (aprender → salvar Mauro pela luz → salvar pelo rádio) e confere as regras.

Prints de tela (precisa de tela ou Xvfb):
```bash
godot --path jogo -- --captura=/pasta/de/saida
```

## Celular

- **Android:** Editor → *Gerenciar modelos de exportação* → baixar; configurar o SDK Android
  em *Configurações do editor*; *Projeto → Exportar → Android*. Para o presente, um APK de debug serve.
- **iPhone:** só com Mac e conta de desenvolvedor da Apple.
