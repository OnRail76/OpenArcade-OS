# Decisiones de arquitectura 0.1

## Filosofía

Una consola personal para los juegos de Tony C. Ware. Sin escritorio generalista, sin navegador ni servicios de red, sin gestor de tiendas, sin actualizaciones automáticas durante el juego.

## Cadena de arranque

```
PC BIOS / UEFI
   └── ISO-hybrid (USB) o disco instalado
       └── Debian 13 trixie + systemd
           └── sesión PAM/logind 'arcade' (systemd sin getty visible, tty1)
               └── Xorg / startx (sin escritorio)
                   └── Pygame: selector gráfico de TCW
                       ├── CIRCO DIMENSIONAL 2: Pygame CE 2.5.8 nativo
                       │    └── pantalla completa de escritorio, sin F11
                       └── CONTACTO 2010: Gritnova C++/SDL2 nativo
                            └── fullscreen desktop SDL2, sin F11

                 (RetroArch y los núcleos retro quedan para otra fase)
```

## Perfiles

- LIVE USB: sistema comprimido en imagen SquashFS. Sin persistencia en fase 0.1. No escribe en discos internos para jugar.
- INSTALACIÓN: Debian Installer copia la imagen y configura arranque y usuario. Tiene almacenamiento local y salva configuraciones.
- Construcción: requiere Internet en PC de desarrollo, no así el resultado final. Desde Bazzite, se utiliza Podman rootful + contenedor Debian 13 `--privileged` para disponer de `live-build` sin instalar Debian ni alterar el sistema anfitrión.

## Usuario y seguridad

El usuario local de kiosco `arcade` inicia sesión automáticamente sin contraseña y no forma parte de `sudo`. El equipo debe ser físicamente accesible solo a personas autorizadas; **no está pensado como terminal multiusuario o de seguridad fuerte**. Las interfaces de red se deshabilitan de forma operativa, pero no constituye aislamiento de hardware garantizado. El entorno no ejecuta servicios de red deliberadamente.

Para actualizar bibliotecas o parchear vulnerabilidades, se reconstruye la ISO mediante un host de construcción conectado y actualizado. No impedir las actualizaciones de seguridad del host de construcción.

## UX / Audio

- Grafito y rojo sobrios, carátulas originales y título del juego.
- Cinco OGG normalizados aleatorios, mini-player con medidores L/R reales.
- Fundido de salida antes de lanzar el juego y entrada gradual al volver.
- Se sugiere 1280x720 como objetivo, adaptando resolución al monitor y escalando sin imponerla.
- Mando XInput/USB mediante eventos joystick de Pygame, con teclado como respaldo.
- Sin screenshots inventados: únicamente carátulas y capturas reales añadidas por el usuario.

## Pruebas obligatorias antes de llamar 'ISO lista'

1. `lb build` sin errores, checksum SHA-256 del ISO.
2. Arranque en QEMU con BIOS y OVMF/UEFI, ambas opciones Live e Installer.
3. Servicio `tcw-arcade-kiosk.service` con PAMName=login en tty1, sin autologin textual; Xorg/SDL.
4. Gráficos, sonido, volumen, mando USB y retorno tras cerrar juegos.
5. Juego sin salida al escritorio o shell accidental.
6. Verificar instalador en un disco virtual **desechable**, y que el sistema instalado arranque en el selector.
7. Uso offline real: Ethernet, Wi-Fi y Bluetooth sin conexiones activas.
8. ROM propietarias y posibles restricciones de distribución revisadas.
9. Ejecutables reales de Circo Dimensional 2 y CONTACTO 2010 empaquetados y testeados en Debian 13.
10. Comportamiento sin persistencia Live y con persistencia tras instalación documentado.

## Mejoras previstas

- Partición de persistencia cifrada opcional para USB, solo después de validar el arranque básico.
- Paquetes USB oficiales Tony C. Ware y marcos RetroArch por plataforma, cuando la base nativa esté sólida.
- Distribución mediante GitHub de **scripts y assets originales**, sin subir BIOS/ROM de terceros o instalaciones generadas con condiciones de redistribución no revisadas.

## Splash 0.1.2

GRUB/BIOS/UEFI inicia kernel con `quiet splash` → Plymouth pinta PNG + barra real → se lanza la sesión arcade. Tema instalado en `/usr/share/plymouth/themes/tcw-arcade/` y empaquetado al initramfs por el hook chroot. Comprobar específicamente en BIOS y UEFI: modo gráfico temprano, transición sin parpadeo, mensajes de contraseña y preservación tras la instalación con Debian Installer.
