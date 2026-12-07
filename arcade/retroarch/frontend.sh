#!/usr/bin/env bash
# Selecciona un ejecutable de RetroArch para TODOS los sistemas (nunca por núcleo).
# El vídeo lo configura RetroArch globalmente, en su propio menú.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
STATE_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/tcw-arcade"
STATE="$STATE_DIR/retroarch-frontend"
APPIMAGE="${TCW_RETROARCH_APPIMAGE_BINARY:-$ROOT/retroarch/appimage/RetroArch-1.22.2-x86_64.AppImage}"
DEBIAN="${TCW_RETROARCH_DEBIAN_BINARY:-/usr/bin/retroarch}"
mkdir -p -- "$STATE_DIR"
mode="debian"
if [[ -f "$STATE" ]]; then IFS= read -r mode < "$STATE" || true; fi
case "$mode" in appimage|debian) ;; *) mode=debian ;; esac
case "${1:---mode}" in
  --mode) printf '%s\n' "$mode" ;;
  --binary)
    if [[ "$mode" == appimage ]]; then binary="$APPIMAGE"; else binary="$DEBIAN"; fi
    [[ -x "$binary" ]] || { echo "RetroArch $mode no disponible: $binary" >&2; exit 14; }
    printf '%s\n' "$binary" ;;
  --toggle)
    if [[ "$mode" == appimage ]]; then mode=debian; else mode=appimage; fi
    umask 077
    temp="$(mktemp "$STATE_DIR/.frontend.XXXXXX")"
    trap 'rm -f -- "$temp"' EXIT
    printf '%s\n' "$mode" > "$temp"
    mv -f -- "$temp" "$STATE"
    printf '%s\n' "$mode" ;;
  *) echo 'Uso: frontend.sh --mode|--binary|--toggle' >&2; exit 2 ;;
esac
