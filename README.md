# TONY C. WARE ARCADE OS 0.1.16.20 — catálogo integral de prueba

**Revisión a 29/11/2026. 30 juegos: 19 originales de Tony C. Ware y 11 OPEN ARCADE.**

Se rescanean **21 repositorios** de OnRail76; de ellos 19 son juegos originales publicables, uno es GRIT ENGINE ZX (herramienta) y uno Ports-Privados (no distribuible). La colección integra dos juegos nuevos desde la última revisión: **NEPTUNO ATACA MASTER SYSTEM V1.0** y **RED ABYSS LEVIATHAN V1.0 (Spectrum 128K)**; actualiza **NEPTUNO ATACA ZX a V1.1.4**, **ESCORIA SIDERAL a V1.0.1**, **TARRACO a V1.0.1**. Todo por versiones publicadas y hashes oficiales, no pruebas sueltas.

OPEN ARCADE conserva sus siete entradas anteriores y añade **Frozen Bubble (Debian 13), LibreQuake 0.09-beta FULL (con QuakeSpasm Debian estable) y Nazi Zombies: Portable nightly Linux x86_64 (2026-11-26, SHA-256 fijada)**. Ambos FPS se descargan y verifican solo durante la construcción: no usan archivos comerciales de Quake, no instalan Flatpak ni requieren acceso a Internet para jugar. Se añaden licencias y créditos originales de los datos. **AstroMenace NO está incluido**, por decisión del autor.

**Carátulas:** conservadas las anteriores; LibreQuake usa el PNG HD original; nuevas portadas para Frozen Bubble y NZ:P son **provisionales elaboradas para el catálogo**, sustituibles por los PNG HD aprobados previamente cuando estén disponibles (no fueron recuperables en el paquete fuente). Nunca alterar versiones de otros juegos para obtener una portada.

