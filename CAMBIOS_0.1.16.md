# TONY C. WARE ARCADE OS 0.1.16 — Hardware real

Base: 0.1.15 probada en Boxes; no cambian los 13 juegos, carátulas, música ni el sonido SDL2 que funciona.

## Cambios

1. Inclusión offline de firmware AMD/Intel, controladores Mesa/DRM, Nouveau (sin NVIDIA privativo), perfiles de audio Intel SOF, controladores HID/USB y diagnósticos.
2. Kernel Linux **6.18 LTS** de Debian trixie-backports instalado durante la compilación. Se exige instalación exitosa; comprobar versión arrancada en el PC real. La ISO aún no se ha generado en este entorno.
3. Antes de iniciar el selector, fijar pantalla 1920×1080 / 60 Hz con `xrandr`, salida detectada (preferencia HDMI/DP), registro de errores.
4. CONTACTO 2010: cambiar SDL fullscreen EWMH por ventana nativa sin bordes que ocupa el modo físico, escalando los 960×540 lógicos. F11 continúa desactivada.
5. Selector: módulo `mandos.py` con SDL GameController cuando está disponible, joystick genérico, cruceta, sticks analógicos, A/B, conexión y desconexión en caliente.
6. RetroArch: controlador de entrada `udev`, perfiles oficiales `udev` y `sdl2` añadidos en el build (fijados en commit), START+SELECT, F1 y audio existentes sin alteraciones.
7. Offline sin bloquear Bluetooth: `rfkill block wlan/wwan` y `unblock bluetooth` en el **equipo destino**, no en el PC constructor.
8. Diagnóstico ampliado de GPU, render OpenGL, entradas USB, rfkill, configuración 1080p y kernel.

**Pendiente:** compilar ISO en Bazzite, comprobar el kernel de arranque y validar en RX 580 y mini-PC Intel. La compatibilidad NVIDIA Nouveau dependerá del modelo.
