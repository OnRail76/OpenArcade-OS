#!/usr/bin/env bash
set -Eeuo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec "$HERE/../../retroarch/lanzar.sh" "atari" "$HERE/juego.xex"
