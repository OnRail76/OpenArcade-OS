# Open Arcade OS

Sistema Live arcade basado en **Xubuntu 26.04.1 LTS con XFCE** para PC x86_64. Se construye en **Bazzite** mediante el constructor de este repositorio y se ejecuta desde USB sin instalarse.

## Versión de desarrollo

- ISO de arranque Xubuntu recuperada con método R1.8: **confirmada funcionando en Cajas** por el tester del proyecto. No se afirma que la siguiente compilación ya haya superado pruebas de hardware.
- 40 juegos (25 colección, 12 Open Arcade, 3 Open Ports) integrados y auditados estáticamente; funcionamiento individual pendiente.
- Circo Dimensional 2 **v1.1.1 DOM + OLI** es la versión oficial cooperativa; SHA-256 fijado.
- LibreQuake usa **QuakeSpasm SDL2**, no TyrQuake (cambio pendiente de validar físicamente).
- MSX: blueMSX con `Machines` y `Databases`. Barra espaciadora reservada para el juego; sin avance rápido asociado a Espacio en RetroArch.
- Contacto 2010: carátula oficial **v1.3** fijada por SHA-256.
- Marca del sistema: **Open Arcade OS**, sin marca personal en la interfaz.
- Cabecera: **cassette FutureDark compacto**, bobinas animadas, medidores reales L/R (datos estéreo `.vu` sincronizados con cada OGG), reproducción automática aleatoria en ciclos sin repeticiones y sin botones visibles. Desaparece el reproductor inferior redundante.
- Arranque gráfico de Xubuntu intacto. No se toca Plymouth, ni se impone fullscreen a ventanas ajenas.
- Descripciones visibles temporalmente ocultas. Véase `DESCRIPCIONES_PENDIENTES_40_JUEGOS.md`.

## Construcción desde Bazzite

Requisitos: Podman, GitHub CLI `gh auth login` para los ports privados, al menos 42 GiB libres y conexión para la preparación. Ejecute:

```bash
bash CREAR_ISO_XUBUNTU_BAZZITE.sh
```

La ISO saldrá bajo `dist/`. La descarga oficial de Xubuntu se conserva en `cache/`.

**Advertencia:** la prueba automatizada no reemplaza el arranque en máquina virtual y las partidas reales con mando. No subir ISO como release estable sin validación.

## Historial

El constructor antiguo Debian está archivado en la rama `archive/debian-0.1.16`. **No es el método vigente**.
