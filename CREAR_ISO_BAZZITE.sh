#!/usr/bin/env bash
# Constructor independiente de TCW Arcade OS 0.1.16.21 para Bazzite.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$ROOT"
if [[ "${1:-}" == "--ayuda" || "${1:-}" == "--help" ]]; then
  echo "Uso: bash CREAR_ISO_BAZZITE.sh [--comprobar]"
  echo "Sin argumentos: valida y construye la ISO (usa Podman y sudo)."
  echo "--comprobar: validación estática y requisitos, sin compilación."
  exit 0
fi
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "--comprobar" ) ]]; then
  echo 'Opción no reconocida.' >&2; exit 2
fi
[[ -f "$ROOT/arcade/catalog.json" && -f "$ROOT/debian/arcade.list.chroot" ]] || {
  echo 'ERROR: paquete incompleto, faltan fuentes del constructor.' >&2; exit 1;
}
echo '[TCW 0.1.16.21] Comprobando archivos y pruebas...'
bash "$ROOT/validar.sh"
echo '[TCW 0.1.16.21] Comprobando entorno Bazzite...'
bash "$ROOT/CONSTRUIR_EN_BAZZITE.sh" --comprobar
if [[ "${1:-}" == "--comprobar" ]]; then
  echo '[TCW 0.1.16.21] Validación local finalizada. No se ha construido una ISO.'
  exit 0
fi
echo '[TCW 0.1.16.21] Construyendo ISO a partir del proyecto completo...'
bash "$ROOT/CONSTRUIR_EN_BAZZITE.sh"
ISO="$ROOT/dist/TCW-Arcade-OS-0.1.16.21-amd64.hybrid.iso"
[[ -s "$ISO" && -s "$ISO.sha256" ]] || { echo 'ERROR: no se generó una ISO válida.' >&2; exit 1; }
(cd "$ROOT/dist" && sha256sum -c "$(basename "$ISO.sha256")")
echo "ISO y SHA256 listos en: $ROOT/dist/"
echo 'IMPORTANTE: pendiente de verificar arranque del selector y retorno desde juegos en PC físico.'
