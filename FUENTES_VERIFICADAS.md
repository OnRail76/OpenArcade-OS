# Fuentes y carátulas — verificación del 22/11/2026

**CONTACTO 2010:** última release oficial comprobada: **v1.3**.

- Repo: https://github.com/OnRail76/Contacto-2010
- Release: https://github.com/OnRail76/Contacto-2010/releases/tag/v1.3
- Etiqueta `v1.3`, commit: `189892708fdedf736bab1f29688a1088e3653671`
- Carátula: https://github.com/OnRail76/Contacto-2010/releases/download/v1.3/CONTACTO_2010_CARATULA_OFICIAL_4K.png
- SHA-256 de carátula: `9311af409463db1649bd5d618df78b383d75d3d0b0e312ac2c4726abf8e8e86f`
- AppImage público (no utilizado en la ISO por F11): https://github.com/OnRail76/Contacto-2010/releases/download/v1.3/Contacto_2010_V1.3-x86_64.AppImage
- SHA-256 AppImage público: `e022d88fd2ee3e82ceca018eec7062f7019c36e3440c029e8c98366748c48483`

**Circo Dimensional 2:** última release oficial comprobada: **v1.0.0**.

- Repo: https://github.com/OnRail76/Circo-Dimensional-2
- Release: https://github.com/OnRail76/Circo-Dimensional-2/releases/tag/v1.0.0
- Etiqueta `v1.0.0`, commit: `596321be11ae19bd143a5606ccca7a225e9a9b46`
- Carátula: https://github.com/OnRail76/Circo-Dimensional-2/releases/download/v1.0.0/caratula_oficial.png
- SHA-256 de carátula: `2c66f203a60a8d2779396f4bf47188dfc773159d3ff448300c6586bcf956d0d0`
- AppImage público (no utilizado en la ISO por F11): https://github.com/OnRail76/Circo-Dimensional-2/releases/download/v1.0.0/Circo_Dimensional_2_v1.0.0_x86_64.AppImage
- SHA-256 AppImage público: `cec2a1182a80d526b90bae6fecb8c1a7c63b9df0dc51e338db9e09f6d31e4128`

## Cómo se mantiene la coherencia

- El script `PREPARAR_NATIVOS_FULLSCREEN.sh` descarga únicamente las etiquetas
  fijadas de los repos oficiales y comprueba el SHA de cada **commit**.
- `DESCARGAR_JUEGOS_OFICIALES.sh` descarga las portadas de las releases y
  comprueba el **SHA-256** completo de cada PNG antes de procesarlo.
- `parches/forzar_fullscreen.py` rechaza automáticamente las fuentes que no
  tengan los fragmentos necesarios para aplicar el fullscreen a salvo.
- Ninguno de los dos repos de juegos se modifica. La ISO lleva las versiones
  nativas construidas para ARCADE OS, no los AppImage de escritorio.

La selección está fijada deliberadamente para obtener una ISO reproducible.
Una nueva release publicada después de la fecha anterior requiere revisión
antes de cambiar la etiqueta, el commit y los hashes de este constructor.

Puedes volver a consultar esas versiones en vivo antes de construir con
`bash COMPROBAR_ENLACES.sh`. El comando **no descarga juegos ni modifica archivos**.
No se ejecuta obligatoriamente dentro del constructor para no bloquear una
construcción repetible cuando se agote la cuota pública de la API de GitHub.


## Revisión adicional 0.1.12 — Corrección del logo dentro de CONTACTO 2010

La release oficial sigue siendo **v1.3** (publicada el 22/11/2026). Su etiqueta Git apunta a `189892708fdedf736bab1f29688a1088e3653671`, **anterior** al cambio que restauró el logo legible del título. Por eso la ISO 0.1.11 podía mostrar un logo oscuro aunque utilizase una carátula v1.3 correcta.

La nueva ISO reconstruye CONTACTO desde el commit fijo `c840186df3c4896961fea117a252db05d79c4664` (que incluye la restauración del logo de la v1.2.1 y la recompilación en v1.3). El blob Git de `assets/CONTACTO_2010_LOGO_JUEGO.png` **debe** ser `4b2094c6e3463b4813273e403ca502ee60d74b0d`. El constructor aborta si no coincide. Portada y logo interior no se confunden.

Además, las cinco releases retro oficiales están descritas con URLs y SHA-256 en `MANIFIESTO_RETRO.json`. El núcleo Fuse se construye desde el commit `e997e2bc32c888348f862f69f2c53babfedf7791`. No se descargan packs de ROM ni BIOS comerciales.
