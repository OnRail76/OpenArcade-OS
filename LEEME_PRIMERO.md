# Open Arcade OS — constructor Xubuntu 26.04.1 XFCE

Esta es la **única base vigente**. El historial Debian se conserva en la rama
`archive/debian-0.1.16` del repositorio oficial.

## Estado comprobado y límite real

La recuperación BIOS/UEFI **R1.8** arrancó en **Cajas**, confirmado por el probador.
La siguiente ISO, que incorpora R1.9 LibreQuake, nueva portada de Contacto 2010,
MSX sin tecla rápida en Espacio y el deck FutureDark, **todavía NO se ha construido
ni validado arrancando en hardware real**. La auditoría de las 40 entradas no es
una garantía de que se puedan jugar todas.

No se toca Plymouth, ni se impone el escritorio en segundo plano, ni se modifica el
comportamiento XFCE ya probado. Queda pendiente sustituir el logo de arranque
Xubuntu, y todavía no se hace para conservar el arranque estable.

## Construcción desde Bazzite

Con conexión a Internet, Podman, Python 3, GitHub CLI con acceso a los tres OPEN
PORTS privados y unos 42 GiB libres, desde esta carpeta:

```bash
bash CREAR_ISO_XUBUNTU_BAZZITE.sh
```

La ISO oficial de Xubuntu descargada se conserva en `cache/`.
La ISO nueva aparecerá en `dist/OPEN_ARCADE_OS_XUBUNTU_26_04_1_x86_64.iso`
si finaliza correctamente. No borres la ISO R1.8 que ya arranca hasta validar la
nueva en Cajas y la RX580.

## Cambios consolidados

- Nombre: **Open Arcade OS**. Se quita la antigua cabecera superior que invadía el marco.
- Deck cassette FutureDark en la cabecera, con bobinas animadas y VU estéreo
  **basados en medidas reales por canal** de los OGG sincronizadas con la música.
- Música automática aleatoria: las cinco pistas pasan una vez antes de repetirse;
  nunca se repite inmediatamente al renovar la lista. **Sin botones en el cassette**.
- No se duplica un reproductor en la parte inferior. Preferencias de música y volumen
  existentes permanecen en Ajustes.
- Contacto 2010: carátula oficial de la Release v1.3, SHA-256 verificado.
- Circo Dimensional 2: AppImage v1.1.1 DOM + OLI, cooperativo simultáneo.
- LibreQuake: QuakeSpasm SDL2 nativo; no TyrQuake (probado estáticamente, falta juego real).
- PASTELITO y MSX: blueMSX con directorios de BIOS, Espacio reservado al juego,
  teclas de avance rápido desactivadas mediante configuración por sistema MSX.
- Se ocultan temporalmente las sinopsis no aprobadas. Los datos originales se guardan
  en `DESCRIPCIONES_PENDIENTES_40_JUEGOS.md` para su revisión.
- XFCE, arranque e interfaz de ventanas quedan intactos, conforme a lo acordado.

## Publicación en GitHub

```bash
bash PUBLICAR_EN_GITHUB_BAZZITE.sh
```

Primero ejecuta 43 pruebas, comprueba los recursos, verifica que existe la rama
archivo Debian, clona `OnRail76/OpenArcade-OS` en una carpeta temporal y realiza
un commit sin `--force`. No publica una Release estable ni la ISO experimental.
