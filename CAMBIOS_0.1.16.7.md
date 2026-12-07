# TONY C. WARE ARCADE OS — 0.1.16.7 — separar video SDL2 / OpenGL

## Evidencia real recibida el 24 de noviembre de 2026

En el PC real la pantalla de diagnóstico muestra a FUSE cargando ZX (256x192,
50 Hz), detección de pantalla 1920x1080@60 Hz y el registro terminando justo
tras enumerar las pantallas del controlador SDL2 de RetroArch; el selector
recibió SIGSEGV (-11). Las búsquedas de `POKES/*.pok` son opcionales y no
identifican por sí mismas la causa. Una captura de las últimas líneas no
prueba cuál fue la instrucción que provocó el fallo.

La versión 0.1.16.6 había cambiado el ejecutable a RetroArch 1.22.2 pero
mantenía `video_driver = "sdl2"`; por tanto el nuevo ejecutable seguía usando
la misma ruta gráfica sospechosa.

## Corrección acotada

- El vídeo de RetroArch usa **`video_driver = "gl"`** por defecto (OpenGL/GLX
  sobre Xorg) en lugar de SDL2. Debian 13 ya incluye Mesa/GLX en la ISO.
- El audio continúa con `audio_driver = "sdl2"`, sin cambiar los mandos udev.
- F3 en el selector alterna **gl → glcore → sdl2 → gl** para el *siguiente*
  juego. Guarda la selección en `~/.config/tcw-arcade/retro-video`, en el
  área escribible del usuario; no exige reconstruir otra ISO para comparar.
- Al elegir SDL2 se mantiene el renderer por software original; GL no hereda
  `SDL_RENDER_DRIVER=software`. El registro distingue explícitamente modo,
  ejecutable, DISPLAY, núcleo y ROM; en modo GL añade datos de `glxinfo -B`.
- F2 enseña cabecera/versión/modo del último intento además del final del log.
- **No se ejecutan reintentos automáticos**; el selector mantiene su protección
  contra el doble lanzamiento al volver de un juego.

**Sin cambios:** 13 juegos, carátulas, ejecutables nativos, núcleos libretro,
RetroArch 1.22.2 AppImage, SO/firmware, audio y mandos.

## Verificación y límites

`bash validar.sh` verifica sintaxis y reglas de integración; no puede probar la
interacción física de Mesa/SDL/OpenGL con RX 580 ni con GNOME Boxes. Es una
**prueba correctiva controlada**, no una afirmación de que el `-11` esté resuelto.

En la ISO generada: probar un Spectrum (FUSE) y luego un Game Boy. Si sigue
fallando, abrir F2 y fotografiar la pantalla (que ahora incluye el modo usado).
F3 cambia a GLCORE; repetir una vez. Si ambos fallan, conservar el log completo
para aislar el fallo con `coredumpctl` o `gdb` (no incluidos en el Live mínimo).
