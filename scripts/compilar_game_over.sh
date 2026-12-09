#!/usr/bin/env bash
# Compilación local de la revisión aprobada. No publica ni entrega credenciales al contenedor.
set -Eeuo pipefail
[[ $# == 2 && $1 =~ ^[0-9a-f]{40}$ ]] || { echo 'Uso: compilar_game_over.sh COMMIT APPIMAGE'; exit 2; }
commit=$1; output=$(realpath -m "$2")
tmp=$(mktemp -d); trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/source"
gh repo clone OnRail76/Game-Over-AE "$tmp/repo" -- --no-checkout
git -C "$tmp/repo" cat-file -e "$commit^{commit}"
git -C "$tmp/repo" archive "$commit" | tar -xf - -C "$tmp/source"
# No .git, token, HOME ni dispositivo del host montados. Python 3.11 coincide con el workflow.
podman run --rm --security-opt label=disable -v "$tmp/source:/src:rw" -w /src docker.io/library/python:3.11-bookworm bash -ec '
 apt-get update
 apt-get install -y --no-install-recommends g++ libsdl2-2.0-0 libsndfile1 zip curl file desktop-file-utils libfuse2 libglib2.0-0 ca-certificates
 python -m pip install -r requirements.txt pyinstaller==6.11.1
 bash packaging/build-linux.sh
'
asset="$tmp/source/dist/GameOver_AE_v1.0_x86_64.AppImage"
[[ -s $asset ]] || { echo 'No se generó la AppImage de Game Over'; exit 1; }
mkdir -p "$(dirname "$output")"
install -m 755 "$asset" "$output.parcial"
mv "$output.parcial" "$output"
