#!/usr/bin/env bash
# Instala la AppImage OFICIAL ESTABLE 1.22.2 para integrarla en la ISO.
# La descarga se hace al construir: ARCADE OS Live seguirá 100% offline.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
VERSION=1.22.2
URL="https://buildbot.libretro.com/stable/${VERSION}/linux/x86_64/RetroArch.7z"
CACHE="$ROOT/dist/cache/retroarch-$VERSION-linux-x86_64.7z"
DEST_DIR="$ROOT/arcade/retroarch/appimage"
DEST="$DEST_DIR/RetroArch-${VERSION}-x86_64.AppImage"
LOG="$DEST_DIR/ORIGEN_APPIMAGE.txt"

fail() { printf 'ERROR (RetroArch AppImage): %s\n' "$*" >&2; exit 1; }
for command in curl 7z sha256sum python3; do
  command -v "$command" >/dev/null 2>&1 || fail "falta $command; debe estar en el contenedor constructor Debian"
done
mkdir -p "$(dirname "$CACHE")" "$DEST_DIR"
# Una construcción que se repite reutiliza el ejecutable ya verificado.
appimage_ok() {
  [[ -s "$1" ]] || return 1
  python3 - "$1" <<'PY'
import pathlib,sys
f=pathlib.Path(sys.argv[1]); data=f.open('rb').read(4)
assert data==b'\x7fELF', 'La supuesta AppImage no es un ejecutable ELF'
assert f.stat().st_size>5_000_000, 'AppImage demasiado pequeña'
PY
}
if [[ -s "$DEST" && -s "$LOG" ]] && appimage_ok "$DEST"; then
  echo "[TCW] RetroArch ${VERSION} ya preparado: $(sha256sum "$DEST")"
  exit 0
fi
# Recuperación segura tras una descarga incompleta: siempre archivo .part y rename.
if [[ ! -s "$CACHE" ]] || ! 7z t "$CACHE" >/dev/null 2>&1; then
  rm -f -- "$CACHE.part"
  echo "[TCW] Descargando RetroArch oficial ${VERSION} (~180 MiB): $URL"
  curl --fail --location --retry 4 --retry-delay 4 --connect-timeout 30 \
    --output "$CACHE.part" "$URL" || fail "No se pudo descargar el paquete oficial: $URL"
  7z t "$CACHE.part" >/dev/null || fail 'El archivo 7z oficial no supera la comprobación de integridad'
  mv -f -- "$CACHE.part" "$CACHE"
fi
TMP="$(mktemp -d -t tcw-retroarch-appimage-XXXXXX)"
trap 'rm -rf -- "$TMP"' EXIT
# La distribución oficial lleva AppImage y configuración auxiliar bajo un directorio.
# Extraer únicamente la entrada AppImage ubicada en el paquete oficial.
# Localizar primero el nombre de ruta exacto; '7z x *.AppImage' no siempre
# encuentra entradas anidadas según la implementación de 7-Zip.
mapfile -t entries < <(7z l -slt "$CACHE" | sed -n 's/^Path = //p' | grep -Ei '(^|/)RetroArch[^/]*\.AppImage$' || true)
(( ${#entries[@]} == 1 )) || fail "El paquete 7z contiene ${#entries[@]} entradas AppImage (se esperaba una)"
7z x -y -bd -o"$TMP" "$CACHE" "${entries[0]}" >/dev/null || fail 'No se pudo extraer la AppImage'
mapfile -d '' -t images < <(find "$TMP" -type f -iname '*RetroArch*.AppImage' -print0)
(( ${#images[@]} == 1 )) || fail "Esperábamos exactamente una AppImage RetroArch; encontramos ${#images[@]}"
appimage_ok "${images[0]}" || fail 'Ejecutable AppImage inválido'
install -m 0755 "${images[0]}" "$DEST.new"
mv -f -- "$DEST.new" "$DEST"
{
  printf 'Proyecto: TONY C. WARE ARCADE OS\n'
  printf 'RetroArch: %s estable, compilación oficial Linux x86_64\n' "$VERSION"
  printf 'Descarga oficial: %s\n' "$URL"
  printf 'Paquete 7z SHA256: %s\n' "$(sha256sum "$CACHE" | cut -d' ' -f1)"
  printf 'AppImage SHA256: %s\n' "$(sha256sum "$DEST" | cut -d' ' -f1)"
  printf 'Nota: La fuente oficial no ofrece un checksum del archivo en el índice consultado.\n'
  printf 'Se valida integridad de 7z y ELF y se registra SHA256 para reproducibilidad.\n'
} > "$LOG"
echo "[TCW] RetroArch ${VERSION} AppImage listo para la ISO: $DEST"
