#!/usr/bin/env bash
# Perfiles udev/SDL2 originales de Libretro, fijados en un commit verificable.
# La máquina destino NO descarga absolutamente nada.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
TEMP="$(mktemp -d -t tcw-mandos-XXXXXX)"
trap 'rm -rf -- "$TEMP"' EXIT
SHA=0a675f2e98bd43d2eff088a2dd580797d3a8e89f
git -C "$TEMP" init -q
git -C "$TEMP" remote add origin https://github.com/libretro/retroarch-joypad-autoconfig.git
git -C "$TEMP" fetch -q --depth 1 origin "$SHA"
git -C "$TEMP" checkout -q --detach FETCH_HEAD
[[ "$(git -C "$TEMP" rev-parse HEAD)" == "$SHA" ]] || { echo 'Commit de perfiles de mandos inesperado' >&2; exit 1; }
DEST="$ROOT/arcade/retroarch/autoconfig"
mkdir -p "$DEST"
for driver in udev sdl2; do
  [[ -d "$TEMP/$driver" ]] || { echo "Falta directorio de mandos $driver" >&2; exit 1; }
  mkdir -p "$DEST/$driver"
  cp -a "$TEMP/$driver/." "$DEST/$driver/"
  count="$(find "$DEST/$driver" -type f -name '*.cfg' | wc -l)"
  (( count >= 10 )) || { echo "Perfiles incompletos para $driver: $count" >&2; exit 1; }
  echo "Perfiles $driver incluidos: $count"
done
printf '%s\n' "$SHA" > "$DEST/COMMIT_AUTOCONFIG.txt"
[[ -f "$TEMP/COPYING" ]] && cp "$TEMP/COPYING" "$DEST/LICENCIA_AUTOCONFIG.txt" || true
