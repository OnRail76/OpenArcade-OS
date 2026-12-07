# ARCADE OS 0.1.16.6 — RetroArch oficial AppImage

**Cambio exclusivo de esta revisión:** experimento con RetroArch **1.22.2** (AppImage oficial x86_64) para investigar el código de salida `-11` compartido por los juegos ZX/GB/Atari/SMS de la 0.1.16.4.

- La fuente oficial es `https://buildbot.libretro.com/stable/1.22.2/linux/x86_64/RetroArch.7z`.
- `PREPARAR_RETROARCH_APPIMAGE.sh` descarga el paquete durante la construcción, verifica su integridad 7z, extrae la única AppImage, comprueba firma ELF, registra SHA256 y la incorpora a `/opt/tcw-arcade-os/retroarch/appimage/`.
- Se reutiliza la descarga en `dist/cache/` si ya se ha descargado; la ISO Live **no** requiere Internet.
- El lanzador selecciona explícitamente la AppImage; guarda la ruta ejecutada en `~/.local/state/tcw-arcade/retroarch.log`.
- Se conserva, solo como respaldo de diagnóstico, la versión RetroArch de Debian. **No se utiliza para lanzar ningún juego**.
- Se incluye `libfuse2t64` y `fuse3` para arrancar la AppImage sin extraer su contenido en cada juego.
- Se mantienen los 13 juegos, los cuatro núcleos, los mandos, la configuración de RetroArch, el audio, los dos juegos nativos y la corrección de doble lanzamiento de 0.1.16.5.
- No se modifica el kernel estable, el vídeo de los juegos nativos ni el diseño del selector. Open Arcade sigue pendiente.

**Límites de verificación:** el paquete no incluye la AppImage (se baja en el constructor). Se han comprobado la URL y la distribución oficial, pero sin Internet en el entorno de empaquetado no se ha descargado ni ejecutado la AppImage y **no se ha probado una ISO real**. Si la descarga falla, el constructor detiene la operación antes de crear la ISO.

**Prueba recomendada:** primero GB y Spectrum, después Atari y Master System. Comparar pantalla, mando y salida al selector. Si falla, entregar últimas líneas de `~/.local/state/tcw-arcade/retroarch.log`.
