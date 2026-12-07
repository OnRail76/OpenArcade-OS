#!/usr/bin/env bash
# Install Plymouth theme on Debian 13 only. Never run on Bazzite.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
CODENAME="$(. /etc/os-release && printf '%s' "${VERSION_CODENAME:-}")"
if [[ "$CODENAME" != "trixie" ]] || [[ ! -f /etc/debian_version ]]; then
  echo 'ERROR: esta instalación requiere Debian 13. No ejecutar en Bazzite/MX.' >&2
  exit 1
fi
if [[ "${1:-}" != "--instalar" ]]; then
  echo 'Uso: sudo bash INSTALAR_SPLASH_EN_DEBIAN.sh --instalar'
  echo 'Instala Plymouth en Debian y regenera initramfs (no formatea nada).'
  exit 0
fi
if [[ "$EUID" -ne 0 ]]; then echo 'Ejecuta con sudo' >&2; exit 1; fi
apt-get update
apt-get install -y plymouth
install -d /usr/share/plymouth/themes/tcw-arcade
cp -a "$ROOT/debian/includes.chroot/usr/share/plymouth/themes/tcw-arcade/." /usr/share/plymouth/themes/tcw-arcade/
install -D -m 0644 "$ROOT/debian/includes.chroot/etc/default/grub.d/80-tcw-splash.cfg" /etc/default/grub.d/80-tcw-splash.cfg
plymouth-set-default-theme tcw-arcade
update-initramfs -u -k all
if command -v update-grub >/dev/null 2>&1; then update-grub; fi
printf 'Tema TCW activado. Solo se verá al reiniciar este Debian.\n'
