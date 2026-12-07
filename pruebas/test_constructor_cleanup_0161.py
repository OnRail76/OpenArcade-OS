"""Regression test: Bazzite cleanup must not chown yet-unbuilt native runtimes."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'CONSTRUIR_EN_BAZZITE.sh'

class TestConstructorCleanup0161(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SCRIPT.read_text(encoding='utf-8')

    def test_cleanup_only_existing_files_and_does_not_mask_failure(self):
        match = re.search(r'(?ms)^fix_output_owner\(\) \{\n.*?^\}\n', self.source)
        self.assertIsNotNone(match)
        function = match.group(0)
        with tempfile.TemporaryDirectory(prefix='tcw0161-') as tmp:
            root = Path(tmp)
            (root/'dist').mkdir()
            (root/'arcade/covers').mkdir(parents=True)
            # The two runtime paths and VERSIONES_NATIVAS.txt are intentionally absent.
            shell = '''
set -Eeuo pipefail
ROOT=%s
sudo() {
  if [[ "$1" != '-n' || "$2" != 'chown' ]]; then
    echo 'Unexpected sudo command' >&2; return 4
  fi
  shift 5
  for arg in "$@"; do
    if [[ ! -e "$arg" ]]; then
      echo "chown: missing file: $arg" >&2
      return 3
    fi
  done
  return 0
}
%s
trap fix_output_owner EXIT
exit 17
''' % (str(root), function)
            p=subprocess.run(['bash','-c',shell],capture_output=True,text=True)
            self.assertEqual(p.returncode,17,p.stderr)
            self.assertNotIn('chown: missing file:',p.stderr)
            self.assertIn('código 17',p.stderr)

    def test_build_failure_log_and_stage_labels(self):
        for value in ('CONSTRUCCION_PODMAN.log','2>&1 | tee "$LOG"',
                      'STAGE=nativos_contacto_circo','STAGE=nucleo_fuse',
                      'STAGE=live_build_iso','if sudo podman run'):
            self.assertIn(value,self.source)
        self.assertIn('sudo -n chown -R',self.source)
        self.assertIn('[[ -e "$path" && ! -L "$path" ]]',self.source)

    def test_source_pack_has_no_pretend_runtime(self):
        for rel in ('arcade/games/contacto_2010/runtime',
                    'arcade/games/circo_dimensional_2/runtime',
                    'arcade/VERSIONES_NATIVAS.txt'):
            self.assertFalse((ROOT/rel).exists())
        self.assertIn('mkdir -p "$CONTACTO" "$CIRCO"',
                      (ROOT/'PREPARAR_NATIVOS_FULLSCREEN.sh').read_text())

if __name__ == '__main__':
    unittest.main()
