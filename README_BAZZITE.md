# Construcción y primera prueba — 0.1.16.19 (30 juegos)

Desde la carpeta del **proyecto completo 0.1.16.19**:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh --comprobar
bash CONSTRUIR_EN_BAZZITE.sh
```

El archivo resultante será `dist/TCW-Arcade-OS-0.1.16.19-amd64.hybrid.iso`, con `.sha256` y log `dist/CONSTRUCCION_PODMAN.log`. No está compilado en el ZIP: necesita Podman e Internet solo durante la construcción. La consola funciona offline.

**Mantén la 0.1.16.14 intacta** como referencia funcional. Esta prueba integra los 19 juegos propios, diez OPEN ARCADE (incluidos Frozen Bubble, LibreQuake con QuakeSpasm y NZ:P) y sus 29 carátulas. Primero probar en USB dedicado en el mismo PC real y después otro equipo si procede. Lleva un registro de qué juegos, mandos, audio, fullscreen y retorno funcionan; consulta `PRUEBA_PENDRIVE_0.1.16.19.md`.

**Si falla NZ:P:** quizá haya cambiado la nightly que publica GitHub. No elimines la comprobación SHA-256: conserva o aporta la compilación exacta descrita en `PREPARAR_NZP.py`. Las versiones nuevas deben revisarse separadamente. Consulta primera línea `ERROR` de `dist/CONSTRUCCION_PODMAN.log` si falla la compilación.

---

## Archivo histórico de instrucciones anteriores

# Actualización 0.1.16.17 — 24 videojuegos (17 propios + 7 OPEN ARCADE)

Corregido el HTTP 22 de la descarga de NEPTUNO ATACA actualizando al release oficial V1.1, y añadidos TARRACO V1.0 (Spectrum 128K aislado) y CONTACTO 2010 Master System V1.0. Cada juego y portada se verifican antes de construir la ISO. El kernel, arranque, splash, RetroArch global y juegos OPEN ARCADE se conservan sin cambios.

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

La ISO se genera en `dist/TCW-Arcade-OS-0.1.16.17-amd64.hybrid.iso`. No está compilada en el ZIP de proyecto. Si ya tenías una carpeta 0.1.16.16, **utiliza el ZIP completo 0.1.16.17 en un directorio nuevo**, o aplica el parche correspondiente de fuentes para evitar confusiones con cachés antiguas. Los datos se descargan en Bazzite antes de arrancar Podman y se verifican siempre. La ISO final funciona sin Internet.

## Histórico de revisiones

# Actualización 0.1.16.17 — 22 juegos, cuatro OPEN ARCADE nuevos

Sobre 0.1.16.15 se incorporan Maelstrom, SuperTux y Freedoom Episodios 1 y 2 por separado. Freedoom procede de **nightly 0.14 alpha** con únicamente dos IWAD de campaña; Woof! 15.2 es el motor. Los paquetes Debian se instalan durante la fabricación de la ISO; ningún juego descarga contenido después de arrancar la consola. Las cuatro carátulas HD propias se convierten durante la construcción y se conservan sus fuentes originales.

**Primero:** `bash validar.sh`. **Después:** `bash CONSTRUIR_EN_BAZZITE.sh`. El resultado se denomina `dist/TCW-Arcade-OS-0.1.16.17-amd64.hybrid.iso`. La ISO todavía requiere prueba con mandos y pantalla real. La base 0.1.16.14 y todos sus parámetros gráficos permanecen sin cambios.

El detalle y las limitaciones técnicas están en `OPEN_ARCADE_INTEGRACION.md`. Las referencias a 18 juegos que aparecen a continuación pertenecen al **histórico de la versión 0.1.16.15**, no al catálogo actual.

---

> **Estado base probado (0.1.16.14):** OpenOMF arranca con `vsync = false` por defecto. El lanzador migra una sola vez el perfil antiguo con VSync activado, conservando el resto de ajustes. No se toca RetroArch ni el vídeo global.

# TONY C. WARE ARCADE OS 0.1.16.15 — construcción en Bazzite

**Novedad 0.1.16.15:** Fastfetch personalizado en F6, NEPTUNO ATACA y ESCORIA SIDERAL ZX 48K, manteniendo el funcionamiento de 0.1.16.14. Consulte `CAMBIOS_0.1.16.15.md`.

**IMPORTANTE:** Esta entrega es el kit completo para construir la ISO, no una ISO ya compilada. Necesita Internet durante la construcción para descargar fuentes públicas y construir núcleos y juegos; el sistema que se obtiene es offline.

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh --comprobar
bash CONSTRUIR_EN_BAZZITE.sh
```

