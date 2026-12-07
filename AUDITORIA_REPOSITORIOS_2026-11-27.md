# Auditoría integral — repositorios OnRail76 / ARCADE OS

**Fecha:** 27 de noviembre de 2026  
**Base de trabajo:** TONY C. WARE ARCADE OS **0.1.16.17**  
**Estado de verificación:** fuentes, releases y sumas oficiales consultadas en GitHub; 151 pruebas locales del constructor; **NO es una ISO compilada o probada en hardware real**.

## Resultado

Se examinaron los **19 repositorios accesibles** de `OnRail76`. De ellos, **17 son juegos originales publicables y preparados como entradas de la colección**. Los dos restantes son el motor/herramientas `Grit-Engine-ZX` y el repositorio privado `Ports-Privados` (fuera de cualquier ISO pública sin revisión individual de derechos). Se preservan las **7 entradas** de OPEN ARCADE de la base 0.1.16.16. **Total del selector: 24 juegos**.

La última versión confirmada por el propietario sobre hardware real sigue siendo **0.1.16.14**. Este constructor posterior necesita su prueba de aceptación en PC real.

## Catálogo de juegos originales (17)

| # | Repositorio | Plataforma | Versión revisada | Estado en 0.1.16.17 |
|--:|---|---|---|---|
| 1 | [Contacto-2010](https://github.com/OnRail76/Contacto-2010/releases/tag/v1.3) | Linux nativo | v1.3 | Conservado |
| 2 | [Circo-Dimensional-2](https://github.com/OnRail76/Circo-Dimensional-2/releases/tag/v1.0.0) | Linux nativo | v1.0.0 | Conservado |
| 3 | [Circo-Dimensional](https://github.com/OnRail76/Circo-Dimensional/releases/tag/v1.1) | ZX Spectrum 48K | v1.1 | Conservado |
| 4 | [Grit-Claymore](https://github.com/OnRail76/Grit-Claymore/releases/tag/v1.14) | ZX Spectrum 48K | v1.14 | Conservado |
| 5 | [Halcones-Estelares](https://github.com/OnRail76/Halcones-Estelares/releases/tag/v1.4) | ZX Spectrum 48K | v1.4 | Conservado |
| 6 | [ERROR-2026](https://github.com/OnRail76/ERROR-2026/releases/tag/v1.0) | ZX Spectrum 48K | v1.0 | Conservado |
| 7 | [Neptuno-Ataca-ZX](https://github.com/OnRail76/Neptuno-Ataca-ZX/releases/tag/v1.1) | ZX Spectrum 48K | **v1.1** | Actualizado y descarga corregida |
| 8 | [Escoria-Sideral](https://github.com/OnRail76/Escoria-Sideral/releases/tag/v1.0) | ZX Spectrum 48K | v1.0 | Conservado |
| 9 | [Tarraco](https://github.com/OnRail76/Tarraco/releases/tag/v1.0) | **ZX Spectrum 128K** | **v1.0** | **Incorporado** con perfil 128K aislado |
| 10 | [Halcones-Estelares-GB](https://github.com/OnRail76/Halcones-Estelares-GB/releases/tag/v0.18) | Game Boy | v0.18 | Conservado |
| 11 | [La-Noche-De-Los-Strigoi](https://github.com/OnRail76/La-Noche-De-Los-Strigoi/releases/tag/v1.0) | Atari 8-bit | v1.0 | Conservado |
| 12 | [SDI-86-PROTOCOLO-FINAL](https://github.com/OnRail76/SDI-86-PROTOCOLO-FINAL/releases/tag/v1.0) | Atari 8-bit | v1.0 | Conservado |
| 13 | [ZAK-ATTACK](https://github.com/OnRail76/ZAK-ATTACK/releases/tag/v1.0) | Atari 8-bit | v1.0 | Conservado |
| 14 | [Vortice-5](https://github.com/OnRail76/Vortice-5/releases/tag/v1.0) | Atari 8-bit | v1.0 | Conservado |
| 15 | [Vortice-6](https://github.com/OnRail76/Vortice-6/releases/tag/v1.0) | Atari 8-bit | v1.0 | Conservado |
| 16 | [Willow-s-Flatulent-Adventure](https://github.com/OnRail76/Willow-s-Flatulent-Adventure/releases/tag/v1.0) | Sega Master System | v1.0 | Conservado |
| 17 | [Contacto-2010-Master-System-Edition](https://github.com/OnRail76/Contacto-2010-Master-System-Edition/releases/tag/v1.0) | Sega Master System | **v1.0** | **Incorporado** como juego distinto al de PC |

## OPEN ARCADE (7, sin cambios)

**Taisei Project**, **OpenTyrian**, **OpenOMF 2097**, **Maelstrom**, **SuperTux**, **Freedoom Episodio 1** y **Freedoom Episodio 2**. Las campañas de Freedoom siguen independientes y se obtienen de nightly congelada para construir la ISO; no se incluyen WAD de deathmatch.

**No incluidos aún:** Frozen Bubble (candidato aprobado para integración posterior, no forma parte del constructor 0.1.16.16); NZ:P / Nazi Zombies Portable (pendiente de prueba de mando del usuario); AstroMenace (descartado por decisión expresa).

## No juegos / excepciones

- [Grit-Engine-ZX](https://github.com/OnRail76/Grit-Engine-ZX/releases/tag/v1.1): motor y banco de desarrollo con demo técnica; no una entrada de juego final. No se convierte en un juego adicional.
- `OnRail76/Ports-Privados`: repositorio privado de porteos personales; no se incorpora en una distribución pública de la ISO sin revisar licencias y derechos caso por caso. Tampoco se confunden con nuevos juegos originales.

## Incidencia solucionada: HTTP 22 en NEPTUNO ATACA

El constructor 0.1.16.16 intentaba obtener `.../releases/download/v1.0/NEPTUNO_ATACA_V1.0.tap`. Ese release ya no está disponible (GitHub devuelve 404); `curl --fail` termina con código 22. En este proyecto la ROM está fijada al release oficial V1.1:

- Archivo: `NEPTUNO_ATACA_V1.1.tap`
- URL: https://github.com/OnRail76/Neptuno-Ataca-ZX/releases/download/v1.1/NEPTUNO_ATACA_V1.1.tap
- SHA-256 oficial: `2b83182b51f5d52392649b939894f518029a17a89a395172a47143db70946413`
- Alternativa del **mismo tag**, verificada obligatoriamente por el **mismo SHA-256**: `https://raw.githubusercontent.com/OnRail76/Neptuno-Ataca-ZX/v1.1/NEPTUNO_ATACA_V1.1.tap`

También se aplicó esa comprobación alternativa a las dos ROM nuevas. Los archivos que no superen digest se **rechazan**: no hay descargas silenciosamente aceptadas.

## Seguridad de emulación y carátulas

- TARRACO **requiere ZX Spectrum 128K**: se proporciona `arcade/retroarch/retroarch-core-options-128k.cfg`, usado **solo** para Tarraco mediante configuración temporal; se conserva el 48K original de los otros Spectrum y no se modifica el vídeo global.
- CONTACTO 2010 Master System comparte el core Gearsystem existente con Willow, sin añadir BIOS comerciales.
- Las carátulas son las **oficiales** de cada proyecto y se verifican por SHA-256 de release o SHA-1 de blob Git fijado a una etiqueta.
- No se cambia splash, GRUB, Plymouth, Openbox, F6, Fastfetch, volumen, menú ni retorno al selector.

## Verificación y límites

- `bash validar.sh`: **151 / 151 tests correctos** en entorno de desarrollo, más inspección estática.
- Nueva prueba: fallo de `curl` con código 22 seguido de alternativa correcta; alternativa con checksum incorrecto debe abortar.
- El kit **contiene el constructor y las carátulas originales ya incluidas en la base**, no empaqueta previamente todas las ROM ni genera por sí mismo la ISO en este entorno. Se descargarán/verificarán durante la construcción en Bazzite.
- Antes de declarar la versión apta para publicación, compilar y probar la ISO completa en el hardware destino, incluida carga multicarga de Neptuno, TAP de Tarraco en 128K, Master System y navegación con mando.

## Construcción

Desde la carpeta del proyecto descomprimido en Bazzite:

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

Salida esperada: `dist/TCW-Arcade-OS-0.1.16.17-amd64.hybrid.iso`. Guardar siempre una copia de la última ISO estable 0.1.16.14 antes de probar esta revisión.
