# TONY C. WARE ARCADE OS 0.1.14 — carátulas visibles uniformes + audio RetroArch

Base: 0.1.13, que el usuario ha comprobado que ejecuta los emuladores a velocidad normal.
No se cambian juegos, versiones oficiales, commits, arranque, control SELECT+START,
F1 ni el ajuste exacto de Fuse `fuse_size_border = "none"`.

## Carátulas

Se elimina además un segundo fallo, visible al probar en pantallas no 16:9:
el selector **escalaba todo el lienzo 1280x720 hasta el tamaño físico sin
respetar la proporción**. Ahora calcula `min(ancho/1280,alto/720)`, centra
la imagen y deja bandas sobrias cuando la resolución es 4:3/5:4/16:10.
Las portadas no pueden quedar estiradas por la resolución de Boxes.


La grabación de 36 s proporcionada por el usuario muestra que el lienzo exterior
de los 7 juegos sí era idéntico, pero algunas carátulas quedaban aparentemente más
estrechas por márgenes oscuros. La versión previa hacía `contain` sobre un fondo
plano. Ahora el lienzo 600x846 se rellena con una extensión suavemente desenfocada
y oscurecida de la propia ilustración y se superpone encima la carátula ORIGINAL
entera. No se cortan letras, logos ni firmas; el original verificado no se modifica.
El carrusel sigue precargando miniaturas 227x320 y 204x288 para evitar trabajo al navegar.

## Sonido RetroArch

En 0.1.13 no se indicaba `audio_driver`; el juego podía iniciarse sin un backend
funcional en la instalación Debian mínima. El nuevo perfil selecciona
`audio_driver = "sdl2"`, como la interfaz Pygame que sí reproduce música, y fija
explícitamente audio habilitado, sin silencio, ganancia 0 dB, 44,1 kHz y latencia
96 ms. Se incluyen además las configuraciones ALSA UCM y los plugins de ALSA de Debian para mejorar la selección de salida en mini-PCs. El reproductor libera el dispositivo al iniciar el juego y se recupera al
regresar (sin cambios).

Se registra la salida de RetroArch en:
`/home/arcade/.local/state/tcw-arcade/retroarch.log`
El comando `tcw-diagnostico` incluye dispositivos ALSA y últimas líneas del log.

## Pruebas pendientes

La revisión local es estática y de procesamiento de imágenes de prueba.
Aún hay que reconstruir la ISO y verificar SONIDO DE JUEGO en Spectrum y GB
bajo Boxes. Si sigue en silencio, el log y `aplay -l` permitirán distinguir
backend SDL2 no disponible, dispositivo incorrecto o error de apertura.
En esa situación probar `audio_driver = "alsa"` es el siguiente diagnóstico;
no se presupone que sea necesario sin evidencia de la máquina real.
