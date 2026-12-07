#!/usr/bin/env bash
# CONTACTO 2010 · edición ARCADE OS · C++/SDL2 nativo
set -Eeuo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
GAME="$HERE/runtime"
DATA="${XDG_DATA_HOME:-${HOME}/.local/share}/contacto2010"
test -x "$GAME/CONTACTO_2010_LINUX" || { echo 'Falta ejecutable nativo CONTACTO 2010' >&2; exit 1; }
mkdir -p "$DATA"
# El motor espera rutas relativas; los archivos de solo lectura siguen
# dentro de /opt, y las partidas/configuración quedan en el HOME del usuario.
ln -sfn -- "$GAME/assets" "$DATA/assets"
ln -sfn -- "$GAME/banda_sonora_original" "$DATA/banda_sonora_original"
# Pantalla completa controlada por SDL2 dentro del juego, no por xrandr.
cd "$DATA"
exec "$GAME/CONTACTO_2010_LINUX"