**Construcción en Bazzite** (Internet solo para construir, desde carpeta nueva):

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh --comprobar
bash CONSTRUIR_EN_BAZZITE.sh
```

Salida esperada: `dist/TCW-Arcade-OS-0.1.16.20-amd64.hybrid.iso` y fichero `.sha256`. Para grabar en un USB dedicado, seleccionar **el disco completo**, no una partición, y verificar cuidadosamente el destino; grabar la ISO borra los datos del pendrive. La compilación no toca Bazzite y la ISO resultante no necesita conexión de red.

**Garantías que se conservan:** arranque sin cambios, Plymouth, Openbox, RetroArch con vídeo global del usuario, perfiles 48K/128K aislados, carátulas 600×846, retorno al selector, consola F6 con Fastfetch solo hardware y registro de errores. Solo se añade contenido en una revisión aparte. Se ha probado el código del constructor en pruebas locales; **no se ha arrancado esta ISO ni se han ejecutado estos nuevos juegos en hardware físico**.

**Importante sobre NZ:P:** `nightly` es un nombre de descarga mutable en GitHub. Este constructor exige SHA-256 de los bytes publicados el 26/11/2026; si publican una nightly diferente, fallará con seguridad en vez de instalar una compilación no probada. Consulte `CAMBIOS_0.1.16.20.md` para resolverlo sin sacrificar reproducibilidad.

Véanse `AUDITORIA_REPOSITORIOS_2026-11-29.md`, `PRUEBA_PENDRIVE_0.1.16.20.md` y `CAMBIOS_0.1.16.20.md`.

---

## Documentación histórica (las versiones siguientes NO describen el catálogo vigente)

> **Corrección 0.1.16.15:** OpenOMF arranca con `vsync = false` por defecto. El lanzador migra una sola vez el perfil antiguo con VSync activado, conservando el resto de ajustes. No se toca RetroArch ni el vídeo global.

> **Revisión de construcción 0.1.16.3:** kernel oficial estable Debian 13, sin Backports. Ver `CAMBIOS_0.1.16.3.md`.

# Histórico — TONY C. WARE ARCADE OS 0.1.16.17

Consola independiente de Tony C. Ware, basada en Debian 13 y con catálogo de videojuegos propios. Es un proyecto de software libre orientado a mini-PC x86-64, con interfaz dedicada a pantalla completa, música normalizada, selector grafito/rojo y funcionamiento sin Internet una vez instalada o arrancada la ISO.

## 0.1.16.17 — Todos los videojuegos originales publicados

**24 juegos y 24 carátulas:** **17 juegos propios** (2 Linux nativos, 7 Spectrum incl. Tarraco 128K, 1 Game Boy, 5 Atari y 2 Master System), más **7 OPEN ARCADE** con Maelstrom, SuperTux y los dos episodios Freedoom separados. Se conservan las carátulas ya disponibles y se descargan las nuevas oficiales desde etiquetas verificadas de GitHub.

**Corrección de descarga NEPTUNO ATACA:** el constructor anterior apuntaba a la release V1.0, ya retirada (HTTP 404). Se reemplaza por V1.1 con SHA-256 oficial. Si falla GitHub Releases, se intenta el archivo de la etiqueta, que debe coincidir con el SHA oficial; si difiere, aborta sin crear una ISO incompleta.

**Nuevos juegos:** TARRACO V1.0, ZX Spectrum **128K** con perfil específico aislado; CONTACTO 2010 Master System V1.0, independiente de la versión nativa PC. Ningún ajuste global de vídeo, audio, mandos, kernel, X11 o Plymouth cambia.

**No incluidos deliberadamente:** el banco de pruebas GRIT ENGINE ZX (no es un juego completo), Ports-Privados (archivo personal, no redistribuible sin examen de derechos), NZ:P (pendiente de tu prueba con mando) y Frozen Bubble (acordado para ampliar OPEN ARCADE, pero no empaquetado todavía en esta revisión del catálogo de repositorios).

El proyecto es un **kit de construcción**, no una ISO precompilada. La 0.1.16.14 conserva su condición de base confirmada en hardware; las últimas incorporaciones requieren pruebas reales.

Consulta `CAMBIOS_0.1.16.17.md` y `AUDITORIA_REPOSITORIOS_2026-11-27.md`.

## Historial de revisiones anteriores

## 0.1.16.15 — Fastfetch y nuevos Spectrum

- **Fastfetch en F6**, logo ASCII TCW blanco/rojo y exclusivamente hardware: equipo,
  CPU, GPU, RAM, pantalla y discos. No se ejecuta durante el arranque.
- **NEPTUNO ATACA** ZX 48K v1.0 y **ESCORIA SIDERAL** ZX 48K v1.0 añadidos al
  catálogo con sus TAP Gold Master y sus carátulas oficiales desde etiquetas v1.0.
  Los ficheros se descargan y verifican en Bazzite durante la compilación.
- **15 originales + 3 OPEN ARCADE = 18 juegos**, y 18 portadas uniformes.
- **Base conservada**: 0.1.16.14 validada en hardware; sin cambios de vídeo global,
  RetroArch, Openbox, Plymouth, OpenOMF o el mecanismo de regreso al selector.
- No se añaden todavía más títulos a OPEN ARCADE: requieren selección previa.

## 0.1.16.15 — OPEN ARCADE oficial con OpenOMF AppImage extraída

**Esta es la revisión vigente**; los apartados de versiones antiguas de más abajo se mantienen únicamente como historial y **no describen** el modo actual de vídeo.

- Se conservan los 15 juegos de la colección y **OPEN ARCADE** con exactamente 3 juegos (Taisei Project, OpenTyrian y OpenOMF 2097), sus tres carátulas originales, sus lanzadores y las descargas oficiales verificadas con SHA-256. La construcción obtiene los tres paquetes completos de sus GitHub Releases oficiales y bloquea la ISO si falta un ejecutable, un recurso o una dependencia; sin instalación posterior en el PC.
- El selector **no fuerza 1920×1080 ni altera Xorg**. CONTACTO 2010 arranca fullscreen desktop desde SDL2; Circo 2 desde Pygame; los juegos de OPEN ARCADE usan sus opciones propias o un intento de fullscreen por Openbox; RetroArch controla su propio vídeo global para todos los núcleos.
- RetroArch **Debian 1.20.0 es la referencia predeterminada** para aislar la regresión, con AppImage 1.22.2 disponible para comparación (F4). Las preferencias gráficas se guardan desde su menú (F3).
- F6 abre terminal de rescate con Fastfetch de hardware y logo ASCII TCW, sin cargar un escritorio. Ver **CAMBIOS_0.1.16.15.md** y **OPEN_ARCADE_INTEGRACION.md** para el detalle, las limitaciones y las pruebas.
- **Estado:** kit para construir ISO; pruebas locales superadas, ejecución real con GPU y mandos pendiente. OpenOMF 0.8.6 usa AppImage oficial **extraída al construir**: ver `CAMBIOS_0.1.16.15.md`.

## Histórico: 15 juegos propios antes de la revisión 0.1.16.17

- Linux nativo: CONTACTO 2010 v1.3 (logo de título legible corregido) y Circo Dimensional 2 v1.0.0.
- ZX Spectrum 48K (Fuse): Circo Dimensional, GRIT Claymore, Halcones Estelares, ERROR 2026, NEPTUNO ATACA y ESCORIA SIDERAL.
- Game Boy (Gambatte): Halcones Estelares GB.
- Atari 8 bits (Atari800, 130XE 128K, AltirraOS libre): La Noche de los Strigoi, SDI'86: Protocolo Final, Vórtice 5, Vórtice 6 (CAR tipo 42), Zak Attack.
- Sega Master System (Gearsystem, BIOS comercial desactivada): Willow's Flatulent Adventure.

## Reglas de uso

Todas las carátulas se convierten **realmente a 600 × 846 píxeles** mediante redimensionado directo, de modo que ocupan el mismo marco; se permite deformación leve para mantener exactamente el tamaño visual. Las ilustraciones originales se conservan y se verifican por hash antes de convertir.

RetroArch: **SELECT + START** cierra el juego y devuelve al selector; **F1** abre el menú; **ESC** sale desde el teclado. Pantalla completa con proporciones correctas. Spectrum: `fuse_size_border=none` y emulación 100 %. Atari: `atari800_system=130XE (128K)`, AltirraOS. Master System: `gearsystem_system=Master System / Mark III`.

**No aparecerán notificaciones flotantes:** se desactiva el OSD y se impide restaurar el último disco automáticamente. Se mantiene el sonido de RetroArch vía SDL2, que funciona en la 0.1.14.

## Hardware real — edición 0.1.16

- **Pantalla única Full HD 1920 × 1080**: Xorg configura la salida primaria antes del selector; se registra cualquier fallo de EDID/modo en `~/.local/state/tcw-arcade/video.log`. Sin cambiar el modo en los juegos.
- **CONTACTO 2010**: ventana SDL2 sin bordes ajustada al escritorio real, incluso en un kiosco Xorg sin gestor de ventanas; área lógica original 960 × 540 y escalado proporcional. Se conserva el logo corregido de V1.3.
- **Kernel Linux estable de Debian 13**: se instala mediante `linux-image-amd64` y se verifica durante la construcción; sin Backports ni dependencias añadidas de kernel. Comprobar con `uname -r` en la ISO arrancada (no se ha probado aquí el binario Live).
- **Firmware AMD/Intel y Mesa**: paquetes integrados en la ISO; Nouveau como única opción NVIDIA, sin instalar controladores NVIDIA privativos.
- **Mandos**: hotplug, cruceta y sticks en el launcher. RetroArch `udev` con perfiles oficiales incluidos durante la construcción; START+SELECT sigue cerrando al launcher.
- **Sin Internet pero con Bluetooth**: Wi-Fi y interfaces de red desactivadas, Bluetooth no bloqueado para mandos HID. Emparejar por primera vez un mando Bluetooth todavía puede requerir herramientas locales; no se necesita Internet.
- **Diagnóstico**: `tcw-diagnostico` muestra GPU, controlador, kernel, monitor, joysticks y registros desde el equipo real.

La 0.1.16 **no se considera validada en hardware físico hasta que se compruebe** en la RX 580 y al menos en un mini-PC Intel. No se garantiza 1080p si el monitor no anuncia ese modo: quedará un registro de incompatibilidad.

## Crear la ISO en Bazzite

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh --comprobar
bash CONSTRUIR_EN_BAZZITE.sh
```