La construcción usa Debian 13 en Podman. **No modifica ni reinstala Bazzite**. Reserva al menos 10 GB libres. Salida esperada: `dist/TCW-Arcade-OS-0.1.16.15-amd64.hybrid.iso` (y archivo `.sha256`).

## Nota vigente de 0.1.16.15 — vídeo separado y OPEN ARCADE

**Las referencias históricas a forzar 1080p en este mismo README describen la 0.1.16, pero ya NO son aplicables.** La revisión actual no impone `xrandr`, ni resolución ni Hz a todos los programas. Xorg detecta el modo; CONTACTO 2010, Circo Dimensional 2 y RetroArch gestionan su fullscreen por separado. RetroArch Debian es el motor inicial, no la AppImage. Openbox se conserva únicamente como gestor de ventanas ligero.

El catálogo contiene **15 juegos de Tony C. Ware + 3 OPEN ARCADE** (Taisei Project, OpenTyrian y OpenOMF 2097), con **18 carátulas** tras la fase de preparación. Los tres juegos se descargan de sus **GitHub Releases oficiales para Linux x86-64** durante la construcción, se comprueban mediante SHA-256 y se integran con sus datos en la ISO. OpenTyrian incluye los datos freeware. No es necesaria ninguna instalación ni configuración posterior. **Aún hay que comprobar los binarios oficiales y su renderizado en la GPU real; el constructor aborta si detecta recursos o dependencias faltantes.** Consulta `OPEN_ARCADE_INTEGRACION.md`.

**IMPORTANTE, corrección 0.1.16.15:** OpenOMF utiliza la AppImage 0.8.6 oficial extraída durante la construcción; sustituye la release tar Linux incompatible con Debian 13 (`GLIBC_2.43`). No se instala ni monta la AppImage durante el uso y no cambia GLIBC del sistema. Ver `CAMBIOS_0.1.16.15.md`.

Pruebas de regresión en orden: F3 RetroArch Debian; juego GB; juego Spectrum; F4 AppImage para comparar; CONTACTO y Circo 2 fullscreen; juegos OPEN ARCADE. F2 enseña registro RA, F6 abre xterm de rescate sobre Openbox. No se ha arrancado esta ISO en PC real. El kit completo no contiene la ISO creada.

## Biblioteca: 15 videojuegos de Tony C. Ware

Dos Linux nativos: CONTACTO 2010 v1.3 (logo visible corregido) y Circo Dimensional 2 v1.0.0.
Seis ZX Spectrum 48K: Circo Dimensional, GRIT Claymore, Halcones Estelares, ERROR 2026, NEPTUNO ATACA y ESCORIA SIDERAL.
Uno Game Boy: Halcones Estelares GB.
Cinco Atari 130XE: La Noche de los Strigoi, SDI'86: Protocolo Final, Vórtice 5, Vórtice 6 (cartucho CAR Atarimax 1 MB tipo 42) y Zak Attack.
Uno Master System: Willow's Flatulent Adventure.

Los seis archivos Atari/SMS y sus carátulas proporcionados por el autor están físicamente incluidos en el ZIP; los otros nueve juegos y carátulas se obtienen de repos/releases oficiales y se verifican.

**Fastfetch F6:** CPU, GPU, RAM, pantalla, discos y equipo; logo ASCII TCW blanco/rojo. El shell de diagnóstico y `journalctl -b -f` permanecen disponibles, sin acceso a red.

## Reglas de operación

- Todas las carátulas se convierten mediante `resize` directo a **600 × 846**, sin bandas, sin preservar proporciones si son distintas. La imagen ocupa el 100 % del marco seleccionado.
- Los cuatro núcleos RA arrancan a pantalla completa. Spectrum: borde `fuse_size_border=none`. Atari: 130XE de 128 KB y AltirraOS libre. Master System: BIOS comercial desactivada.
- **Sonido SDL2 conservado de 0.1.14.** No hay notificaciones superpuestas de RetroArch. No intenta restaurar el disco de una sesión anterior.
- **START + SELECT**: salir al selector. **F1**: opciones RA. **ESC**: salir del RA usando teclado.

## Pruebas prioritarias

1. Comprobar el selector con trece carátulas del mismo tamaño visual y elegir los seis nuevos juegos.
2. Comprobar Atari 130XE en XEX y CAR, y Willow en Master System; los núcleos deben abrirse fullscreen y producir sonido.
3. Comprobar juegos Spectrum sin avisos de disco previo ni mensajes flotantes.
4. Comprobar el menú F1 y la salida directa con START + SELECT; los mandos físicos no pueden verificarse en todas las instalaciones de Boxes.
5. Comprobar logo legible en el título de CONTACTO 2010 y retorno al selector.

