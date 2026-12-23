#!/usr/bin/env bash
# Roteamento de audio do RPG para o Discord (PipeWire + pactl). Idempotente.
# Uso: audio-discord.sh            monta tudo (pula o que ja existe) e move os apps
#      audio-discord.sh --mover    so reencaminha os apps
#      audio-discord.sh --desligar descarrega os modulos do RPG
set -euo pipefail

HEADSET_WANT="alsa_output.usb-C-Media_Electronics_Inc._Redragon_Gaming_Headset_999-00.analog-stereo"
MIC_WANT="alsa_input.usb-C-Media_Electronics_Inc._Redragon_Gaming_Headset_999-00.mono-fallback"
LAT=30

sink_existe()   { pactl list short sinks   | awk '{print $2}' | grep -qxF "$1"; }
source_existe() { pactl list short sources | awk '{print $2}' | grep -qxF "$1"; }

if sink_existe "$HEADSET_WANT"; then HEADSET="$HEADSET_WANT"; else
  HEADSET="$(pactl get-default-sink)"; echo "Headset nao encontrado; usando saida padrao: $HEADSET"; fi
if source_existe "$MIC_WANT"; then MIC="$MIC_WANT"; else
  MIC="$(pactl get-default-source)"; echo "Microfone nao encontrado; usando entrada padrao: $MIC"; fi

# IDs dos modulos do RPG (null-sink, loopback e remap-source ligados aos nossos nomes)
modulos_rpg() {
  pactl list short modules | awk -F'\t' '
    ($2=="module-null-sink" && $3 ~ /sink_name=(trilha_rpg|mix_discord)( |$)/) ||
    ($2=="module-loopback" && $3 ~ /source=trilha_rpg\.monitor|sink=mix_discord( |$)/) ||
    ($2=="module-remap-source" && $3 ~ /source_name=microfone_rpg( |$)/) {print $1}'
}

loopback_existe() { # $1=source $2=sink
  pactl list short modules | awk -F'\t' -v s="source=$1" -v k="sink=$2" '
    $2=="module-loopback" { n=split($3,a," "); fs=0; fk=0
      for(i=1;i<=n;i++){ if(a[i]==s) fs=1; if(a[i]==k) fk=1 }
      if(fs&&fk) found=1 } END{exit !found}'
}

montar() {
  if sink_existe trilha_rpg; then echo "Trilha_RPG ja existe."; else
    pactl load-module module-null-sink sink_name=trilha_rpg sink_properties=device.description=Trilha_RPG >/dev/null
    echo "Criada saida Trilha_RPG."; fi
  if sink_existe mix_discord; then echo "Mix_Discord ja existe."; else
    pactl load-module module-null-sink sink_name=mix_discord sink_properties=device.description=Mix_Discord >/dev/null
    echo "Criada saida Mix_Discord."; fi
  local par src dst
  for par in "trilha_rpg.monitor|$HEADSET" "trilha_rpg.monitor|mix_discord" "$MIC|mix_discord"; do
    src="${par%%|*}"; dst="${par#*|}"
    if loopback_existe "$src" "$dst"; then echo "Loopback $src -> $dst ja existe."; else
      pactl load-module module-loopback source="$src" sink="$dst" latency_msec=$LAT >/dev/null
      echo "Criado loopback $src -> $dst."; fi
  done
  if source_existe microfone_rpg; then echo "Microfone_RPG ja existe."; else
    pactl load-module module-remap-source master=mix_discord.monitor source_name=microfone_rpg \
      source_properties=device.description=Microfone_RPG >/dev/null
    echo "Criado microfone virtual Microfone_RPG."; fi
}

# Lista "id<TAB>application.name<TAB>media.name" de cada sink-input
sink_inputs() {
  pactl list sink-inputs | awk '
    /^Sink Input #/ { if(id!="") print id"\t"app"\t"med; id=substr($3,2); app=""; med="" }
    /application\.name = / { v=$0; sub(/.*= "/,"",v); sub(/"$/,"",v); app=v }
    /media\.name = / { v=$0; sub(/.*= "/,"",v); sub(/"$/,"",v); med=v }
    END { if(id!="") print id"\t"app"\t"med }'
}

mover() {
  if ! sink_existe trilha_rpg; then echo "Trilha_RPG nao existe; rode sem --mover primeiro."; return 1; fi
  local id app med l n=0
  while IFS=$'\t' read -r id app med; do
    [[ -z "$id" ]] && continue
    l="${app,,}"
    if [[ "$l" == *"webrtc voiceengine"* || "$l" == *discord* ]]; then
      pactl move-sink-input "$id" "$HEADSET" && echo "Discord (#$id) -> headset."; n=$((n+1))
    elif [[ "${app,,}" =~ spotify|brave|chromium|chrome|firefox ]]; then
      pactl move-sink-input "$id" trilha_rpg && echo "$app (#$id) -> Trilha_RPG."; n=$((n+1))
    fi
  done < <(sink_inputs)
  [[ $n -eq 0 ]] && echo "Nenhum app para mover."
  return 0
}

desligar() {
  local ids id
  ids="$(modulos_rpg | sort -rn)"   # ordem reversa: loopbacks/remap antes dos null-sinks
  if [[ -z "$ids" ]]; then echo "Nada para desligar."; return 0; fi
  for id in $ids; do pactl unload-module "$id" && echo "Modulo $id descarregado."; done
  echo "Roteamento do RPG desligado."
}

case "${1:-}" in
  "") montar; mover; echo "Pronto. No Discord use Microfone_RPG como entrada." ;;
  --mover) mover ;;
  --desligar) desligar ;;
  -h|--help) sed -n '2,5p' "$0" ;;
  *) echo "Opcao desconhecida: $1 (use --mover, --desligar ou --help)"; exit 2 ;;
esac
