# ARCADE OS 0.1.16.3 — Kernel Debian estable

Corrección del error real detectado en Bazzite durante `lb chroot_hooks`:
`linux-image-6.18.15+deb13-amd64` no podía instalarse porque faltaba una dependencia `linux-base-6.18.15+deb13-amd64`.

- Eliminar instalación obligatoria de Linux 6.18 y cualquier dependencia de `trixie-backports`.
- Mantener `linux-image-amd64` de **Debian 13 estable**, ya incluido en la lista principal de paquetes.
- Verificar en el hook que el metapaquete y un `vmlinuz-*` están realmente instalados.
- Eliminar la fuente `tcw-backports.sources` y excluir también copias antiguas que puedan quedar tras aplicar un parche por encima de la 0.1.16.2.
- Retirar el aviso de comprobación de kernel 6.18 al exportar la ISO.
- Actualizar tests automáticos y documentación de la versión vigente.

Sin cambios en los **13 juegos, carátulas, música, sonido, mandos, 1080p, firmware AMD/Intel/Nouveau ni corrección SDL2 de CONTACTO 2010**.

El nombre de la ISO sigue siendo `dist/TCW-Arcade-OS-0.1.16-amd64.hybrid.iso`.

Las pruebas de código no sustituyen la construcción y el arranque real en Bazzite/PC.
