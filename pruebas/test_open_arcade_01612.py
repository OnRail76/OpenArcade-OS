"""Regresión 0.1.16.12: AppImage oficial extraída, sin FUSE en la ISO.

Se utiliza una AppImage sintética para probar el empaquetador, no se finge
que el juego real haya arrancado ni que la GPU haya sido comprobada.
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('prep01612', ROOT/'PREPARAR_OPEN_ARCADE_OFICIAL.py')
prep=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)

class TestAppImageOpenOMF(unittest.TestCase):
    def test_github_release_pinned(self):
        games=json.loads((ROOT/'OPEN_ARCADE_RELEASES.json').read_text())
        self.assertEqual(len(games),3)
        rec=next(x for x in games if x['id']=='openomf')
        self.assertEqual(rec['format'],'appimage')
        self.assertEqual(rec['version'],'0.8.6')
        self.assertTrue(rec['url'].startswith('https://github.com/omf2097/openomf/releases/download/0.8.6/'))
        self.assertEqual(rec['sha256'],'1b57f564b2823dad0c5bdcb6c09dd5e57d286c8afa9ba99a351bf0b3939f56df')
        self.assertNotIn('openomf_0.8.6_linux_amd64.tar.gz',rec['url'])

    def _fake_image(self,p,malformed=False):
        code='''#!/bin/sh
set -eu
[ "$1" = --appimage-extract ] || exit 8
mkdir -p squashfs-root/usr/bin squashfs-root/usr/share/games/openomf/resources
printf '#!/bin/sh\\n[ -n "$OPENOMF_RESOURCE_PATH" ] && [ -d "$OPENOMF_STATE_PATH" ] && [ -d "$OPENOMF_CONFIG_PATH" ]\\n' > squashfs-root/AppRun
chmod +x squashfs-root/AppRun
printf '#!/bin/sh\\nexit 0\\n' > squashfs-root/usr/bin/openomf
printf '%s' 'X' | dd of=squashfs-root/usr/bin/openomf bs=1 seek=2000 conv=notrunc 2>/dev/null
chmod +x squashfs-root/usr/bin/openomf
'''
        if not malformed:
            code += "dd if=/dev/zero of=squashfs-root/usr/share/games/openomf/resources/ARENA.DAT bs=1024 count=700 2>/dev/null\n"
        p.write_text(code)
        p.chmod(0o755)
        return hashlib.sha256(p.read_bytes()).hexdigest()

    def test_extracts_appimage_and_launches_through_apprun(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            archive=base/'openomf.AppImage'
            sha=self._fake_image(archive)
            rec={'id':'openomf','name':'OpenOMF','version':'test','format':'appimage',
                 'url':'https://github.com/omf2097/openomf','filename':archive.name,
                 'sha256':sha,'executable':'openomf'}
            with patch.object(prep,'TARGET',base/'bundles'):
                prep.prepare_one(rec,archive)
                prep.verify_one(rec)
                script=base/'bundles/openomf/run.sh'
                self.assertIn('AppRun',script.read_text())
                self.assertNotIn('appimage-extract',script.read_text())
                self.assertTrue((base/'bundles/openomf/squashfs-root/AppRun').exists())
                env={**os.environ,'HOME':str(base), 'XDG_CONFIG_HOME':str(base/'cfg'),
                     'XDG_STATE_HOME':str(base/'state')}
                result=subprocess.run(['bash',str(script)],env=env,capture_output=True,text=True,timeout=8)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertTrue((base/'cfg/openomf').is_dir())

    def test_invalid_sha_and_missing_resources_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            archive=base/'bad.AppImage';sha=self._fake_image(archive,malformed=True)
            rec={'id':'openomf','name':'OpenOMF','version':'test','format':'appimage',
                 'url':'https://github.com/omf2097/openomf','sha256':sha,'executable':'openomf'}
            with patch.object(prep,'TARGET',base/'bundles'):
                with self.assertRaisesRegex(RuntimeError,'recursos|datos'):
                    prep.prepare_one(rec,archive)
                rec['sha256']='0'*64
                with self.assertRaisesRegex(RuntimeError,'SHA-256'):
                    prep.prepare_one(rec,archive)

    def test_iso_hook_checks_glibc_as_well_as_missing_libraries(self):
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn("version .+ not found",hook)
        self.assertIn('squashfs-root',hook)
        self.assertIn('LD_LIBRARY_PATH',hook)
        self.assertIn('AppRun',hook)

if __name__=='__main__':
    unittest.main()
