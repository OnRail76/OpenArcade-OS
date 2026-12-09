# Estado R1.13 — 9 diciembre 2026

43 fichas, 26/12/5. 51 pruebas automatizadas superadas y auditoría de estructura sin errores. La rama main remota ya contiene la base Xubuntu R1.10; la publicación R1.11 queda a cargo del usuario mediante el script. R1.8 arrancó anteriormente en Cajas según el documento de continuidad. R1.11 no tiene ISO construida ni verificación física. Game Over no tenía release al consultar y utiliza una compilación local candidata cuando no hay asset oficial. Las pruebas físicas de arranque, pantalla, 43 juegos, audio, mandos, apagado y hardware RX580 siguen pendientes.


## Splash de arranque OAOS

Esta revisión integra un tema visual propio de Plymouth (`open-arcade-os`) con el logotipo de Open Arcade OS, para sustituir el splash visual de Xubuntu sin alterar el mecanismo de arranque BIOS/UEFI ni forzar resoluciones.


## R1.12 — Identidad visual oficial

Nuevo marco Open Arcade OS RGBA 1920×1080, predeterminado en perfiles nuevos; se mantienen los otros tres estilos seleccionables y preferencias ya guardadas. Cassette y selector se ajustan proporcionalmente a la ventana transparente; VU cian/magenta, sin cambiar audio ni lógica de juegos. Se conserva el splash R1.11.1 sin cambios. No se ha ejecutado Pygame ni arrancado una ISO en este entorno.

## R1.13 — 9 diciembre 2026

Circus Tony V1.1 y Game Over V1.0 AppImage oficial fijados mediante SHA-256. No se compila Game Over automáticamente con el manifiesto actual. Se conservan los 43 juegos, cuatro temas, cassette y remasterizador de R1.12. Los apartados históricos describen revisiones anteriores.
