#!/usr/bin/env bash
# CIRCO DIMENSIONAL 2 · edición ARCADE OS · Pygame CE con fuentes oficiales
set -Eeuo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
GAME="$HERE/runtime"
PY="$HERE/venv/bin/python3"
test -f "$GAME/main.py" || { echo 'Falta Circo Dimensional 2 (fuentes)' >&2; exit 1; }
test -x "$PY" || { echo 'Falta entorno de Python/pymame-ce de Circo' >&2; exit 1; }
cd "$GAME"
exec "$PY" main.py
