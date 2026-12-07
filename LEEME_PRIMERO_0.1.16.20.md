# TONY C. WARE ARCADE OS 0.1.16.20 — paquete completo

Este ZIP contiene todo el árbol fuente del constructor; **no necesita aplicar ningún parche previo** ni descomprimir ZIPs antiguos.

## En Bazzite

1. Extraer el ZIP completo en una carpeta nueva en un disco con al menos 10 GiB libres.
2. Abrir una terminal dentro de esa carpeta.
3. Ejecutar `bash CREAR_ISO_BAZZITE.sh --comprobar` (requiere Python 3, sudo y Podman).
4. Ejecutar `bash CREAR_ISO_BAZZITE.sh` para validar, descargar componentes oficiales necesarios y construir.
5. Resultado esperado: `dist/TCW-Arcade-OS-0.1.16.20-amd64.hybrid.iso` y `.sha256`.

**Atención:** La compilación requiere conexión a Internet; el sistema Live resultante está pensado para ejecutarse sin red. No se graba ningún pendrive automáticamente. **No se ha verificado el arranque en PC físico.**

## Integrado
- Selector: se elimina `plymouth quit --retain-splash`, se añade diagnóstico de sesión gráfica; pendiente confirmar visibilidad en monitor real.
- Kernel y systemd: ocultar mensajes normales durante el arranque, preservando registros consultables después.
- 30 entradas de catálogo de la edición 0.1.16.19, incluyendo T-Crisis 4 y Powermanga, sin Maelstrom.
- Correcciones de permisos Open Arcade (Freedoom, LibreQuake, NZ:P) y arte de carátulas existente.
- Correcciones anteriores de Debian/APT y OpenOMF conservadas.

## Sin inventar cambios
Esta edición consolida la 0.1.16.19 y los dos hotfixes gráficos 0.1.16.20. **No declara actualizados todos los juegos desde GitHub** ni cambia automáticamente TAP a DSK para Neptuno Ataca y Red Abyss: esas conversiones quedan pendientes de comprobar con imágenes DSK reales. La ISO no está generada dentro de este ZIP. Los errores tempranos de firmware/UEFI o fallos de hardware podrían mostrar texto pese al silenciamiento de Linux.

## Diagnóstico si falla
`dist/CONSTRUCCION_PODMAN.log` en el PC constructor. En la recreativa, `journalctl -b -p err` o `journalctl -b -u tcw-arcade-kiosk.service`, y `/home/arcade/.local/state/tcw-arcade/`.
