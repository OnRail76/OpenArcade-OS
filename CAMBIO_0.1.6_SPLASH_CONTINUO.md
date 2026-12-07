# 0.1.6 — Splash continuo hasta el selector

## Problema anterior

Debian terminaba Plymouth al llegar al entorno de usuario. Durante la inicialización
X11/Pygame reaparecía brevemente una consola o un fondo negro. Además el tema
mostraba cualquier mensaje normal del sistema encima de la ilustración.

## Modificaciones implementadas

1. Live USB e instalación: parámetros `quiet splash`, `loglevel=3`,
   `systemd.show_status=false`, `rd.systemd.show_status=false`,
   `udev.log_level=3` y cursor de VT oculto.
2. Plymouth solo representa el progreso estimado hasta un máximo de 98 %.
   Al finalizar la fase de arranque de systemd, `plymouth-quit.service`
   envía la señal `TCW_BOOT_HANDOFF`, el tema completa el 100 % y
   se cierra con `quit --retain-splash`.
3. X11 inicializa un fondo idéntico, con la barra completada, mediante `feh`.
   Ese fondo permanece mientras Pygame arranca y pinta el selector.
4. Los mensajes normales no se imprimen encima de la ilustración.
   Los avisos permanecen disponibles en `journalctl`; los mensajes de
   errores del selector se guardan en `~/.local/state/tcw-arcade/`.
5. Se conservan los diálogos de contraseña de Plymouth para dispositivos
   que requieren intervención, sin simular un arranque correcto.

## Limitaciones reales

- El porcentaje de Plymouth es **estimado**, no mide paquetes ni progreso
  real de X11. El 100 % se marca en el **traspaso de systemd**, no como prueba
  de que Pygame esté ya listo.
- Ninguna configuración puede garantizar ausencia absoluta de un fotograma
  oscuro cuando Xorg toma el control de la pantalla: depende de KMS, GPU,
  monitor y virtualizador. Esta revisión minimiza ese intervalo.
- Al inicio, el firmware, GRUB o un fallo grave anterior a Plymouth
  pueden mostrar texto: el splash no controla esas etapas.
- NO enmascarar `plymouth-quit.service` ni `plymouth-quit-wait.service`:
  eso puede bloquear la sesión de usuario.

## Prueba

En Bazzite, dentro de la carpeta extraída:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

Arrancar la ISO resultante en **GNOME Boxes** o QEMU sin tocar los discos.
Confirmar: splash, barra que se completa, fondo de transición, selector.
Si falla, obtener por tty2 los errores con `journalctl -b -p warning`,
`systemctl status plymouth-quit.service` y `tcw-diagnostico`.

**Estado de validación:** comprobación de código y estructura;
ISO completa y continuidad gráfica aún requieren prueba real en VM.
