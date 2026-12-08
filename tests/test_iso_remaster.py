"""Regresión estática para lectura de imágenes ISO.
No equivale a ejecutar xorriso ni a arrancar una ISO real.
"""
import unittest
import subprocess
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
S = (ROOT / 'scripts/remasterizar_en_ubuntu.sh').read_text()
class TestIsoReader(unittest.TestCase):
    def test_find_uses_xorriso_grammar(self):
        self.assertIn('-sh_style_result on -indev "$ORIG" -find /casper -type file -exec echo --', S)
        self.assertNotIn('-find /casper -type f -print', S)
    def test_failures_are_reported(self):
        self.assertIn('XORRISO_LECTURA.log', S)
        self.assertIn('cat "$PROJECT/dist/XORRISO_LECTURA.log" >&2', S)
        self.assertIn('ESTRUCTURA_LIVE.txt', S)
        self.assertIn('ESTRUCTURA_LIVE_RAW.txt', S)
        self.assertIn('xorriso -sh_style_result on -indev "$ORIG" -ls /casper', S)
    def test_quoted_paths_are_normalized(self):
        # Ensayo de la misma normalización sed empleada por el constructor.
        sample = "'/casper/minimal.squashfs'\n'/casper/minimal.standard.squashfs'\n"
        sed = ("sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' "
               "-e \"s/^'//\" -e \"s/'$//\" "
               "-e 's/^\"//' -e 's/\"$//' "
               "| grep -E '^/casper/[^/]+\\.squashfs$'")
        cmd = sed
        run = subprocess.run(['bash','-c',cmd],input=sample,capture_output=True,text=True)
        self.assertEqual(run.returncode,0,run.stderr)
        self.assertEqual(run.stdout.splitlines(),[
            '/casper/minimal.squashfs','/casper/minimal.standard.squashfs'])
    def test_boot_is_preserved(self):
        self.assertIn('-boot_image any replay', S)
        self.assertIn('SQUASHES', S)
        self.assertIn('-overwrite nondir', S)
        self.assertIn('ISO original', S)
if __name__ == '__main__': unittest.main()
