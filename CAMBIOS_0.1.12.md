# ARCADE OS 0.1.12 — juegos retro y logo de CONTACTO corregido

- Mantiene el selector estable de 0.1.10/0.1.11, los nativos fullscreen, las canciones normalizadas y los VU reales.
- Corrige la procedencia del LOGO DENTRO DEL JUEGO de CONTACTO 2010: el tag v1.3 tiene logo antiguo; se compila desde commit `c840186df3c4896961fea117a252db05d79c4664`, con blob corregido `4b2094c6e3463b4813273e403ca502ee60d74b0d`.
- La carátula externa continúa siendo la nueva portada oficial de la release V1.3.
- Incorpora juegos ZX de Circo Dimensional v1.1, GRIT Claymore v1.14, Halcones Estelares v1.4, ERROR 2026 v1.0 y Halcones Estelares GB v0.18.
- Integra RetroArch con Fuse compilado desde código fuente verificado y Gambatte del repositorio Debian. Ninguna BIOS comercial añadida.
- RetroArch: `SELECT+START` sale directamente al selector (`input_quit_gamepad_combo=4`); `F1` abre su menú; `ESC` en teclado cierra RetroArch.
- TAP y GB se descargan con sus SHA-256 verificados; Circo ZX carátula Git con SHA de objeto; carátulas se reducen a 600x810 como máximo para ahorrar memoria.
- Sin Sega Master System ni Atari porque aún no hay juego publicado en esos repositorios. No ROMs ajenas ni explorador de ROMs.

**PENDIENTE:** construir ISO en Bazzite y probar el funcionamiento completo de Fuse (TAP, autoload, mapeado de mando) y Gambatte en máquina real. Las pruebas locales verifican el paquete, código y hashes fijados; no sustituyen una prueba real del sistema.
