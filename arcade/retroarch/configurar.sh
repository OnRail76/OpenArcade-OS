#!/usr/bin/env bash
# Abre RetroArch sin núcleo utilizando el MISMO motor y perfil que los juegos.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
CFG="$(bash "$ROOT/retroarch/perfil_global.sh")"
FRONTEND_SH="$ROOT/retroarch/frontend.sh"
MOTOR="$(bash "$FRONTEND_SH" --mode)"
BIN="$(bash "$FRONTEND_SH" --binary)"
LOGDIR="${XDG_STATE_HOME:-$HOME/.local/state}/tcw-arcade"
mkdir -p "$LOGDIR"
LOG="$LOGDIR/retroarch.log"
{
  echo "=== RetroArch menú $(date -Is) ==="
  echo "[TCW] MOTOR=$MOTOR BINARIO=$BIN CONFIG_GLOBAL=$CFG SIN_NUCLEO=true"
} >> "$LOG"
bash "$ROOT/retroarch/preflight.sh" "$LOG"
exec "$BIN" --verbose --config "$CFG" >> "$LOG" 2>&1
