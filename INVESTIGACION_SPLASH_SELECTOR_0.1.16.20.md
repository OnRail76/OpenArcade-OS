# Investigación del splash persistente — TCW Arcade OS

## Observación real
La pantalla de inicio se mantuvo mientras se oía música del selector y el mando abrió CONTACTO 2010. Al salir, la pantalla de selector no se hizo visible.

## Evidencia en fuentes 0.1.16.19
- `plymouth-quit.service.d/tcw-handoff.conf` ejecutaba `plymouth quit --retain-splash`.
- `tcw-arcade-session` añadía un segundo puente visual con `feh --bg-max` antes de iniciar Openbox y `selector.py`.
- `selector.py` creaba la pantalla Pygame fullscreen mediante `pg.display.set_mode((0,0),pg.FULLSCREEN)` y enviaba cada cuadro con `pg.display.flip()`.
- Al salir de un juego, ejecutaba `pg.display.quit()`, volvía a llamar a `open_screen()` y reanudaba música.
- Los tests `test_transicion_splash` y `test_sin_texto_tty` exigían conservar el framebuffer Plymouth, sin prueba visual del resultado final.

## Diagnóstico
Probable problema de traspaso gráfico Plymouth → Xorg/VT/foco, no de catálogo o mando. No está demostrada una causa única: la presencia de música e input no certifica que X11 ocupe el VT visible. `--retain-splash` es un riesgo evitable, pero puede haber además problemas de VT, compositor/WM o controlador GPU.

## Corrección propuesta y aplicada al código fuente (NO ISO)
1. Quitar `--retain-splash` para liberar el framebuffer de Plymouth antes de iniciar X11. Se mantiene la imagen de fondo `feh` para una transición visual durante el inicio de la ventana.
2. Registrar VT actual, DISPLAY, propiedades de WM y resolución durante la sesión X11.
3. Registrar el backend SDL, tamaño de pantalla y primer `flip`, sin confundir dibujar con ser visible.
4. Actualizar las pruebas unitarias para impedir reintroducir la retención gráfica.

## Comprobación pendiente en PC real
- Fotografiar el estado de arranque y validar que se vea el carrusel.
- Lanzar CONTACTO 2010, volver, cambiar de sección y entrar a un segundo juego.
- Revisar `/home/arcade/.local/state/tcw-arcade/{arranque,selector,openbox}.log`, `journalctl -b -u tcw-arcade-kiosk.service`, `fgconsole` y `loginctl list-sessions` si falla.
- Registrar GPU y controlador desde `tcw-diagnostico`.

Estas pruebas estáticas no equivalen a arranque de ISO, comprobación de visibilidad ni pruebas de mando.
