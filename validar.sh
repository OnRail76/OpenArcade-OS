#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
# Normaliza una carpeta actualizada desde 0.1.16.2 antes de validar.
python3 -m py_compile arcade/*.py arcade/games/prueba_tecnica/*.py PREPARAR_CARATULAS.py normalizar_musica.py preparar_vu.py parches/forzar_fullscreen.py parches/verificar_api_sdl.py PREPARAR_RETRO.py PREPARAR_JUEGOS_LOCALES.py PREPARAR_OPEN_ARCADE_OFICIAL.py PREPARAR_FREEDOOM_NIGHTLY.py PREPARAR_NZP.py PREPARAR_LIBREQUAKE.py PREPARAR_TCRISIS4.py
python3 -m json.tool arcade/catalog.json >/dev/null
python3 -m unittest discover -s pruebas -v
for sh in INSTALAR_DEPENDENCIAS_CONTENEDOR.sh PREPARAR_RETROARCH_APPIMAGE.sh LEER_ERROR_CONSTRUCCION.sh PREPARAR_PERFILES_MANDOS.sh PREPARAR_NUCLEO_FUSE.sh PREPARAR_NUCLEOS_ADICIONALES.sh arcade/open_arcade/lanzar.sh arcade/retroarch/lanzar.sh arcade/retroarch/frontend.sh arcade/retroarch/configurar.sh arcade/retroarch/perfil_global.sh PREPARAR_NATIVOS_FULLSCREEN.sh DESCARGAR_JUEGOS_OFICIALES.sh COMPROBAR_ENLACES.sh arcade/games/contacto_2010/start.sh arcade/games/circo_dimensional_2/start.sh PROBAR_ISO_EN_QEMU.sh DIAGNOSTICO_EN_ARCADE_OS.sh debian/includes.chroot/usr/local/bin/tcw-diagnostico debian/includes.chroot/usr/local/bin/tcw-rescue-shell debian/includes.chroot/usr/local/bin/tcw-hardware-info INSTALAR_SPLASH_EN_DEBIAN.sh CONSTRUIR_EN_BAZZITE.sh construir_iso.sh probar_selector.sh debian/0990-tcw-kiosk.hook.chroot debian/includes.chroot/usr/local/bin/tcw-arcade-autostart debian/includes.chroot/usr/local/bin/tcw-arcade-session debian/includes.chroot/usr/local/sbin/tcw-no-network; do bash -n "$sh"; done
python3 PREPARAR_JUEGOS_LOCALES.py verificar
python3 pruebas/test_splash.py
echo 'Validaciones estáticas completadas. No equivalen a probar arranque ni instalación.'
