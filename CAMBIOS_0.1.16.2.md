# ARCADE OS 0.1.16.2 — CONTACTO 2010 compila de nuevo

**Error real del usuario:** `SDL_DisplayMode`, `SDL_GetCurrentDisplayMode` y
`SDL_SetWindowPosition` no estaban declarados al compilar
`fuentes/contacto_native.cpp`. El motor GRIT NOVA publica una API SDL2
mínima en `motor/grit_nova_engine.hpp` sin incluir SDL2/SDL.h.

**Solución:** en la copia del código de CONTACTO descargada durante el build,
crear la ventana en `(0,0)` a **1920×1080**, `SDL_WINDOW_SHOWN | SDL_WINDOW_BORDERLESS`
(`0x4 | 0x10`). Usamos solo `SDL_CreateWindow` y `SDL_RenderSetLogicalSize`,
ambas funciones declaradas por GRIT NOVA. No añadimos llamadas o cabeceras
SDL nuevas; el script del sistema ya establece 1080p con xrandr.

- Añadido chequeo `parches/verificar_api_sdl.py` sobre los fuentes reales antes
  de compilar, para evitar que un futuro parche invoque APIs SDL no declaradas.
- Adelantada la etapa `nativos_contacto_circo` para que un error de CONTACTO
  aparezca antes de compilar Fuse, Atari800 y Gearsystem.
- Corregidos los tests que, incorrectamente, exigían la API ausente.
- Conservadas las 13 ROM, carátulas, músicas, firmware, kernel, perfiles de
  mandos, sonido y ajustes de RetroArch de la 0.1.16.1.
- La ISO mantiene el nombre `TCW-Arcade-OS-0.1.16-amd64.hybrid.iso`.

**Validación:** tests locales y comparación de firmas contra los fuentes
originales. Compilación C++ completa en Podman/ISO pendiente de Bazzite.
