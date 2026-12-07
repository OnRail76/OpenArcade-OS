# TONY C. WARE ARCADE OS — 0.1.16.14

## OpenOMF 2097: VSync desactivado

En la prueba real de 26/11/2026, OpenOMF 0.8.6 mostró: `Failed to initialize game engine: Unable to set any VSYNC mode -- something is really broken.` Tras la validación del selector, emuladores, Taisei y OpenTyrian, esta revisión cambia exclusivamente la configuración local de OpenOMF.

- Perfil inicial: `vsync = false` en `arcade/open_arcade/config/openomf.conf`.
- Migración **una sola vez** para perfiles ya existentes con `vsync = true` (o `1` / `on`), desde el propio `run.sh` generado para OpenOMF. La migración solo cambia la opción de VSync y crea `~/.config/openomf/.tcw-vsync-off-01614`; respetará cambios posteriores de preferencias.
- Se conservan OpenGL3, 1920x1080, FB SCALE 4x, Nearest, aspecto Native y Fullscreen ON. El resto de juegos, el selector, Xorg, Openbox y RetroArch permanecen sin cambios de código ni configuración.
- **La corrección se valida en pruebas locales de scripts y configuración; la ejecución OpenOMF real y el comportamiento del controlador quedan pendientes de la próxima prueba en hardware.**

Para construir: `bash validar.sh` y `bash CONSTRUIR_EN_BAZZITE.sh`. El resultado previsto se llama `dist/TCW-Arcade-OS-0.1.16.14-amd64.hybrid.iso`.