**Limitación:** las pruebas automáticas estáticas no demuestran aún que Atari800/GEARSYSTEM hayan compilado y arrancado con éxito; el constructor aborta si falta un núcleo, un juego o una carátula. No usar en hardware sin antes probar la imagen.


## Novedades de la 0.1.16: prueba en equipo real

Comprueba que el arranque es 1080p a 60 Hz. Los controladores gráficos, firmware y kernel estable proceden de Debian 13, descargados **durante la compilación**. Ningún juego necesita Internet en la consola.

Pruebas prioritarias: (1) mando USB en el selector (cruceta, stick, A, B); (2) START+SELECT en RetroArch; (3) contacto a fullscreen completo sin recortes; (4) sonido y carátulas; (5) desde tty3 con Ctrl+Alt+F3 ejecutar `sudo tcw-diagnostico` y comprobar `uname -r` y `video.log`. La consola no incluye aplicaciones de red.

Si la imagen muestra un trozo en la RX 580, conserva el fichero `/home/arcade/.local/state/tcw-arcade/video.log` y los detalles de `tcw-diagnostico`. No pruebes resoluciones distintas sin registrar el resultado.

## Revisión del constructor 0.1.16.1 — errores `chown` al salir

En la versión 0.1.16, al fallar una compilación antes de preparar los juegos
nativos, el script intentaba cambiar el propietario de carpetas `runtime` y de
`VERSIONES_NATIVAS.txt` que todavía no existían. Esto generaba avisos secundarios
de `chown` que no eran la causa original del fallo.

Esta revisión deja de intentar modificar rutas ausentes y registra toda la salida
del contenedor en `dist/CONSTRUCCION_PODMAN.log`. El marcador `ETAPA` indica qué
fase estaba ejecutándose cuando falló. Para ver los mensajes más útiles:

```bash
bash LEER_ERROR_CONSTRUCCION.sh
```

La imagen Live resultante sigue llamándose `TCW-Arcade-OS-0.1.16.15-amd64.hybrid.iso`.
No se han sustituido binarios de juegos por carpetas ficticias.

## Revisión 0.1.16.2 — error SDL en CONTACTO 2010

Se elimina el uso accidental de tres APIs SDL2 no declaradas por GRIT NOVA.
La copia local de CONTACTO abrirá directamente a 1920×1080 sin bordes; Xorg
fija previamente ese modo con `tcw-fijar-1080p`. Se ejecuta un chequeo de
compatibilidad de las funciones SDL antes de compilar. Para probar:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

Esta corrección **no cambia** ningún juego de GitHub ni los 13 títulos de la ISO.


### Si utilizas el parche 0.1.16.3 sobre la 0.1.16.2

Extrae el parche en la carpeta del proyecto, **sobrescribiendo** los ficheros, y ejecuta `bash validar.sh` y `bash CONSTRUIR_EN_BAZZITE.sh`. Ambos eliminan la fuente Backports heredada mediante el script incluido `APLICAR_CORRECCION_KERNEL.sh`. No se alteran los repositorios ni los drivers del PC anfitrión.


### 0.1.16.4 — Video RetroArch en hardware real

El selector y los juegos nativos ya funcionaron en el PC real. Los cuatro núcleos
comunican con RetroArch; la nueva base fija SDL2/software sobre X11 para evitar
los problemas del vídeo GL en Xorg kiosco. Ver `CAMBIOS_0.1.16.4.md`.
Si sigue apareciendo pantalla negra, leer el registro con `tcw-ver-retroarch`
en la consola de la ISO o buscar `retroarch.log` en el directorio de estado de arcade.


### 0.1.16.5 — Regreso y diagnóstico SIGSEGV

El retorno al launcher descarta la tanda de eventos anterior y espera a soltar
el botón antes de volver a permitir entrar en un juego. Ante error RetroArch
`-11` se muestra una pantalla de diagnóstico en la televisión, que se puede
cerrar con B/INTRO/ESC. F2 vuelve a mostrarla. Ver `CAMBIOS_0.1.16.5.md`.
**No se ha corregido todavía el SIGSEGV**, pendiente del registro real.


## Revisión 0.1.16.6 — RetroArch 1.22.2 oficial en AppImage

La 0.1.16.4 dio `-11` tanto en Boxes como en PC real. Esta edición prueba **otro ejecutable**, el paquete AppImage oficial de RetroArch 1.22.2. Se descarga antes de generar la ISO, desde Libretro, dentro del contenedor Debian. El paquete original `.7z` tiene unos 180 MiB; necesitarás Internet y algo más de espacio durante la **construcción**, pero el USB Live seguirá completamente offline.

