#!/usr/bin/env bash
# Una instancia RetroArch por juego; motor y vídeo GLOBALES para todos los núcleos.
set -Eeuo pipefail
KIND="${1:?zx|zx128|gb|atari|sms}"
ROM="${2:?ruta de juego}"
[[ -f "$ROM" ]] || { echo "Juego no encontrado: $ROM" >&2; exit 11; }
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
CFG="$(bash "$ROOT/retroarch/perfil_global.sh")"
case "$KIND" in
  zx|zx128) CORE="$ROOT/retroarch/cores/fuse_libretro.so" ;;
  gb) CORE=/usr/lib/x86_64-linux-gnu/libretro/gambatte_libretro.so ;;
  atari) CORE="$ROOT/retroarch/cores/atari800_libretro.so" ;;
  sms) CORE="$ROOT/retroarch/cores/gearsystem_libretro.so" ;;
  *) echo "Plataforma no permitida: $KIND" >&2; exit 12 ;;
esac
[[ -s "$CORE" ]] || { echo "Núcleo RetroArch no disponible: $CORE" >&2; exit 13; }
mkdir -p "$HOME/.local/share/tcw-arcade/retroarch/saves" "$HOME/.local/share/tcw-arcade/retroarch/states"
FRONTEND_SH="$ROOT/retroarch/frontend.sh"
MOTOR="$(bash "$FRONTEND_SH" --mode)"
BIN="$(bash "$FRONTEND_SH" --binary)"
LOGDIR="${XDG_STATE_HOME:-$HOME/.local/state}/tcw-arcade"
mkdir -p "$LOGDIR"
LOG="$LOGDIR/retroarch.log"
if [[ "${SDL_AUDIODRIVER:-}" == "dummy" ]]; then unset SDL_AUDIODRIVER; fi
VIDEO_PREF="$(sed -nE 's/^[[:space:]]*video_driver[[:space:]]*=[[:space:]]*"([^"]+)".*/\1/p' "$CFG" | tail -1)"
{
  echo "=== RetroArch juego $(date -Is) $KIND $ROM ==="
  echo "[TCW] MOTOR=$MOTOR BINARIO=$BIN CONFIG_GLOBAL=$CFG VIDEO_GLOBAL=${VIDEO_PREF:-auto}"
  echo "[TCW] CORE=$CORE ROM=$ROM"
} >> "$LOG"
bash "$ROOT/retroarch/preflight.sh" "$LOG"
# El ejecutable, el vídeo y el sonido nunca se cambian por núcleo.
if [[ "$KIND" == zx128 ]]; then
  # El juego TARRACO requiere 128K; los otros ZX permanecen SIEMPRE en 48K.
  # Copia temporal de la configuración completa del usuario: video/audio/mandos INTACTOS.
  OPTIONS_128K="$ROOT/retroarch/retroarch-core-options-128k.cfg"
  [[ -s "$OPTIONS_128K" ]] || { echo 'Perfil Fuse 128K ausente' >&2; exit 14; }
  TMP_CFG="$(mktemp "${XDG_RUNTIME_DIR:-/tmp}/tcw-retroarch-zx128-XXXXXXXX.cfg")"
  trap 'rm -f -- "$TMP_CFG"' EXIT
  sed -E "s|^[[:space:]]*core_options_path[[:space:]]*=.*|core_options_path = \"$OPTIONS_128K\"|" "$CFG" > "$TMP_CFG"
  if ! grep -Eq '^core_options_path[[:space:]]*=' "$TMP_CFG"; then
    printf 'core_options_path = "%s"\n' "$OPTIONS_128K" >> "$TMP_CFG"
  fi
  # No guardar la configuración temporal (el usuario sigue teniendo su global intacto).
  sed -i -E 's|^config_save_on_exit[[:space:]]*=.*|config_save_on_exit = "false"|' "$TMP_CFG"
  printf '[TCW] ZX 128K: perfil exclusivo, global conservado; %s\n' "$OPTIONS_128K" >> "$LOG"
  "$BIN" --verbose --config "$TMP_CFG" --libretro "$CORE" "$ROM" >> "$LOG" 2>&1
else
  exec "$BIN" --verbose --config "$CFG" --libretro "$CORE" "$ROM" >> "$LOG" 2>&1
fi
