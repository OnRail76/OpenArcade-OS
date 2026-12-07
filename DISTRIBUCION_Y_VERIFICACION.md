# Procedencia y verificación · versión 0.1.12

La distribución 0.1.12 usa dos juegos **preparados desde fuentes oficiales etiquetados**.
Los AppImage de escritorio de la versión 0.1.8 no sirven para bloquear el modo
ventana, por lo que no se utilizan al ejecutar la consola.

| Recurso | Identificador verificado |
|---|---|
| CONTACTO 2010 v1.3 | commit `189892708fdedf736bab1f29688a1088e3653671` |
| CIRCO DIMENSIONAL 2 v1.0.0 | commit `596321be11ae19bd143a5606ccca7a225e9a9b46` |
| Carátula oficial CONTACTO 2010 4K | SHA-256 `9311af409463db1649bd5d618df78b383d75d3d0b0e312ac2c4726abf8e8e86f` |
| Carátula oficial CIRCO DIMENSIONAL 2 | SHA-256 `2c66f203a60a8d2779396f4bf47188dfc773159d3ff448300c6586bcf956d0d0` |

El constructor comprueba cada commit de la etiqueta y cada checksum de portada.
`parches/forzar_fullscreen.py` también aborta si cambia un fragmento del
fuente que se necesita parchear. No se altera ninguna de las etiquetas
oficiales ni se publican commits en los repositorios de los videojuegos.

CONTACTO 2010 se compila C++17/SDL2 en el contenedor Debian 13. CIRCO conserva
sus fuentes Python y utiliza pygame-ce 2.5.8 en un venv que se instala offline
a partir de un wheel descargado durante la construcción.

Los juegos y carátulas se incorporan a la ISO mediante `live-build`.
El equipo que ejecuta ARCADE OS no necesita conexión a Internet.

**Las 39 validaciones de código no equivalen a haber generado una ISO válida ni
comprobado los juegos en la máquina virtual.** Hay que hacer esas pruebas antes
de dar por completado el cambio de pantalla.


**0.1.12:** incluye constructor de Fuse Libretro desde fuente, paquete Debian Gambatte, siete lanzadores y descargas verificadas. **No se ha construido ni probado la ISO real en este entorno**; las pruebas del ZIP solo verifican código, sintaxis, parches y manifiestos.
