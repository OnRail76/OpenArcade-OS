# Corrección Xubuntu constructor R1.2 — 2026-12-07

## Causa verificable
En `scripts/remasterizar_en_ubuntu.sh`, la etapa `lectura_estructura_iso`
llamaba a `xorriso -find /casper -type f -print`. `-print` pertenece a
`find(1)` de GNU, no al lenguaje de búsqueda de `xorriso`; por eso el
programa devolvió un error durante la inspección de la ISO. Además,
`2>/dev/null` ocultaba el texto diagnóstico.

## Cambio
Sustituido por:

```bash
xorriso -indev "$ORIG" -find /casper -type file -exec echo --
```

La salida se guarda en `dist/ESTRUCTURA_LIVE.txt` y el diagnóstico en
`dist/XORRISO_LECTURA.log`; si ocurre un error se muestra en pantalla y
se detiene la construcción con mensaje explícito.

## Precauciones
La ISO descargada en `cache/iso/` se conserva. NO eliminar `work/` si
contiene montajes activos (en el error mostrado no se llegó a montar
ninguno). El constructor R1.2 sigue siendo experimental: no tenemos
la ISO de origen ni Podman en este entorno para validarlo de extremo a extremo.

## Posibles fallos posteriores
- capas SquashFS de Xubuntu incompatibles con la reconstrucción actual;
- instalación APT/apt chroot, montajes y dependencias de juegos;
- reescritura El Torito/UEFI de la ISO final;
- runtime real del selector y de los 40 juegos.

No llamar ISO final a un archivo sin arranque comprobado.
