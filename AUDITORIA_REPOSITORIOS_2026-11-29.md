# Auditoría OnRail76 — 29 noviembre 2026

Se revisaron **21 repositorios** accesibles a la conexión de GitHub: **20 públicos**, y **1 privado** que queda fuera de una ISO distribuible. 19 son juegos publicables, GRIT ENGINE ZX es un motor/demo técnica y Ports-Privados un contenedor personal. No se incluyen proyectos sin ROM/release completa.

| Repositorio GitHub OnRail76/ | Versión vigente consultada | Plataforma / decisión |
|---|---|---|
| [Circo-Dimensional](https://github.com/OnRail76/Circo-Dimensional) | v1.1 | ZX48 · original |
| [Grit-Claymore](https://github.com/OnRail76/Grit-Claymore) | v1.14 | ZX48 · original |
| [Halcones-Estelares](https://github.com/OnRail76/Halcones-Estelares) | v1.4 | ZX48 · original |
| [Halcones-Estelares-GB](https://github.com/OnRail76/Halcones-Estelares-GB) | v0.18 | GB · original |
| [Circo-Dimensional-2](https://github.com/OnRail76/Circo-Dimensional-2) | v1.0.0 | Linux Pygame · original |
| [Contacto-2010](https://github.com/OnRail76/Contacto-2010) | v1.3 | Linux SDL2 · original |
| [ERROR-2026](https://github.com/OnRail76/ERROR-2026) | v1.0 | ZX48 · original |
| [Willow-s-Flatulent-Adventure](https://github.com/OnRail76/Willow-s-Flatulent-Adventure) | v1.0 | SMS · original |
| [La-Noche-De-Los-Strigoi](https://github.com/OnRail76/La-Noche-De-Los-Strigoi) | v1.0 | Atari 130XE · original |
| [SDI-86-PROTOCOLO-FINAL](https://github.com/OnRail76/SDI-86-PROTOCOLO-FINAL) | v1.0 | Atari 130XE · original |
| [ZAK-ATTACK](https://github.com/OnRail76/ZAK-ATTACK) | v1.0 | Atari 130XE · original |
| [Vortice-5](https://github.com/OnRail76/Vortice-5) | v1.0 | Atari 130XE · original |
| [Vortice-6](https://github.com/OnRail76/Vortice-6) | v1.0 | Atari 130XE · original |
| [Ports-Privados](https://github.com/OnRail76/Ports-Privados) | privado | EXCLUIDO · contenido privado |
| [Neptuno-Ataca-ZX](https://github.com/OnRail76/Neptuno-Ataca-ZX) | v1.1.4 | ZX48 · actualizado |
| [Grit-Engine-ZX](https://github.com/OnRail76/Grit-Engine-ZX) | v1.1 | EXCLUIDO · motor y demo, no juego |
| [Escoria-Sideral](https://github.com/OnRail76/Escoria-Sideral) | v1.0.1 | ZX48 · actualizado |
| [Tarraco](https://github.com/OnRail76/Tarraco) | v1.0.1 | ZX128 · actualizado |
| [Contacto-2010-Master-System-Edition](https://github.com/OnRail76/Contacto-2010-Master-System-Edition) | v1.0 | SMS · original |
| [OnRail76-Neptuno-Ataca-Master-System-Edition](https://github.com/OnRail76/OnRail76-Neptuno-Ataca-Master-System-Edition) | v1.0 | SMS · nuevo |
| [Red-Abyss-Leviathan](https://github.com/OnRail76/Red-Abyss-Leviathan) | v1.0 | ZX128 · nuevo |

**Revisión de contenido:** 19 originales (2 Linux nativos, 8 Spectrum, 1 Game Boy, 5 Atari y 3 Master System) + 10 OPEN ARCADE = **29 juegos**. Los originales llevan su ejecutable o ROM original y una única portada, con hash para cada descarga oficial.

**OPEN ARCADE:** Taisei Project, OpenTyrian, OpenOMF 2097, Maelstrom, SuperTux, Freedoom Episodio 1 (WAD de campaña), Freedoom Episodio 2 (WAD de campaña), Frozen Bubble, LibreQuake y Nazi Zombies: Portable. AstroMenace descartado. Los dos Freedoom siguen independientes y sin FREEDM.

**Fuentes públicas adicionales:** LibreQuake [v0.09-beta/full.zip](https://github.com/lavenderdotpet/LibreQuake/releases/tag/v0.09-beta) SHA-256 `623e463b35811216244f9ba15e0c45abc1765288650b5e3d36a899b35e4bcf3d`; NZ:P [nightly Linux64](https://github.com/nzp-team/nzportable/releases/tag/nightly) SHA-256 `daf9f505f0926decc5a9ca7971704903db5a5d6d9b355906091412af17f60a62`, publicada 2026-11-26. Ambas se verifican y quedan aisladas del sistema y del resto de juegos. Frozen Bubble y QuakeSpasm proceden de Debian Trixie.

**Limitaciones:** sin prueba de nueva ISO en GPU, USB o mandos; estas fuentes no se descargaron dentro del contenedor de validación porque carece de acceso a Internet, por lo que la descarga real se hace en Bazzite al crear la ISO. Portadas nuevas NZ:P y Frozen Bubble provisionales. Las nightlies son mutables: un SHA distinto debe provocar fallo, no actualización tácita.