El ejecutable oficial se coloca en `/opt/tcw-arcade-os/retroarch/appimage/`. Los cuatro núcleos permanecen donde estaban y el sistema conserva el paquete RetroArch 1.20 de Debian únicamente como copia de diagnóstico (no lo usa el selector). El hook comprueba la presencia del AppImage y su runtime FUSE antes de publicar una ISO.

**En Bazzite**, tras descomprimir el ZIP 0.1.16.6 en una carpeta nueva:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh --comprobar
bash CONSTRUIR_EN_BAZZITE.sh
```

El constructor usa una caché bajo `dist/cache`, de modo que una segunda construcción reutiliza la descarga si es válida. Para instalarlo como parche sobre 0.1.16.5, extrae el ZIP de parche **en la raíz del proyecto** y sobrescribe archivos, luego ejecuta los mismos tres comandos.

**Prueba real:** abrir primero Halcones Estelares GB y un juego ZX; después Atari y Master System. Si hay un `-11`, abre tty3 y copia `tail -n 50 ~/.local/state/tcw-arcade/retroarch.log`. El propósito es comprobar si cambiar el ejecutable soluciona el fallo, **no se afirma que ya esté corregido**.


## Revisión 0.1.16.7 — cambio de ruta gráfica

Tras recibir la captura real del bloqueo, la ruta de vídeo SDL2 es la primera
sospechosa: FUSE y pantalla aparecen inicializados antes del SIGSEGV. Esta
revisión **cambia solo el vídeo de RetroArch a OpenGL/GLX**. El audio sigue en
SDL2 y los juegos nativos no cambian. Se mantiene el ejecutable 1.22.2.

- **F2**: últimas líneas del intento, incluyendo ejecutable y vídeo elegido.
- **F3**: cambiar para el siguiente juego `GL` → `GLCORE` → `SDL2` → `GL`.
  La preferencia persiste en el USB Live mientras dure la sesión y, si se
  instala en disco, entre arranques. No se auto-reintentan juegos que fallan.
- Prueba controlada: con **GL**, abrir Halcones Estelares (ZX); si aún hay `-11`,
  pulsar F3 para **GLCORE** y volver a abrirlo. Después probar Game Boy.

Construye con los mismos tres comandos ya indicados. **La solución aún tiene
que verificarse en el PC real**: la prueba estática no puede garantizar el
comportamiento de GLX/SDL en esa máquina.


## 0.1.16.8 — El vídeo se elige DENTRO de RetroArch

F3 desde el selector (también Opciones → Ajustes RetroArch con el mando) abre
RetroArch 1.22.2 sin cargar ningún núcleo. En la propia interfaz:
1. Ajustes → Controladores → Vídeo: seleccionar Vulkan, GLCore o GL.
2. Salir del menú de RetroArch para que el perfil personal se guarde.
3. Abrir cualquier juego desde el selector: **todos usan ese mismo vídeo global**.

Si el menú carga pero FUSE cae al iniciar un juego, eso no prueba fallo Vulkan:
consultar F2, probar primero otro núcleo (Gambatte GB) y obtener
`tcw-ver-retroarch` desde una terminal dentro de la sesión X11. El comando
imprime el perfil, `glxinfo` y `vulkaninfo --summary` para distinguir problemas
de GPU de los que ocurren al cargar el núcleo. El selector ya no escribe
`~/.config/tcw-arcade/retro-video` ni sobrescribe ajustes globales.
En una Live ISO sin persistencia, los cambios duran solo la sesión.

## 0.1.16.15 — Reparación de ventana completa y diagnóstico comparativo

1. Descomprime la nueva versión en una carpeta limpia (o aplica el parche sobre
   **0.1.16.8**) y ejecuta `bash validar.sh` y `bash CONSTRUIR_EN_BAZZITE.sh`.
2. Prueba F3: debería abrir el menú del motor **AppImage 1.22.2**, con controlador
   de vídeo global **gl**, bajo el gestor de ventanas liviano Openbox.
3. Si sigue en negro, intenta **Alt+F4** para regresar al selector (o
   START+SELECT si RetroArch procesa el mando). Pulsa F2 y fotografía el registro.
4. Pulsa F4 para alternar **AppImage 1.22.2 / Debian 1.20.0** en todos los juegos
   y F3 para comprobar el menú con el segundo ejecutable. No se cambian los núcleos.
5. Si un ajuste Vulkan/GLCORE vuelve a dejar la pantalla negra, F5 restaura
   **solamente** el vídeo global a `gl`, guardando una copia del perfil anterior.

Estas funciones también están en Opciones, accesibles con mando. Si ambos
programas siguen fallando, el diagnóstico F2 incluirá el estado de Openbox,
OpenGL/Mesa y Vulkan. Adjunta la captura: **los tests locales no prueban la GPU real**.
