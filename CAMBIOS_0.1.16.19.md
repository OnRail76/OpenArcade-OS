# TONY C. WARE ARCADE OS 0.1.16.19 — 30 juegos, corrección OPEN ARCADE

Edición de prueba basada en la **0.1.16.18 + HOTFIX 4**. 19 juegos propios y 11 OPEN ARCADE.

## Novedades
- Corrección crítica del permiso `0700` en los directorios de Freedoom, LibreQuake y NZ:P. Los archivos podían ser leídos por root, pero no por el usuario `arcade`, y por eso el selector los mostraba como no disponibles.
- `PERMISOS_OPEN_ARCADE.py` publica los directorios con 0755, los recursos de datos con 0644 y los ejecutables con 0755, conservando el contenido y sus hashes. También repara descargas en caché.
- Comprobación extra al construir la ISO, llamando al `--check` de estos tres juegos como usuario `arcade`. Si no puede acceder, aborta la construcción.
- Nuevas carátulas oficiales proporcionadas por Tony C. Ware: Frozen Bubble, Nazi Zombies: Portable y Powermanga, conservadas en formato fuente PNG y adaptadas al selector de 600 × 846.
- Nuevo juego **Powermanga 0.93.1**, desde paquete Debian Trixie estable, con sus datos oficiales, joystick y fullscreen.
- **Maelstrom excluido por decisión del creador**: falla en arranque y no reconoce el mando tampoco con Flatpak. Se elimina del selector, instalador y paquete de Debian. No se sustituye por simulación de teclado.

## Estado de validación
- Pruebas estáticas, unitarias y de permisos. Sin afirmaciones de ISO arrancada o mando comprobado en hardware.
- No cambia el kernel, GRUB, perfiles de RetroArch, versiones de los juegos anteriores ni el arranque en kiosco.
- Esta edición **no implementa todavía la futura instalación asistida UEFI de disco completo**, que exige sus propias pruebas destructivas en máquinas virtuales.

## Aplicación
- Conservar `descargas_verificadas`, `dist` y la base funcional 0.1.16.14.
- Superponer el parche a un árbol 0.1.16.18 + HOTFIX 4 o usar el ZIP completo.
- Ejecutar `bash validar.sh` y luego `bash CONSTRUIR_EN_BAZZITE.sh` para producir `dist/TCW-Arcade-OS-0.1.16.19-amd64.hybrid.iso`.
- El pendrive con la ISO anterior no cambia; hay que copiar/grabar la nueva ISO.

## T-Crisis 4 110% A.I. Turbo Remix (4.3.1)

- Añadido juego Linux SDL2 con soporte nativo `SDL_GameController`, hasta cuatro jugadores locales.
- Compilación desde GitHub, fijada al commit `1c63e8efc00a254b6d21abe0eda08cf274cd5fcd`.
- Binario y datos se integran juntos, con un manifiesto de hashes por archivo y su licencia MIT.
- Acceso real como `arcade` y validación de dependencias con `ldd` dentro de live-build.
- Carátula original de Tony C. Ware reutilizada desde su biblioteca.
- Pendiente de prueba de ejecución en Debian 13 real y mandos físicos.
- Maelstrom continúa excluido; el catálogo total pasa a 30 (19 propios, 11 OPEN ARCADE).
