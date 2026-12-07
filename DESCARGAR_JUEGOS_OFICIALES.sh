#!/usr/bin/env bash
# Importa carátulas oficiales fijadas a hashes conocidos. Los juegos se construyen desde fuentes.
# Se ejecuta SOLO durante la construcción, desde Bazzite con Internet.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
CACHE="$ROOT/descargas_verificadas"
mkdir -p "$CACHE" "$ROOT/arcade/games/contacto_2010" "$ROOT/arcade/games/circo_dimensional_2"
command -v curl >/dev/null || { echo 'ERROR: instala curl en el equipo constructor'; exit 1; }
command -v sha256sum >/dev/null || { echo 'ERROR: falta sha256sum'; exit 1; }
fetch() {
  local name="$1" url="$2" sha="$3" file="$CACHE/$1" tmp
  if [[ -f "$file" ]] && printf '%s  %s\n' "$sha" "$file" | sha256sum --check --status; then
    echo "Ya verificado: $name"
  else
    tmp="$file.part"
    rm -f -- "$tmp"
    echo "Descargando y verificando: $name"
    curl --fail --location --retry 3 --retry-delay 2 --connect-timeout 25 \
      --output "$tmp" "$url"
    printf '%s  %s\n' "$sha" "$tmp" | sha256sum --check || {
      rm -f -- "$tmp"; echo "ERROR: SHA-256 no coincide en $name" >&2; exit 1;
    }
    mv -- "$tmp" "$file"
  fi
}

fetch 'caratula_oficial_contacto_v1.3.png' \
  'https://github.com/OnRail76/Contacto-2010/releases/download/v1.3/CONTACTO_2010_CARATULA_OFICIAL_4K.png' \
  '9311af409463db1649bd5d618df78b383d75d3d0b0e312ac2c4726abf8e8e86f'
fetch 'caratula_oficial_circo_v1.0.0.png' \
  'https://github.com/OnRail76/Circo-Dimensional-2/releases/download/v1.0.0/caratula_oficial.png' \
  '2c66f203a60a8d2779396f4bf47188dfc773159d3ff448300c6586bcf956d0d0'

echo 'Carátulas oficiales verificadas. Los juegos se recompilarán a pantalla completa desde sus fuentes etiquetados.'

# Más siete juegos ZX Spectrum, un juego Game Boy y un Master System, todos oficiales y verificables.
python3 "$ROOT/PREPARAR_RETRO.py" descargar
