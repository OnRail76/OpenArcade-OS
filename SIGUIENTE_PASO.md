> **Corrección 0.1.16.15:** OpenOMF arranca con `vsync = false` por defecto. El lanzador migra una sola vez el perfil antiguo con VSync activado, conservando el resto de ajustes. No se toca RetroArch ni el vídeo global.

# Próxima prueba — ARCADE OS 0.1.16.15

Compilar la ISO en Bazzite y comprobar **transiciones sucesivas**, NO solo el primer arranque: 

1. ERROR 2026 (RetroArch) → salir → Halcones Estelares (RetroArch) → salir.
2. Taisei → salir → OpenTyrian → salir → OpenOMF → salir.
3. Repetir un juego previamente ejecutado, **sin apagar ni reiniciar**.
4. Primera ejecución limpia de OpenOMF: comprobar los 9 valores exactos de VIDEO. Si ya hay configuración propia, debe conservarse.
5. Si hay cualquier fallo, F6 para diagnóstico y conservar `~/.local/state/tcw-arcade/selector.log`, `retroarch.log` y `open_arcade.log`.

Las 129 pruebas de validación local son estructurales y simuladas; NO acreditan prueba en GPU real.
