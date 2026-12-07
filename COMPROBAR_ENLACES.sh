#!/usr/bin/env bash
# Comprobación EN LÍNEA opcional: no modifica carpetas ni sustituye versiones.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
python3 - "$ROOT/FUENTES_PINNED.json" <<'PY'
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

manifest = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
headers = {'User-Agent': 'TCW-Arcade-OS-version-check/0.1.12', 'Accept': 'application/vnd.github+json'}


def get_json(url):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.load(resp)

errors = []
for entry in manifest['repos']:
    repo = entry['full_name']
    api = f'https://api.github.com/repos/{repo}'
    try:
        release = get_json(f'{api}/releases/latest')
        latest = release.get('tag_name')
        if latest != entry['tag']:
            errors.append(f'{repo}: la última release ahora es {latest}, el constructor usa {entry["tag"]}; revisar parches y hashes.')
        by_name = {asset['name']: asset for asset in release.get('assets', [])}
        cover = by_name.get(entry['cover'])
        if not cover:
            errors.append(f'{repo}: falta la carátula {entry["cover"]} en la última release.')
        elif cover.get('digest') != 'sha256:' + entry['cover_sha256']:
            errors.append(f'{repo}: cambió el hash de la carátula {entry["cover"]}.')
        ref = get_json(f'{api}/git/ref/tags/{entry["tag"]}')
        obj = ref.get('object', {})
        if obj.get('type') != 'commit':
            errors.append(f'{repo}: no se pudo leer el commit de la etiqueta.')
        elif 'logo_git_blob_sha' not in entry and obj.get('sha') != entry['commit']:
            errors.append(f'{repo}: la etiqueta ha cambiado; revisar antes de construir.')
        elif 'logo_git_blob_sha' in entry:
            # Contacto usa el commit POSTERIOR a v1.3 donde se corrigió el logo de juego.
            fixed = get_json(f'{api}/commits/{entry["commit"]}')
            trees = get_json(f'{api}/contents/assets/CONTACTO_2010_LOGO_JUEGO.png?ref={entry["commit"]}')
            if fixed.get('sha') != entry['commit'] or trees.get('sha') != entry['logo_git_blob_sha']:
                errors.append(f'{repo}: commit o logo corregido no coinciden.')
        print(f'{repo}: última release {latest}; carátula y etiqueta comprobadas en GitHub')
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as exc:
        errors.append(f'{repo}: no se pudo consultar GitHub: {exc}')
if errors:
    for message in errors:
        print('ERROR:', message, file=sys.stderr)
    sys.exit(1)
print('OK: releases comprobadas; CONTACTO utiliza además un commit posterior con logo legible.')
PY
