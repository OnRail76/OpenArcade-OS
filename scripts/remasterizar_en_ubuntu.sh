#!/usr/bin/env bash
# Dentro del contenedor ubuntu:26.04, NO en el host Bazzite.
set -Eeuo pipefail
export DEBIAN_FRONTEND=noninteractive
PROJECT=/proyecto
WORK=$PROJECT/work
ROOTFS=$WORK/rootfs
OUT=$PROJECT/dist/OPEN_ARCADE_OS_XUBUNTU_26_04_1_x86_64.iso
ORIG=$PROJECT/cache/iso/xubuntu-26.04.1-desktop-amd64.iso
STAGE=inicio
MOUNTS=()
cleanup(){
 rc=$?
 trap - EXIT
 for ((i=${#MOUNTS[@]}-1;i>=0;i--));do
  p=${MOUNTS[$i]}
  if mountpoint -q "$p";then umount -R "$p" || echo "[CRITICO] Sigue montado $p; NO borrar work/rootfs" >&2;fi
 done
 if ((rc));then echo "[TCW] Fallo $rc en $STAGE" >&2;fi
 exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
[[ -f $ORIG && -d $PROJECT/resources/arcade ]] || { echo 'ISO origen o recursos inexistentes';exit 2; }
STAGE=herramientas
apt-get update -qq
apt-get install -y --no-install-recommends xorriso squashfs-tools curl ca-certificates file coreutils mount util-linux rsync git
# PROBADOR OVERLAYFS: antes de extraer ~4 GiB de SquashFS, confirmar que
# Podman puede montar capas de sólo lectura en el volumen de trabajo de Bazzite.
# También probar conflicto directorio(no vacío) -> enlace simbólico, que
# precisamente provocó el fallo de unsquashfs -f en la R1.3.
STAGE=preflight_overlayfs
mkdir -p "$WORK"
PROBE="$WORK/.tcw_overlay_probe"
if findmnt -rn -o TARGET | grep -F -x "$PROBE/merged" >/dev/null;then
 echo '[BLOQUEO] Persistió el montaje del preflight anterior; no se elimina.' >&2
 exit 4
fi
rm -rf -- "$PROBE"
mkdir -p "$PROBE/lower/dracut/fips" "$PROBE/upper/dracut" "$PROBE/merged"
printf 'antiguo\n' > "$PROBE/lower/dracut/fips/archivo"
ln -s /etc "$PROBE/upper/dracut/fips"
if ! mount -t overlay overlay -o "lowerdir=$PROBE/upper:$PROBE/lower" "$PROBE/merged";then
 echo '[BLOQUEO] El contenedor no puede montar OverlayFS en la carpeta de Bazzite.' >&2
 echo '[DIAGNOSTICO] No es un fallo de descarga ni de los juegos. No se procesará la ISO.' >&2
 exit 4
fi
MOUNTS+=("$PROBE/merged")
if [[ ! -L "$PROBE/merged/dracut/fips" ]] || [[ -e "$PROBE/merged/dracut/fips/archivo" ]];then
 echo '[BLOQUEO] OverlayFS no respeta la prioridad de las capas en este volumen.' >&2
 exit 4
fi
umount "$PROBE/merged"
MOUNTS=()
rm -rf -- "$PROBE"
echo '[TCW] PRE-FLIGHT OverlayFS superado: montajes y sustitución directorio→enlace.'
STAGE=lectura_estructura_iso
# El El Torito original no se reconstruye a mano. xorriso reutiliza las entradas de arranque.
# ATENCIÓN: xorriso -find NO es GNU find. No acepta «-print»; la acción
# compatible es «-exec echo --». Antes se escondía stderr y el error real.
# Conservar el stderr y mostrarlo si falla para que el log sea accionable.
# Importante: xorriso ENTRECOMILLA rutas en el canal de resultados por defecto.
# Con -sh_style_result on produce rutas planas, aptas para el patrón ^/casper/.
# Para soporte de versiones con quoting, además se normaliza la salida debajo.
if ! xorriso -sh_style_result on -indev "$ORIG" -find /casper -type file -exec echo -- \
       > "$PROJECT/dist/ESTRUCTURA_LIVE_RAW.txt" \
       2> "$PROJECT/dist/XORRISO_LECTURA.log"; then
 echo '[BLOQUEO] xorriso no pudo inspeccionar /casper de la ISO original:' >&2
 cat "$PROJECT/dist/XORRISO_LECTURA.log" >&2
 exit 5
fi
# Evitar falsos negativos en detección de capas por comillas, CR o sangrías.
sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' \
    -e "s/^'//" -e "s/'$//" \
    -e 's/^"//' -e 's/"$//' \
    "$PROJECT/dist/ESTRUCTURA_LIVE_RAW.txt" > "$PROJECT/dist/ESTRUCTURA_LIVE.txt"
LAYOUT=$(cat "$PROJECT/dist/ESTRUCTURA_LIVE.txt")
if [[ ! "$LAYOUT" == *'/casper/'* ]];then
 echo '[BLOQUEO] xorriso ha terminado pero no ha enumerado /casper:' >&2
 cat "$PROJECT/dist/XORRISO_LECTURA.log" >&2
 printf 'ESTRUCTURA_LIVE.txt:\n%s\n' "$LAYOUT" >&2
 exit 5
fi
mapfile -t SQUASHES < <(printf '%s\n' "$LAYOUT" | grep -E '^/casper/[^/]+\.squashfs$' || true)
if (( ${#SQUASHES[@]} < 1 ));then
 echo '[BLOQUEO SEGURO] No se han reconocido capas SquashFS en /casper' >&2
 echo '[DIAGNOSTICO] Listado normalizado de xorriso (primeras 100 líneas):' >&2
 sed -n '1,100p' "$PROJECT/dist/ESTRUCTURA_LIVE.txt" >&2
 echo '[DIAGNOSTICO] Contenido directo de /casper:' >&2
 xorriso -sh_style_result on -indev "$ORIG" -ls /casper >&2 || true
 echo '[DIAGNOSTICO] La ISO se conserva intacta; no se ha intentado modificar.' >&2
 exit 3
fi
# En Ubuntu moderno la Live suele tener capas minimal, minimal.standard, etc.
# Identificar orden prefijo: NO aplastar solo una de ellas ignorando las demás.
mapfile -t SQUASHES < <(printf '%s\n' "${SQUASHES[@]}" | awk '{n=split($0,a,".");print n" "$0}' | sort -n | cut -d' ' -f2-)
TOP=${SQUASHES[${#SQUASHES[@]}-1]}
if (( ${#SQUASHES[@]} > 1 ));then
 for ((i=1;i<${#SQUASHES[@]};i++));do
  p=${SQUASHES[$((i-1))]##*/};n=${SQUASHES[$i]##*/}
  # "minimal.squashfs" -> "minimal.standard.squashfs" -> "minimal.standard.live.squashfs"
  if [[ ${n%.squashfs} != "${p%.squashfs}".* ]];then
   echo "[BLOQUEO] Jerarquía inesperada de capas $p => $n" >&2;exit 3
  fi
 done
fi
printf '[TCW] Capas detectadas, de base a superior:\n%s\n' "${SQUASHES[@]}"
mkdir -p "$WORK" "$PROJECT/dist"
if [[ -d $ROOTFS ]];then
 if [[ -L $ROOTFS ]] || findmnt -rn -o TARGET | grep -qF "$ROOTFS";then
  echo '[BLOQUEO] rootfs enlazado o con montaje activo; no se elimina.' >&2;exit 4
 fi
 echo '[TCW] Limpiando rootfs de intento anterior sin montajes activos'
 rm -rf -- "$ROOTFS"
fi
mkdir -p "$ROOTFS"
# Xubuntu 26.04 tiene capas OverlayFS, NO directorios que se deban
# extraer con «unsquashfs -f» unos encima de otros. Este último método falla
# al convertir un directorio con contenido en symlink/archivo y además
# ignora los whiteouts y directorios opacos. Extraer cada capa de forma
# independiente, montar la pila como la monta casper, y copiar su vista.
STAGE=extraer_capas_squashfs
LAYER_DIRS=()
for ((i=0;i<${#SQUASHES[@]};i++));do
 src=${SQUASHES[$i]}
 archive="$WORK/layer_${i}.squashfs"
 layerdir="$WORK/extraida_${i}"
 if findmnt -rn -o TARGET | grep -F -x "$layerdir" >/dev/null;then
  echo "[BLOQUEO] Una capa anterior sigue montada: $layerdir" >&2;exit 4
 fi
 rm -rf -- "$layerdir"
 # Dejamos que unsquashfs cree el destino; sin -f rehúsa los destinos existentes.
 # Evitar errores de extracción por residuos de la ejecución anterior.
 rm -f -- "$archive"
 xorriso -osirrox on -indev "$ORIG" -extract "$src" "$archive" >/dev/null
 unsquashfs -d "$layerdir" "$archive" >/dev/null
 LAYER_DIRS+=("$layerdir")
 echo "[TCW] Capa $((i+1))/${#SQUASHES[@]} extraída independientemente: $src"
done
STAGE=integrar_overlayfs
MERGED="$WORK/vista_live_unificada"
if findmnt -rn -o TARGET | grep -F -x "$MERGED" >/dev/null;then
 echo "[BLOQUEO] Vista unificada sigue montada: $MERGED" >&2;exit 4
fi
mkdir -p "$MERGED"
# lowerdir se especifica de MAYOR prioridad a MENOR (orden inverso).
LOWERS=''
for ((i=${#LAYER_DIRS[@]}-1;i>=0;i--));do
 if [[ -z "$LOWERS" ]];then LOWERS=${LAYER_DIRS[$i]};else LOWERS+=":${LAYER_DIRS[$i]}";fi
done
if ! mount -t overlay overlay -o "lowerdir=$LOWERS" "$MERGED";then
 echo '[BLOQUEO] No se pudieron integrar las capas con OverlayFS.' >&2
 echo '[DIAGNOSTICO] Se conservan las capas originales y sus extracciones para investigar.' >&2
 exit 4
fi
MOUNTS+=("$MERGED")
[[ -f "$MERGED/etc/os-release" && -x "$MERGED/usr/bin/python3" ]] || {
 echo '[BLOQUEO] Vista OverlayFS incompleta; no se fabricará una ISO.' >&2;exit 4;
}
# rsync copia tipos de archivo, propietarios, enlaces duros, ACL y xattrs.
# NO utilizar --delete sobre capas parciales: los borrados ya los resuelve OverlayFS.
rsync -aHAX --numeric-ids "$MERGED/" "$ROOTFS/"
umount "$MERGED"
MOUNTS=()
# No borrar rootfs ni capas si el desmontaje no se ha completado.
if mountpoint -q "$MERGED";then echo '[BLOQUEO] OverlayFS sigue montado.' >&2;exit 4;fi
rmdir "$MERGED"
for d in "${LAYER_DIRS[@]}";do rm -rf -- "$d";done
printf '[TCW] Vista Live unificada correctamente con OverlayFS: %s capas.\n' "${#SQUASHES[@]}"
# Ahora ROOTFS contiene la vista real que ve el kernel en el arranque Live.
[[ -e $ROOTFS/etc/os-release && -d $ROOTFS/usr/bin ]] || { echo 'Rootfs inválido';exit 2; }
STAGE=montajes_chroot
for f in proc sys dev;do mkdir -p "$ROOTFS/$f";done
mount -t proc proc "$ROOTFS/proc";MOUNTS+=("$ROOTFS/proc")
mount --rbind /dev "$ROOTFS/dev";MOUNTS+=("$ROOTFS/dev")
mount --rbind /sys "$ROOTFS/sys";MOUNTS+=("$ROOTFS/sys")
# Conservar el /etc/resolv.conf de la ISO tal como estaba (puede ser enlace simbólico).
cp -a "$ROOTFS/etc/resolv.conf" "$WORK/resolv.original" 2>/dev/null || true
rm -f "$ROOTFS/etc/resolv.conf"
cp /etc/resolv.conf "$ROOTFS/etc/resolv.conf"
STAGE=configurar_apt_live
# La ISO Xubuntu 26.04.1 incluye un repositorio instalador file:/cdrom
# que NO existe en un chroot de la Live. APT debe trabajar exclusivamente
# con repositorios oficiales Ubuntu firmados, no usar /cdrom ni PPAs.
# Conservar copia de las fuentes originales FUERA de la imagen definitiva.
bash "$PROJECT/scripts/normalizar_apt_live.sh" "$ROOTFS" "$WORK/apt_sources_original"
# Verificar distro/arquitectura antes de editar el sistema.
chroot "$ROOTFS" dpkg --print-architecture | grep -Fxq amd64 || {
 echo '[BLOQUEO] Rootfs no es amd64' >&2;exit 3;
}
STAGE=instalar_paquetes
# Impedir que el chroot intente arrancar/reiniciar demonios del sistema Live.
cat > "$ROOTFS/usr/sbin/policy-rc.d" <<'POLICY'
#!/bin/sh
exit 101
POLICY
chmod 0755 "$ROOTFS/usr/sbin/policy-rc.d"
cat > "$ROOTFS/etc/apt/preferences.d/99-tcw-no-snap" <<'PREF'
Package: snapd
Pin: version *
Pin-Priority: -1
PREF
# Purga antes del pin, para que APT no intente recuperar snapd.
rm -f "$ROOTFS/etc/apt/preferences.d/99-tcw-no-snap"
# El instalador aporta fuentes file:/cdrom inválidas en chroot.
# APT update ya usa únicamente las fuentes oficiales firmadas, tras normalizar.
chroot "$ROOTFS" apt-get update -o Acquire::Retries=3
# Comprobar paquetes antes de instalarlos (errores claros y tempranos).
# No se acepta sustituir nombres por --fix-missing o --skip-unavailable.
NECESARIOS=( python3-pygame python3-pil python3-numpy retroarch
  xserver-xorg-video-amdgpu libgl1-mesa-dri mesa-vulkan-drivers
  linux-firmware libfuse2t64 fuse3 alsa-utils
  libsdl2-2.0-0 libsdl2-mixer-2.0-0 libsdl2-image-2.0-0 libsdl2-ttf-2.0-0
  libsdl2-dev libsdl2-mixer-dev libsdl2-image-dev libsdl2-ttf-dev
  supertux frozen-bubble powermanga quakespasm dbus-x11 lightdm xfce4-session )
for paquete in "${NECESARIOS[@]}";do
 candidato=$(chroot "$ROOTFS" apt-cache policy "$paquete" | sed -n 's/^  Candidate: //p' | head -1)
 if [[ -z "$candidato" || "$candidato" == '(none)' ]];then
   echo "[BLOQUEO APT] No hay candidato para: $paquete. Comprueba los repositorios Ubuntu 26.04 y la conectividad." >&2
   exit 100
 fi
done
printf '[TCW] APT oficial validado: %s paquetes críticos disponibles.\n' "${#NECESARIOS[@]}"
if chroot "$ROOTFS" dpkg-query -W -f='${Status}' snapd 2>/dev/null | grep -q 'install ok installed';then
 chroot "$ROOTFS" apt-get purge -y snapd
fi
cat > "$ROOTFS/etc/apt/preferences.d/99-tcw-no-snap" <<'PREF'
Package: snapd
Pin: version *
Pin-Priority: -1
PREF
# No instalar el metapaquete xubuntu-desktop para evitar reintroducir Snap.
chroot "$ROOTFS" apt-get install -y --no-install-recommends \
 python3 python3-pygame python3-pil python3-numpy \
 retroarch xserver-xorg-video-amdgpu libgl1-mesa-dri mesa-vulkan-drivers \
 linux-firmware libfuse2t64 fuse3 alsa-utils \
 libsdl2-2.0-0 libsdl2-mixer-2.0-0 libsdl2-image-2.0-0 libsdl2-ttf-2.0-0 \
 git make g++ libsdl2-dev libsdl2-mixer-dev libsdl2-image-dev libsdl2-ttf-dev \
 supertux frozen-bubble powermanga quakespasm \
 dbus-x11 lightdm xfce4-session
# QuakeSpasm debe instalarse en la Live y no requerir Internet al jugar.
# Su ejecutable puede estar en /usr/games o /usr/bin según empaquetado.
[[ -x "$ROOTFS/usr/games/quakespasm" || -x "$ROOTFS/usr/bin/quakespasm" ]] || {
  echo '[BLOQUEO] QuakeSpasm ausente después de APT';exit 3;
}
STAGE=integracion_arcade
mkdir -p "$ROOTFS/opt/tcw-arcade-os"
rsync -a --exclude='__pycache__' "$PROJECT/resources/arcade/" "$ROOTFS/opt/tcw-arcade-os/"
# Los AppImage son ELF x86_64, con ejecución autorizada.
find "$ROOTFS/opt/tcw-arcade-os" -name '*.AppImage' -type f -exec chmod 0755 '{}' +
# NZ:P: al pasar por ZIP/descarga, algunos binarios ELF pierden el bit ejecutable.
# Se corrige el binario que lanzará el selector, nunca datos ni scripts no verificados.
chroot "$ROOTFS" python3 - <<'NZP_EXEC'
from pathlib import Path
import sys
sys.path.insert(0, '/opt/tcw-arcade-os')
from launch import command
folder=Path('/opt/tcw-arcade-os/open_arcade/nzp')
if not folder.is_dir():raise SystemExit('[BLOQUEO NZP] Carpeta inexistente')
n=0
for p in folder.rglob('*'):
    if p.is_symlink() or not p.is_file():continue
    with p.open('rb') as fh: b=fh.read(20)
    if len(b)>=20 and b[:5]==b'\x7fELF\x02' and b[18:20]==b'\x3e\x00':
        p.chmod(p.stat().st_mode|0o111)
        n+=1
if not n:raise SystemExit('[BLOQUEO NZP] No existe binario ELF x86_64')
print(f'[TCW] NZ:P: {n} binarios ELF x86_64 con permiso ejecutable')
NZP_EXEC
# Validar por PACKAGE Y RUTA, no por PATH (chroot no incluye /usr/games).
for entry in 'supertux:/usr/games/supertux2' 'frozen-bubble:/usr/games/frozen-bubble' 'powermanga:/usr/games/powermanga';do
 package=${entry%%:*}
 binary=${entry#*:}
 status=$(chroot "$ROOTFS" dpkg-query -W -f='${Status}' "$package" 2>/dev/null || true)
 if [[ "$status" != 'install ok installed' || ! -x "$ROOTFS$binary" ]];then
  echo "[BLOQUEO] Juego $package no instalado o no ejecutable: $binary" >&2
  chroot "$ROOTFS" dpkg-query -L "$package" 2>/dev/null | grep -E '^/usr/(games|bin)/' >&2 || true
  exit 3
 fi
 echo "[TCW] Juego DEB validado: $package -> $binary"
done
mkdir -p "$ROOTFS/opt/tcw-arcade-os/retroarch"
cat > "$ROOTFS/opt/tcw-arcade-os/retroarch/retroarch.cfg" <<'CFG'
system_directory = "/opt/tcw-arcade-os/retroarch/system"
libretro_directory = "/opt/tcw-arcade-os/retroarch/cores"
video_fullscreen = "true"
video_windowed_fullscreen = "true"
input_autodetect_enable = "true"
audio_enable = "true"
menu_driver = "ozone"
CFG
# T-Crisis 4 debe compilarse con las bibliotecas DEL SISTEMA de destino.
SRC="$ROOTFS/opt/tcw-arcade-os/open_arcade/tcrisis4/source"
[[ -f $SRC/makefile ]] || { echo 'Fuentes T-Crisis ausentes';exit 3; }
chroot "$ROOTFS" sh -c 'cd /opt/tcw-arcade-os/open_arcade/tcrisis4/source && make -f makefile -j2'
[[ -x $SRC/tc4-tribute3 ]] || { echo 'No se compiló T-Crisis 4';exit 3; }
# Validación ELF/arquitectura/libretro dentro del sistema Live destino.
chroot "$ROOTFS" python3 /opt/tcw-arcade-os/auditoria_runtime.py
# Plymouth: mantener la mecánica de arranque oficial de Xubuntu, pero con tema visual propio.
# No se toca GRUB, VT ni resoluciones forzadas; únicamente se instala un tema OAOS.
mkdir -p "$ROOTFS/usr/share/plymouth/themes/open-arcade-os"
install -D -m0644 "$PROJECT/resources/branding/open_arcade_os_boot_logo.png"   "$ROOTFS/usr/share/plymouth/themes/open-arcade-os/open_arcade_os_boot_logo.png"
cat > "$ROOTFS/usr/share/plymouth/themes/open-arcade-os/open-arcade-os.plymouth" <<'PLY'
[Plymouth Theme]
Name=Open Arcade OS
Description=Boot splash for Open Arcade OS
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/open-arcade-os
ScriptFile=/usr/share/plymouth/themes/open-arcade-os/open-arcade-os.script
PLY
cat > "$ROOTFS/usr/share/plymouth/themes/open-arcade-os/open-arcade-os.script" <<'PLYSC'
Window.SetBackgroundTopColor(0.01, 0.02, 0.04);
Window.SetBackgroundBottomColor(0.01, 0.02, 0.04);
logo = Image("open_arcade_os_boot_logo.png");
logo_sprite = Sprite(logo);
fun refresh_callback ()
{
  w = Window.GetWidth();
  h = Window.GetHeight();
  iw = logo.GetWidth();
  ih = logo.GetHeight();
  logo_sprite.SetX((w - iw) / 2);
  logo_sprite.SetY((h - ih) / 2 - 20);
}
Plymouth.SetRefreshFunction(refresh_callback);
refresh_callback();
PLYSC
if chroot "$ROOTFS" command -v plymouth-set-default-theme >/dev/null 2>&1; then
  chroot "$ROOTFS" plymouth-set-default-theme -R open-arcade-os || true
elif chroot "$ROOTFS" command -v update-alternatives >/dev/null 2>&1; then
  chroot "$ROOTFS" update-alternatives --set default.plymouth     /usr/share/plymouth/themes/open-arcade-os/open-arcade-os.plymouth || true
fi
install -D -m0755 "$PROJECT/scripts/iniciar_selector.sh" "$ROOTFS/usr/local/bin/tcw-selector"
install -D -m0644 "$PROJECT/scripts/tcw-selector.desktop" "$ROOTFS/etc/xdg/autostart/tcw-selector.desktop"
install -D -m0644 "$PROJECT/scripts/49-tcw-power.rules" "$ROOTFS/etc/polkit-1/rules.d/49-tcw-power.rules"
# El usuario Live de casper puede tener nombre diferente, no alteramos autologin de Xubuntu.
# Los .desktop sólo se ejecutan si el kernel ha arrancado con boot=casper.
# Mantener XFCE de rescate si el selector cierra inesperadamente.
STAGE=limpiar_chroot
rm -f "$ROOTFS/usr/sbin/policy-rc.d"
chroot "$ROOTFS" apt-get clean
rm -rf "$ROOTFS/var/cache/apt/archives/partial"/* "$ROOTFS/var/lib/apt/lists"/*
# Purga todos los snapshots Snap que pudiera dejar la Live después de desinstalar snapd.
rm -rf "$ROOTFS/var/lib/snapd" "$ROOTFS/snap" "$ROOTFS/root/snap"
find "$ROOTFS/usr/share/applications" -maxdepth 1 -type f  \( -name 'snap-store*.desktop' -o -name 'snapd*.desktop' \) -delete 2>/dev/null || true
if chroot "$ROOTFS" dpkg-query -W -f='${Status}' snapd 2>/dev/null | grep -q 'install ok installed';then
 echo '[BLOQUEO] snapd sigue instalado';exit 3
fi
if [[ -e $WORK/resolv.original ]];then rm -f "$ROOTFS/etc/resolv.conf";mv "$WORK/resolv.original" "$ROOTFS/etc/resolv.conf";fi
# Desmontar ANTES de mksquashfs; jamás comprimir /proc o /sys.
for ((i=${#MOUNTS[@]}-1;i>=0;i--));do umount -R "${MOUNTS[$i]}";done
MOUNTS=()
STAGE=regenerar_squashfs
mksquashfs "$ROOTFS" "$WORK/tcw.squashfs" -comp xz -noappend -processors 2 >/dev/null
[[ -s $WORK/tcw.squashfs ]] || exit 4
# Se generan metadatos de la nueva raíz; solo se reemplazan aquellos presentes en la ISO.
du -sb "$ROOTFS" | awk '{print $1}' > "$WORK/filesystem.size"
chroot "$ROOTFS" dpkg-query -W --showformat='${Package} ${Version}\n' > "$WORK/filesystem.manifest"
STAGE=reconstruir_iso
rm -f "$OUT" "$OUT.sha256"
# Replay conserva el diseño El Torito híbrido de la ISO oficial. Nunca rehacer EFI a mano.
# Se retira el md5sum.txt antiguo, pues sus hashes serían falsos tras modificar SquashFS.
# -map sobre archivos existentes da FAILURE por defecto: permitir reemplazo de ficheros.
# La reconstrucción debe sustituir TODOS los SquashFS anteriores; -overwrite nondir
# permite reemplazarlos sin autorizar borrado recursivo accidental de directorios.
XOR=( -indev "$ORIG" -outdev "$OUT" -overwrite nondir )
if (( ${#SQUASHES[@]} > 1 ));then
 mkdir -p "$WORK/vacia"
 mksquashfs "$WORK/vacia" "$WORK/vacia.squashfs" -comp xz -noappend >/dev/null
 for ((i=0;i<${#SQUASHES[@]}-1;i++));do
  XOR+=( -map "$WORK/vacia.squashfs" "${SQUASHES[$i]}" )
 done
fi
XOR+=( -map "$WORK/tcw.squashfs" "$TOP" )
# No introducir nuevas rutas de metadatos cuando la ISO carezca de ellas.
for n in filesystem.size filesystem.manifest;do
 if xorriso -indev "$ORIG" -ls "/casper/$n" >/dev/null 2>&1;then
  XOR+=( -map "$WORK/$n" "/casper/$n" )
 fi
done
# Borrar el manifiesto checksum antiguo en lugar de dejar validaciones engañosas.
if xorriso -indev "$ORIG" -ls /md5sum.txt 2>/dev/null | grep -q md5sum;then
 XOR+=( -rm /md5sum.txt -- )
fi
xorriso "${XOR[@]}" -boot_image any replay -commit -end
[[ -s $OUT ]] || exit 5
STAGE=verificar_iso
xorriso -indev "$OUT" -report_el_torito plain > "$PROJECT/dist/EL_TORITO_XUBUNTU.txt" 2>&1
if ! grep -Eq 'BIOS|UEFI' "$PROJECT/dist/EL_TORITO_XUBUNTU.txt";then
 echo '[BLOQUEO] No se ha podido validar la presencia de entradas de arranque';exit 5
fi
xorriso -indev "$OUT" -check_media > "$PROJECT/dist/INTEGRIDAD_ISO.txt" 2>&1
(cd "$PROJECT/dist" && sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256")
echo '[TCW] ISO recompuesta y suma SHA-256 generada. No equivale a prueba de arranque.'

# OAOS LibreQuake QuakeSpasm SDL2 R1.9
