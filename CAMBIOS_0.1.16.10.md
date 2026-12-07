# TONY C. WARE ARCADE OS — 0.1.16.10

## Corrección estructural: la pantalla completa pertenece a cada aplicación

La regresión de RetroArch se manifestó después de la 0.1.15: en la 0.1.16 se añadió una política de resolución global (`tcw-fijar-1080p`) para intentar resolver únicamente el arranque a pantalla completa de CONTACTO 2010 y Circo Dimensional 2. No está demostrado que dicho cambio sea la **única** causa del cierre con `-11`, pero es innecesario y perjudica la independencia de los motores gráficos.

**Cambios aplicados:**

- El arranque de Xorg/Openbox ya no invoca `tcw-fijar-1080p` ni cambia el modo físico. Xorg elige el modo anunciado por EDID. El selector se adapta a cualquier resolución y mantiene la proporción 16:9 de su interfaz.
- CONTACTO 2010 vuelve a abrir desde el inicio con `SDL_WINDOW_FULLSCREEN_DESKTOP` en el **propio juego**, manteniendo resolución lógica 1280×720 y escalado. No modifica RetroArch, Xorg ni ningún repositorio de GitHub.
- Circo Dimensional 2 inicia con Pygame `FULLSCREEN` según el tamaño de pantalla que el monitor ofrece; tampoco altera RetroArch ni requiere `xrandr`.
- RetroArch dispone de una sola configuración global (`~/.config/retroarch/retroarch.cfg`) para todos sus núcleos. Se recupera la base conocida de 0.1.15, sin inyectar `video_driver`, `input_driver` ni controladores por sistema. RetroArch ofrece su propia pantalla completa. Los cambios efectuados desde su menú se guardan cuando se sale correctamente.
- La instalación de Debian 1.20.0 es ahora la predeterminada; F4 permite comparar con la AppImage 1.22.2 sin cambiar los juegos. La AppImage es **solo comparación**, no una corrección supuesta.
- Openbox se conserva sin escritorio como gestor X11 ligero. F6 (o la opción RESCATE del menú) abre una terminal xterm sobre la misma sesión; Ctrl+Alt+F3 da acceso a otra consola.
- El selector tiene **dos secciones independientes**: COLECCIÓN TONY C. WARE (13) y OPEN ARCADE (3). Se cambia con Arriba/Abajo, cruceta vertical o TAB; Izquierda/Derecha recorre cada colección.
- Se añaden **3 carátulas aportadas por el usuario** para OPEN ARCADE, normalizadas a PNG 600×846. Las 13 originales se completan durante el build: total final **16**.
- OPEN ARCADE incorpora un lanzador independiente de RetroArch para juegos Linux x86-64. Los juegos instalados que tienen opción de pantalla completa la reciben; otros reciben el mensaje X11 `_NET_WM_STATE_FULLSCREEN` de Openbox por `wmctrl`, si su ventana permite identificar el proceso. No hay garantía universal hasta probar cada juego.
- La ISO instalará solamente `taisei` y `opentyrian` para OPEN ARCADE. OpenOMF aparece con su portada y **pendiente de ejecutable Linux genuino**. OpenTyrian se considera pendiente hasta disponer de sus datos de juego originales.
- `OPEN_ARCADE_INTEGRACION.md` documenta para cada título los paquetes, datos necesarios, modalidad de fullscreen y prueba en la ISO.
- El diagnóstico incorpora los registros de OPEN ARCADE y la configuración global RetroArch; se retira el texto obsoleto «Resolución prevista 1920×1080 60 Hz».

## Verificación

Se ejecuta `bash validar.sh` y se añade `pruebas/test_open_arcade_01610.py`, con comparaciones de catálogo, tres carátulas, ninguna modificación de Xorg, SDL/Pygame fullscreen independientes, perfil de RetroArch, navegación entre zonas y disponibilidad de los tres juegos. El resultado es local, **no una prueba de la GPU real**.

## Protocolo de búsqueda de regresión (no cambiar cinco variables a la vez)

1. Arrancar; verificar selector y ambas zonas. F6 → `xrandr --current` para registrar resolución **real** y confirmar que Xorg no la impone.
2. F3 con RetroArch Debian (predeterminado), sin núcleo. Si negro, F2 tras volver; probar `glxinfo -B`, `vulkaninfo --summary` y `retroarch.log` en F6.
3. Ejecutar juego Game Boy, Spectrum, Atari y Master System por ese orden. Si se cuelga, registrar qué núcleo y qué backend muestra F2.
4. F4 → AppImage 1.22.2. Repetir F3 y el mismo juego; comparar registros. Cambiar **solamente** el motor, no el controlador de vídeo en esta primera comparación.
5. Abrir CONTACTO y Circo 2; verificar fullscreen nativo y vuelta al selector. Después probar Taisei, OpenTyrian y OpenOMF (estos dos últimos solo cuando tengan datos y binarios reales); comprobar visualmente fullscreen, sonido, mandos y cierre.
6. Si RA falla en ambas versiones, volver al árbol de 0.1.15 y comparar Xorg, bibliotecas, firmware y variables de entorno en la GPU; no atribuir automáticamente el error a un núcleo ni a Openbox.

## Estado honesto

Se entrega un **kit de construcción** con código, carátulas y scripts. No contiene una ISO ya compilada ni juegos abiertos no redistribuidos. No se ha probado el resultado en el PC real. Taisei y OpenTyrian se instalan desde Debian durante el build; los datos genuinos de Tyrian y el ejecutable Linux de OpenOMF siguen pendientes.
