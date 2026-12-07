# TONY C. WARE ARCADE OS 0.1.7 — sin login visible

## Problema observado

En el arranque real de la 0.1.6, después del splash aparece brevemente la
pantalla «Debian GNU/Linux 13 tcw-arcade tty1», seguida de «login: arcade
(automatic login)» y el mensaje de licencia. Después reaparece el splash y
se ejecuta el selector correctamente.

## Causa confirmada en el código

La 0.1.6 ejecutaba `agetty --autologin arcade` sobre `tty1`, que imprime el
mensaje de bienvenida de Debian **antes de que bash pueda ejecutar** el
lanzador. `quiet splash` no silencia una sesión getty ordinaria.

## Solución incluida

- Se elimina el autologin `getty@tty1`, que se deja enmascarado.
- `tcw-arcade-kiosk.service` lanza el supervisor directamente como usuario
  `arcade` con `PAMName=login`, `TTYPath=/dev/tty1` y `StandardInput=tty`.
  Así Xorg conserva la sesión local registrada en logind, sin imprimir el
  banner ni la licencia en la pantalla.
- Los logs se envían al journal o al archivo `arranque.log`, nunca a tty1.
- Plymouth sigue cerrando con `--retain-splash` y el puente de X11 sigue
  usando la misma ilustración final.
- Para recuperación se habilita autologin local solo en `tty3` (Ctrl+Alt+F3).
  Desde ahí se puede ejecutar `tcw-diagnostico` o
  `systemctl status tcw-arcade-kiosk.service`.

## Limitación de la verificación

Es una corrección probada por análisis y tests estáticos. **No se ha arrancado
una ISO 0.1.7 aquí**, así que un pequeño cambio de modo gráfico del
hipervisor/driver aún podría hacer parpadear la pantalla. No debería
aparecer el texto de Debian por la ruta normal de getty.

## Instalación segura

Descomprime el ZIP completo en una carpeta NUEVA. En Bazzite:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

Inicia en GNOME Boxes la ISO **nueva** `dist/TCW-Arcade-OS-0.1.7-amd64.hybrid.iso`.
No instales en disco hasta validar el Live y el instalador de forma separada.
