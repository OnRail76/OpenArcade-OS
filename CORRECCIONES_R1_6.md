# Xubuntu R1.6 — auditoría de la etapa de integración

**Error de origen:** 3 programas de paquetes DEB sí se instalaron, pero la auditoría los buscaba en `PATH` usando nombres incorrectos. Los paquetes Debian/Ubuntu colocan estos juegos en `/usr/games` y el comando de SuperTux es `supertux2`. La auditoría trataba los programas del sistema como si todos fueran ELF (Frozen Bubble usa un script Perl). NZ:P se extraía de ZIP sin garantizar bit ejecutable.

## Cambios

- `launch.py`: comandos absolutos `/usr/games/supertux2`, `/usr/games/frozen-bubble`, `/usr/games/powermanga`; el selector y la auditoría comparten rutas.
- `auditoria_runtime.py`: verifica paquete mediante `dpkg-query` y permisos/ruta real; acepta ejecutables ELF y scripts `#!` para juegos distribuidos por Ubuntu.
- `obtener_recursos.py`: NZ:P recupera permiso de ejecución solo en ELF 64 bits x86_64 reales.
- `remasterizar_en_ubuntu.sh`: corrige permisos de NZ:P *también tras la copia al destino* y exige que los tres paquetes tengan ejecutables reales antes de iniciar la auditoría de 40 entradas.
- `tests/test_sistema_juegos_r16.py`: regresiones sobre rutas, nombres, scripts y ZIP sin permiso.

No se borra `cache/` ni se modifica el firmware, particiones o arranque del Bazzite del usuario. La ISO Xubuntu base se reutiliza. No se han ejecutado juegos en una sesión gráfica real ni construido la ISO completa en este entorno.
