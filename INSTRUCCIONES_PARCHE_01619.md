# Actualización a 0.1.16.19 — 30 juegos

Sobre la carpeta de **0.1.16.18 HOTFIX4**, descomprime `TCW_0.1.16.19_PARCHE_OPEN_ARCADE_30_JUEGOS.zip` **sobrescribiendo los archivos**.
Después ejecuta: `bash APLICAR_PARCHE_01619.sh`, `bash validar.sh` y finalmente `bash CONSTRUIR_EN_BAZZITE.sh`.
El paso APLICAR es necesario para eliminar solo dos carátulas obsoletas de Maelstrom; el resto del proyecto y las descargas se preservan.

La ISO todavía no existe en el ZIP. Requiere Internet para descargar/compilar T-Crisis durante la construcción.
El compilador fallará si la versión fuente no coincide con el commit oficial fijado, si faltan datos o si no se puede validar la instalación.
No se ha probado el videojuego en ejecución dentro de esta sesión.
**No incluye aún el nuevo instalador UEFI exclusivo ni el sistema de borrado confirmado**; no usar para instalar en discos de producción.
