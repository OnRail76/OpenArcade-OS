# 0.1.8 — Los dos juegos nativos y mini-deck musical

- Edición de prueba con solo CONTACTO 2010 y CIRCO DIMENSIONAL 2 en el carrusel.
- Nuevo tema visual grafito y rojo, sin efectos costosos, 30 fps máximos en el selector.
- Cinco pistas originales del autor analizadas y normalizadas de -25,7...-26,5 LUFS a -17,1...-17,0 LUFS. True peak inferior a -2,8 dBTP en los cinco masters.
- `.vu` contiene RMS estéreo *real*, medido en las versiones normalizadas cada 40 ms; gráficos vinculados a `pygame.mixer.music.get_pos()`.
- Desvanecimiento de ~0,6 s al abrir juego, liberación de dispositivo de audio, reanudación cercana al punto anterior y fade-in 1,2 s al volver.
- Opciones mínimas y persistencia de volumen y música para instalación en disco.
- Descarga oficial de binarios y carátulas desde las releases fijadas (hash SHA-256), sin necesidad de incluir AppImages en el ZIP fuente.
- Imágenes reducidas a PNG dentro del constructor Debian para no cargar carátulas 4K en RAM.
- Se conserva Plymouth y el inicio directo sin tty de 0.1.7.

## Pendiente de validación real

La ISO final y el comportamiento de ambas AppImages requieren la compilación en Bazzite y la prueba en GNOME Boxes. Las versiones oficiales todavía incluyen F11 para conmutar el modo de pantalla; se necesita una edición arcade posterior para impedirlo de forma estable. Este documento no certifica 2 GB de RAM ni 60 FPS.
