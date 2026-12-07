#!/usr/bin/env bash
# Instalar herramientas de construcción *solo dentro del contenedor Debian*.
# Los mirrors pueden desincronizar temporalmente indices APT y paquetes .deb.
# Nunca desactivar la comprobación de hashes ni las firmas de los repositorios.
set -Eeuo pipefail

if [[ ! -e /run/.containerenv && ! -e /.dockerenv && "${TCW_APT_TEST_MODE:-0}" != 1 ]]; then
  echo '[TCW APT] ERROR: este script solo debe ejecutarse dentro de Podman Debian.' >&2
  exit 2
fi

paquetes=(
  ca-certificates live-build debootstrap squashfs-tools
  xorriso isolinux syslinux-common grub-efi-amd64-bin
  grub-pc-bin dosfstools mtools python3-pil
  git ca-certificates g++ make pkg-config libpng-dev libvorbis-dev libsdl2-dev
  libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev
  python3-pip python3-venv zlib1g-dev libbz2-dev binutils curl 7zip
)

# Solo rutas internas del contenedor, con overrides controlados para pruebas.
listas="${TCW_APT_LISTS_DIR:-/var/lib/apt/lists}"
parciales="${TCW_APT_PARTIAL_DIR:-/var/cache/apt/archives/partial}"
pausa="${TCW_APT_RETRY_WAIT:-12}"
[[ "$pausa" =~ ^[0-9]+$ ]] || { echo '[TCW APT] ERROR: pausa inválida' >&2; exit 2; }

for intento in 1 2 3; do
  echo "[TCW APT] Actualización de índices e instalación: intento ${intento}/3"
  if apt-get update -o Acquire::Retries=4 && \
     apt-get install -y --no-install-recommends -o Acquire::Retries=4 "${paquetes[@]}"; then
    echo '[TCW APT] Dependencias instaladas con verificación de APT intacta.'
    exit 0
  fi

  if (( intento == 3 )); then
    echo '[TCW APT] ERROR: el repositorio sigue fallando tras 3 intentos.' >&2
    echo '[TCW APT] Si aparece File has unexpected size / Mirror sync, espere a la sincronización del espejo.' >&2
    echo '[TCW APT] NO se han desactivado los hashes, las firmas ni las comprobaciones HTTPS.' >&2
    exit 100
  fi

  echo '[TCW APT] El espejo puede estar desincronizado; se descartan SOLO índices y descargas parciales APT del contenedor.' >&2
  # Los paquetes .deb descargados correctamente permanecen en la cache APT.
  # Conservar fuera del contenedor: descargas_verificadas, juegos, carátulas, dist y trabajo-live.
  if [[ -d "$listas" ]]; then find "$listas" -maxdepth 1 -type f -delete; fi
  if [[ -d "$parciales" ]]; then find "$parciales" -maxdepth 1 -type f -delete; fi
  echo "[TCW APT] Reintentando tras ${pausa}s (no borra recursos del proyecto)." >&2
  sleep "$pausa"
done
