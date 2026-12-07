# Cambios TONY C. WARE ARCADE OS 0.1.16.15 — Fastfetch y dos juegos propios

Basado en la edición 0.1.16.14 confirmada en hardware real; no modifica Xorg,
Plymouth, RetroArch, Openbox, OpenOMF, Taisei, OpenTyrian ni el regreso al selector.

## Terminal F6

- Fastfetch disponible como paquete de Debian 13; no se ejecuta en el arranque.
- Logo ASCII original de TCW en blanco y rojo; no incluye ninguna fuente tipográfica externa.
- Solo módulos de hardware: equipo/placa, CPU, GPU, RAM, pantalla y discos físicos.
- Permanece el shell interactivo con `journalctl -b -f` y registros de errores.

## Dos juegos nuevos de nuestros repositorios

- NEPTUNO ATACA ZX 48K v1.0, TAP oficial, SHA256 publicado en la release,
  carátula oficial `ARTE/01_CARATULA_OFICIAL_SPECTRUM.png`, tag v1.0 y hash Git Blob fijo.
- ESCORIA SIDERAL ZX 48K v1.0, TAP oficial, SHA256 en SHA256SUMS.txt,
  carátula `DOCUMENTACION/PORTADA_OFICIAL.png`, tag v1.0 y hash Git Blob fijo.

Se descargan y comprueban en el constructor Bazzite; la ISO resultante
funciona completamente desconectada. No se integran demos técnicas de GRIT ENGINE.

## OPEN ARCADE

Sin nuevas incorporaciones de terceros hasta escoger títulos específicos y
verificar el ejecutable, todos los datos, licencias y funcionamiento sin red.

## Límites

Las validaciones locales de código no demuestran que los TAP multicarga
funcionen en el emulador del equipo real. La reconstrucción completa de
la ISO y la prueba en hardware siguen pendientes.
