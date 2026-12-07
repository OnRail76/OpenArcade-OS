# TCW ARCADE OS — 0.1.16.5 (regreso al selector + diagnóstico SIGSEGV)

## Observaciones confirmadas en las pruebas de la 0.1.16.4

* CONTACTO 2010 y Circo Dimensional 2 funcionan con imagen completa y mando.
* Todos los emuladores RetroArch terminan con código -11 tanto en GNOME Boxes como en un PC Live real.
* Al volver al selector, a veces se relanza el mismo juego sin pulsación nueva.

## Corrección del doble lanzamiento

`arcade/selector.py`: después de lanzar un juego, se interrumpe el procesamiento de
la tanda de eventos de SDL que ya se había recogido antes de abrir el juego. Se
establece además un bloqueo corto para impedir una nueva confirmación hasta que
se haya soltado el botón/tecla de activación.

## Diagnóstico gráfico sin terminal

Si RetroArch termina con SIGSEGV (-11), el selector muestra las últimas líneas
de su registro en pantalla, directamente desde el mando. Se cierra con B,
INTRO o ESC. F2 permite volver a consultar el registro, sin interferir con el
juego normal. La ruta del registro existente es:
`/home/arcade/.local/state/tcw-arcade/retroarch.log`.

La ISO 0.1.16.4 YA guarda ese registro. En esa versión se puede recuperar sin
reconstruir nada: Ctrl+Alt+F3 -> sesión automática del usuario arcade ->
`tcw-ver-retroarch` -> fotografiar o copiar el final del registro.
Ctrl+Alt+F1 para regresar a la pantalla gráfica.

## Qué NO se cambia

No se modifican los juegos, RetroArch, núcleos Libretro, su configuración,
kernel, mandos, audio, ISO ni arte del selector. Esta revisión **no afirma
corregir SIGSEGV**: hace falta leer el registro real para localizar la causa.

## Validaciones

88 pruebas locales automatizadas, incluidas simulaciones de doble pulsación y
bloqueo hasta soltar el botón; validaciones sintácticas. No equivalen a arrancar
la ISO Live en un PC real ni prueban la corrección del fallo -11.