Salida prevista: `dist/TCW-Arcade-OS-0.1.16.17-amd64.hybrid.iso` con checksum. No se incluye la ISO preconstruida: el constructor la genera en un contenedor Debian 13 sin cambiar el SO del equipo. Necesita red durante el build, pero la consola es offline.

Consulta `README_BAZZITE.md` para las comprobaciones de prueba y `CAMBIOS_0.1.16.md` para detalles. Las releases de ZX/GB se descargan con SHA-256 de GitHub, mientras que los seis archivos nuevos de Atari/SMS se incluyen en `juegos_aportados_originales/`, tal como los aportó el autor.

**Estado**: el kit pasa sus tests locales, pero la nueva ISO y los núcleos Atari/Gearsystem deben compilarse y probarse en Bazzite/Boxes. No se han hecho afirmaciones de compatibilidad jugable sin esa prueba.


**Revisión 0.1.16.2:** fallo C++ en CONTACTO al usar funciones SDL fuera del motor GRIT NOVA corregido. Ver `CAMBIOS_0.1.16.2.md`.


## 0.1.16.6 — experimento RetroArch AppImage

Sustituimos **solo el ejecutable utilizado por el selector** por la AppImage oficial RetroArch 1.22.2 Linux x86_64. Se descarga en la fase de construcción desde Libretro. El 1.20 instalado por Debian queda únicamente como respaldo diagnóstico. Ver `CAMBIOS_0.1.16.6.md` y `README_BAZZITE.md`. No se ha probado la AppImage en hardware real y no se garantiza aún que resuelva el error -11.


