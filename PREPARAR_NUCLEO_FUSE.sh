#!/usr/bin/env bash
# Núcleo Fuse real de Libretro. No confundir con el emulador fuse-emulator-sdl.
# Se compila en Debian 13 del constructor, desde commit revisado.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
COMMIT=e997e2bc32c888348f862f69f2c53babfedf7791
TMP="$(mktemp -d -t tcw-fuse-libretro-XXXXXX)"
trap 'rm -rf -- "$TMP"' EXIT
cd "$TMP"
git init -q fuse
cd fuse
git remote add origin https://github.com/libretro/fuse-libretro.git
git fetch -q --depth 1 origin "$COMMIT"
git checkout -q --detach FETCH_HEAD
[[ "$(git rev-parse HEAD)" == "$COMMIT" ]] || { echo 'ERROR: núcleo Fuse no coincide con commit fijado.' >&2; exit 1; }
make -j2 -f Makefile.libretro
CORE="$(find . -type f -name fuse_libretro.so -print -quit)"
[[ -n "$CORE" && -s "$CORE" ]] || { echo 'ERROR: Fuse no produjo un núcleo libretro real.' >&2; exit 1; }
if command -v nm >/dev/null 2>&1; then
  nm -D "$CORE" | grep ' retro_load_game$' >/dev/null || { echo 'ERROR: símbolos Libretro ausentes'; exit 1; }
fi
mkdir -p "$ROOT/arcade/retroarch/cores"
install -m 0644 "$CORE" "$ROOT/arcade/retroarch/cores/fuse_libretro.so"
if [[ -f LICENSE ]]; then
  install -m 0644 LICENSE "$ROOT/arcade/retroarch/cores/LICENSE_FUSE.txt"
fi
printf '%s\n' "$COMMIT" > "$ROOT/arcade/retroarch/cores/FUSE_COMMIT.txt"
echo "Núcleo Fuse libretro incluido desde $COMMIT"
