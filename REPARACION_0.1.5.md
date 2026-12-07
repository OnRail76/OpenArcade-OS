# Reparación verificada del fallo de compilación (0.1.5)

## Error corregido

El hook `debian/0990-tcw-kiosk.hook.chroot` intentaba ejecutar:

```sh
install -m 0755 /usr/local/bin/tcw-arcade-autostart /usr/local/bin/tcw-arcade-autostart
```

Eso copia el archivo sobre sí mismo y `install` aborta el proceso con
`are the same file`. La línea se ha sustituido por comprobación de existencia
más `chmod 0755` del archivo ya integrado mediante `includes.chroot`.

## Recuperación automática de una construcción fallida

El constructor de Bazzite ahora permite reintentar. Si detecta restos en
`trabajo-live`, ejecuta **`lb clean` dentro del contenedor Debian** antes
de configurar la nueva compilación. Es la limpieza soportada por `live-build`;
conserva las cachés y evita borrar directorios con puntos de montaje usando
`rm -rf`. Si `lb clean` falla, el script se detiene y no fuerza el borrado.

## En Bazzite

1. Extrae **este ZIP completo** en una carpeta nueva, distinta de 0.1.4.
2. Abre terminal en esa carpeta.
3. Ejecuta `bash validar.sh`.
4. Ejecuta `bash CONSTRUIR_EN_BAZZITE.sh`.
5. Comprueba el archivo `dist/TCW-Arcade-OS-0.1.5-amd64.hybrid.iso`.
6. Prueba primero la ISO en GNOME Boxes o con `bash PROBAR_ISO_EN_QEMU.sh`.

No hace falta borrar los restos de la carpeta antigua 0.1.4 para usar la nueva.
El script **no** flashea pendrives ni instala nada en los discos de Bazzite.

## Límites de la validación

Se comprueba estáticamente que el hook no realiza la autocopia y que los
scripts tienen sintaxis válida. No se ha completado la construcción real
ni la validación del arranque de la ISO en el entorno del asistente.
