#!/usr/bin/env bash
# Muestra fallos con contexto del log de Podman. No modifica el proyecto.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
LOG="$ROOT/dist/CONSTRUCCION_PODMAN.log"
if [[ ! -f "$LOG" ]]; then
  echo "No existe $LOG. La compilación falló antes de arrancar Podman o aún no se ejecutó." >&2
  exit 1
fi
echo '=== Etapas registradas ==='
grep -nE 'TCW CONSTRUCTOR.*ETAPA' "$LOG" || true
echo '=== Últimos errores visibles ==='
grep -nEi '\b(error|failed|fatal|fall[oó]|no such file|not found)\b' "$LOG" | tail -n 30 || true
echo '=== Últimas 65 líneas ==='
tail -n 65 "$LOG"
