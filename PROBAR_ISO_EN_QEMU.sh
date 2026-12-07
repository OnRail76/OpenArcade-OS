#!/usr/bin/env bash
# Prueba no destructiva de la ISO en una máquina virtual QEMU.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
ISO="$ROOT/dist/TCW-Arcade-OS-0.1.16.20-amd64.hybrid.iso"
if [[ "${1:-}" == --comprobar ]]; then
  echo "QEMU: $(command -v qemu-system-x86_64 || echo no instalado)"
  echo "ISO: $ISO"
  if [[ -s "$ISO" ]]; then echo 'ISO encontrada.'; else echo 'ISO no encontrada: primero construirla.'; fi
  exit 0
fi
if [[ "${1:-}" == --ayuda || "${1:-}" == -h ]]; then
  echo 'Uso: bash PROBAR_ISO_EN_QEMU.sh [--comprobar]'
  echo 'Arranca la ISO en QEMU, sin discos virtuales y sin modificar Bazzite.'
  exit 0
fi
if [[ $# -ne 0 ]]; then echo 'Opción desconocida.' >&2; exit 2; fi
if ! command -v qemu-system-x86_64 >/dev/null 2>&1; then
  echo 'ERROR: necesitas qemu-system-x86_64 en el equipo constructor.' >&2
  exit 1
fi
if [[ ! -s "$ISO" ]]; then
  echo 'ERROR: primero genera la ISO: bash CONSTRUIR_EN_BAZZITE.sh' >&2
  exit 1
fi
qemu_args=( -m 3072 -smp 2 -boot order=d -cdrom "$ISO" -net none -device qemu-xhci -device usb-tablet )
if [[ -r /dev/kvm && -w /dev/kvm ]]; then
  qemu_args+=( -enable-kvm -cpu host )
else
  qemu_args+=( -cpu max )
  echo 'Aviso: /dev/kvm no accesible; emulación de CPU más lenta.'
fi
echo 'Iniciando prueba BIOS de QEMU. No se escribirá ningún disco del equipo.'
exec qemu-system-x86_64 "${qemu_args[@]}"
