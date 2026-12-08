# R1.5 — Corrección estructural de repositorios APT para Xubuntu 26.04.1

## Fallo real R1.4

`E: The repository 'file:/cdrom resolute Release' does not have a Release file.`

La ISO oficial incluye una fuente de repositorios para el entorno de instalación,
que no existe dentro de nuestro chroot de remasterización.

## Qué cambia

- Nuevo `scripts/normalizar_apt_live.sh`: detecta todas las fuentes APT activas
  (`*.sources`, `*.list`, incluidas variantes `cdrom.sources`), conserva backups
  en `work/` fuera de la raíz y crea `ubuntu.sources` oficial firmado.
- Verificación de identidad Ubuntu Resolute y del llavero Ubuntu original.
- Nunca usa `trusted=yes`, `--allow-unauthenticated`, `--fix-missing` ni evita los errores APT.
- Verifica el acceso a paquetes críticos tras `apt-get update` y antes de instalarlos.
- Protege la caché de descargas de juegos y la ISO Xubuntu original.
- Pruebas sobre raíces simuladas con varias combinaciones de sources.

## Nota importante

Esta revisión corrige el fallo APT documentado. No se ha compilado ni arrancado
la ISO final en esta sesión; ningún test estático lo sustituye. Los resultados
pueden revelar otros errores de integración a partir de aquí.
