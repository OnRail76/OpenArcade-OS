# ARCADE OS 0.1.13 — RITMO REAL / CARÁTULAS UNIFORMES / SPECTRUM SIN BORDE

Basada en 0.1.12, que el usuario ya ha podido arrancar. No modifica los dos juegos nativos.

## Correcciones

- **Spectrum Fuse:** `fuse_size_border = "none"` por defecto, en **Core Options → Video → Size Video Border**. No es un overlay de RetroArch. El área visible pasa a 256 × 192 píxeles, respetando su proporción 4:3.
- **Velocidad:** RetroArch usa audio-sync y VSync explícitos, intervalo 1, vídeo sin hilos y `vrr_runloop_enable = "true"` para temporización por reloj del contenido incluso en máquinas virtuales con VSync o audio inoperantes. Se desactivan atajos de avance rápido; si se activa por otro mecanismo, se limita a 1.0x. Se mantienen los 50 Hz del Spectrum 48K PAL y los ~59,7 Hz de Game Boy, en lugar de fijar 60 para ambos.
- **Carátulas:** las siete se convierten durante el build a PNG **600×846**, imagen oficial íntegra, sin recortes ni deformaciones, fondo grafito en zonas de relleno. El selector precalcula las versiones 227×320 y 204×288: no reescala portada alguna durante los frames.
- **RetroArch:** se conservan START+SELECT -> volver al carrusel, F1 menú, Esc salir, fullscreen y aspecto correcto.
- **Sistema:** conserva el logo corregido de CONTACTO 2010 y la biblioteca original 0.1.12.

## Importante sobre el ritmo

En la 0.1.12 ya figuraba VSync ON, pero la velocidad descontrolada observada indica que el sincronismo efectivo fallaba en ese entorno, posiblemente por no existir bloqueo de vídeo o audio. La temporización por el reloj propio del núcleo es la nueva protección. **Sin ejecutar la ISO en el equipo concreto no puede garantizarse todavía que el problema esté resuelto.** Si la velocidad sigue acelerada, necesitamos su log RetroArch (véase DIAGNOSTICO_EN_ARCADE_OS.sh) para identificar el controlador que falla.

## Pruebas

`bash validar.sh` verifica scripts, opción real de Fuse, ritmo, siete formatos de carátula con imágenes sintéticas y el catálogo. No sustituye una prueba de ISO en Boxes ni con mando físico.

La comprobación se ha realizado contra `libretro/fuse-libretro/src/libretro.c`: nombres y valores de opciones. También se corrigieron `fuse_fast_load` a `enabled` y `fuse_load_sound` a `disabled`, ya que el núcleo no admite `On`/`Off` para esas claves.
