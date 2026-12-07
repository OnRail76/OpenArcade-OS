# TONY C. WARE ARCADE OS 0.1.11 — REFRESCO DE RELEASES

Fecha de contraste: 22 de noviembre de 2026 (GitHub, repositorios oficiales).

- CONTACTO 2010 actualizado a **v1.3**: tag/commit fijados; carátula nueva
  `CONTACTO_2010_CARATULA_OFICIAL_4K.png` de la release v1.3.
- Circo Dimensional 2 mantiene la **v1.0.0**: sin release posterior.
- Conservados los arreglos 0.1.10 para el catálogo: no interpretar el Python
  externo de un virtualenv como un ejecutable extraído de la carpeta del juego.
- Conservado el fullscreen obligatorio de los dos juegos, sin F11.
- Adaptada la autoprueba del menú de CONTACTO 2010 a cuatro entradas; el
  código original de GitHub sigue intacto.
- Tres nuevas pruebas de navegación del selector, sin dependencia gráfica.
- Se corrigió además la ruta obsoleta de la ISO 0.1.8 en el lanzador de QEMU.
- La recompilación limpia la copia de biblioteca del árbol de configuración
  de live-build para no arrastrar carátulas/recursos de una ISO previa.
- Todos los enlaces y hashes están en `FUENTES_VERIFICADAS.md`.

**Alcance de la verificación:** pruebas automáticas del constructor y
contraste de fuentes con GitHub. Sin Podman, live-build ni acceso directo a
Internet en el entorno de entrega, no se ha construido ni arrancado una ISO
0.1.11 aquí. La prueba funcional corresponde a GNOME Boxes en Bazzite.
