# CAMBIOS 0.1.15 — ATARI 130XE + MASTER SYSTEM + CARÁTULAS IGUALES + RA SIN AVISOS

Esta edición se basa en 0.1.14, que el usuario confirmó que tiene sonido funcional.

- **13 juegos**: siete anteriores; cinco de Atari 8 bits aportados en el ZIP; Willow's Flatulent Adventure, Sega Master System, archivo SMS individual.
- Los originales del usuario están incluidos en `juegos_aportados_originales/` y se verifican con SHA-256 antes de copiarlos. No se consultan ROMs comerciales ni fuentes externas para estos seis juegos.
- **Atari800 Libretro** desde commit fijado con 130XE (128K), AltirraOS y Altirra BASIC internos (sin BIOS comerciales).
- **Gearsystem Libretro** desde commit fijado para Master System y BIOS SMS desactivada.
- **Carátulas**: las 13 se convierten realmente a 600x846 con `resize` directo; puede haber una pequeña deformación, deliberada. No existen bandas, mosaicos ni fondos desenfocados. En el carrusel ocupan todo el rectángulo central y lateral.
- **Sin mensajes flotantes**: `video_font_enable=false`, widgets desactivados, todas las notificaciones desactivadas y `initial_disk_change_enable=false` y `global_core_options=true` (impide que RetroArch ignore la configuración fija de los núcleos) para evitar búsqueda de disco anterior. F1 mantiene el menú RetroArch; SELECT+START cierra RA.
- No se cambian las opciones de audio SDL2 ni la sincronización de la versión 0.1.14.
- Conservado contacto v1.3 de commit corregido que incluye logo visible; carátula exterior v1.3 oficial.

**Validación**: tests estáticos en Linux, verificación offline de ZIP Atari, cabecera CAR tipo 42 y SMS. La compilación y ejecución gráfica completas de la ISO deben comprobarse en Bazzite / Boxes o hardware real. No confundir pruebas locales con juego ejecutado en máquina real.
