# Selección confirmada — 26/11/2026

El usuario ha elegido tres proyectos que generan **cuatro** entradas jugables de OPEN ARCADE: **Maelstrom**, **SuperTux**, **Freedoom Episodio 1** y **Freedoom Episodio 2**. Para Freedoom son solo las IWAD de campaña de las **nightlies 0.14-alpha**, con Woof! 15.2. Dos carátulas y dos lanzadores independientes; se excluye `freedm.wad`.

Ver `OPEN_ARCADE_INTEGRACION.md` para su implementación.

---

## Propuestas anteriores (histórico)

# OPEN ARCADE — candidatos para la próxima ampliación

**Estado:** propuesta para elegir. Ninguno de estos títulos se añade todavía al constructor.
La edición 0.1.16.15 conserva únicamente los tres títulos ya probados:
Taisei Project, OpenTyrian y OpenOMF 2097.

## Primera selección recomendada

| Título | Tipo | Fuente comprobable | Evaluación previa a la integración |
| --- | --- | --- | --- |
| Maelstrom | Asteroids / acción espacial arcade | paquete `maelstrom` de Debian 13 | Arranque directo, ventana fullscreen, mandos, cierre limpio y carátula original |
| SuperTux | Plataformas 2D clásico | paquete `supertux` + datos en Debian 13 | Arranque fullscreen, tamaño adicional de datos, mandos y regreso al selector |
| Freedoom + Woof! | FPS 3D clásico con datos libres | paquetes `freedoom` y `woof-doom` en Debian 13 | Confirmar licencia de todos los datos, juego offline, controles y salida limpia |

## Alternativa, si se quiere ampliar géneros

**SuperTuxKart:** carreras arcade 3D, con paquete y datos en Debian 13.
Es bastante más exigente en recursos gráficos y tamaño de ISO; necesita comprobación en hardware real.

## Condiciones para aprobar cualquier título

- Ejecutable y datos íntegros dentro de la ISO, sin conexión durante las partidas.
- Derecho de distribución comprobado, incluyendo assets, música y portada.
- Pantalla completa desde el primer arranque; el juego administra su vídeo, sin `xrandr` global.
- Controles de teclado y, cuando proceda, mando correctamente configurados.
- Salida y regreso al selector manteniendo INTRO operativo.
- Carátula propia aprobada por el autor del sistema, 600×846 sin alterar los originales HD.
- Registro de versión, hashes y validación de build.

## Decisión pendiente

Elegir primero qué títulos entran (uno, dos, tres o ninguno). Tras la aprobación,
se estudia la implementación de cada uno. No introducir todos de golpe.

Referencias para comprobar disponibilidad:
- https://packages.debian.org/trixie/games/
- https://packages.debian.org/trixie/supertux
- https://packages.debian.org/trixie/woof-doom
- https://packages.debian.org/trixie/supertuxkart
