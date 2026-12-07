# CAMBIOS 0.1.16.16 — OPEN ARCADE ampliado, DOS campañas de Freedoom

Base de partida **0.1.16.15**, sin cambios en arranque, RetroArch ni Pygame/retorno al selector.

- Maelstrom 3.0.7 y SuperTux 0.6.3 desde paquetes Debian 13: instalados dentro de la ISO, no en la sesión Live.
- Woof! 15.2 desde Debian 13. Dos entradas separadas FREEDOOM — EPISODE 1 y EPISODE 2, con IWAD `freedoom1.wad` y `freedoom2.wad` de autobuilds oficiales Freedoom 0.14 alpha. Excluir `freedm.wad` y el paquete Debian `freedoom`.
- Constructor guarda commit, URL y SHA256 del ZIP nightly + ambos IWAD; solo descarga durante fabricación de ISO.
- Juegos se lanzan con fullscreen, sin tocar modo global X11. Regreso al selector manejado por el lanzador 0.1.16.13 ya probado en hardware.
- Cuatro carátulas de Tony C. Ware (dos distintas Freedoom), a 600x846. Se conservan las originales completas.
- Catálogo pasa de 18 a 22 juegos (15 colección, 7 OPEN ARCADE).

**Pruebas pendientes en hardware real:** mandos de Maelstrom, SuperTux, Woof! 15.2 y captura fullscreen/reseteo al selector. No confundir las pruebas locales con ejecución real en GPU.
**Nightlies:** la descarga se resuelve en momento de construcción (y se registra con SHA-256). La ISO resultante es 100% offline; para repetir exactamente la compilación, conservar `NIGHTLY_ORIGEN.json` junto a los WAD en la carpeta de proyecto.
