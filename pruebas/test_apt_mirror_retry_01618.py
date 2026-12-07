"""Regresión de mirror desincronizado en Bazzite/Podman el 29/11/2026.
No se usa Internet ni se modifica el APT real: prueba con apt-get simulado.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / 'INSTALAR_DEPENDENCIAS_CONTENEDOR.sh'

FAKE_APT = '''#!/usr/bin/env python3
import os, sys
from pathlib import Path
log = Path(os.environ['TCW_TEST_APT_LOG'])
with log.open('a') as f: f.write(' '.join(sys.argv[1:]) + '\\n')
op = sys.argv[1]
number = sum(1 for line in log.read_text().splitlines() if line.startswith(op + ' '))
limit = int(os.environ.get('TCW_TEST_FAIL_INSTALL', '0')) if op == 'install' else int(os.environ.get('TCW_TEST_FAIL_UPDATE', '0'))
if number <= limit:
    print('File has unexpected size (208756 != 164240). Mirror sync in progress?', file=sys.stderr)
    sys.exit(100)
'''

class TestReintentosAPT(unittest.TestCase):
    def run_case(self, fail_install=0, fail_update=0):
        with tempfile.TemporaryDirectory() as work:
            base = Path(work)
            bin_dir = base / 'bin'
            bin_dir.mkdir()
            fake = bin_dir / 'apt-get'
            fake.write_text(FAKE_APT)
            fake.chmod(0o755)
            lists = base / 'lists'
            partial = base / 'partial'
            lists.mkdir(); partial.mkdir()
            (lists / 'Packages').write_text('stale')
            (partial / 'libburn4t64.partial').write_text('partial')
            saved = base / 'descargas_verificadas'
            saved.mkdir()
            (saved / 'juego.tap').write_bytes(b'correct game data')
            log = base / 'apt_calls.log'
            env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}',
                       TCW_APT_TEST_MODE='1', TCW_APT_RETRY_WAIT='0',
                       TCW_APT_LISTS_DIR=str(lists), TCW_APT_PARTIAL_DIR=str(partial),
                       TCW_TEST_APT_LOG=str(log), TCW_TEST_FAIL_INSTALL=str(fail_install),
                       TCW_TEST_FAIL_UPDATE=str(fail_update))
            result = subprocess.run(['bash', str(INSTALLER)], env=env, text=True,
                                    capture_output=True, timeout=15)
            calls = log.read_text().splitlines()
            return result, calls, (lists / 'Packages').exists(), (partial / 'libburn4t64.partial').exists(), (saved / 'juego.tap').read_bytes()

    def test_instalacion_directa(self):
        result, calls, *_ = self.run_case()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([x.split()[0] for x in calls], ['update', 'install'])

    def test_error_de_mirror_se_recupera_tras_renovar_indices(self):
        result, calls, stale, partial, data = self.run_case(fail_install=1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([x.split()[0] for x in calls], ['update', 'install', 'update', 'install'])
        self.assertFalse(stale)
        self.assertFalse(partial)
        self.assertEqual(data, b'correct game data')

    def test_actualizacion_fallida_tambien_se_reintenta(self):
        result, calls, *_ = self.run_case(fail_update=1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([x.split()[0] for x in calls], ['update', 'update', 'install'])

    def test_fallo_persistente_no_se_oculta(self):
        result, calls, *_ = self.run_case(fail_install=4)
        self.assertEqual(result.returncode, 100)
        self.assertEqual([x.split()[0] for x in calls], ['update', 'install'] * 3)
        self.assertIn('sigue fallando tras 3 intentos', result.stderr)

    def test_integridad_y_configuracion_anterior_conservadas(self):
        text = INSTALLER.read_text()
        for forbidden in ('--allow-unauthenticated', '--force-yes', 'AllowInsecureRepositories=true', 'Verify-Peer=false', 'Check-Valid-Until=false'):
            self.assertNotIn(forbidden, text)
        builder = (ROOT / 'CONSTRUIR_EN_BAZZITE.sh').read_text()
        self.assertIn('STAGE=instalacion_dependencias', builder)
        self.assertIn('bash ./INSTALAR_DEPENDENCIAS_CONTENEDOR.sh', builder)
        self.assertIn('STAGE=live_build_iso', builder)
        self.assertIn('bash ./construir_iso.sh', builder)
        self.assertIn('INSTALAR_DEPENDENCIAS_CONTENEDOR.sh', (ROOT / 'validar.sh').read_text())

if __name__ == '__main__':
    unittest.main()
