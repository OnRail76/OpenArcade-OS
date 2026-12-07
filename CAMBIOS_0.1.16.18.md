# Cambios TONY C. WARE ARCADE OS 0.1.16.18

1. Reescaneo oficial completo de OnRail76 (21 repos, 19 juegos publicables). Sin alterar ninguno de los 24 juegos anteriores ni sus métodos de salida.
2. Nuevo NEPTUNO ATACA Master System V1.0 y RED ABYSS LEVIATHAN V1.0 ZX128. ROMs y carátulas oficiales con SHA-256/Git Blob. Nuevos lanzadores RetroArch reutilizan el vídeo global; ZX128 usa perfil FUSE separado.
3. Actualización NEPTUNO ATACA ZX V1.1.4, ESCORIA SIDERAL V1.0.1, TARRACO V1.0.1. Versiones fijas y alternativas `raw.githubusercontent.com` para resistir la retirada de archivos Releases, siempre verificadas antes de usar.
4. LibreQuake 0.09-beta FULL: datos oficiales libres verificados por SHA-256; solo `id1/pak0.pak` y `id1/pak1.pak`; README, COPYING y CREDITS oficiales conservados/verificados. Motor QuakeSpasm paquete Debian estable, pantalla completa nativa, sin Quake comercial ni Internet en el sistema arrancado.
5. Nazi Zombies: Portable: `nzportable-linux64.zip` de la nightly oficial del 26/11/2026 con SHA fijada. SDL2, datos QuakeC, licencias del motor y recursos; ejecución Linux nativa con FTEHOME aislado, fullscreen y logs del launcher. No se actualiza al arrancar. Si cambia el contenido publicado por la etiqueta rolling `nightly`, el constructor aborta hasta revisar la nueva compilación.
6. Frozen Bubble: paquete Debian 13 con datos completos y `--fullscreen`.
7. Portadas 600x846: las existentes conservadas; original LibreQuake HD recuperada; para NZ:P/Frozen Bubble se incluyen artes provisionales, no se afirma que sean los mismos PNG originales de anteriores conversaciones.
8. Compilación y pruebas: nuevas pruebas locales de ZIPs de datos alterados, hash, permisos y lanzadores. NO se ha construido/arrancado la ISO en PC real; el constructor instala y comprueba los datos durante la creación en Bazzite. Todos los cambios exclusivamente en el kit 0.1.16.18, nunca en la base 0.1.16.14.

**Resultado:** 19 juegos propios + 10 OPEN ARCADE = 29 títulos. Lo que queda por verificar en el USB: pantalla completa, audio, mandos, juego efectivo y regreso al selector en todos ellos.
