# Informe de regresión — ARCADE OS 0.1.16.13

**Origen:** incidencia reproducida por el usuario en hardware el 25/11/2026: tras cerrar un juego se puede navegar por el selector pero INTRO no abre ninguna partida posterior. Taisei y OpenTyrian sí abren directamente a pantalla completa; OpenOMF 0.8.6 requiere perfil inicial predeterminado.

**Evidencia lógica:** `_ready_to_launch()` se invocaba solamente en un evento de activación y exigía que la misma activación no estuviera pulsada. Al recibir KEYDOWN, siempre está pulsada, por lo que el bloqueo no se liberaba. Se retira esa contradicción, dejando un bloqueo temporal finito y vaciado de eventos residuales al volver.

**Verificación local:** `bash validar.sh` con **129 pruebas en verde**, incluida regresión nueva `pruebas/test_regreso_selector_01613.py`. Se ha ejecutado la envoltura de una AppImage **falsa** para comprobar que los ajustes OpenOMF se escriben en el primer arranque y no se sobrescriben después. No equivale a arrancar la AppImage auténtica ni a validar un monitor 1080p o mandos reales.

**Comprobación de hardware necesaria:** iniciar ERROR 2026 → salir → iniciar Halcones Estelares → salir → iniciar Taisei → salir → iniciar OpenTyrian → salir → iniciar OpenOMF → salir → repetir alguno. Se espera que INTRO funcione en todas las transiciones. OpenOMF deberá mostrar su perfil VIDEO predefinido si arranca en un perfil limpio.
