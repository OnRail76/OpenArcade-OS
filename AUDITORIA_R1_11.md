# Auditoría de repositorios OnRail76 — 2026-12-08

35 repositorios accesibles (incluidos privados) en la consulta. Releases consultadas de los juegos que forman la colección y los ports; se conserva el catálogo externo anterior para no modificar sus dependencias sin una prueba integral. No se modificaron repositorios remotos.

| Juego | Release / revisión | Acción |
|---|---|---|
| Circo Dimensional | v1.1 | conserva |
| Grit Claymore | v1.14 | conserva |
| Halcones Estelares ZX | v1.4 | conserva |
| Halcones Estelares GB | v0.18 | conserva |
| Circo Dimensional 2 | v1.1.1 | DOM + OLI, conserva SHA, portada exacta |
| Contacto 2010 | v1.3 | SHA completado |
| ERROR 2026 | v1.0 | conserva |
| Willow | v1.0 | repo, asset y SHA corregidos |
| Strigoi | V1.2 | SHA completado |
| SDI-86 | v1.0 | repo exacto y SHA |
| ZAK-ATTACK | v1.0 | SHA completado |
| Vórtice 5 | v1.0 | SHA completado |
| Vórtice 6 | v1.0 | SHA completado |
| Neptuno Ataca ZX | v1.1.4 | DSK FAST |
| Escoria Sideral | v1.0.1 | conserva |
| Tarraco | v1.4 | SHA completado |
| Contacto SMS | v1.0 | conserva |
| Neptuno SMS | v1.0 | conserva |
| Red Abyss Leviathan | v1.0 | DSK FAST del blob cee06bcb1dd89a29fbe652f091d0570f0c773bf0, coincide con DSK local, SHA-256 fijado |
| Punks Don't Die | v1.0 | conserva |
| Neptuno HuCard | v1.2.1 | conserva |
| Circus Tony | v1.0.1 | conserva |
| Vórtice Cero Atari | V1.0 | conserva |
| Pastelito | V1.0 | SHA completado |
| Zero Vortex | V1.0.2 | AppImage y portada actualizadas |
| HK98 | v1.0 | nuevo |
| Bionic Police Enhanced | v1.1 | conserva |
| Super Freddy Hardest Overdrive | v1.2.5 | conserva |
| KRLP | v1.0 | portada exacta |
| Silent Shadow | v1.1 | nuevo, AppImage privada; release de pruebas |
| Game Over | v1.0 fuente | nuevo; sin release ni artefactos; fallback local desde commit fijado |

Otros repositorios: Grit Engine ZX, Grit Engine A8, Ports-Privados (contenedor auxiliar) y OpenArcade-OS (sistema, main ya Xubuntu). No son juegos individuales del catálogo. No se encontraron nuevos repositorios para Unidad Zero o Encofreitor.

Referencias: https://github.com/OnRail76 y los repositorios/etiquetas exactos en sources.json. SHA-256 de los assets publicados obtenidos de la API de Releases. El SHA del DSK local se contrastó también con el ID del blob Git. Las portadas nuevas se recuperan por blob Git o SHA de release. No se han descargado los binarios nuevos aquí.

51 pruebas de código y auditoría estructural superadas. Se conserva el remasterizador de R1.10 sin cambios. No se ha generado una ISO ni se han ejecutado juegos en Xubuntu Live. El fallback de Game Over solo se ha probado mediante mocks; depende de las dependencias externas del empaquetador oficial y Podman. No distribuir públicamente recursos privados sin autorización.


## Splash de arranque OAOS

Esta revisión integra un tema visual propio de Plymouth (`open-arcade-os`) con el logotipo de Open Arcade OS, para sustituir el splash visual de Xubuntu sin alterar el mecanismo de arranque BIOS/UEFI ni forzar resoluciones.
