#!/usr/bin/env bash
# Construye TONY C. WARE ARCADE OS (Debian 13) desde Bazzite usando Podman.
# Solo comparte la carpeta del proyecto con un contenedor Debian temporal.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

help() {
  cat <<'FIN'
TONY C. WARE ARCADE OS — constructor para Bazzite (revisión 0.1.16.21)

Uso:
  bash CONSTRUIR_EN_BAZZITE.sh --comprobar   (requisitos, sin modificar nada)
  bash CONSTRUIR_EN_BAZZITE.sh              (construcción de la ISO)

No instala Debian en el PC, no modifica el arranque y NO escribe en un USB.
La compilación sí necesita Internet y privilegios sudo para Podman.
La ISO final queda en dist/TCW-Arcade-OS-0.1.16.21-amd64.hybrid.iso
El log completo de compilación queda en dist/CONSTRUCCION_PODMAN.log
FIN
}

case "${1:-}" in
  --ayuda|-h|--help) help; exit 0 ;;
  --comprobar|'') ;;
  *) help >&2; exit 2 ;;
esac

if [[ "$(uname -m)" != x86_64 ]]; then
  echo 'ERROR: el constructor inicial solo admite PCs x86-64.' >&2
  exit 1
fi
if ! command -v podman >/dev/null 2>&1; then
  echo 'ERROR: no encuentro Podman. En Bazzite viene integrado habitualmente.' >&2
  exit 1
fi
if ! command -v sudo >/dev/null 2>&1; then
  echo 'ERROR: se necesita sudo para permitir las operaciones de montaje de live-build.' >&2
  exit 1
fi
if [[ ! -f "$ROOT/construir_iso.sh" || ! -f "$ROOT/debian/arcade.list.chroot" ]]; then
  echo 'ERROR: faltan archivos del proyecto. Extrae el ZIP completo.' >&2
  exit 1
fi

# Espacio disponible en el destino: 10 GiB mínimos como comprobación prudente.
avail_kb="$(df -Pk "$ROOT" | awk 'NR == 2 {print $4}')"
if [[ ! "$avail_kb" =~ ^[0-9]+$ ]]; then
  echo 'ERROR: no se pudo consultar el espacio libre del proyecto.' >&2
  exit 1
fi
printf 'Entorno: %s | Podman: %s\n' "$(uname -m)" "$(command -v podman)"
printf 'Espacio libre en el proyecto: %s GiB\n' "$((avail_kb / 1024 / 1024))"
if (( avail_kb < 10 * 1024 * 1024 )); then
  echo 'ERROR: reserva al menos 10 GiB libres en el disco del proyecto.' >&2
  exit 1
fi
if [[ "${1:-}" == --comprobar ]]; then
  echo 'Comprobación local correcta. No se ha descargado nada ni ejecutado el constructor.'
  exit 0
fi

# Si quedó una compilación interrumpida, construir_iso.sh usará 'lb clean'
# DENTRO del contenedor Debian privilegiado antes de crear la nueva ISO.
# No se eliminan manualmente los directorios con posibles puntos de montaje.

# Eliminar el .sources heredado si se aplicó el ZIP de corrección
# sobre un proyecto anterior. No toca los repositorios del anfitrión.
mkdir -p "$ROOT/dist"
# Descarga originales de once carátulas y nueve juegos retro oficiales, verificando sus hashes.
echo '[TCW 0.1.16.21] Etapa previa: verificar juegos y carátulas aportados.'
python3 "$ROOT/PREPARAR_JUEGOS_LOCALES.py" verificar
echo '[TCW 0.1.16.21] Etapa previa: descargar y comprobar juegos oficiales.'
bash "$ROOT/DESCARGAR_JUEGOS_OFICIALES.sh"
echo 'Se utilizará la imagen oficial docker.io/library/debian:trixie.'
echo 'Solo se montará la carpeta actual /proyecto dentro del contenedor.'
echo 'El contenedor necesita --privileged para construir sistemas Live (mount/chroot).'
echo 'No se modificarán particiones ni el arranque de Bazzite.'

