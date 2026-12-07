#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ "$(id -u)" != 0 ]]; then
  echo 'ERROR: ejecutar con sudo en Debian 13 amd64.' >&2
  exit 1
fi
if ! command -v lb >/dev/null; then
  echo 'ERROR: instala live-build y las herramientas indicadas en README.md.' >&2
  exit 1
fi
if [[ "$(dpkg --print-architecture)" != "amd64" ]]; then
  echo 'ERROR: esta receta inicial requiere host amd64.' >&2
  exit 1
fi
if [[ "$(. /etc/os-release && echo "${VERSION_CODENAME:-}")" != trixie ]]; then
  echo 'AVISO: lo recomendado es construir en Debian 13 (trixie).'
fi
for artifact in \
  "$ROOT/arcade/games/contacto_2010/runtime/CONTACTO_2010_LINUX" \
  "$ROOT/arcade/open_arcade/bundles/taisei/run.sh" \
  "$ROOT/arcade/open_arcade/bundles/opentyrian/run.sh" \
  "$ROOT/arcade/open_arcade/bundles/openomf/run.sh" \
  "$ROOT/arcade/open_arcade/freedoom/freedoom1.wad" \
  "$ROOT/arcade/open_arcade/freedoom/freedoom2.wad" \
  "$ROOT/arcade/open_arcade/freedoom/NIGHTLY_ORIGEN.json" \
  "$ROOT/arcade/open_arcade/freedoom/COPYING.adoc" \
  "$ROOT/arcade/open_arcade/librequake/id1/pak0.pak" \
  "$ROOT/arcade/open_arcade/librequake/id1/pak1.pak" \
  "$ROOT/arcade/open_arcade/librequake/ORIGEN.json" \
  "$ROOT/arcade/open_arcade/nzp/run.sh" \
  "$ROOT/arcade/open_arcade/nzp/nzp/progs.dat" \
  "$ROOT/arcade/open_arcade/nzp/ORIGEN.json" \
  "$ROOT/arcade/open_arcade/tcrisis4/ORIGEN.json" \
  "$ROOT/arcade/open_arcade/tcrisis4/run.sh" \
  "$ROOT/arcade/open_arcade/tcrisis4/tc4-tribute3" \
  "$ROOT/arcade/open_arcade/tcrisis4/data/visuals/T-C-4-Logo.png" \
  "$ROOT/arcade/open_arcade/tcrisis4/license.txt" \
  "$ROOT/arcade/games/circo_dimensional_2/runtime/main.py" \
  "$ROOT/arcade/games/circo_dimensional_2/runtime/circo/game.py" \
  "$ROOT/arcade/games/circo_dimensional_2/runtime/wheels" \
  "$ROOT/arcade/covers/contacto_2010.png" \
  "$ROOT/arcade/covers/circo_dimensional_2.png" \
  "$ROOT/arcade/covers/strigoi.png" \
  "$ROOT/arcade/covers/sdi86.png" \
  "$ROOT/arcade/covers/vortice_5.png" \
  "$ROOT/arcade/covers/vortice_6.png" \
  "$ROOT/arcade/covers/zak_attack.png" \
  "$ROOT/arcade/covers/willow_sms.png" \
  "$ROOT/arcade/retroarch/appimage/RetroArch-1.22.2-x86_64.AppImage" \
  "$ROOT/arcade/retroarch/cores/fuse_libretro.so" \
  "$ROOT/arcade/retroarch/cores/atari800_libretro.so" \
  "$ROOT/arcade/retroarch/cores/gearsystem_libretro.so" \
  "$ROOT/arcade/games/circo_dimensional/juego.tap" \
  "$ROOT/arcade/games/grit_claymore/juego.tap" \
  "$ROOT/arcade/games/halcones_zx/juego.tap" \
  "$ROOT/arcade/games/error_2026/juego.tap" \
  "$ROOT/arcade/games/tarraco/juego.tap" \
  "$ROOT/arcade/games/contacto_2010_sms/juego.sms" \
  "$ROOT/arcade/games/red_abyss_leviathan/juego.tap" \
  "$ROOT/arcade/games/neptuno_ataca_sms/juego.sms" \
  "$ROOT/arcade/retroarch/retroarch-core-options-128k.cfg" \
  "$ROOT/arcade/games/neptuno_ataca_zx/juego.tap" \
  "$ROOT/arcade/games/escoria_sideral/juego.tap" \
  "$ROOT/arcade/games/halcones_gb/juego.gb" \
  "$ROOT/arcade/games/strigoi/juego.xex" \
  "$ROOT/arcade/games/sdi86/juego.xex" \
  "$ROOT/arcade/games/vortice_5/juego.xex" \
  "$ROOT/arcade/games/vortice_6/juego.car" \
  "$ROOT/arcade/games/zak_attack/juego.xex" \
  "$ROOT/arcade/games/willow_sms/juego.sms"; do
  if [[ ! -e "$artifact" ]]; then
    echo "ERROR: faltan los juegos nativos preparados o sus carátulas oficiales: $artifact" >&2
    echo 'En Bazzite ejecuta CONSTRUIR_EN_BAZZITE.sh, que descarga y verifica todo.' >&2
    exit 1
  fi
