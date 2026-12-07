#!/usr/bin/env bash
# OPEN ARCADE: tres releases oficiales, SuperTux, Freedoom 1/2,
# Frozen Bubble, LibreQuake, NZ:P, Powermanga y T-Crisis4. Maelstrom excluido.
# Ninguna selección de resolución global, ningún fallback a paquetes Debian.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
check=0
if [[ "${1:-}" == '--check' ]]; then check=1; shift; fi
id="${1:-}"
case "$id" in taisei|opentyrian|openomf|supertux|freedoom1|freedoom2|frozen_bubble|librequake|nzp|powermanga|tcrisis4) ;; *) echo "OPEN ARCADE: ID desconocido: $id" >&2; exit 2 ;; esac
# Resolver ejecutables del paquete Debian y de las releases oficiales.
resolve_game() {
  local x
  for x in "$@"; do if [[ -x "$x" ]]; then printf '%s' "$x"; return 0; fi; done
  return 1
}
cmd=()
case "$id" in
 taisei|opentyrian|openomf)
    bundle="$ROOT/bundles/$id"
    run="$bundle/run.sh"
    origin="$bundle/ORIGEN.json"
    if [[ ! -x "$run" || ! -s "$origin" ]]; then
      if (( check )); then exit 1; fi
      echo "OPEN ARCADE: falta integración oficial de $id (ejecutar el constructor completo)" >&2
      exit 21
    fi
    cmd=("$run") ;;
 tcrisis4)
    basedir="$ROOT/tcrisis4"
    run="$basedir/run.sh"
    if [[ -x "$run" && -x "$basedir/tc4-tribute3" && -s "$basedir/ORIGEN.json" \
          && -s "$basedir/data/fonts/Font-01.ttf" && -s "$basedir/data/visuals/T-C-4-Logo.png" ]]; then
      cmd=("$run")
    fi ;;
 powermanga)
    bin="$(resolve_game /usr/games/powermanga /usr/bin/powermanga || :)"
    if [[ -n "$bin" ]]; then cmd=("$bin" --fullscreen); fi ;;
 frozen_bubble)
    bin="$(resolve_game /usr/games/frozen-bubble /usr/bin/frozen-bubble || :)"
    if [[ -n "$bin" ]]; then cmd=("$bin" --fullscreen); fi ;;
 librequake)
    bin="$(resolve_game /usr/games/quakespasm /usr/bin/quakespasm || :)"
    basedir="$ROOT/librequake"
    if [[ -n "$bin" && -s "$basedir/id1/pak0.pak" && -s "$basedir/id1/pak1.pak" && -s "$basedir/ORIGEN.json" ]]; then
      cmd=("$bin" -basedir "$basedir" -fullscreen)
    fi ;;
 nzp)
    run="$ROOT/nzp/run.sh"
    if [[ -x "$run" && -s "$ROOT/nzp/nzp/progs.dat" && -s "$ROOT/nzp/ORIGEN.json" ]]; then
      cmd=("$run")
    fi ;;
 supertux)
    bin="$(resolve_game /usr/games/supertux2 /usr/bin/supertux2 || :)"
    if [[ -n "$bin" ]]; then cmd=("$bin" --fullscreen); fi ;;
 freedoom1|freedoom2)
    bin="$(resolve_game /usr/games/woof /usr/bin/woof || :)"
    wad="$ROOT/freedoom/$id.wad"
    if [[ -n "$bin" && -s "$wad" && "$(head -c 4 "$wad")" == IWAD ]]; then
       cmd=("$bin" -iwad "$wad" -fullscreen -noautoload)
    fi ;;
esac
if (( ${#cmd[@]} == 0 )); then
  if (( check )); then exit 1; fi
  echo "OPEN ARCADE: falta juego completo $id (reconstruye la ISO)" >&2
  exit 21
fi
if (( check )); then exit 0; fi
LOGDIR="${XDG_STATE_HOME:-$HOME/.local/state}/tcw-arcade"
mkdir -p -- "$LOGDIR"
LOG="$LOGDIR/open_arcade.log"
echo "=== OPEN ARCADE $(date -Is) / $id / ${cmd[*]} ===" >> "$LOG"
# No modificar ~/.config/retroarch, DISPLAY ni xrandr.
# Cada juego conserva sus propias preferencias en $HOME.
"${cmd[@]}" >> "$LOG" 2>&1 &
pid=$!
# Solicitar fullscreen EWMH a los juegos con ventana nativa.
# No cambia el modo físico del monitor ni invade los ajustes de RetroArch.
(
  if command -v wmctrl >/dev/null 2>&1; then
    for ((i=0; i<80; i++)); do
      kill -0 "$pid" 2>/dev/null || break
      window="$(wmctrl -lp 2>/dev/null | awk -v game_pid="$pid" '$3==game_pid {print $1; exit}')"
      if [[ -n "$window" ]]; then
        wmctrl -ir "$window" -b add,fullscreen >/dev/null 2>&1 || true
        echo "[TCW] Fullscreen EWMH solicitado a $window (PID $pid)" >> "$LOG"
        break
      fi
      sleep 0.1
    done
  fi
) & watcher=$!
set +e
wait "$pid"; rc=$?
set -e
kill "$watcher" 2>/dev/null || true
wait "$watcher" 2>/dev/null || true
echo "[TCW] $id finalizó con código $rc" >> "$LOG"
exit "$rc"
