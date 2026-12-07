# TONY C. WARE ARCADE OS — 0.1.16.17

**Revisión del catálogo público de OnRail76 (27/11/2026).**

- NEPTUNO ATACA actualizado a v1.1. El enlace anterior v1.0 devolvía 404: la release fue retirada. Todas las descargas se verifican con digest oficial.
- Nuevo TARRACO v1.0 (ZX Spectrum 128K). Perfil de emulación **128K aislado** sin modificar global 48K, vídeo, sonido ni controles.
- Nuevo CONTACTO 2010 Master System v1.0, distinto de CONTACTO 2010 de PC.
- Carátulas oficiales desde GitHub, con checksum/blob asociado a la etiqueta; sin fabricar portadas ni incluir manuales extra en la ISO.
- Descarga alternativa de la ROM desde la etiqueta del repositorio cuando la descarga de la release falla, siempre que supere la misma verificación.
- Total preparado: **17 originales + 7 OPEN ARCADE = 24 títulos**. Sin duplicar fuentes o demos del motor. El repositorio privado Ports-Privados NO se incorpora a una ISO distribuible.
- No se cambia el arranque, Plymouth, F6, Openbox, RetroArch global ni los títulos OPEN ARCADE.
- La versión 0.1.16.14 sigue siendo la última base confirmada por el usuario en hardware; ésta es una nueva revisión del constructor, todavía sin probar en PC real.

## Construcción desde Bazzite

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

La ISO se genera en `dist/TCW-Arcade-OS-0.1.16.17-amd64.hybrid.iso`. No es una ISO precompilada; la conexión solo se usa durante la construcción.
