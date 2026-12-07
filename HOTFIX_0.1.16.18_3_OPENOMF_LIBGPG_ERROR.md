# HOTFIX 3 — OpenOMF / libgpg-error0 — 29/11/2026

## Causa confirmada en el registro

El hook `0990-tcw-kiosk.hook.chroot` detecta `libgpg-error.so.0 => not found`
mediante `ldd` con el `LD_LIBRARY_PATH` de la AppImage extraída OpenOMF 0.8.6.
La construcción aborta correctamente antes de producir una ISO defectuosa.

`libgpg-error.so.0` forma parte del paquete `libgpg-error0` de Debian 13 Trixie.
Referencia: https://packages.debian.org/trixie/amd64/libgpg-error0/filelist

## Corrección de alcance mínimo

- `debian/arcade.list.chroot`: instalar `libgpg-error0` dentro de la imagen.
- `debian/0990-tcw-kiosk.hook.chroot`: comprobar que la biblioteca está presente
  antes de validar todas las bibliotecas de OpenOMF; se conserva el rechazo de
  `not found` y errores de versiones GLIBC.
- Prueba de regresión para la receta, la validación y la configuración `vsync=false`.

No se modifica el juego, la AppImage, los demás juegos, el selector, Xorg, el
arranque, Plymouth ni el perfil de RetroArch.

## Aplicación sobre la carpeta existente

Descomprimir el parche **en la raíz del proyecto**, sobrescribiendo únicamente
los tres archivos de código y añadiendo documentación y pruebas.

```
cd ~/Descargas/TONY_C_WARE_ARCADE_OS_0.1.16.18_29_JUEGOS_LIBREQUAKE_NZP_COMPLETO
unzip -o ~/Descargas/TCW_0.1.16.18_HOTFIX_3_OPENOMF_GPG_ERROR.zip
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

Conservar `descargas_verificadas`, `dist` y cualquier caché de descargas.
El propio script `construir_iso.sh` utiliza `lb clean` para limpiar el estado de
live-build y preservar cachés; no ejecutar `rm -rf` sobre `trabajo-live/chroot`.

Si la construcción termina correctamente, verificar existencia de la ISO y su
checksum antes de escribir en USB. La validación estática no prueba boot en hardware.
