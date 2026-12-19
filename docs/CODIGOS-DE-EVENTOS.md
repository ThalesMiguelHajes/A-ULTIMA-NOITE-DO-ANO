# Códigos de eventos

> Documento do mestre. Não é publicado no site (a pasta `docs/` não entra no build).

Os jogadores digitam o código em **Inserir código**, ou abrem o link
`<endereço-do-site>/#/evento/<código>` (o painel do mestre gera o QR Code de
cada um em **Eventos**). Códigos são idempotentes: usar duas vezes não duplica
nada. Um link aberto antes do login fica guardado e é aplicado logo após o
login. O conteúdo de cada evento é criptografado com o próprio código — sem o
código, o site não sabe o que ele faz.

| Código | Evento | Ciclo sugerido | Efeito |
|---|---|---|---|
| `847291` | Desbloquear rádio | 01–02 | Libera o módulo Rádio com todas as frequências ativas. |
| `193704` | Desbloquear gravador | 02 | Libera o Gravador com as fitas 01 e 02. |
| `228461` | Desbloquear câmeras | 02–03 | Libera o CFTV, incluindo a lista de 1.847 registros. |
| `614820` | Desbloquear arquivos administrativos | 03 | Libera os arquivos administrativos (planta antiga, contas de energia, escritura). |
| `307184` | Desbloquear painel elétrico | 02–03 | Libera o painel elétrico (1000 W). |
| `591326` | Desbloquear amigo secreto | 01 | Libera o amigo secreto (resultado fixo e circular). |
| `175940` | Ativar ciclo 02 | 02 | Portal entra no Ciclo 02 (relógio 7 min atrasado, reserva duplicada, mensagens repetidas). |
| `831572` | Ativar ciclo 03 | 03 | Ciclo 03: fotos alteradas, mensagens do futuro, temperaturas impossíveis. Libera fita 04 se o gravador estiver ativo. |
| `492016` | Ativar ciclo 04 | 04 | Ciclo 04: sinais de abandono, avisos antigos, caminhos adicionais no mapa. Libera fita 06. |
| `760328` | Ativar ciclo 05 | 05 | Ciclo 05: portal parcialmente corrompido, relógios presos em 23h59. |
| `235959` | Ativar manifestação final | Final | Interface final (Morte + Energia). Revela estação subterrânea e câmara central no mapa. |
| `578231` | Primeira mensagem individual | 02 | Mensagem individual 1 (diferente para cada jogador). |
| `904167` | Segunda mensagem individual | 03 | Mensagem individual 2. |
| `362805` | Terceira mensagem individual | 04–05 | Mensagem individual 3. |
| `441892` | Desbloquear arquivos científicos | 04 | Libera arquivos científicos, fitas 03 e 05 e ativa o registro secreto do painel elétrico (Subsolo + Câmeras + Rádio). |
| `681307` | Liberar desfecho | Final | Libera a tela de desfecho. Escolha o desfecho (A/B/C/D) na aba Jogadores e envie o link de sincronização. |

## Liberação individual (sem código fixo)

Na aba **Jogadores** do painel do mestre, marque as ferramentas de cada jogador
e clique em **Sincronizar** na coluna dele. São gerados:

- **QR Code / link** `#/sync/<token>` — leva ferramentas, ciclo, horário,
  fitas, eventos e desfecho;
- **Código curto** `XXXX-XXXX-XXXX` — para ditar em voz alta; leva ferramentas
  e ciclo. Aceita minúsculas e confunde O/0 e I/L/1 a favor do jogador.

Os dois só funcionam no perfil daquele jogador e têm número de sequência:
um link antigo não desfaz um mais novo.
