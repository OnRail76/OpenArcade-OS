# Informe de pruebas — TONY C. WARE ARCADE OS 0.1.16.10

Fecha del proyecto: 24 de noviembre de 2026.

## Pruebas ejecutadas en el entorno de desarrollo

- `bash validar.sh`: **116 pruebas automatizadas de regresión superadas**. Incluye compatibilidad de catálogo, rutas, 3 carátulas OPEN ARCADE, conservación de núcleo, arranque global de RA, no modificación del modo físico de X11, Pygame y SDL fullscreen independientes, recuperación y terminal.
- Invocación de Taisei con ejecutable ficticio: escribe registro, termina y no relanza el programa; `--check` informa no disponible cuando faltan binarios.
- Protocolo de ventanas X11: bajo Xvfb a 1280×720, Openbox y xterm de prueba, `wmctrl` aplica `_NET_WM_STATE_FULLSCREEN` y `xprop` confirma ese estado. **No mide la tasa de FPS ni prueba la RX 580 real.**
- `bash -n` para scripts de producción; `py_compile` Python; manifiesto JSON válido; originales locales aportados comprobados con los scripts de build.
- La compilación de la ISO no ha sido ejecutada en este entorno. La descarga de fuentes, paquetes Debian y el hardware real requieren la construcción sobre Bazzite y una prueba Live posterior.

## Lo que NO acredita esta batería

No garantiza que todos los juegos abiertos acepten la pantalla completa desde el primer fotograma, ni que Vulkan/GL funcionen con un driver específico, ni que RetroArch de Debian y sus núcleos arranquen sin SIGSEGV en la GPU. Tampoco inventa datos del juego que no se han proporcionado: la ausencia de binario y datos se refleja como una entrada pendiente en OPEN ARCADE.

## Pistas y resultados que debe producir la prueba real

1. Registrar el modo EDID real de la pantalla con `xrandr --current` desde F6, en lugar de asumir 1920×1080/60 Hz.
2. Abrir F3 de RetroArch Debian sin núcleo, guardar foto de pantalla o F2 después del retorno.
3. Lanzar Game Boy y luego Spectrum, con el mismo motor/driver. Si falla en ambos, el problema está antes del núcleo específico.
4. Cambiar solo F4 a AppImage y repetir; contrastar con Debian con idéntico vídeo.
5. Lanzar CONTACTO y Circo 2 para distinguir fullscreen SDL/Pygame de la salida de RA.
6. Abrir juegos OPEN ARCADE y comprobar qué tecnologías gráficas sí funcionan. Registrar código de salida y resultado de pantalla completa.

Archivos de log en `/home/arcade/.local/state/tcw-arcade/`: `selector.log`, `retroarch.log`, `open_arcade.log`, `openbox.log`, `arranque.log`. Desde otra terminal usar Ctrl+Alt+F3.
