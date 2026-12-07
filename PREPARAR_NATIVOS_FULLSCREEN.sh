#!/usr/bin/env bash
# Solo en el Debian 13 de construcción. Obtiene y modifica copias locales
# de versiones etiquetadas y verificadas; NO toca los repositorios originales.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
[[ "$(id -u)" == 0 ]] || { echo 'ERROR: debe ejecutarse dentro del contenedor de construcción como root.' >&2; exit 1; }
for cmd in git g++ python3 pkg-config sha256sum; do
  command -v "$cmd" >/dev/null || { echo "ERROR: falta $cmd" >&2; exit 1; }
done
TMP="$(mktemp -d -t tcw-nativos-XXXXXXXX)"
trap 'rm -rf -- "$TMP"' EXIT

get_source() {
  local url="$1" tag="$2" pinned_sha="$3" output="$4" got
  echo "Obteniendo ${url} (${tag}) ..."
  git init -q "$output"
  git -C "$output" remote add origin "$url"
  git -C "$output" fetch -q --depth 1 origin "$pinned_sha"
  git -C "$output" checkout -q --detach FETCH_HEAD
  got="$(git -C "$output" rev-parse HEAD)"
  if [[ "$got" != "$pinned_sha" ]]; then
    echo "ERROR: el repositorio $tag no coincide con el commit fijado ($got frente a $pinned_sha)." >&2
    exit 1
  fi
  echo "Commit verificado: $got"
}

get_source https://github.com/OnRail76/Contacto-2010.git v1.3-LOGO-CORREGIDO \
  c840186df3c4896961fea117a252db05d79c4664 "$TMP/contacto"
# El logo oscuro estaba en la etiqueta v1.3; se restaura desde el commit posterior.
get_source https://github.com/OnRail76/Circo-Dimensional-2.git v1.0.0 \
  596321be11ae19bd143a5606ccca7a225e9a9b46 "$TMP/circo"

# Asegurar que está el logo legible y NO el asset oscuro de la antigua etiqueta.
LOGO_SHA="$(git -C "$TMP/contacto" rev-parse HEAD:assets/CONTACTO_2010_LOGO_JUEGO.png)"
[[ "$LOGO_SHA" == "4b2094c6e3463b4813273e403ca502ee60d74b0d" ]] || { echo 'ERROR: logo legible de CONTACTO 2010 no coincide'; exit 1; }
python3 "$ROOT/parches/forzar_fullscreen.py" contacto "$TMP/contacto"
python3 "$ROOT/parches/verificar_api_sdl.py" "$TMP/contacto"
python3 "$ROOT/parches/forzar_fullscreen.py" circo "$TMP/circo"
python3 -m py_compile "$TMP/circo/circo/game.py"

# Contacto: compilar SDL2 contra Debian 13, sin PyInstaller, AppImage ni FUSE.
(cd "$TMP/contacto" && bash desarrollo/COMPILAR_LINUX.sh)
CONTACTO="$ROOT/arcade/games/contacto_2010/runtime"
CIRCO="$ROOT/arcade/games/circo_dimensional_2/runtime"
mkdir -p "$(dirname "$CONTACTO")" "$(dirname "$CIRCO")"
# Son subdirectorios generados por el constructor, nunca rutas de usuario ni montajes.
rm -rf -- "$CONTACTO" "$CIRCO"
mkdir -p "$CONTACTO" "$CIRCO"
install -m 0755 "$TMP/contacto/CONTACTO_2010_LINUX" "$CONTACTO/CONTACTO_2010_LINUX"
cp -a "$TMP/contacto/assets" "$TMP/contacto/banda_sonora_original" "$CONTACTO/"
install -m 0644 "$TMP/contacto/LICENSE" "$CONTACTO/LICENSE"
install -m 0644 "$TMP/contacto/LICENCIA_RECURSOS.md" "$CONTACTO/LICENCIA_RECURSOS.md"

# Circo: ejecutar los fuentes oficiales originales, salvo 3 cambios mínimos
# de fullscreen; venv Pygame CE se creará DENTRO del sistema Live.
cp -a "$TMP/circo/main.py" "$TMP/circo/circo" "$TMP/circo/assets" "$CIRCO/"
install -m 0644 "$TMP/circo/LICENSE" "$CIRCO/LICENSE"
mkdir -p "$CIRCO/wheels"
python3 -m pip download --no-deps --only-binary=:all: \
  --dest "$CIRCO/wheels" 'pygame-ce==2.5.8'
find "$CIRCO/wheels" -maxdepth 1 -type f -name 'pygame_ce-2.5.8-*.whl' | grep -q . || {
  echo 'ERROR: no se ha descargado un wheel compatible con Python Debian.' >&2; exit 1;
}

# Registrar la procedencia exacta de los juegos utilizados en esta ISO.
cat > "$ROOT/arcade/VERSIONES_NATIVAS.txt" <<EOF
CONTACTO 2010 v1.3; source commit: c840186df3c4896961fea117a252db05d79c4664 (logo legible restaurado; blob 4b2094c6e3463b4813273e403ca502ee60d74b0d)
CIRCO DIMENSIONAL 2 v1.0.0; source commit: 596321be11ae19bd143a5606ccca7a225e9a9b46
Modificaciones locales para ARCADE OS: SDL2 fullscreen desktop en CONTACTO y Pygame FULLSCREEN en CIRCO, sin cambiar el modo X11; F11 deshabilitada.
Sin cambios en los repositorios oficiales.
EOF
printf '\nPreparados los dos juegos nativos, con modo de pantalla bloqueado.\n'
