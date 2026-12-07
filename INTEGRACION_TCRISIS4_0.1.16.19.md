# T-Crisis 4 110% A.I. Turbo Remix — propuesta de integración nativa

- Repositorio oficial: https://github.com/savantsavior/t-crisis4
- Versión de Makefile: 4.3.1. Commit fijado: `1c63e8efc00a254b6d21abe0eda08cf274cd5fcd`.
- Licencia del repositorio: MIT. Se copia el archivo `license.txt` original.
- API: SDL2 GameController, SDL2 Image, SDL2 Mixer, SDL2 TTF. Hasta 4 jugadores.
- Binario: `tc4-tribute3` compilado con `make -j2` dentro del Debian 13 del constructor.
- El juego se ejecuta desde su directorio `data` original; opciones y puntuaciones usan `SDL_GetPrefPath` en el HOME del usuario arcade.
- Pantalla completa: WM EWMH del lanzador, sin alterar xrandr ni RetroArch.
- Se comprueban archivos SHA-256, bibliotecas SDL y acceso como `arcade` en live-build.
- Carátula ya creada para T-Crisis 4, recuperada de la biblioteca de Tony C. Ware.

## Estado de pruebas

El código y la integración del constructor se revisan de forma estática. **No se ha
podido descargar/compilar y arrancar el juego en este contenedor sin red.**
La integración queda condicionada al pase de `PREPARAR_TCRISIS4.py preparar`
y a la comprobación completa de `live-build` y del mando en hardware real.

Maelstrom permanece fuera. No se toca el instalador ni el arranque en esta integración.
