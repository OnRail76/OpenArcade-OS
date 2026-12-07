#!/usr/bin/env bash
# Construye DOS núcleos Libretro, con commits fijados, en Debian 13.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
TEMP="$(mktemp -d -t tcw-cores-XXXXXX)"
trap 'rm -rf -- "$TEMP"' EXIT
mkdir -p "$ROOT/arcade/retroarch/cores"

build_core() {
  local repo="$1" sha="$2" slug="$3" name="$4" command="$5"
  local work="$TEMP/$slug" core
  mkdir -p "$work"
  git -C "$work" init -q
  git -C "$work" remote add origin "$repo"
  git -C "$work" fetch --quiet --depth 1 origin "$sha"
  git -C "$work" checkout --quiet --detach FETCH_HEAD
  [[ "$(git -C "$work" rev-parse HEAD)" == "$sha" ]] || {
    echo "ERROR: referencia de núcleo $slug inesperada" >&2; exit 1; }
  (cd "$work" && eval "$command")
  core="$(find "$work" -type f -name "$name" -print -quit)"
  [[ -n "$core" && -s "$core" ]] || {
    echo "ERROR: no se generó $name (consulta salida de make)" >&2; exit 1; }
  nm -D "$core" | grep -E ' retro_load_game$' >/dev/null || {
    echo "ERROR: no es un núcleo Libretro: $name" >&2; exit 1; }
  install -m 0644 "$core" "$ROOT/arcade/retroarch/cores/$name"
  for license in LICENSE COPYING; do
    if [[ -f "$work/$license" ]]; then
      install -m 0644 "$work/$license" "$ROOT/arcade/retroarch/cores/LICENSE_${slug}.txt"
      break
    fi
  done
  printf '%s\n' "$sha" > "$ROOT/arcade/retroarch/cores/${slug}_COMMIT.txt"
  echo "Núcleo $slug verificado: $sha"
}
build_core 'https://github.com/libretro/libretro-atari800.git' \
  '4e7fbc73765c1a9670c7506616046ad1d4ccda51' 'atari800' 'atari800_libretro.so' 'make -j2 -f Makefile'
build_core 'https://github.com/drhelius/Gearsystem.git' \
  'bcaf15c4881134950a6a2b7621e231c5b7e15f2c' 'gearsystem' 'gearsystem_libretro.so' 'make -j2 -C platforms/libretro'
