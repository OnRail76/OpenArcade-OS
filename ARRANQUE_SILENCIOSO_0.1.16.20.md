# Arranque silencioso de TCW Arcade OS 0.1.16.20

Este parche se aplica encima del proyecto COMPLETO 0.1.16.19, y contiene también la corrección splash→selector de 0.1.16.20. No es una ISO compilada.

## Cambios
- `loglevel=0` en LIVE y parámetros equivalentes para instalaciones con GRUB.
- `systemd.show_status=false` y `rd.systemd.show_status=false`.
- niveles de mensajes udev al mínimo; cursor de VT oculto.
- `kernel.printk = 0 4 1 7`: silenciar impresión en consola, sin vaciar buffers.
- journald sin reenvío a consola, kernel o sesiones wall; logs en journal para diagnóstico.
- NO se ocultan errores del log ni se deshabilitan comprobaciones de construcción.

## Aplicación
Extraer el ZIP en la raíz del proyecto completo, sobrescribiendo los archivos indicados. Ejecutar `python3 -m unittest discover -s pruebas -p 'test_arranque_silencioso.py'` y la validación normal del constructor; construir la ISO desde Debian 13/Bazzite siguiendo el README del proyecto.

## Diagnóstico posterior
`journalctl -b -p err`, `journalctl -b -k`, `journalctl -b -u tcw-arcade-kiosk.service` y los logs en `/home/arcade/.local/state/tcw-arcade/`.
En modo LIVE el journal puede desaparecer al reiniciar; recogerlo antes de apagar o configurar almacenamiento persistente externo. Fallos antes de que arranque journald pueden requerir volcados o consola de rescate.

## Alcance
El firmware, cargador de arranque, errores de hardware que pinten directamente en pantalla y los pánicos pueden escapar al silenciamiento de Linux. No se garantiza ocultar absolutamente todo en esas condiciones. El parche no sustituye pruebas de arranque en hardware real.
