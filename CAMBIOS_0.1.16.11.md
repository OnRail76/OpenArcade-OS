# TONY C. WARE ARCADE OS — 0.1.16.11

**Cambio principal:** integración de las tres releases oficiales de Linux de OPEN ARCADE, en lugar de paquetes de juego Debian o lanzadores que no podían ejecutarse.

- Taisei Project 1.4.6 Linux x86-64, OpenTyrian 2.1.20260913 Linux x86-64 y OpenOMF 2097 0.8.6 Linux amd64.
- Manifiesto fijo `OPEN_ARCADE_RELEASES.json` con URL de upstream, nombre y SHA256 oficial.
- Nuevo preparador `PREPARAR_OPEN_ARCADE_OFICIAL.py` que descarga con caché, verifica SHA, extrae de forma segura, inspecciona recursos y prepara `run.sh` en `arcade/open_arcade/bundles/<juego>`.
- El constructor invoca el preparador antes de generar la ISO. El hook Live verifica los tres ejecutables, librerías e integración y cancela el proceso si hay incompletos.
- Eliminados `taisei` y `opentyrian` de los paquetes de Debian: Debian sólo aporta bibliotecas compartidas compatibles para los binarios oficiales. OPEN ARCADE no necesita Internet ni `apt` tras arrancar.
- RetroArch mantiene su vídeo global, sin restricciones por núcleo. CONTACTO/Circo 2 siguen fullscreen propio. OPEN ARCADE solicita a Openbox fullscreen y guarda configuraciones propias.
- Conservados 13 juegos originales y 3 OPEN ARCADE; ningún título añadido a la lista sin autorización.

**Estado de verificación:** pruebas unitarias y sintácticas locales disponibles; descarga e inspección de las tres releases reales sólo posible en la etapa de compilación con acceso a GitHub. NO equivale a una ISO construida ni a juegos probados en la GPU del usuario.