# Los archivos runtime y VERSIONES_NATIVAS.txt NO existen en un ZIP nuevo:
# PREPARAR_NATIVOS_FULLSCREEN.sh los crea después de clonar/compilar ambos juegos.
# Antes, esta función intentaba hacer chown de rutas ausentes, confundiendo el
# error secundario de limpieza con el error primario de la construcción.
fix_output_owner() {
  local status=$? path
  local -a candidates=(
    "$ROOT/dist"
    "$ROOT/arcade/covers"
    "$ROOT/arcade/games/contacto_2010/runtime"
    "$ROOT/arcade/games/circo_dimensional_2/runtime"
    "$ROOT/arcade/retroarch/cores"
    "$ROOT/arcade/open_arcade/bundles"
    "$ROOT/arcade/retroarch/appimage"
    "$ROOT/arcade/open_arcade/nzp" "$ROOT/arcade/open_arcade/librequake" "$ROOT/arcade/open_arcade/tcrisis4"
    "$ROOT/dist/cache"
    "$ROOT/arcade/games/circo_dimensional"
    "$ROOT/arcade/games/grit_claymore"
    "$ROOT/arcade/games/halcones_zx"
    "$ROOT/arcade/games/error_2026" "$ROOT/arcade/games/neptuno_ataca_zx" "$ROOT/arcade/games/escoria_sideral"
    "$ROOT/arcade/games/halcones_gb"
    "$ROOT/arcade/games/tarraco" "$ROOT/arcade/games/contacto_2010_sms"
    "$ROOT/arcade/games/red_abyss_leviathan" "$ROOT/arcade/games/neptuno_ataca_sms"
    "$ROOT/arcade/games/strigoi" "$ROOT/arcade/games/sdi86"
    "$ROOT/arcade/games/vortice_5" "$ROOT/arcade/games/vortice_6"
    "$ROOT/arcade/games/zak_attack" "$ROOT/arcade/games/willow_sms"
    "$ROOT/arcade/VERSIONES_NATIVAS.txt"
  )
  local -a existing=()
  for path in "${candidates[@]}"; do
    # Nunca seguir enlaces; nunca reclamar rutas que todavía no se han creado.
    if [[ -e "$path" && ! -L "$path" ]]; then
      existing+=("$path")
    fi
  done
  if (( ${#existing[@]} > 0 )); then
    if ! sudo -n chown -R -- "$(id -u):$(id -g)" "${existing[@]}"; then
      echo 'AVISO: no se pudo recuperar la propiedad de algunos archivos generados.' >&2
      echo 'No es necesario borrarlos: conserva dist/ y el registro de errores.' >&2
    fi
  fi
  if (( status != 0 )); then
    printf '\nERROR: construcción interrumpida (código %s).\n' "$status" >&2
    if [[ -f "$ROOT/dist/CONSTRUCCION_PODMAN.log" ]]; then
      echo 'Registro: dist/CONSTRUCCION_PODMAN.log' >&2
      echo 'Busca el PRIMER ERROR o la primera etapa fallida; los avisos de chown ya no lo ocultarán.' >&2
    else
      echo 'Fallo anterior al arranque del contenedor. Revisa el mensaje de error precedente.' >&2
    fi
  fi
  return "$status"
}
# sudo -v primero: no lanzar más solicitudes de sudo desde una salida fallida.
sudo -v
trap fix_output_owner EXIT

LOG="$ROOT/dist/CONSTRUCCION_PODMAN.log"
echo "[TCW 0.1.16.21] Compilación registrada en: $LOG"
if sudo podman run --rm \
  --privileged \
  --security-opt label=disable \
  --pull=missing \
  --volume "$ROOT:/proyecto:rw" \
  --workdir /proyecto \
  --env DEBIAN_FRONTEND=noninteractive \
  docker.io/library/debian:trixie \
  bash -c '
    set -Eeuo pipefail
    STAGE=instalacion_dependencias
    trap "echo [TCW_CONSTRUCTOR]_FALLO_etapa_\$STAGE >&2" ERR
    echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    # Debian puede publicar indices y .deb desde servidores desincronizados.
    # Reintentos seguros sin desactivar firmas, hashes ni validacion TLS.
    bash ./INSTALAR_DEPENDENCIAS_CONTENEDOR.sh
    STAGE=juegos_aportados; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_JUEGOS_LOCALES.py instalar
    STAGE=juegos_retro; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_RETRO.py instalar
    STAGE=caratulas; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_CARATULAS.py
    # Algunos descompresores gráficos no conservan los bits ejecutables de ZIP.
    find arcade/games -mindepth 2 -maxdepth 2 -type f -name start.sh -exec chmod 0755 {} +
    chmod 0755 arcade/retroarch/lanzar.sh
    # Compilar juegos nativos antes de los núcleos pesados: errores C++ visibles pronto.
    STAGE=open_arcade_releases_oficiales; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_OPEN_ARCADE_OFICIAL.py preparar
    STAGE=freedoom_nightly_0_14; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_FREEDOOM_NIGHTLY.py preparar
    STAGE=librequake_full; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_LIBREQUAKE.py preparar
    STAGE=nzp_nightly_linux64; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_NZP.py preparar
    STAGE=tcrisis4_431; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    python3 PREPARAR_TCRISIS4.py preparar
    STAGE=nativos_contacto_circo; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    bash PREPARAR_NATIVOS_FULLSCREEN.sh
    STAGE=nucleo_fuse; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    bash PREPARAR_NUCLEO_FUSE.sh
    STAGE=nucleos_atari_master; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    bash PREPARAR_NUCLEOS_ADICIONALES.sh
    STAGE=mandos; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    bash PREPARAR_PERFILES_MANDOS.sh
    STAGE=retroarch_appimage_1_22_2; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    bash PREPARAR_RETROARCH_APPIMAGE.sh
    STAGE=live_build_iso; echo "[TCW CONSTRUCTOR] ETAPA: $STAGE"
    bash ./construir_iso.sh
  ' 2>&1 | tee "$LOG"; then
  echo '[TCW CONSTRUCTOR] Las etapas del contenedor terminaron sin errores.'
else
  status=$?
  echo "ERROR: falló la construcción en Podman (código $status)." >&2
  echo "Revisa $LOG; busca la última línea ETAPA y el primer ERROR anterior a los avisos finales." >&2
  exit "$status"
fi

ISO="$ROOT/dist/TCW-Arcade-OS-0.1.16.21-amd64.hybrid.iso"
CHECKSUM="$ISO.sha256"
if [[ ! -s "$ISO" || ! -s "$CHECKSUM" ]]; then
  echo 'ERROR: faltan ISO o checksum: consultar dist/build.log.' >&2
  exit 1
fi
(cd "$ROOT/dist" && sha256sum -c "$(basename "$CHECKSUM")")
printf '\nISO construida: %s\n' "$ISO"
echo 'Pendiente: validación del arranque Live e Installer en máquina virtual.'
