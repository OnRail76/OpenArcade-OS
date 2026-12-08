# Xubuntu R1.4 — integración real de las tres capas SquashFS

## Causa comprobada con el registro del usuario

`unsquashfs -f -d rootfs` sobre varias capas falla cuando una capa superior
sustituye un directorio no vacío de una inferior por otro tipo de entrada:
`unlink_file: failed to rmdir directory .../dracut/dracut.conf.d/fips`.
La extracción recursiva tampoco garantiza manejar whiteouts ni directorios opacos.

## Cambio incorporado

1. Preflight real de montaje OverlayFS (incluye sustitución de directorio por symlink).
2. Extrae `minimal.squashfs`, `minimal.standard.squashfs` y
   `minimal.standard.live.squashfs` en **tres directorios independientes**.
3. Monta la vista real de capas con el orden kernel `superior:intermedia:inferior`.
4. Copia esa vista unificada con `rsync -aHAX --numeric-ids` al rootfs editable.
5. Desmonta y libera el material temporal **antes** del chroot y la compresión.
6. Conserva la ISO oficial en `cache/iso/` y todas las descargas existentes.
7. Falla al principio si Podman no puede montar OverlayFS; no recurre a una
   fusión imprecisa de archivos que pudiera generar una ISO corrupta.

## Uso sin repetir descargas

Extraer el ZIP en el escritorio y reemplazar los ficheros de código de la
carpeta `TCW_ARCADE_OS_XUBUNTU_26_04_R1`, manteniendo íntegros `cache/`,
`work/` (salvo temporales) y `dist/`. Ejecutar:

```bash
cd ~/Escritorio/TCW_ARCADE_OS_XUBUNTU_26_04_R1
bash CREAR_ISO_XUBUNTU_BAZZITE.sh
```

Esta corrección es más rigurosa que `unsquashfs -f`, pero **no constituye una
prueba de construcción ni arranque real en Bazzite**. La validación funcional
de ISO, mandos, controlador RX580 y catálogo 40/40 sigue pendiente.
