# Corrección Xubuntu R1.3 — 7 diciembre 2026

## Causa del bloqueo R1.2

`xorriso -find ... -exec echo` devuelve por defecto rutas entrecomilladas.
`grep -E '^/casper/...'` esperaba rutas sin comillas, por lo que inventariaba cero SquashFS
incluso en la ISO oficial que los contiene.

## Cambios realizados

1. `xorriso -sh_style_result on`, que elimina el entrecomillado de los resultados,
   según la página de manual oficial de xorriso.
2. Normalización defensiva de rutas y captura tanto de salida original como limpia.
3. Si no se detecta SquashFS, mostrar el listado de /casper y los 100 primeros
   resultados, en vez de comunicar erróneamente ausencia de SquashFS.
4. `-overwrite nondir` en la reconstrucción para sustituir los SquashFS anteriores
   sin intentar sobrescribir directorios.
5. Actualización del test de regresión de `xorriso`.

## Precauciones

- El paquete contiene el proyecto entero, NO la ISO ni los binarios ya descargados.
- Extraer sobre la carpeta existente manteniendo `cache/` y `dist/`.
- Comprobadas sintaxis y pruebas locales; **NO** se ha ejecutado una remasterización
  completa porque aquí no hay Podman ni la ISO oficial descargada.
- Solo dar por válida una ISO cuando complete y sea probada en máquina virtual y RX580.
