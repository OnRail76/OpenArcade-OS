#!/usr/bin/env bash
# Configura repositorios oficiales para chroot de Xubuntu 26.04.1.
# Uso: bash normalizar_apt_live.sh ROOTFS BACKUP_WORK
set -Eeuo pipefail
[[ $# == 2 ]] || { echo 'Uso: normalizar_apt_live.sh ROOTFS BACKUP_WORK' >&2;exit 2; }
ROOTFS=$(realpath -m -- "$1")
BACKUP=$(realpath -m -- "$2")
APT="$ROOTFS/etc/apt"
[[ "$ROOTFS" != / && -d "$APT" ]] || { echo '[APT] rootfs inválido' >&2;exit 2; }
[[ "$BACKUP" != "$ROOTFS"/* ]] || { echo '[APT] Backup debe quedar FUERA del rootfs' >&2;exit 2; }
[[ -f "$ROOTFS/usr/share/keyrings/ubuntu-archive-keyring.gpg" ]] || {
 echo '[APT] Falta ubuntu-archive-keyring.gpg: no se deshabilitará la verificación de firmas.' >&2
 exit 2
}
[[ -f "$ROOTFS/etc/os-release" ]] || { echo '[APT] Falta os-release' >&2;exit 2; }
. "$ROOTFS/etc/os-release"
[[ "${VERSION_CODENAME:-}" == resolute && "${ID:-}" == ubuntu ]] || {
 echo "[APT] Sistema inesperado ID=${ID:-?}, VERSION_CODENAME=${VERSION_CODENAME:-?}" >&2
 exit 2
}
mkdir -p "$APT/sources.list.d" "$BACKUP"
# Remover únicamente archivos APT activos; copias de seguridad quedan en work.
# No confiar en nombres: puede llamarse cdrom.sources, ubuntu-cdrom.sources,
# ubuntu.sources o un fichero legacy .list, según la imagen oficial.
while IFS= read -r -d '' FILE; do
  REL=${FILE#"$APT"/}
  DEST="$BACKUP/$REL"
  mkdir -p "$(dirname "$DEST")"
  if [[ -e "$DEST" ]];then
    # Segunda ejecución con backups previos: no destruir la copia antigua.
    echo "[APT] Copia previa conservada: $REL" >&2
  else
    cp -a -- "$FILE" "$DEST"
  fi
  rm -f -- "$FILE"
done < <(find "$APT" -maxdepth 2 -type f \( -name '*.list' -o -name '*.sources' \) -print0)
# No añadir trusted=yes: Ubuntu-archive-keyring firma ambos repositorios.
cat > "$APT/sources.list.d/ubuntu.sources" <<'SOURCES'
Types: deb
URIs: http://archive.ubuntu.com/ubuntu/
Suites: resolute resolute-updates resolute-backports
Components: main restricted universe multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg

Types: deb
URIs: http://security.ubuntu.com/ubuntu/
Suites: resolute-security
Components: main restricted universe multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg
SOURCES
# Eliminar índices previos del CD y prepararlos para su regeneración.
mkdir -p "$APT/../../var/lib/apt/lists/partial"
find "$ROOTFS/var/lib/apt/lists" -mindepth 1 -maxdepth 1 \! -name partial -exec rm -rf -- '{}' +
chmod 0755 "$ROOTFS/var/lib/apt/lists/partial"
if grep -RniE '(^|[[:space:]])(deb[[:space:]]+)?(cdrom:|file:/cdrom)'   "$APT/sources.list.d" "$APT/sources.list" 2>/dev/null; then
 echo '[BLOQUEO APT] Quedan repositorios CDROM activos' >&2
 exit 3
fi
echo '[TCW] APT Live normalizado: resolute, updates, backports, security; sin file:/cdrom.'
