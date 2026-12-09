# R1.13 — Leer primero

Esta entrega sustituye R1.10. Ver README.md para los comandos y AUDITORIA_R1_11.md para la revisión de repositorios. No es una ISO terminada. Usar una carpeta nueva y guardar la ISO R1.8 que ya arrancaba. No se modifica la base XFCE, Plymouth ni el remasterizador BIOS/UEFI.

## Comandos

- `bash CREAR_ISO_XUBUNTU_BAZZITE.sh --auditar` — estructura y tests sin Internet.
- `bash CREAR_ISO_XUBUNTU_BAZZITE.sh --recursos` — descarga, compilación local de Game Over si hace falta y auditoría de recursos.
- `bash CREAR_ISO_XUBUNTU_BAZZITE.sh` — construcción ISO completa.
- `bash PUBLICAR_EN_GITHUB_BAZZITE.sh` — publica fuentes con respaldo remoto, no los juegos privados ni la ISO.

Para Game Over, la release v1.0 aún no existía al preparar este ZIP. Se ha integrado una vía de compilación local desde commit fijado mediante su empaquetador original. No se ha ejecutado en este entorno. Si falla, se detiene la construcción; no se sustituye por una versión diferente ni se omite un juego en silencio. Consultar `dist/CONSTRUCCION_XUBUNTU.log` y `dist/AUDITORIA_DESCARGAS.txt`.


## R1.12 — Identidad visual oficial

Nuevo marco Open Arcade OS RGBA 1920×1080, predeterminado en perfiles nuevos; se mantienen los otros tres estilos seleccionables y preferencias ya guardadas. Cassette y selector se ajustan proporcionalmente a la ventana transparente; VU cian/magenta, sin cambiar audio ni lógica de juegos. Se conserva el splash R1.11.1 sin cambios. No se ha ejecutado Pygame ni arrancado una ISO en este entorno.

## R1.13 — 9 diciembre 2026

Circus Tony V1.1 y Game Over V1.0 AppImage oficial fijados mediante SHA-256. No se compila Game Over automáticamente con el manifiesto actual. Se conservan los 43 juegos, cuatro temas, cassette y remasterizador de R1.12. Los apartados históricos describen revisiones anteriores.
