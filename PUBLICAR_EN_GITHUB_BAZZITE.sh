#!/usr/bin/env bash
# Open Arcade OS - sincroniza el árbol Xubuntu probado estáticamente con el GitHub oficial.
# NO publica la ISO experimental como release; NO usa git push --force.
set -Eeuo pipefail
REPO=OnRail76/OpenArcade-OS
SRC="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
for cmd in git gh rsync python3 bash; do command -v "$cmd" >/dev/null || { echo "Falta $cmd" >&2; exit 2; }; done
[[ -f "$SRC/CREAR_ISO_XUBUNTU_BAZZITE.sh" && -f "$SRC/resources/arcade/selector.py" && -f "$SRC/resources/arcade/retroarch/msx-no-fastforward.cfg" ]] || { echo 'Directorio de fuentes Xubuntu incompleto' >&2; exit 2; }
python3 -m unittest discover -s "$SRC/tests" -p 'test_*.py' -q
bash -n "$SRC/CREAR_ISO_XUBUNTU_BAZZITE.sh" "$SRC/scripts/remasterizar_en_ubuntu.sh"
python3 "$SRC/scripts/auditar_constructor.py" --estructura
gh auth status >/dev/null || { echo 'Autentícate con gh auth login' >&2; exit 2; }
TEMP="$(mktemp -d "${TMPDIR:-/tmp}/openarcade-github.XXXXXXXX")"
trap 'echo "[OAOS] Copia temporal de git: $TEMP (puedes borrarla tras verificar GitHub)."' EXIT
# gh respeta la cuenta del usuario; solo trabaja en una copia temporal nueva.
gh repo clone "$REPO" "$TEMP/repo"
cd "$TEMP/repo"
OLD=$(git rev-parse HEAD)
[[ "$(git branch --show-current)" == main ]] || { echo '[BLOQUEO] Rama remota principal inesperada';exit 3; }
[[ "$(git remote get-url origin)" == *"$REPO"* ]] || { echo '[BLOQUEO] Repositorio inesperado';exit 3; }
# Retirar del nuevo HEAD toda la base Debian. Queda conservada en archive/debian-0.1.16.
git rm -r -q -- .
# Si quedan ficheros ignorados, eliminar SOLO dentro del clon temporal recién creado.
find . -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf -- {} +
# Copia los recursos del constructor en el repositorio.
# Se excluyen descargas/caches/ISOs, binarios privados, archivos temporales y rechazos.
rsync -a --exclude .git --exclude cache --exclude work --exclude dist \
 --exclude __pycache__ --exclude '*.pyc' --exclude '*.antes_*' \
 --exclude '*.bak' --exclude '*.rechazada-*' --exclude '*.parcial' \
 --exclude '*.AppImage' --exclude '*.exe' --exclude '*.so' \
 --exclude '/resources/arcade/open_ports/' --exclude '/resources/arcade/open_arcade/' \
 --exclude '/resources/arcade/retroarch/cores/' --exclude '/resources/arcade/retroarch/system/' \
 --exclude '/resources/arcade/covers/port_*.png' \
 --exclude '/resources/arcade/games/*/' --include '/resources/arcade/games/' \
 "$SRC/" ./
# Nunca publicar accidentalmente juegos propietarios descargados / ejecutables privados.
if find resources/arcade -type f \( -name '*.AppImage' -o -name '*.exe' -o -name '*.so' \) | grep -q .; then
 echo '[BLOQUEO] Se detectaron binarios ejecutables que no deben publicarse.' >&2; exit 3
fi
git add -A
git diff --cached --check
echo '--- Cambios que se publicarán ---'
git diff --cached --stat
if git diff --cached --quiet;then echo 'GitHub ya coincide con el constructor';exit 0;fi
# Utiliza la identidad git configurada en Bazzite; no inventamos autor.
BACKUP="archive/pre-r113-$(date -u +%Y%m%dT%H%M%SZ)-${OLD:0:8}"
git push origin "$OLD:refs/heads/$BACKUP"
[[ $(git ls-remote origin "refs/heads/$BACKUP" | cut -f1) == "$OLD" ]]
git commit -m 'Open Arcade OS R1.13: Circus Tony V1.1 y Game Over oficial, 43 juegos'
git push origin HEAD:refs/heads/main
[[ $(git ls-remote origin refs/heads/main | cut -f1) == $(git rev-parse HEAD) ]]
echo '[OAOS] Publicado en https://github.com/OnRail76/OpenArcade-OS'
echo "[OAOS] Respaldo: $BACKUP"
echo '[OAOS] No se ha publicado una release estable ni se han subido archivos de los juegos privados.'
