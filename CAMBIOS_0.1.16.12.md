# TONY C. WARE ARCADE OS — 0.1.16.12

## Reparación de la construcción: OpenOMF en AppImage oficial

El registro real de Bazzite/Podman en `Texto pegado.txt` muestra que el paquete
`openomf_0.8.6_linux_amd64.tar.gz` requiere **GLIBC_2.43** y no encuentra
`libminiupnpc.so.21` ni `libnatpmp.so.1` en Debian 13. El constructor de la
0.1.16.11 abortaba correctamente durante `0990-tcw-kiosk.hook.chroot`.

La corrección NO cambia el sistema base, ni fuerza una GLIBC ajena a Debian,
ni modifica RetroArch. Sustituye SOLO el origen de OpenOMF por la AppImage
Linux x86-64 **0.8.6 oficial de omf2097/openomf**, fabricada por sus
responsables sobre **Ubuntu 24.04**, con SHA-256 fijo:

`1b57f564b2823dad0c5bdcb6c09dd5e57d286c8afa9ba99a351bf0b3939f56df`

El paquete se descarga durante la construcción de la ISO, se verifica antes
de ejecutarlo y se extrae con `--appimage-extract` en el contenedor Debian.
En el sistema Live se ejecuta su `AppRun` desde el árbol extraído:
**no hay descarga ni montaje FUSE de OpenOMF al jugar**. Se conservan
su directorio de recursos y las bibliotecas distribuidas con el paquete.

Las rutas del estado y configuración se establecen individualmente en
`$XDG_STATE_HOME/openomf` y `$XDG_CONFIG_HOME/openomf`; no se mezclan con
RetroArch ni con otros juegos. Taisei y OpenTyrian se mantienen intactos.

El hook de la ISO valida también errores de versión de biblioteca (por ejemplo
`GLIBC_2.43 not found`), además de bibliotecas ausentes; para OpenOMF emplea
la ruta privada de librerías de su AppImage. Si hay incompatibilidad, el
constructor se detiene y conserva `dist/CONSTRUCCION_PODMAN.log`.

## Estado de verificación

- Pruebas locales con emuladores de archivos y AppImage sintética: realizadas.
- Versiones, URLs y SHA de los tres paquetes: fijadas en `OPEN_ARCADE_RELEASES.json`.
- **No se ha descargado aquí la AppImage auténtica ni compilado/arrancado la ISO**.
- La compatibilidad gráfica de OpenOMF y RetroArch con la GPU real sigue pendiente.

## Reconstruir en Bazzite

Partir preferentemente del ZIP completo 0.1.16.12 en **carpeta nueva**;
para un parche, sobrescribir los archivos sobre el proyecto completo 0.1.16.11.
No borrar manualmente `trabajo-live/chroot` si quedó un montaje: `lb clean` lo
hace desde `construir_iso.sh`. Después ejecutar:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh --comprobar
bash CONSTRUIR_EN_BAZZITE.sh
```

Resultado previsto: `dist/TCW-Arcade-OS-0.1.16.12-amd64.hybrid.iso`.
Si falla: `bash LEER_ERROR_CONSTRUCCION.sh` y conservar
`dist/CONSTRUCCION_PODMAN.log`.
