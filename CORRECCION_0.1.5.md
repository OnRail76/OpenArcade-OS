# TCW Arcade OS 0.1.5 — SIN MANOS + corrección de compilación

## Fallo observado en 0.1.3

Tras Plymouth apareció una **consola interactiva** con el prompt `arcade@tcw-arcade:~$`.
El autologin funciona: el fallo está entre el inicio de sesión y Xorg/Pygame.
La captura **no permite saber todavía** si no se llamó a `startx` o si este falló.

## Correcciones incorporadas

- El inicio automático se engancha al `tty1` mediante `/etc/profile.d`, `.bash_profile`, `.profile` y `.bashrc`.
- La sesión principal ejecuta `tcw-arcade-autostart` **sin devolver un prompt**.
- `tcw-arcade-autostart` registra errores y reintenta `startx` sin intervención humana.
- Se agregan `xauth`, `xserver-xorg-legacy` y `dbus-x11` para robustecer el inicio X11 en VM y PC.
- El hook falla durante la construcción si no existen Xorg, startx o Pygame.
- Hay un nuevo diagnóstico que incluye `arranque.log`, `selector.log` y Xorg.
- Como rescate, el argumento kernel `tcw.debug=1` **desactiva el kiosco automático**, permitiendo depurar en tty1; solo es para desarrollo.

## Resultado exigido

ISO -> splash Plymouth -> sesión `arcade` en tty1 -> Xorg -> selector Pygame.
El usuario no debe teclear ningún comando. Si Xorg no puede arrancar, el supervisor reintenta y registra la causa; **no hay garantía de que problemas de GPU o paquetes puedan resolverse solos**.

## Construir desde Bazzite

Extraer este ZIP en una carpeta NUEVA y ejecutar desde ella:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

La imagen esperada se guarda en `dist/TCW-Arcade-OS-0.1.5-amd64.hybrid.iso`. En la máquina virtual hay que **seleccionar la nueva ISO**. La ISO anterior no puede actualizarse sola.

## Verificación

1. Verificar que el modo Live pasa de Plymouth directamente a Pygame.
2. Comprobar teclado/mando y la demo técnica.
3. Si vuelve a fallar, editar temporalmente la entrada Live del cargador para añadir `tcw.debug=1` y, en la consola ya disponible, ejecutar `tcw-diagnostico`. También se puede cambiar a tty2 si hay acceso a una sesión válida.
4. Usar el texto del diagnóstico para solucionar la causa. No instalar en un disco físico hasta validar también el modo instalado, no solo Live.

**Estado:** cambios y pruebas de código, **sin validación real en una ISO arrancada** en este entorno.
