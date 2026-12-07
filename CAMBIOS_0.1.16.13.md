# TONY C. WARE ARCADE OS — 0.1.16.13

## El selector vuelve a aceptar INTRO después de salir de un juego

En las pruebas reales del 25/11/2026, RetroArch pudo abrir ERROR 2026 y Halcones Estelares, pero **tras salir** la interfaz del selector seguía dibujando y navegando sin permitir iniciar otro juego (o repetir el mismo).

**Defecto reproducido en código:** `_ready_to_launch()` examinaba `pygame.key.get_pressed()` *dentro del evento KEYDOWN*. La comprobación encuentra lógicamente la tecla pulsada, interpreta la nueva pulsación como una tecla residual, y deja `launch_guard` activo indefinidamente. Para mandos, también podía bloquearse si detectaba cualquier botón mantenido.

**Corrección mínima:** mantener `pg.event.clear()` después de reconstruir la pantalla y la protección temporal de 0,4 s, pero **retirar la comprobación de teclas físicamente pulsadas del momento de aceptar KEYDOWN**. Pasados 0,4 s, el siguiente INTRO, SPACE o botón de confirmación puede volver a lanzar otro juego. La cola de eventos residuales ya se descarta al retornar. No se toca RetroArch, los núcleos, Openbox ni la configuración de vídeo global.

## OpenOMF 2097 — preferencias predeterminadas, primer arranque

Se ha preparado un perfil **específico para OpenOMF** de acuerdo con la captura real del usuario:

| VIDEO | Valor |
|---|---|
| API | OpenGL3 |
| Resolución | 1920x1080 |
| FPS | None (sin límite, `0`) |
| FB Scale | 4x |
| Scaling | Nearest |
| VSync | ON |
| Aspect | Native |
| Fullscreen | ON |

Archivo fuente: `arcade/open_arcade/config/openomf.conf`. El empaquetador lo incorpora en `bundles/openomf/config-defaults/openomf.conf`; `run.sh` lo copia a `~/.config/openomf/openomf.conf` **solo cuando ese archivo no existe**. Si ya se configuró el juego, se conserva sin sobrescribir. No se fuerza resolución global de X11 ni se modifica RA. OpenOMF mantiene `OPENOMF_CONFIG_PATH`, `OPENOMF_STATE_PATH` y `OPENOMF_RESOURCE_PATH` individuales.

## Estado de verificación

- **129/129 pruebas locales**: `bash validar.sh`. Incluyen segundo lanzamiento tras el retardo, protección de 0,4 s, extracción sintética de la AppImage y preservación de ajustes del usuario.
- **Sin prueba de GPU/ISO real en este entorno**: ejecutar en Bazzite y confirmar en hardware la secuencia de entrar/salir a *varios* juegos, incluidos juegos de RetroArch y OPEN ARCADE.
- Se mantienen 13 juegos originales y exactamente 3 de OPEN ARCADE (Taisei, OpenTyrian y OpenOMF) con sus carátulas.

## Construcción

```bash
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh --comprobar
bash CONSTRUIR_EN_BAZZITE.sh
```

Salida: `dist/TCW-Arcade-OS-0.1.16.13-amd64.hybrid.iso` (si se completan las descargas y la compilación). En caso de falla, consultar `dist/CONSTRUCCION_PODMAN.log`.
