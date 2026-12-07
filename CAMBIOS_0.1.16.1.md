# 0.1.16.1 — Corrección del constructor Bazzite

- Protegido el trap de salida para recuperar propiedad solo de rutas existentes.
- Conservado el estado de error original de Podman sin enmascararlo por fallos de chown.
- Registro completo en `dist/CONSTRUCCION_PODMAN.log` con etiquetas de etapa.
- Herramienta de diagnóstico `LEER_ERROR_CONSTRUCCION.sh`.
- Tres pruebas automáticas nuevas, incluida simulación real de EXIT tras error.
- Ningún cambio a juegos, gráficos, mandos, kernel o configuración de ISO de 0.1.16.
