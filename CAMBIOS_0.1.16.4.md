# TCW ARCADE OS 0.1.16.4 — Corrección de vídeo RetroArch (experimental en hardware real)

La prueba de 0.1.16.3 en PC real confirma que CONTACTO 2010 y Circo Dimensional 2,
el selector, el mando y la pantalla 1080p funcionan. Todos los emuladores muestran
pantalla negra. El problema es común a RetroArch; la causa exacta exige su registro.

## Corrección

- Establecer `video_driver = "sdl2"` en `arcade/retroarch/retroarch.cfg`.
- Forzar `SDL_VIDEODRIVER=x11` y `SDL_RENDER_DRIVER=software` **solo en RetroArch**.
  Esto evita depender de un contexto OpenGL/Xorg con gestor de ventanas ausente.
- Registrar explícitamente los controladores seleccionados, DISPLAY, núcleos y ROMs
  en `$HOME/.local/state/tcw-arcade/retroarch.log`.
- Añadir `tcw-ver-retroarch` a la imagen para diagnosticar desde consola si hace falta.
- Mantener intactos sonido SDL2, entrada udev, SELECT+START, carátulas, juegos nativos
  y kernel Debian estable; sin cambios en nuestros trece juegos.

## Nivel de validación

Probado sintácticamente y con pruebas locales. **No se ha arrancado la ISO en el PC real**.
La causa exacta de la pantalla negra permanece sin confirmar hasta ver el registro de RetroArch.
Si el controlador SDL2 no está disponible en el ejecutable instalado o el emulador
persiste en negro, hay que inspeccionar `/home/arcade/.local/state/tcw-arcade/retroarch.log`.
