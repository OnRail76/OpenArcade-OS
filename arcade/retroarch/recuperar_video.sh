#!/usr/bin/env bash
# Recupera solo la salida global OpenGL. Conserva los demás ajustes de RetroArch.
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
CFG="$(bash "$ROOT/retroarch/perfil_global.sh")"
python3 - "$CFG" <<'PY'
import os, pathlib, re, sys, tempfile
p=pathlib.Path(sys.argv[1]); original=p.read_text(encoding='utf-8')
backup=p.with_name('retroarch.cfg.pre-recuperacion')
backup.write_text(original, encoding='utf-8')
# Eliminar TODAS las opciones video_driver para evitar valores repetidos.
lines=[l for l in original.splitlines() if not re.match(r'^\s*video_driver\s*=',l)]
lines.append('video_driver = "gl"')
with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=p.parent,prefix='.retroarch-repair-',delete=False) as f:
    f.write('\n'.join(lines)+'\n'); name=f.name
os.chmod(name,0o600); os.replace(name,p)
print('Vídeo global RetroArch restaurado a GL; copia previa:', backup)
PY
