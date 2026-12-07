# ARCADE OS 0.1.9 — EDICIÓN FULLSCREEN NATIVOS

Objetivo: resolver que CONTACTO 2010 y especialmente CIRCO DIMENSIONAL 2
arranquen en ventana en vez de ocupar toda la pantalla en GNOME Boxes.

## Cambio fundamental

Los AppImage oficiales de v0.1.8 no se podían configurar con garantías para
bloquear el modo ventana. En esta edición se **recompilan desde los fuentes
oficiales etiquetados**, aplicando parches a copias locales, sin modificar los
repositorios de los juegos ni alterar sus versiones normales para PC.

Versiones de origen exactas:

- CONTACTO 2010, tag `v1.2.1`, commit `24028cb965f34312b099ef50fec66297d36624c1`.
- CIRCO DIMENSIONAL 2, tag `v1.0.0`, commit `596321be11ae19bd143a5606ccca7a225e9a9b46`.

## CONTACTO 2010

- Crea ventana SDL2 con **SDL_WINDOW_FULLSCREEN_DESKTOP** desde el inicio, sin
  forzar cambio de resolución de vídeo.
- Escala la resolución lógica 960 × 540 a la pantalla conservando proporciones.
- Retira la opción «PANTALLA COMPLETA» del menú principal, adapta los índices
  de opciones y elimina el texto de F11.
- F11 no cambia a ventana.
- Construye el ejecutable C++ nativo desde fuentes Debian usando el script de
  compilación del juego (`desarrollo/COMPILAR_LINUX.sh`).
- Los datos del usuario se guardan en `~/.local/share/contacto2010`.

## CIRCO DIMENSIONAL 2

- Empieza inmediatamente con `pg.display.set_mode((0,0), pg.NOFRAME)`, usando
  el tamaño del escritorio de Xorg sin cambiar de modo de pantalla.
- Conserva el escalado proporcional de 480 × 300 con bandas cuando sean necesarias.
- Elimina la transición F11 a `pg.FULLSCREEN`, que fallaba en GNOME Boxes, y actualiza la ayuda para no sugerir F11.
- Utiliza **pygame-ce 2.5.8** de un wheel Linux para Python 3.13, instalado
  de forma offline en un virtualenv incluido en la ISO.
- Mantiene el código y recursos originales, salvo los cambios explícitos
  en `circo/game.py`. Configuración en `~/.config/circo-dimensional-2`.

## Constructor y dependencias

- `DESCARGAR_JUEGOS_OFICIALES.sh` descarga solo dos carátulas, con SHA-256.
- `PREPARAR_NATIVOS_FULLSCREEN.sh` descarga las etiquetas y valida sus SHA de
  commit, parchea, compila/copia fuentes y descarga el wheel de pygame-ce.
- El hook Debian instala el venv de Circo sin Internet, comprueba las
  dependencias de CONTACTO y elimina el wheel temporal de la ISO.
- El selector, splash, música normalizada, medidores reales L/R, fundidos,
  opciones y apagado de v0.1.8 permanecen intactos.

## Estado de verificación

Pruebas de código incluidas en `validar.sh`: sintaxis, cambios de fullscreen,
catálogo de dos juegos, hashes/etiquetas y el resto de validaciones anteriores.

**Todavía falta una compilación completa en Bazzite y ejecutar la ISO en GNOME
Boxes y en mini-PC real.** El diseño evita el modo ventana; queda por confirmar
que el controlador X11 de la VM presenta el modo sin bordes correctamente.

## Mandos

No se modifican los controles del juego. La redirección de USB/Bluetooth en
GNOME Boxes Flatpak no es prueba concluyente de compatibilidad física. Probar
un mando conectado directamente al mini-PC/PC arrancado desde USB.
