# Corrección del constructor — 0.1.16.1

Este ZIP conserva íntegros el sistema y los juegos de ARCADE OS 0.1.16. Cambia **solo el proceso de construcción** para corregir el aviso `chown: no se puede acceder a .../runtime` y `.../VERSIONES_NATIVAS.txt`.

## Causa identificada

La función de salida `fix_output_owner` intentaba hacer `chown` sobre rutas que **solo se crean si el paso de juegos nativos llega hasta el final**. Esos mensajes pueden aparecer tras un fallo previo por descarga, compilación o preparación y son **un síntoma secundario**. No prueban por sí solos cuál fue el error anterior.

## Cambios

- Solo se cambia el propietario de rutas **existentes**, sin seguir symlinks. La función no convierte un error de build en un éxito falso.
- Se registra la salida completa del contenedor en `dist/CONSTRUCCION_PODMAN.log`.
- Cada etapa del contenedor tiene un marcador `ETAPA` reconocible y un aviso cuando falla.
- Incluye `LEER_ERROR_CONSTRUCCION.sh` para mostrar el error con contexto.
- **No crea carpetas runtime vacías** para disfrazar un fallo real; la ISO exige los binarios nativos auténticos.
- Mantiene el nombre de ISO **0.1.16**, ya que no modifica su contenido previsto.

## Construir desde Bazzite

Descomprime el ZIP en una carpeta nueva y ejecuta:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

Si se interrumpe, ejecuta:

```bash
bash LEER_ERROR_CONSTRUCCION.sh
```

Copia el error y el nombre de la etapa fallida. Los avisos de permisos sobre directorios ausentes ya no deberían aparecer.

**Estado de pruebas**: comprobación estática en esta sesión; el arranque de Podman y la construcción completa de la ISO necesitan comprobarse en Bazzite.
