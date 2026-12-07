# TCW ARCADE OS 0.1.16.8 — vídeo global RetroArch

- Se elimina la selección artificial GL/GLCORE/SDL2 desde el selector y la reescritura de `video_driver` durante el lanzamiento.
- Configuración compartida por **todos** los núcleos, elegible en RetroArch 1.22.2 → Ajustes → Controladores → Vídeo.
- Se genera una sola vez un archivo personal `~/.config/retroarch/retroarch.cfg`; no se sobrescribe al lanzar cada juego.
- Cambios de la interfaz guardados (`config_save_on_exit=true`).
- F3 del selector y la opción accesible con mando **Ajustes RetroArch** abren el menú de RetroArch sin núcleo.
- SDL2 mantiene sonido; sin forzar SDL_VIDEODRIVER ni SDL_RENDER_DRIVER.
- Añadido `vulkan-tools` para inspeccionar si Vulkan realmente ve un dispositivo de GPU.
- Se conservan ROMs, cores, arte, música, salida y prevención de relanzamientos.
- Las pruebas son de scripts y comportamiento simulado. Pendiente de verificar el `-11` en hardware real.
