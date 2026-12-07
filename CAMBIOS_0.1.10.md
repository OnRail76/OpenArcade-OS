# TONY C. WARE ARCADE OS 0.1.10 — SOLUCIÓN AL REINICIO DEL SELECTOR

## Fallo diagnosticado y reproducido

En la ISO 0.1.9, al navegar hasta CIRCO DIMENSIONAL 2, `disponible()`
resolvía `games/circo_dimensional_2/venv/bin/python3` y encontraba el enlace
simbólico del virtualenv Debian hacia `/usr/bin/python3`. La validación de
seguridad de `ruta_archivo` rechazaba la ruta externa y lanzaba `ValueError`.
El proceso `selector.py` terminaba y `tcw-arcade-session` lo relanzaba;
entre medias se veía el fondo de splash de X11. No era un reinicio de Debian.

## Correcciones

- El catálogo verifica `venv/pyvenv.cfg`, archivo de control que queda dentro
  del juego, en lugar de desreferenciar el enlace del intérprete.
- `disponible()` devuelve «no disponible» en vez de lanzar una excepción si
  hay un archivo ausente o una ruta inválida.
- Los errores puntuales de entrada se escriben en `selector.log` y no
  cierran el selector.
- Prueba de regresión que crea un virtualenv de ejemplo con enlace
  `/usr/bin/python3`, cambia al juego Circo y comprueba que está disponible.
- Se conservan fullscreen, música, carátulas, dos juegos nativos y el
  comportamiento anterior que funcionaba en 0.1.9.

## Comprobación prevista en Boxes

Arrancar ISO 0.1.10; mover izquierda/derecha repetidamente: no debe reaparecer
el splash; seleccionar cada juego con INTRO y comprobar regreso al menú.
Si alguna ejecución falla consultar:
`/home/arcade/.local/state/tcw-arcade/selector.log`.

**No se ha construido una ISO ni validado el comportamiento real en Boxes en
este entorno.** El constructor para Bazzite incluye los mismos pasos que 0.1.9.