## 0.1.16.7 — diagnóstico controlado del `-11` en RetroArch

La captura de FUSE muestra inicialización de vídeo SDL2 justo antes de la
finalización SIGSEGV. Por eso se prueba `video_driver = "gl"` sobre Xorg,
con el audio SDL2 y todos los juegos originales intactos. F2 muestra el modo
real del último intento; F3 alterna GL/GLCORE/SDL2 para próximos lanzamientos
sin necesidad de reconstruir. Ver `CAMBIOS_0.1.16.7.md`.
**Pendiente de prueba en hardware**; no se promete un arreglo aún.

## 0.1.16.8 — vídeo global, controlado por RetroArch

Se retira el forzado de vídeo en `lanzar.sh` y el conmutador de drivers de
F3. Ahora **todos los núcleos** usan el mismo perfil personal
`~/.config/retroarch/retroarch.cfg`, inicializado una sola vez. Se guarda en
la salida. Desde F3 o **Opciones → Ajustes RetroArch** se abre RetroArch SIN
núcleo, para escoger el controlador en **Ajustes → Controladores → Vídeo**
(Vulkan, GLCore, GL, etc. según esté disponible) y guardar la configuración.
Tras cambiarlo, cerrar RetroArch y volver a entrar en un juego. Vulkan
apareciendo en la lista no demuestra por sí solo compatibilidad funcional;
`tcw-ver-retroarch` inspecciona el dispositivo gráfico y `vulkaninfo`.
Esta revisión no acredita haber corregido el fallo `-11`: queda por validar
con una prueba real en el equipo. La ISO Live sin persistencia externa pierde
los ajustes personales al reiniciar el USB; no los pierde al cambiar de juego.

## 0.1.16.9 — Diagnóstico y reparación de la sesión X11

La 0.1.16.8 mostró pantalla negra en F3 y en cualquier núcleo. En esta edición
se elimina la incompatibilidad de diseño entre **Xorg sin gestor de ventanas**
y `video_windowed_fullscreen=true`, iniciando **Openbox sin escritorio** antes del
selector. RetroArch parte de `video_driver=gl` como valor **global inicial**; el
usuario puede cambiarlo dentro de Ajustes de RetroArch (no por plataforma).

Se mantiene AppImage 1.22.2 como motor inicial y se añade una comparación
manual con RetroArch Debian 1.20 mediante F4 u Opciones > Motor RetroArch.
F5 u Opciones > Recuperar Vídeo GL permite deshacer un ajuste gráfico incompatible.
F2 captura vídeo del sistema (GL/Vulkan), gestor X11, ejecutable y errores.
Los 13 juegos anteriores, núcleos y ejecutables nativos se mantienen sin cambios.

**No se afirma que el problema del PC real esté resuelto hasta probar la ISO.**
La prueba de Openbox/Xvfb verifica el protocolo X11, no el renderizado de la GPU
real ni el funcionamiento final de la AppImage. Ver `CAMBIOS_0.1.16.9.md`.

### T-Crisis 4 (4.3.1)

Nuevo título nativo SDL2 con mandos y hasta cuatro jugadores. La carátula oficial
creada para el catálogo se incluye. `PREPARAR_TCRISIS4.py` obtiene el commit
fijado del repositorio MIT, compila el ejecutable en el contenedor Debian 13 y
copia todos los datos a la ISO; no requiere Flatpak ni conexión al jugar.
La integración exige comprobaciones del usuario arcade, bibliotecas y SHA-256.
**No se ha podido probar el binario ni una partida en este entorno sin red.**
