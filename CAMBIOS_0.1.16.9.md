# TONY C. WARE ARCADE OS 0.1.16.9 — Auditoría X11/RetroArch

## Incidencia documentada

Pantalla negra tanto al abrir F3 (RetroArch sin núcleo) como al lanzar cualquier
juego RetroArch. Si falla el menú vacío, el problema **no puede atribuirse** a una
ROM, a los archivos POKES de FUSE ni a un núcleo concreto.

## Problemas estructurales localizados

- `tcw-arcade-session` levantaba Xorg y Pygame pero NO un gestor de ventanas.
- El perfil RetroArch solicitaba `video_windowed_fullscreen=true`. En X11 el
  cambio a pantalla completa sin bordes usa normalmente _NET_WM_STATE_FULLSCREEN.
- 0.1.16.8 omitía video_driver: podía elegir automáticamente un backend que
  no funcionara en esa máquina, sin ofrecer recuperación desde el selector.
- Se validaba el ELF de la AppImage, no la inicialización de una ventana GL/Vulkan.
- El paquete RetroArch de Debian estaba instalado pero no se podía seleccionar.

## Correcciones 0.1.16.9

1. Iniciar Openbox sin escritorio ni panel, como gestor mínimo en la sesión X11.
   Verificar el atributo _NET_SUPPORTING_WM_CHECK al inicio.
2. Configuración global inicial `video_driver="gl"`, también migrada cuando un
   perfil antiguo no contiene ninguna preferencia de vídeo (editable desde el menú de
   RetroArch y preservada en todos los juegos). No hay ajustes por núcleo.
3. Motor global intercambiable AppImage 1.22.2 / paquete Debian 1.20.0 con F4,
   también accesible desde Opciones, como prueba A/B. No cambia cores.
4. F5 o Recuperar vídeo GL: copia de seguridad y restauración de **esa opción
   solamente**; manteniendo mandos, audio y rutas del usuario.
5. Prevuelo GPU con `xprop`, `glxinfo -B` y `vulkaninfo --summary`, una vez
   por sesión, y registro en F2 del motor, controlador y errores RetroArch.
6. Anotar explícitamente que los tests estáticos no equivalen a una prueba real
   de OpenGL/Vulkan en la máquina del usuario.
7. Salida de la ISO identificada correctamente: 0.1.16.9.

## Sin cambios

No se modifican ROM, núcleos, arte, música, juegos Linux nativos ni regla de
retorno al selector. Sigue sin haber relanzamiento automático de RetroArch.

## Validación

Suite Python y validación sintáctica de Bash, prueba de Openbox/EWMH bajo Xvfb,
prueba de ambos ejecutables con dobles de prueba y recuperación de configuración.
**Sin pruebas de imagen real, no se considera reparado el hardware físico.**
