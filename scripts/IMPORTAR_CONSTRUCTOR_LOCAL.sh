#!/usr/bin/env bash
# Importar los FUENTES del constructor local a OpenArcade-OS.
# No sube automáticamente material privado, musical, ilustrado o binarios.
set -Eeuo pipefail

uso() {
  cat <<'HELP'
Uso:
  bash scripts/IMPORTAR_CONSTRUCTOR_LOCAL.sh RUTA_ZIP_COMPLETO [--push]
Requisitos: git, unzip, python3; GitHub autenticado para usar --push.
La importación conserva archivos y fuentes del sistema. Los recursos binarios y
las carátulas se excluyen HASTA comprobar licencia/permiso de distribución.
--push solo sube código, configuraciones, pruebas y documentación seleccionados.
HELP
}
if [[ ${1:-} == --help || $# -lt 1 || $# -gt 2 ]]; then uso; [[ $# -eq 1 ]] && exit 0 || exit 2; fi
ZIP="$(realpath "$1")"
[[ -s "$ZIP" ]] || { echo "No existe el ZIP: $ZIP" >&2; exit 1; }
MODE="${2:-}"
[[ -z "$MODE" || "$MODE" == --push ]] || { uso; exit 2; }
command -v git >/dev/null && command -v unzip >/dev/null && command -v python3 >/dev/null || {
  echo 'Faltan git, unzip o python3.' >&2; exit 1;
}
unzip -tq "$ZIP" >/dev/null || { echo 'ZIP corrupto' >&2; exit 1; }

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
[[ -f docs/POLITICA_DE_RECURSOS.md ]] || { echo "No parece el repositorio OpenArcade-OS." >&2; exit 1; }
[[ -z "$(git status --porcelain)" ]] || { echo "Hay cambios sin guardar; confirma o guarda antes." >&2; exit 1; }
if [[ "$MODE" == --push ]]; then
  git remote -v | grep -q 'OnRail76/OpenArcade-OS' || {
    echo 'La URL remota no es OnRail76/OpenArcade-OS'; exit 1;
  }
fi

# ZIPs históricos pueden contener subcarpetas: conservar la ruta original.
python3 - "$ZIP" "$ROOT" <<'PY'
import os, pathlib, shutil, sys, tempfile, zipfile
src, target = sys.argv[1:]
allowed_dirs = ('arcade/', 'debian/', 'pruebas/', 'parches/')
allowed_ext = {'.sh','.py','.cfg','.json','.md','.txt','.ini','.conf','.service',
               '.desktop','.list','.rules','.theme','.xml','.yaml','.yml','.toml',
               '.css','.html','.c','.cc','.cpp','.h','.hpp','.patch','.diff'}
allowed_root = {'CREAR_ISO_BAZZITE.sh','CONSTRUIR_EN_BAZZITE.sh',
                'CONSTRUIR_ISO.sh','construir_iso.sh','validar.sh'}
excluded = ('arcade/audio/','arcade/covers/','juegos_aportados_originales/',
            'portadas_openarcade/','arcade/games/prueba_tecnica/assets/')
omitted = []
copied = []
with zipfile.ZipFile(src) as z:
    names = [x.filename for x in z.infolist() if not x.is_dir()]
    for path in names:
        pp = pathlib.PurePosixPath(path)
        if path.startswith('/') or '..' in pp.parts or '\\' in path:
            raise SystemExit(f'Ruta peligrosa en ZIP: {path!r}')
    for info in z.infolist():
        path=info.filename
        if info.is_dir(): continue
        if any(path.startswith(prefix) for prefix in excluded):
            omitted.append(path); continue
        if path.startswith('arcade/games/'):
            # Preserve game launchers and metadata, not media/binaries.
            if pathlib.PurePosixPath(path).suffix not in allowed_ext:
                omitted.append(path); continue
        if not (path.startswith(allowed_dirs) or '/' not in path):
            omitted.append(path); continue
        if pathlib.PurePosixPath(path).suffix not in allowed_ext and path not in allowed_root:
            omitted.append(path); continue
        if path == 'LICENSE':
            continue
        dest=pathlib.Path(target,path)
        dest.parent.mkdir(parents=True,exist_ok=True)
        with z.open(info) as inp, open(dest,'wb') as out:
            shutil.copyfileobj(inp,out)
        if path.endswith('.sh'): dest.chmod(dest.stat().st_mode | 0o111)
        copied.append(path)
print(f'Importados {len(copied)} archivos de texto/fuentes.')
print(f'Excluidos {len(omitted)} recursos binarios o no aprobados.')
pathlib.Path(target,'docs','OMISIONES_IMPORTACION.txt').write_text(
   'Excluidos automáticamente de la importación pública:\n'+'\n'.join(omitted)+'\n',
   encoding='utf-8')
PY

git add -A
echo
echo 'Cambios preparados:'
git diff --cached --stat
echo
echo 'IMPORTANTE: revisar derechos y diferencias antes del commit.'
if [[ "$MODE" == --push ]]; then
  git commit -m 'Importar código y configuración del constructor Arcade OS 0.1.16.21'
  git push origin HEAD:main
  echo 'Fuentes publicados. Recursos binarios siguen pendientes de revisión.'
else
  echo 'Importación local terminada, SIN subir. Revisa y usa:'
  echo '  git diff --cached --stat'
  echo '  git diff --cached'
  echo '  git commit -m "Importar constructor 0.1.16.21"'
  echo '  git push origin HEAD:main'
fi
