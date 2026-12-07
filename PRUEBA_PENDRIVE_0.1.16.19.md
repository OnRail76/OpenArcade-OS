# Prueba de pendrive — TCW ARCADE OS 0.1.16.19

Antes de confiar en esta revisión: verificar que se construye la ISO, que bootea en el USB y que el selector vuelve tras cada juego. No instalar en un disco con datos.

1. Freedoom 1/2: el selector muestra la carátula y **permite entrar**; controles, sonido y retorno.
2. LibreQuake: misma prueba; comprobar menú, partida y salida desde QuakeSpasm.
3. NZ:P: misma prueba; comprobar mando y modo offline.
5. Powermanga: portada correcta, fullscreen, joystick y salida al selector.
6. Frozen Bubble: portada oficial, teclado/mando, sonido, regreso.
7. Los restantes 23 juegos: comprobar que no existe ninguna regresión.

**Maelstrom está excluido** hasta que haya una versión con soporte de mando probado.

## T-Crisis 4 — comprobación específica

1. Abrir **T-Crisis 4** desde OPEN ARCADE. Confirmar pantalla completa sin cambios de modo físico.
2. Probar cruceta, botones de giro/caída y pausa en el menú y durante una partida.
3. Conectar un segundo mando; comprobar que el segundo jugador funciona sin modificar el primero.
4. Salir por el menú del juego, confirmar retorno al selector y funcionamiento del audio.
5. Si falla, abrir consola de diagnóstico y revisar `~arcade/.local/state/tcw-arcade/open_arcade.log`.

La integración se prueba en el constructor pero **no se garantiza jugabilidad ni soporte de cada mando sin una prueba en hardware real**.
