# OPEN ARCADE 0.1.16.16 — Ampliación elegida: Maelstrom, SuperTux y dos FREEDOOM

La **base 0.1.16.14 validada en hardware real** se mantiene sin modificaciones del arranque, Xorg, RetroArch ni Pygame. Sobre el constructor 0.1.16.15 se agregan cuatro entradas nuevas en OPEN ARCADE: Maelstrom, SuperTux, **FREEDOOM — EPISODE 1** (`freedoom1.wad`) y **FREEDOOM — EPISODE 2** (`freedoom2.wad`). Cada episodio tiene carátula independiente y se inicia directamente desde el selector, sin pantalla para elegir WAD.

| Entrada | Motor/paquete | Arranque y datos |
| --- | --- | --- |
| Maelstrom | `maelstrom` Debian 13 | `Maelstrom -fullscreen`; datos del paquete offline |
| SuperTux | `supertux` + `supertux-data` Debian 13 | `supertux2 --fullscreen`; datos del paquete offline |
| Freedoom Episodio 1 | Woof! **15.2** (`woof-doom` Debian 13) | `woof -iwad freedoom1.wad -fullscreen -noautoload` |
| Freedoom Episodio 2 | El mismo Woof! **15.2** | `woof -iwad freedoom2.wad -fullscreen -noautoload` |

Los IWADs proceden **exclusivamente del autobuild nightly oficial Freedoom 0.14.0-alpha**: `https://freedoom.soulsphere.org/`. `PREPARAR_FREEDOOM_NIGHTLY.py` selecciona el ZIP que el proyecto identifica como **Single player IWADs**, extrae solamente `freedoom1.wad` y `freedoom2.wad`, incorpora `COPYING.adoc` (BSD-3-Clause) de la revisión del código y registra URL, commit, SHA-256 del archivo y SHA-256 de los dos WAD y licencia. No instala el `freedoom` de Debian, ni incluye `freedm.wad`, deathmatch, WADs comerciales, PWADs o packs de mods. **El ZIP de la nightly se descarga solo durante la construcción de la ISO; los juegos funcionan sin Internet.**

La versión nightly es mutable: la compilación elegida se **fija y conserva localmente** en `NIGHTLY_ORIGEN.json` al prepararla. El constructor no posee de antemano un checksum publicado por el autor de cada nightly: lo calcula tras descargar y lo verifica posteriormente. Esto demuestra integridad local, no autenticidad criptográfica de origen independiente. Si se necesita reproducibilidad estricta entre máquinas, se deben conservar los dos WAD, licencia y `NIGHTLY_ORIGEN.json` generados juntos.

Las cuatro carátulas nuevas proceden de los recursos originales creados para el proyecto, conservados sin modificar en `portadas_openarcade/` y convertidos a 600×846 sin bandas. El catálogo queda en **15 juegos propios + 7 OPEN ARCADE = 22 entradas**. Los tres juegos OPEN ARCADE originales siguen utilizando sus GitHub Releases verificadas, aisladas de los paquetes Debian.

**La validación local no sustituye la prueba con mandos y GPU real** de los cuatro nuevos lanzamientos. En particular, el control por mando de Maelstrom y el ajuste inicial de Woof! deberán comprobarse en el equipo. Si falla la descarga del nightly, las licencias o los IWAD, el constructor aborta: no usa una versión antigua como sustitución silenciosa.

---

## Historial: tres títulos iniciales y sus fuentes oficiales

> **Corrección 0.1.16.14:** OpenOMF arranca con `vsync = false` por defecto. El lanzador migra una sola vez el perfil antiguo con VSync activado, conservando el resto de ajustes. No se toca RetroArch ni el vídeo global.

| Juego | Origen Linux x86-64 | Datos | Configuración y fullscreen |
| --- | --- | --- | --- |
| Taisei Project | GitHub Release **1.4.6**, `.tar.xz` (211 MB) | Completos en el paquete oficial; comprobación de volumen de recursos | Preferencias propias; Openbox solicita fullscreen de la ventana, sin tocar xrandr/RetroArch |
| OpenTyrian | GitHub Release **2.1.20260913**, `.tar.gz` (6 MB) | **Tyrian 2.1 freeware incluido** según README oficial; la preparación localiza los DAT reales | Datos pasados con `--data=`, preferencias personales del juego; Openbox solicita fullscreen |
| OpenOMF 2097 | GitHub Release **0.8.6**, **AppImage** (29,2 MB), extraída durante la construcción | Recursos originales y bibliotecas incluidas en la distribución oficial; verificación antes de generar ISO | Se ejecuta `AppRun` sin FUSE; rutas de configuración, estado y recursos privadas |

Las tres releases están fijadas en **`OPEN_ARCADE_RELEASES.json`** (URL, versión, nombre de archivo y SHA-256 proporcionado por GitHub). `PREPARAR_OPEN_ARCADE_OFICIAL.py preparar` las descarga, comprueba los hashes, extrae sin permitir rutas inseguras y crea lanzadores independientes dentro de `arcade/open_arcade/bundles`. Nunca descarga nada al abrir un juego.

**La ISO solamente se publica si** están presentes los tres `run.sh`, ejecutables verdaderos, los recursos detectados y las bibliotecas que necesita cada ELF (`ldd`). El constructor no utiliza las versiones Debian de `taisei` ni `opentyrian`, ni usa un ejecutable falso de OpenOMF. `--check` no ejecuta el juego, solamente valida la presencia del paquete.

La salida de vídeo es **independiente**: RetroArch conserva sus ajustes globales; Contacto/Circo 2 siguen su fullscreen propio; los juegos de OPEN ARCADE se ejecutan con sus ajustes y se solicita `fullscreen` a Openbox tan pronto como aparece la ventana. No se fuerza 1080p ni 60 Hz globalmente.

## Pruebas pendientes e informes

- Las pruebas de regresión locales usan archivos sintéticos para comprobar integridad, fallos seguros y rutas, **no sustituyen los paquetes auténticos**.
- En este entorno no fue posible descargar/ejecutar los archivos binarios desde GitHub. La etapa `open_arcade_releases_oficiales` se realiza en Bazzite mediante Podman Debian con Internet.
- Si alguna release cambia la disposición de archivos, la construcción deberá abortar e indicar el juego afectado: **no se enviará una ISO con una entrada incompleta**.
- Comprobar después la ejecución en pantalla completa, entrada, audio, retorno y duración de la sesión para cada uno de los tres títulos en el PC real. Usar F6 para abrir el terminal de rescate y `~/.local/state/tcw-arcade/open_arcade.log` para el registro.

## 0.1.16.14: por qué OpenOMF cambia a AppImage

La release Linux `.tar.gz` 0.8.6 falla en Debian 13 por `GLIBC_2.43` y librerías de red ausentes. La AppImage oficial está construida en Ubuntu 24.04. El constructor verifica SHA-256, ejecuta la **extracción en fase de compilación** (no en la consola), ejecuta `AppRun` de forma local y valida el ELF con las bibliotecas privadas incluidas. Si hay errores de versión o recursos ausentes, **aborta**. No se reemplaza GLIBC del sistema.

