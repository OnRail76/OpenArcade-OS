# Verificación 0.1.16.11 — 24 de noviembre de 2026

## Validaciones completadas (local, sin conexión a las Releases)

- `bash validar.sh` — **121 tests de Python superados**; validación de Bash, JSON, cabeceras PNG y archivos de juegos del proyecto.
- Catálogo: **13 juegos de la colección y 3 OPEN ARCADE**, carátulas 600×846 y ninguna entrada adicional.
- Integridad: hashes de 64 caracteres SHA-256 fijados en manifiesto; el preparador rechaza archivos cuya suma no coincida.
- Extracción de prueba: tres archivos `.tar.gz` SINTÉTICOS, binario simulado, rutas de recursos, generación de `run.sh` y errores seguros.
- RetroArch: la configuración global mantiene sus propios controladores, sin `xrandr` forzado en las rutas de juegos.
- Compatibilidad de lanzamiento: se prueba la disponibilidad por la carpeta `bundles/`, no por binarios Debian existentes en `$PATH`.
- El hook de construcción verifica recursos, bibliotecas y ejecutables antes de publicar la ISO.

## Verificaciones que NO se han realizado aquí

- No se han descargado las tres releases verdaderas: este entorno no permite descargar los binarios desde GitHub.
- No se ha generado una ISO desde live-build ni arrancado en QEMU o en un PC real.
- No se ha confirmado visualmente que fullscreen, audio y mando funcionen en Taisei, OpenTyrian, OpenOMF o RetroArch en el hardware de destino.

**Regla de integridad:** si falta una librería o los datos reales de cualquiera de las tres releases, el constructor debe abortar. No se publicará intencionalmente una ISO incompleta ni un juego que dependa de configurar recursos después de arrancar.