done
BUILD="$ROOT/trabajo-live"
DIST="$ROOT/dist"
mkdir -p "$BUILD" "$DIST"
cd "$BUILD"
# Reanudación segura tras una compilación fallida: usar la herramienta oficial
# de live-build para desmontar/limpiar artefactos; conservar las cachés.
# NUNCA ejecutar rm -rf sobre chroot: puede contener sistemas montados.
if [[ -e .build/auto || -d chroot || -e binary ]]; then
  echo 'Construcción anterior detectada: limpiando estados con lb clean (caché conservada).'
  lb clean || { echo 'ERROR: lb clean falló; conserva trabajo-live y revisa los montajes.' >&2; exit 1; }
fi
# ISO híbrida BIOS+UEFI, con Debian Installer desde el menú de arranque.
lb config \
  --distribution trixie \
  --architecture amd64 \
  --binary-image iso-hybrid \
  --bootloaders 'syslinux grub-efi' \
  --apt-recommends false \
  --debian-installer live \
  --archive-areas 'main contrib non-free-firmware' \
  --bootappend-live 'boot=live components quiet splash loglevel=0 rd.udev.log_level=0 udev.log_level=0 systemd.show_status=false rd.systemd.show_status=false systemd.log_target=journal vt.global_cursor_default=0 hostname=tcw-arcade keyboard-layouts=es locales=es_ES.UTF-8' \
  --iso-application 'TCW ARCADE OS' \
  --iso-publisher 'Tony C. Ware'

mkdir -p config/package-lists config/includes.chroot config/hooks/live
cp "$ROOT/debian/arcade.list.chroot" config/package-lists/
cp -a "$ROOT/debian/includes.chroot/." config/includes.chroot/
# Compatibilidad con actualizaciones aplicadas encima de 0.1.16.2 y con
# configuraciones antiguas preservadas por lb clean: NO copiar Backports.
# Esta exclusión vale incluso si el .sources antiguo sigue en la carpeta.
rm -f -- config/includes.chroot/etc/apt/sources.list.d/tcw-backports.sources
cp "$ROOT/debian/0990-tcw-kiosk.hook.chroot" config/hooks/live/
# 'lb clean' preserva la configuración: al pasar de v1.2.1 a v1.3,
# sustituir SOLO los archivos de biblioteca incluidos (no el chroot ni
# directorios de trabajo que puedan contener montajes).
BIBLIOTECA_CONFIG="config/includes.chroot/opt/tcw-arcade-os"
if [[ -d "$BIBLIOTECA_CONFIG" ]]; then
  rm -rf -- "$BIBLIOTECA_CONFIG"
fi
mkdir -p "$BIBLIOTECA_CONFIG"
cp -a "$ROOT/arcade/." "$BIBLIOTECA_CONFIG/"
# No empaquetar cachés de Python creadas al ejecutar validar.sh en Bazzite.
find "$BIBLIOTECA_CONFIG" -type d -name __pycache__ -prune -exec rm -rf -- {} +
chmod +x config/hooks/live/0990-tcw-kiosk.hook.chroot
# No permitir que 'find *.iso' seleccione una salida antigua tras lb clean.
find . -maxdepth 1 -type f -name '*.iso' -delete
lb build 2>&1 | tee "$DIST/build.log"
ISO="$(find . -maxdepth 1 -type f -name '*.iso' | head -1)"
if [[ -z "$ISO" ]]; then
  echo 'ERROR: live-build no generó ISO.' >&2
  exit 1
fi
cp "$ISO" "$DIST/TCW-Arcade-OS-0.1.16.20-amd64.hybrid.iso"
# Comprobación independiente de versión: el kernel de Debian estable
# se verifica antes en el hook. Live-build publica la imagen Live.
if command -v xorriso >/dev/null 2>&1; then
  if ! xorriso -indev "$DIST/TCW-Arcade-OS-0.1.16.20-amd64.hybrid.iso" -ls /live 2>/dev/null | grep -Eq 'vmlinuz'; then
    echo 'AVISO: revisar contenido del directorio /live; no se detectó vmlinuz.' >&2
  fi
fi

(cd "$DIST" && sha256sum "TCW-Arcade-OS-0.1.16.20-amd64.hybrid.iso" > "TCW-Arcade-OS-0.1.16.20-amd64.hybrid.iso.sha256")
echo 'ISO generada. Debe probarse en VM antes de usarla en hardware.'
