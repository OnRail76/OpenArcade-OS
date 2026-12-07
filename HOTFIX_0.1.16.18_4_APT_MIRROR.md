# HOTFIX 4 — espejo Debian desincronizado en Podman

**Proyecto:** TONY C. WARE ARCADE OS 0.1.16.18 — constructor para Bazzite.

## Error real (29/11/2026)

En la etapa `instalacion_dependencias`, Debian informó:

```
Err: ... libburn4t64_1.5.6-1.1+b1_amd64.deb
File has unexpected size (208756 != 164240). Mirror sync in progress?
```

El archivo descargado NO coincide con los metadatos de APT. Es una desincronización del mirror/CDN o de sus índices, **no** un fallo de juegos, carátulas, OpenOMF ni live-build.

## Corrección

El nuevo script `INSTALAR_DEPENDENCIAS_CONTENEDOR.sh` intenta actualizar índices e instalar los mismos paquetes hasta tres veces. Si falla, **solo dentro de Podman**, elimina los índices obsoletos y las descargas parciales APT, espera y vuelve a actualizar los índices. Conserva los paquetes válidos ya descargados en la caché del contenedor. Jamás desactiva firmas, hashes ni TLS.

En caso de que el mirror siga incoherente al tercer intento, el fallo sigue siendo explícito. En ese caso repetir la compilación más adelante: la recuperación depende del servidor externo.

## Aplicar sobre HOTFIX 3

Descomprime el ZIP pequeño en la carpeta raíz del proyecto con sobrescritura, sin borrar `descargas_verificadas`, `dist`, ni ningún directorio del proyecto. Después:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

La ISO no se ha construido en este entorno. Se mantienen los 29 juegos, OpenOMF con vsync desactivado, y las configuraciones de arranque, X11 y RetroArch.
