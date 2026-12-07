#!/usr/bin/env bash
# Desde el terminal de rescate F6: bash /opt/tcw-arcade-os/open_arcade/diagnostico.sh
set -u
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
echo "===== TCW OPEN ARCADE: DIAGNOSTICO SIN MODIFICACIONES ====="
date -Is
id
for game in freedoom1 freedoom2 librequake nzp; do
  echo "---- $game / desde usuario $(id -un) ----"
  bash "$ROOT/lanzar.sh" --check "$game"; rc=$?
  printf 'Comprobación: %s\n' "$rc"
done
for dir in freedoom librequake nzp; do
  echo "---- permisos $dir ----"
  ls -ld "$ROOT/$dir" 2>&1 || true
done
echo '---- últimas 100 líneas de Open Arcade ----'
tail -n 100 "${XDG_STATE_HOME:-$HOME/.local/state}/tcw-arcade/open_arcade.log" 2>&1 || true
echo '---- vídeo y sonido (sin cambiar configuración) ----'
printf 'DISPLAY=%s  SDL_VIDEODRIVER=%s  SDL_AUDIODRIVER=%s\n' "${DISPLAY:-no definido}" "${SDL_VIDEODRIVER:-auto}" "${SDL_AUDIODRIVER:-auto}"
echo '===== FIN ====='
