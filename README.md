# TONY C. WARE ARCADE OS

Sistema arcade dedicado basado en Debian 13, con selector gráfico, controles por mando, emulación de ordenadores y consolas y juegos nativos Linux.

> **Estado (7 diciembre 2026): repositorio en preparación.** La última copia íntegra del constructor conocida es **0.1.16.21** (FutureDark Deck); su importación íntegra a este repositorio **aún no está completada**. No existe aquí una ISO compilada o validada en PC real.

## Objetivo del repositorio

Mantener una **única fuente canónica** del constructor y sus recursos redistribuibles, con versiones, verificaciones y un procedimiento reproducible desde Bazzite. El repositorio público no debe incluir contenidos privados o comerciales que no hayan sido autorizados para redistribución.

## Construcción

Tras importar los fuentes y recursos autorizados desde el ZIP completo 0.1.16.21 (véase `scripts/IMPORTAR_CONSTRUCTOR_LOCAL.sh`):

```bash
bash CREAR_ISO_BAZZITE.sh --comprobar
bash CREAR_ISO_BAZZITE.sh
```

La construcción utiliza Podman en Bazzite para crear una imagen Debian 13. Necesita red para descargar paquetes y dependencias; el sistema terminado está pensado para jugar sin red.

## Requisitos para dar una versión por válida

1. El arranque no debe mostrar mensajes técnicos (mantener logs de diagnóstico).
2. El splash debe desaparecer y el selector **debe mostrarse realmente**, no solo sonar ni recibir mandos.
3. Los juegos deben abrirse y regresar al selector sin perder vídeo.
4. Los controles, música, carátulas, firmas SHA-256 y datos de cada juego deben ser verificados.
5. No publicar una ISO como estable hasta probar el arranque en máquina real.

## Estado de juegos y recursos

- Base conocida del constructor 0.1.16.21: **30 entradas** (19 propias + 11 Open Arcade).
- Candidatos de ampliación: Bionic Police Enhanced, Super Freddy Hardest Overdrive, Ke Rulen Los Petas, Zero Vortex, Punks Don't Die, Circus Tony, Vórtice Cero Atari, Pastelito MSX1 y Neptuno Ataca HUCard; **OpenLF2 v1.2.0** se añade como otro candidato.
- Neptuno Ataca ZX: existe `NEPTUNO_ATACA_V1.1.4_PLUS3_FAST.dsk`. Red Abyss: aún no se ha localizado una imagen DSK publicada; la Release contiene TAP.
- Maelstrom excluido.
- Algunos juegos nativos dependen de AppImages o paquetes oficiales y algunos datos de juegos de terceros tienen derechos de distribución independientes.
- Las canciones FutureDark y las carátulas no pasan a ser MIT por estar cerca del código.

Consulta [ESTADO_DE_IMPORTACION](docs/ESTADO_DE_IMPORTACION.md) y [POLITICA_DE_RECURSOS](docs/POLITICA_DE_RECURSOS.md).

## Privacidad y derechos

El código del constructor es independiente de los materiales de sus juegos. **No copiar automáticamente material de repositorios privados, datos comerciales de Little Fighter 2, imágenes de terceros sin licencia comprobada ni contraseñas/tokens en un repositorio público.** Para el archivo personal `OnRail76/Ports-Privados`, no crear copias públicas.
