"""Regresión OpenOMF 0.1.16.14: migración VSync por juego sin tocar RA.

Simula la AppImage de origen exclusivamente para probar el lanzador generado.
No equivale a ejecutar OpenOMF auténtico con GPU.
"""
import hashlib
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('openomf_vsync_build',ROOT/'PREPARAR_OPEN_ARCADE_OFICIAL.py')
prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)


class TestOpenOMFVsync(unittest.TestCase):
    def make_runner(self,base):
        appimage=base/'OpenOMF-test.AppImage'
        appimage.write_text('''#!/bin/sh
set -eu
[ "$1" = --appimage-extract ] || exit 3
mkdir -p squashfs-root/usr/bin squashfs-root/usr/share/games/openomf/resources
printf '#!/bin/sh\\nexit 0\\n' > squashfs-root/AppRun
chmod +x squashfs-root/AppRun
printf '#!/bin/sh\\nexit 0\\n' > squashfs-root/usr/bin/openomf
truncate -s 2048 squashfs-root/usr/bin/openomf
chmod +x squashfs-root/usr/bin/openomf
truncate -s 700000 squashfs-root/usr/share/games/openomf/resources/ARENA.DAT
''')
        appimage.chmod(0o755)
        record={'id':'openomf','name':'OpenOMF','version':'test','format':'appimage',
                'url':'https://github.com/omf2097/openomf',
                'sha256':hashlib.sha256(appimage.read_bytes()).hexdigest(),
                'executable':'openomf'}
        with patch.object(prep,'TARGET',base/'bundles'):
            prep.prepare_one(record,appimage)
        return base/'bundles/openomf/run.sh'

    def run_game(self,run,home):
        env={**os.environ,'HOME':str(home),'XDG_CONFIG_HOME':str(home/'.config'),
             'XDG_STATE_HOME':str(home/'.local/state')}
        p=subprocess.run(['bash',str(run)],capture_output=True,text=True,env=env,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr)
        return home/'.config/openomf/openomf.conf'

    def test_preset_first_install_vsync_off(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);run=self.make_runner(base)
            cfg=self.run_game(run,base/'home')
            self.assertIn('vsync = false',cfg.read_text())
            self.assertIn('fullscreen = true',cfg.read_text())
            self.assertIn('fb_scale = 4',cfg.read_text())
            self.assertTrue((cfg.parent/'.tcw-vsync-off-01614').exists())

    def test_upgrade_vsync_on_to_off_preserves_other_options(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);run=self.make_runner(base)
            home=base/'home';cfg=home/'.config/openomf/openomf.conf';cfg.parent.mkdir(parents=True)
            cfg.write_text('renderer = "OpenGL3"\nvsync = true\nfullscreen = true\nfb_scale = 2\n')
            self.run_game(run,home)
            self.assertEqual(cfg.read_text(),'renderer = "OpenGL3"\nvsync = false\nfullscreen = true\nfb_scale = 2\n')
            # User's later preferences remain theirs; no recurring enforcement.
            cfg.write_text('vsync = true\nfullscreen = false\n')
            self.run_game(run,home)
            self.assertEqual(cfg.read_text(),'vsync = true\nfullscreen = false\n')

    def test_no_global_changes(self):
        source=(ROOT/'PREPARAR_OPEN_ARCADE_OFICIAL.py').read_text()
        self.assertIn('vsync',source)
        self.assertNotIn('xrandr',source)
        self.assertNotIn('retroarch.cfg',source)

if __name__=='__main__':unittest.main()
