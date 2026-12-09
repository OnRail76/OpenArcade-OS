> Histórico R1–R1.10; para el catálogo actual de 43 juegos consultar AUDITORIA_R1_11.md.

# Auditoría técnica previa — Xubuntu 26.04.1 constructor R1

Fecha: 7/12/2026. **Dictamen: APTO PARA REVISIÓN Y PRUEBAS DE CONSTRUCCIÓN;
NO APTO TODAVÍA PARA DECLARAR UNA ISO FINAL DE 40/40 FUNCIONALES.**

## Alcance probado en esta entrega

- Inspección del código anterior de Fedora R2 y corrección de fallos concretos.
- 40 entradas únicas, distribución 25/12/3, 40 reglas de fuentes.
- Tres PNG de 1920×1080, cinco OGG y cinco archivos TCWV con pares de valores L/R.
- Sintaxis Bash; byte-compilación Python; pruebas unitarias de ocho rutas de lanzamiento.
- Verificación pública: ISO Xubuntu 26.04.1 oficial, disponibilidad de RetroArch,
  Powermanga, SuperTux y libfuse2t64 en repositorios Ubuntu 26.04.
- Verificación del código oficial OpenLF2: soporte `--installer PATH`.
- Se ha comprobado que **los binarios y cores restantes NO están incluidos en el ZIP**.
  La descarga y los chequeos runtime son actividades de construcción todavía no ejecutadas.

## Cambios correctivos sobre problemas conocidos

| Defecto previo | Acción R1 | Validación |
| --- | --- | --- |
| spin-kickstarts / livecd-creator | Sustituidos por remasterización de ISO oficial Xubuntu | Sintaxis y revisión del código; build real pendiente |
| /dev/loop0 y desmontaje /sys de Fedora | Ruta SquashFS + xorriso, sin loop; montaje de chroot con trap | No ejecutado bajo Podman aquí |
| ISO Live moderna multicapa | Extracción de capas ordenadas y normalización de capas inferiores | Esquema implementado; probar contra ISO real |
| blueMSX BIOS ignoradas | `retroarch.cfg` explícito con `system_directory` | Inspección del código; juego pendiente |
| preflight que aceptaba carpetas vacías | Validaciones de ROM, ELF x86_64, cores, `ldd` y rutas del mismo launch.py | Tests de unidad; archivos descargados pendientes |
| T-Crisis 4 makefile y cwd | `make -f makefile` ejecutado dentro del chroot y cwd `source/` | Compilación real pendiente |
| OpenLF2 datos | Verificación de instalador y `--installer` soportado por el proyecto | Prueba del juego pendiente |
| RetroArch PCE, WAD, PAK | Beetle PCE Fast, PrBoom, TyrQuake en `launch.py` | Paths/cores comprobados estáticamente |
| F9/volumen UI/medidores L/R | Controles +/- y lectura de TCWV en lugar de senos | Lectura estática; audio real pendiente |
| Arranque oculto por Plymouth | XFCE autostart dentro de sesión existente; no altera Plymouth | Hardware físico pendiente |
| Política de apagado | Polkit solo para usuario local activo | Prueba con logind pendiente |
| Snap | Purga snapd, bloqueo APT, sin Snap Store | Inspección; `dpkg-query` real pendiente |

## Riesgos bloqueantes antes de llamar a una ISO «final»

1. Probar construcción completa desde Bazzite: descargas, chroot y reconstrucción.
2. Confirmar compatibilidad de capas SquashFS y las entradas de arranque BIOS/UEFI.
3. Arrancar y probar Xubuntu Live con selector visible, sin splash residual.
4. Verificar los 40 lanzamientos, juego, sonido, mando, vuelta y apagado en RX580.
5. Verificar en máquina con 2 GB RAM y ausencia de recursos externos en el USB.
6. Validar que la detección de botones del mando se ajusta al dispositivo físico.

**No es responsable afirmar que se han resuelto «todos» los problemas de runtime
sin tener la ISO funcionando en el equipo de destino.** El constructor
interrumpe la salida ante recursos faltantes o fallos de sistema y conserva logs.
