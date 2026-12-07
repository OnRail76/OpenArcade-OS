# HOTFIX 5 — OPEN ARCADE permisos de datos + diagnóstico Maelstrom

**Basado en TCW 0.1.16.18 con HOTFIX 4.** No toca GRUB, kernel, usuario, RetroArch ni juegos propios.

## Motivo (confirmado por inspección del código)

Los preparadores de Freedoom, LibreQuake y NZ:P usaban `tempfile.TemporaryDirectory()`, cuya raíz es `0700`. Posteriormente la renombraban a `arcade/open_arcade/...`. El hook del ISO verificaba estos juegos como `root`, pero el selector usa `arcade` sin privilegios. El resultado era **«Juego todavía sin ejecutable/datos verificables en esta ISO»**.

## Cambios

- Permisos de directorios `0755`, archivos de datos `0644` y lanzadores/ELF `0755`.
- También corrige la **caché ya preparada** (`preparar` verifica los hashes antes de reparar los permisos).
- Rechaza enlaces simbólicos antes de aplicar cambios; no cambia hashes ni contenido.
- Verificación adicional en el hook de *live-build* ejecutando las comprobaciones con el UID `arcade`.
- Diagnóstico de entradas no disponibles en `selector.log` y `arcade/open_arcade/diagnostico.sh` para ejecutar desde F6.
- Maelstrom: arranque desde el directorio de recursos propio de Debian, si existe. **Esto es preventivo, no confirma que se haya resuelto el error -1**; la causa exacta deberá consultarse en `open_arcade.log` del hardware real.

## Cómo aplicar

Descomprimir el parche sobre la raíz de la carpeta completa de proyecto 0.1.16.18 **con HOTFIX 4**, conservando `dist/cache` y `descargas_verificadas`, ejecutar `bash validar.sh` y reconstruir con `bash CONSTRUIR_EN_BAZZITE.sh`. El USB ya creado contiene la ISO antigua y no se modifica con el parche: grabar una ISO nueva.

**Para revisar Maelstrom en Live:** abrir terminal F6 y ejecutar `bash /opt/tcw-arcade-os/open_arcade/diagnostico.sh`. El registro real se encuentra en `/home/arcade/.local/state/tcw-arcade/open_arcade.log`.

## Estado de validación

Pruebas estáticas y de permisos locales; pendientes pruebas de ISO real en UEFI, vídeo y mando en hardware.
