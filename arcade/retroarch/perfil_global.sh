#!/usr/bin/env bash
# RetroArch usa UNA configuracion de usuario persistente para todos los nucleos.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
TEMPLATE="$ROOT/retroarch/retroarch.cfg"
CFG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/retroarch"
CFG="$CFG_DIR/retroarch.cfg"
umask 077
mkdir -p -- "$CFG_DIR"
if [[ ! -f "$CFG" ]]; then
  # Crear una sola vez; no pisar los cambios realizados desde el propio RetroArch.
  TEMP="$(mktemp "$CFG_DIR/.retroarch.cfg.XXXXXX")"
  trap 'rm -f -- "$TEMP"' EXIT
  cp -- "$TEMPLATE" "$TEMP"
  if [[ ! -e "$CFG" ]]; then
    mv -n -- "$TEMP" "$CFG"
  fi
fi
[[ -s "$CFG" ]] || { echo "No se pudo preparar la configuracion RetroArch: $CFG" >&2; exit 15; }
# NO inyectar video_driver ni input_driver: RetroArch gestiona la salida
# global y elige por sí mismo el controlador disponible. Las preferencias
# hechas desde el menú se conservan íntegramente.
printf '%s\n' "$CFG"
