# Open Arcade OS — R1.13 (2026-12-09)

Constructor Live Xubuntu 26.04.1 XFCE x86_64 desde Bazzite. 43 juegos: 26 COLECCIÓN, 12 OPEN ARCADE, 5 OPEN PORTS. R1.11 conserva el remasterizador y el arranque R1.8, las correcciones R1.9 y el deck R1.10.

## Construcción

Extraer el ZIP en una carpeta nueva. No sobrescribir una construcción antigua. Requiere `gh auth login` con acceso a los cinco repositorios privados, Podman, Python 3, Git, curl, Internet y 42 GiB libres como mínimo (se recomienda 50 GiB con la compilación local de Game Over).

```bash
bash CREAR_ISO_XUBUNTU_BAZZITE.sh --auditar
bash CREAR_ISO_XUBUNTU_BAZZITE.sh --recursos
bash CREAR_ISO_XUBUNTU_BAZZITE.sh
```

La primera orden solo ejecuta auditoría estructural y tests sin descargas; la segunda descarga/compila los juegos y comprueba recursos; la tercera crea la ISO en `dist/OPEN_ARCADE_OS_XUBUNTU_26_04_1_x86_64.iso`. No es necesario ejecutar las tres si se quiere construir directamente. Mantener la ISO anterior arrancable como respaldo.

## GitHub

```bash
bash PUBLICAR_EN_GITHUB_BAZZITE.sh
```

Publica las fuentes en `OnRail76/OpenArcade-OS`, crea una rama de respaldo del HEAD anterior, utiliza commit normal sin force-push y verifica el commit remoto. Excluye juegos descargados, portadas privadas, cachés, ISO y ejecutables. No publica una release estable ni los ports privados.

## R1.11

- HK98 Master System V1.0, Gearsystem, portada oficial de Git.
- Silent Shadow Arcade Edition V1.1, AppImage privada, portada oficial de Git.
- Game Over Arcade Edition V1.0, fuente privada. Si existe release `v1.0`, se exige el asset `GameOver_AE_v1.0_x86_64.AppImage` y su digest oficial. Si todavía no hay release, se compila el commit `de46a6254aadef0e10e8146fb5dbcb09aae203bf` mediante el empaquetador original en un contenedor Python 3.11/Debian Bookworm (solo para empaquetar el juego; la ISO continúa siendo Xubuntu). La compilación local ejecuta los smoke tests del empaquetador y guarda un recibo SHA-256 local. No requiere publicar Game Over ni pasa el token al contenedor. Si falla, la construcción se detiene con diagnóstico.
- Zero Vortex V1.0.2 con QUIT y carátula JANUS; CD2 v1.1.1 DOM + OLI; KRLP v1.0 y portadas oficiales.
- SHA-256 de las releases OnRail76 completados; DSK FAST de Red Abyss verificado contra blob de GitHub y SHA-256. Willow corregido. Copias locales que no coinciden se apartan en caché, fuera de la ISO.
- Se preservan blueMSX (sin avance rápido por Espacio), QuakeSpasm, FutureDark y XFCE.

## Límite de validación

51 pruebas unitarias y auditoría de estructura (43 entradas) superadas en el entorno de preparación. No se ha descargado ni ejecutado el catálogo íntegro, no se ha compilado Game Over localmente ni construido la ISO R1.11; no se certifica el arranque, hardware, mandos, audio ni jugabilidad. Se conservan las versiones externas OPEN ARCADE de R1.10 para no romper las pruebas previas. Antes de redistribuir una ISO comprobar derechos de los ports privados y otros recursos de terceros. Ver `AVISOS_LICENCIAS.md`.


## R1.12 — Identidad visual oficial

Nuevo marco Open Arcade OS RGBA 1920×1080, predeterminado en perfiles nuevos; se mantienen los otros tres estilos seleccionables y preferencias ya guardadas. Cassette y selector se ajustan proporcionalmente a la ventana transparente; VU cian/magenta, sin cambiar audio ni lógica de juegos. Se conserva el splash R1.11.1 sin cambios. No se ha ejecutado Pygame ni arrancado una ISO en este entorno.

## R1.13 — 9 diciembre 2026

Circus Tony V1.1 y Game Over V1.0 AppImage oficial fijados mediante SHA-256. No se compila Game Over automáticamente con el manifiesto actual. Se conservan los 43 juegos, cuatro temas, cassette y remasterizador de R1.12. Los apartados históricos describen revisiones anteriores.

Para revisar futuras releases sin modificar los pins: `bash REVISAR_REPOSITORIOS_BAZZITE.sh`. El informe queda en `dist/REVISION_REPOSITORIOS.txt`. Revisar manualmente las novedades antes de cambiar versiones aprobadas.
