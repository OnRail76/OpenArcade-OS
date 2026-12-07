"""Pruebas autónomas de integridad y empaquetado oficial, sin descargas.

No afirman que los tres binarios reales funcionen sobre la GPU del usuario.
"""
import hashlib
import importlib.util
import io
import json
import os
import stat
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('prep_open', ROOT/'PREPARAR_OPEN_ARCADE_OFICIAL.py')
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)

class TestOpenArcadeOfficial(unittest.TestCase):
    def test_manifest_pins_three_official_releases_and_checksums(self):
        data=json.loads((ROOT/'OPEN_ARCADE_RELEASES.json').read_text())
        self.assertEqual({d['id'] for d in data},{'opentyrian','taisei','openomf'})
        self.assertTrue(all(len(x['sha256'])==64 and x['url'].startswith('https://github.com/')
                            and x['url'].endswith(x['filename']) for x in data))

    def _archive(self, path, files):
        with tarfile.open(path,'w:gz') as t:
            for name,content,mode in files:
                b=content if isinstance(content,bytes) else content.encode()
                ti=tarfile.TarInfo(name)
                ti.size=len(b);ti.mode=mode
                t.addfile(ti,io.BytesIO(b))

    def test_archive_sha256_validation(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test';p.write_bytes(b'official-package')
            good=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertTrue(prep.check_hash(p,good))
            self.assertFalse(prep.check_hash(p,'0'*64))

    def test_three_bundle_extractions_and_run_scripts(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            with patch.object(prep,'TARGET',root/'bundles'):
                for id, exe in [('taisei','taisei'),('opentyrian','opentyrian'),('openomf','openomf')]:
                    archive=root/f'{id}.tar.gz'
                    data_name = 'assets/content.dat' if id != 'taisei' else 'assets/content.bin'
                    data_len = 31_000_000 if id=='taisei' else 700_000
                    files=[(f'pkg/bin/{exe}',b'#!/bin/sh\nexit 0\n'+b'#'*1500,0o755),
                           (f'pkg/{data_name}',b'Z'*data_len,0o644)]
                    self._archive(archive,files)
                    rec={'id':id,'name':id,'version':'test','url':'https://github.com/example',
                         'sha256':'a'*64,'executable':exe}
                    prep.prepare_one(rec,archive)
                    prep.verify_one(rec)
                    run=(root/'bundles'/id/'run.sh')
                    self.assertTrue(os.access(run,os.X_OK))
                    self.assertEqual(subprocess.run(['bash',str(run)],capture_output=True).returncode,0)
                    if id=='opentyrian':
                        self.assertIn('--data=',run.read_text())
                    if id=='openomf':
                        self.assertIn('OPENOMF_RESOURCE_PATH=',run.read_text())

    def test_no_global_video_override(self):
        s=(ROOT/'arcade/open_arcade/lanzar.sh').read_text()
        commands='\n'.join(l for l in s.splitlines() if not l.lstrip().startswith('#'))
        self.assertNotIn('xrandr ',commands)
        self.assertNotIn('video_driver',commands)
        self.assertIn('taisei|opentyrian|openomf',commands)  # releases oficiales conservadas

    def test_fail_closed_when_real_data_missing(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);archive=root/'bad.tar.gz'
            self._archive(archive,[('p/opentyrian',b'#!/bin/sh\n'+b'a'*1500,0o755)])
            with patch.object(prep,'TARGET',root/'bundles'):
                rec={'id':'opentyrian','name':'OpenTyrian','version':'test',
                     'url':'https://github.com/example','sha256':'b'*64,'executable':'opentyrian'}
                with self.assertRaises(RuntimeError):
                    prep.prepare_one(rec,archive)

if __name__=='__main__': unittest.main()
