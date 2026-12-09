#!/usr/bin/env bash
# OPEN ARCADE OS - Xubuntu 26.04.1 LTS x86_64
# Remasteriza la Live oficial, NO usa livecd-creator ni dispositivos loop.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
mkdir -p "$ROOT/dist" "$ROOT/cache" "$ROOT/work"
LOG="$ROOT/dist/CONSTRUCCION_XUBUNTU.log"
exec > >(tee -a "$LOG") 2>&1
ETAPA=inicio
trap 'rc=$?; echo "[TCW] ERROR $rc en etapa $ETAPA. Revisa $LOG" >&2' ERR
usage(){ cat <<'END'
Open Arcade OS Xubuntu 26.04.1 LTS — constructor independiente, sin Fedora/Debian antiguos
  bash CREAR_ISO_XUBUNTU_BAZZITE.sh --auditar     comprueba scripts y recursos (sin descargar)
  bash CREAR_ISO_XUBUNTU_BAZZITE.sh --recursos    descarga y audita catálogo, sin construir
  bash CREAR_ISO_XUBUNTU_BAZZITE.sh              descarga y construye ISO Live
Requiere podman, gh autenticado, conexión y espacio libre (>= 42 GiB).
No toca Bazzite, discos ni firmware. El contenedor dispone de privilegios root
solo durante construcción; revisa scripts antes de ejecutarlos.
END
}
case "${1:-}" in -h|--help)usage;exit 0;; ''|--auditar|--recursos) ;;*)usage >&2;exit 2;;esac
[[ $(uname -m) == x86_64 ]] || { echo 'Solo x86_64';exit 2; }
for x in bash python3; do command -v "$x" >/dev/null || { echo "Falta herramienta de Bazzite: $x";exit 2; }; done
ETAPA=sintaxis
while IFS= read -r -d '' f; do bash -n "$f"; done < <(find "$ROOT/scripts" -name '*.sh' -print0)
python3 -m compileall -q "$ROOT/scripts" "$ROOT/resources/arcade"
python3 -m unittest discover -s "$ROOT/tests" -p "test_*.py" -q
python3 "$ROOT/scripts/auditar_constructor.py" --estructura
if [[ ${1:-} == --auditar ]];then exit 0;fi
for x in podman gh git curl sha256sum; do command -v "$x" >/dev/null || { echo "Falta herramienta: $x";exit 2; }; done
ETAPA=descargas
python3 "$ROOT/scripts/obtener_recursos.py"
ETAPA=auditoria_recursos
python3 "$ROOT/scripts/auditar_constructor.py" --recursos
[[ ${1:-} == --recursos ]] && exit 0
free_kb=$(df -Pk "$ROOT" | awk 'NR==2{print $4}')
if ((free_kb < 42*1024*1024));then echo 'Reserva al menos 42 GiB libres en la partición del constructor';exit 2;fi
ETAPA=iso_origen
"$ROOT/scripts/descargar_xubuntu.sh"
ETAPA=remasterizacion
sudo -v
# No se comparten ni los discos ni el HOME del usuario; únicamente el proyecto.
# Los montajes de proc/dev/sys se harán dentro del contenedor con desmontaje estricto.
sudo podman run --rm --privileged --security-opt label=disable --pull=missing \
 -v "$ROOT:/proyecto:rw" -w /proyecto \
 -e DEBIAN_FRONTEND=noninteractive \
 docker.io/library/ubuntu:26.04 bash /proyecto/scripts/remasterizar_en_ubuntu.sh
ETAPA=salida
ISO="$ROOT/dist/OPEN_ARCADE_OS_XUBUNTU_26_04_1_x86_64.iso"
[[ -s $ISO && -s $ISO.sha256 ]] || { echo 'ISO o suma ausentes';exit 1; }
(cd "$ROOT/dist" && sha256sum -c "$(basename "$ISO").sha256")
echo "[TCW] ISO CREADA $ISO"
echo '[TCW] IMPORTANTE: creación y checksum NO son validación de arranque ni 43/43 en hardware.'
