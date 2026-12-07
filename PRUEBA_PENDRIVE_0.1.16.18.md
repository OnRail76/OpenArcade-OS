# Prueba de pendrive — versión 0.1.16.18

**No es una garantía de compatibilidad; es una lista para comprobarla en hardware real.** Arrancar la ISO desde USB dedicado (no Ventoy si se quiere aislar la posible causa de lentitud). Usar el mismo PC donde 0.1.16.14 ya funciona. No restaurar automáticamente ajustes de vídeos ni grabar discos internos.

## Arranque y hardware

- [ ] Splash limpio y selector completo, sin mensajes de error visibles.
- [ ] F6 muestra Fastfetch de hardware y permite `journalctl -b -f`; salir de F6 al selector.
- [ ] Mando conectado, cruceta y botones en selector, sonido de menú y reproducción música normal.
- [ ] F2/F3/F4 mantienen diagnósticos de RetroArch; el vídeo y el audio quedan sin cambios globales.

## Todos los juegos: abrir, jugar, sonido, pantalla completa, salir y abrir otro

En cada fila anotar `OK` o incidencia y comprobar retorno al selector **sin reiniciar**:

| Nº | Título | Plataforma | Juego | Mando | Fullscreen | Salida |
|---:|---|---|---|---|---|---|
| 1 | CONTACTO 2010 | LINUX NATIVO · GRITNOVA ENGINE | ☐ | ☐ | ☐ | ☐ |
| 2 | CIRCO DIMENSIONAL 2 | LINUX NATIVO · PYGAME | ☐ | ☐ | ☐ | ☐ |
| 3 | CIRCO DIMENSIONAL | ZX SPECTRUM 48K | ☐ | ☐ | ☐ | ☐ |
| 4 | GRIT CLAYMORE | ZX SPECTRUM 48K | ☐ | ☐ | ☐ | ☐ |
| 5 | HALCONES ESTELARES | ZX SPECTRUM 48K | ☐ | ☐ | ☐ | ☐ |
| 6 | ERROR 2026 | ZX SPECTRUM 48K | ☐ | ☐ | ☐ | ☐ |
| 7 | HALCONES ESTELARES GB | GAME BOY | ☐ | ☐ | ☐ | ☐ |
| 8 | LA NOCHE DE LOS STRIGOI | ATARI 130XE · 8 BITS | ☐ | ☐ | ☐ | ☐ |
| 9 | SDI'86: PROTOCOLO FINAL | ATARI 130XE · 8 BITS | ☐ | ☐ | ☐ | ☐ |
| 10 | VÓRTICE 5: CORAZÓN DE ACERO | ATARI 130XE · 8 BITS | ☐ | ☐ | ☐ | ☐ |
| 11 | VÓRTICE 6: CORAZÓN DEL VACÍO | ATARI 130XE · 8 BITS | ☐ | ☐ | ☐ | ☐ |
| 12 | ZAK ATTACK | ATARI 130XE · 8 BITS | ☐ | ☐ | ☐ | ☐ |
| 13 | WILLOW'S FLATULENT ADVENTURE | SEGA MASTER SYSTEM | ☐ | ☐ | ☐ | ☐ |
| 14 | NEPTUNO ATACA | ZX SPECTRUM 48K | ☐ | ☐ | ☐ | ☐ |
| 15 | ESCORIA SIDERAL | ZX SPECTRUM 48K | ☐ | ☐ | ☐ | ☐ |
| 16 | TARRACO | ZX SPECTRUM 128K | ☐ | ☐ | ☐ | ☐ |
| 17 | CONTACTO 2010 · MASTER SYSTEM | SEGA MASTER SYSTEM | ☐ | ☐ | ☐ | ☐ |
| 18 | NEPTUNO ATACA · MASTER SYSTEM | SEGA MASTER SYSTEM | ☐ | ☐ | ☐ | ☐ |
| 19 | RED ABYSS LEVIATHAN | ZX SPECTRUM 128K | ☐ | ☐ | ☐ | ☐ |
| 20 | TAISEI PROJECT | SHOOT EM UP · LINUX | ☐ | ☐ | ☐ | ☐ |
| 21 | OPENTYRIAN | SHOOT EM UP · LINUX | ☐ | ☐ | ☐ | ☐ |
| 22 | OPENOMF: ONE MUST FALL 2097 | LUCHA · LINUX | ☐ | ☐ | ☐ | ☐ |
| 23 | MAELSTROM | ARCADE ESPACIAL · LINUX | ☐ | ☐ | ☐ | ☐ |
| 24 | SUPERTUX | PLATAFORMAS · LINUX | ☐ | ☐ | ☐ | ☐ |
| 25 | FREEDOOM — EPISODE 1 | FPS CLÁSICO · LINUX | ☐ | ☐ | ☐ | ☐ |
| 26 | FREEDOOM — EPISODE 2 | FPS CLÁSICO · LINUX | ☐ | ☐ | ☐ | ☐ |
| 27 | FROZEN BUBBLE | PUZLES · LINUX | ☐ | ☐ | ☐ | ☐ |
| 28 | LIBREQUAKE | FPS CLÁSICO · LINUX | ☐ | ☐ | ☐ | ☐ |
| 29 | NAZI ZOMBIES: PORTABLE | SUPERVIVENCIA FPS · LINUX | ☐ | ☐ | ☐ | ☐ |

## Orden aconsejado

1. Spectrum 48K y 128K: validar que arrancan con el modelo correcto. Probar multicarga NEPTUNO, ESCORIA y RED ABYSS, no solo el menú. No tocar el perfil de vídeo global.
2. Atari/XEX y CAR, Game Boy y Master System, incluidas las dos ediciones de Neptuno y Contacto SMS.
3. Nativos CONTACTO y Circo 2: fullscreen y regreso, sin ventana/pantalla partida.
4. OPEN ARCADE previo: Taisei, OpenTyrian, OpenOMF, Maelstrom, SuperTux, Freedoom Episode 1 y Episode 2.
5. Nuevos: Frozen Bubble (mando), LibreQuake (teclado/ratón, mapa, pantalla completa), NZ:P (teclado/ratón, partida, mando y salida). No intentar actualizar automáticamente la nightly.

**Diagnóstico si algo falla:** F6, `journalctl -b -f` y registros en `~/.local/state/tcw-arcade/`; `retroarch.log` y `open_arcade.log`. Conservar la primera etapa/primer error de `dist/CONSTRUCCION_PODMAN.log` si es un fallo de construcción. Si queda en pantalla negra, anotar juego, controlador gráfico, error exacto y si fue posible cerrar el proceso.

**La base 0.1.16.14, validada previamente en hardware, se conserva intacta como copia de seguridad.**
