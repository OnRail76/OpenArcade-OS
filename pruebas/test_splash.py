#!/usr/bin/env python3
from pathlib import Path
import struct
ROOT = Path(__file__).resolve().parents[1]
theme = ROOT/'debian/includes.chroot/usr/share/plymouth/themes/tcw-arcade'
files = ['splash.png','progress-fill.png','tcw-arcade.script','tcw-arcade.plymouth']
for name in files:
    path=theme/name
    assert path.is_file() and path.stat().st_size > 10, f"Missing splash: {path}"
for name in ['splash.png','progress-fill.png']:
    data=(theme/name).read_bytes()[:24]
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
assert struct.unpack('>II',(theme/'splash.png').read_bytes()[16:24]) == (1920,1080)
script=(theme/'tcw-arcade.script').read_text()
assert 'Plymouth.SetBootProgressFunction' in script
assert 'Plymouth.SetDisplayPasswordFunction' in script
assert 'progress_original.Scale' in script
assert 'plymouth' in (ROOT/'debian/arcade.list.chroot').read_text().splitlines()
assert 'quiet splash' in (ROOT/'construir_iso.sh').read_text()
assert 'plymouth-set-default-theme tcw-arcade' in (ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
print('OK: archivos PNG, tema Plymouth, scripts de inicio y build integrados.')
