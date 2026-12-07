#!/usr/bin/env python3
"""Integración offline, reproducible y obligatoria de tres releases oficiales.

Esta herramienta se ejecuta EN EL CONSTRUCTOR Debian, con red. La ISO no
necesita red, apt, datos descargados por separado ni configuraciones externas.
No convierte un binario simulado en uno jugable: valida las releases genuinas.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'dist' / 'cache' / 'open-arcade'
TARGET = ROOT / 'arcade' / 'open_arcade' / 'bundles'
SPEC = json.loads((ROOT / 'OPEN_ARCADE_RELEASES.json').read_text(encoding='utf-8'))


def check_hash(path: Path, expected: str) -> bool:
    if not path.is_file():
        return False
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest() == expected


def download(record: dict) -> Path:
    path = CACHE / record['filename']
    if check_hash(path, record['sha256']):
        print(f'[TCW] Caché oficial verificada: {record["filename"]}', flush=True)
        return path
    if path.exists():
        path.unlink()
    CACHE.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + '.part')
    part.unlink(missing_ok=True)
    print(f'[TCW] Descargando {record["name"]} {record["version"]}: {record["url"]}', flush=True)
    try:
        req = urllib.request.Request(record['url'], headers={'User-Agent': 'TCW-Arcade-OS/0.1.16.15'})
        with urllib.request.urlopen(req, timeout=90) as response, part.open('wb') as dest:
            shutil.copyfileobj(response, dest, 1024 * 1024)
        if not check_hash(part, record['sha256']):
            raise RuntimeError(f'SHA-256 incorrecto para {record["name"]}; compilación CANCELADA')
        part.replace(path)
    finally:
        part.unlink(missing_ok=True)
    return path


def safe_extract(archive: Path, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, 'r:*') as tar:
        tar.extractall(folder, filter='data')


def candidates(folder: Path, basename: str) -> list[Path]:
    paths = []
    for p in folder.rglob(basename):
        if p.is_file() and not p.is_symlink() and p.stat().st_size > 1000:
            paths.append(p)
    paths.sort(key=lambda p: (len(p.relative_to(folder).parts), str(p)))
    return paths


def data_dirs(folder: Path, suffixes: tuple[str, ...]) -> list[tuple[int, Path]]:
    groups: dict[Path, int] = {}
    for f in folder.rglob('*'):
        if not f.is_file() or f.is_symlink():
            continue
        if f.suffix.lower() in suffixes and f.stat().st_size > 1024:
            groups[f.parent] = groups.get(f.parent, 0) + f.stat().st_size
    return sorted([(v, k) for k, v in groups.items()], key=lambda x: -x[0])


def prepare_one(record: dict, archive: Path) -> None:
    id = record['id']
    path = TARGET / id
    stage = TARGET / ('.' + id + '.nuevo')
    if stage.exists():
        shutil.rmtree(stage)
    # La release tar de OpenOMF se compiló con Ubuntu 26.04 y requiere
    # GLIBC 2.43. Extraer la AppImage oficial Ubuntu 24.04 al construir.
    if record.get('format') == 'appimage':
        stage.mkdir(parents=True, exist_ok=True)
        if not check_hash(archive, record['sha256']):
            raise RuntimeError(f'{id}: SHA-256 inválido de la AppImage')
        archive.chmod(archive.stat().st_mode | stat.S_IXUSR)
        result = subprocess.run([str(archive.resolve()), '--appimage-extract'],
                                cwd=stage, text=True, capture_output=True)
        if result.returncode != 0:
            raise RuntimeError(f'{id}: no se pudo extraer la AppImage: {result.stderr[-1500:]}')
        appdir = stage / 'squashfs-root'
        if not (appdir / 'AppRun').exists() or not (appdir / 'usr').is_dir():
            raise RuntimeError(f'{id}: AppImage extraída sin AppRun o usr/')
    else:
        safe_extract(archive, stage)
    main = candidates(stage, record['executable'])
    if not main:
        raise RuntimeError(f'{id}: release sin ejecutable {record["executable"]}; no publicar ISO')
    exe = main[0]
    exe.chmod(exe.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    relative_exe = exe.relative_to(stage)
    extra = ''
    exports = ''
    # OpenTyrian oficiales llevan Tyrian freeware. Buscar la carpeta REAL de
    # datos (no exigir el inventado "tyrian.dat" de la 0.1.16.10).
    if id == 'opentyrian':
        groups = data_dirs(stage, ('.dat',))
        if not groups or groups[0][0] < 100_000:
            raise RuntimeError('OpenTyrian: faltan archivos DAT de juego en la release oficial')
        rel_data = groups[0][1].relative_to(stage)
        extra = f' --data="$DIR/{rel_data}"'
    if id == 'taisei':
        assets = sum(f.stat().st_size for f in stage.rglob('*') if f.is_file() and not f.is_symlink() and f != exe)
        if assets < 30_000_000:
            raise RuntimeError('Taisei: el paquete no contiene suficientes datos de juego')
    if id == 'openomf':
        resource_dirs = data_dirs(stage, ('.dat', '.af', '.bin'))
        if not resource_dirs or resource_dirs[0][0] < 500_000:
            raise RuntimeError('OpenOMF: no se han detectado los datos originales')
        preferred = stage / 'squashfs-root/usr/share/games/openomf/resources'
        resource_path = preferred if preferred.is_dir() and any(preferred.iterdir()) else resource_dirs[0][1]
        rel = resource_path.relative_to(stage)
        # Configuración verificable y propia en la primera ejecución.
        # No alterar las opciones del usuario en partidas posteriores.
        preset = ROOT / 'arcade/open_arcade/config/openomf.conf'
        if not preset.is_file():
            raise RuntimeError('OpenOMF: falta el perfil VIDEO inicial')
        defaults = stage / 'config-defaults'
        defaults.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(preset, defaults / 'openomf.conf')
        exports = (f'export OPENOMF_RESOURCE_PATH="$DIR/{rel}"\n'
                   'export OPENOMF_CONFIG_PATH="${XDG_CONFIG_HOME:-$HOME/.config}/openomf"\n'
                   'export OPENOMF_STATE_PATH="${XDG_STATE_HOME:-$HOME/.local/state}/openomf"\n'
                   'mkdir -p -- "$OPENOMF_CONFIG_PATH" "$OPENOMF_STATE_PATH"\n'
                   'if [[ ! -e "$OPENOMF_CONFIG_PATH/openomf.conf" ]]; then\n'
                   '  cp -- "$DIR/config-defaults/openomf.conf" "$OPENOMF_CONFIG_PATH/openomf.conf"\n'
                   'fi\n'
                   '# TCW 0.1.16.15: migracion una sola vez del perfil anterior.\n'
                   'migration_flag="$OPENOMF_CONFIG_PATH/.tcw-vsync-off-01614"\n'
                   'if [[ ! -e "$migration_flag" ]]; then\n'
                   '  if grep -Eq "^[[:space:]]*vsync[[:space:]]*=[[:space:]]*(true|1|on)([[:space:]]*(#.*)?)?$" "$OPENOMF_CONFIG_PATH/openomf.conf"; then\n'
                   '    sed -i -E "s/^([[:space:]]*vsync[[:space:]]*=[[:space:]]*)(true|1|on)([[:space:]]*(#.*)?)?$/\\1false\\3/" "$OPENOMF_CONFIG_PATH/openomf.conf"\n'
                   '  fi\n'
                   '  touch -- "$migration_flag"\n'
                   'fi\n')
    if record.get('format') == 'appimage':
        # AppRun aplica el entorno privado de la distribución oficial.
        wrapper = ( '#!/usr/bin/env bash\nset -Eeuo pipefail\n'
                    'DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"\n'
                    'export APPDIR="$DIR/squashfs-root"\n'
                    + exports + 'exec "$APPDIR/AppRun" "$@"\n')
    else:
        wrapper = ( '#!/usr/bin/env bash\nset -Eeuo pipefail\n'
                    'DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"\n'
                    'export LD_LIBRARY_PATH="$DIR/lib:$DIR/usr/lib:$DIR/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"\n'
                    + exports + f'cd -- "$DIR/{relative_exe.parent}"\n'
                    + f'exec "$DIR/{relative_exe}"{extra} "$@"\n')
    script = stage / 'run.sh'
    script.write_text(wrapper, encoding='utf-8')
    script.chmod(0o755)
    info = {'id': id, 'name': record['name'], 'version': record['version'],
            'url': record['url'], 'sha256': record['sha256'],
            'executable': str(relative_exe), 'format': record.get('format', 'tar'),
            'packaged_by': 'TCW Arcade OS',
            'origin': 'GitHub Release oficial'}
    (stage / 'ORIGEN.json').write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if path.exists():
        shutil.rmtree(path)
    stage.rename(path)
    print(f'[TCW] {record["name"]} verificado e integrado: {relative_exe}', flush=True)


def verify_one(record: dict) -> None:
    folder = TARGET / record['id']
    info = json.loads((folder / 'ORIGEN.json').read_text())
    if info['version'] != record['version'] or info['sha256'] != record['sha256']:
        raise RuntimeError(f'{record["id"]}: versión o procedencia incorrecta')
    if not (folder / 'run.sh').is_file() or not os.access(folder / 'run.sh', os.X_OK):
        raise RuntimeError(f'{record["id"]}: falta lanzador real')
    exe = folder / info['executable']
    if not exe.is_file() or not os.access(exe, os.X_OK):
        raise RuntimeError(f'{record["id"]}: falta ejecutable de la release oficial')
    if record.get('format') == 'appimage':
        if not (folder / 'squashfs-root/AppRun').exists():
            raise RuntimeError(f'{record["id"]}: falta AppRun')
        if info.get('format') != 'appimage':
            raise RuntimeError(f'{record["id"]}: tipo de distribución incorrecto')
        if record['id'] == 'openomf' and not (folder / 'config-defaults/openomf.conf').is_file():
            raise RuntimeError('OpenOMF: falta el perfil de primera ejecución')
    print(f'[TCW] OK: {record["id"]} {record["version"]}')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['preparar', 'verificar'])
    args = ap.parse_args()
    if len(SPEC) != 3 or {x['id'] for x in SPEC} != {'taisei','opentyrian','openomf'}:
        raise RuntimeError('El catálogo de procedencias debe tener exactamente tres juegos')
    if args.action == 'preparar':
        TARGET.mkdir(parents=True, exist_ok=True)
        for r in SPEC:
            p = download(r)
            prepare_one(r, p)
    for r in SPEC:
        verify_one(r)
    print('[TCW] OPEN ARCADE: los 3 juegos deben estar integrados en la ISO.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError, tarfile.TarError) as err:
        print(f'ERROR: {err}', file=sys.stderr)
        raise SystemExit(1)
