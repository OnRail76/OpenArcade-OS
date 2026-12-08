# Estado — Open Arcade OS / Xubuntu 26.04.1 XFCE

- Base Xubuntu oficial, arranque R1.8 **probado en Cajas**. Esta versión de fuentes integra R1.9 LibreQuake, pero esa nueva ISO aún no se ha construido y probado.
- 40 fichas, 25/12/3, auditoría de existencia superada, **no equivalen a 40 juegos probados**.
- Cabecera del selector eliminada, nombre Open Arcade OS. Descripciones técnicas ocultas hasta aprobación.
- XFCE queda tal cual. No modificar minimizado, ventanas ni Plymouth. Se vigilará en futuras pruebas.
- QuakeSpasm SDL2 para LibreQuake: soporte de mando documentado; falta prueba.
- PASTELITO y cualquier otro MSX por blueMSX, con hotkeys de avance rápido desactivadas solo para MSX; salto ESPACIO dentro del juego.
- Contacto 2010: imagen oficial v1.3 obligatoria, descarga con SHA-256.
- Circo Dimensional 2 v1.1.1 DOM+OLI SHA-256.
- No publicar estable hasta verificar modo Live BIOS/UEFI, mando, sonido, apagado, emulación y los 40 juegos.

## Deck FutureDark superior

- Cassette dibujado en la cabecera entre los marcos, sin alterar los PNG ni el escritorio XFCE.
- Bobinas animadas únicamente cuando hay reproducción; VU L/R basados en medidas independientes de audio OGG, sincronizadas por posición de reproducción.
- Reproducción automática aleatoria con bolsa de cinco pistas: ninguna se repite hasta terminar la vuelta, tampoco se repite al cambiar de vuelta.
- No se añaden controles al cassette; se suprime el reproductor inferior. Las preferencias de audio existentes en Ajustes permanecen.
- Prueba en pantalla 1080p y audio real Xubuntu pendiente; las comprobaciones unitarias cubren lógica y geometría.
