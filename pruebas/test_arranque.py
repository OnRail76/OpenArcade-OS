import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class ArranqueTest(unittest.TestCase):
    def test_constructor_sin_riesgo_en_vm(self):
        s=(ROOT/'PROBAR_ISO_EN_QEMU.sh').read_text()
        self.assertIn('-net none', s)
        self.assertNotIn(' -drive ',s)
        self.assertNotIn(' -hda ',s)
    def test_registro_selector(self):
        s=(ROOT/'debian/includes.chroot/usr/local/bin/tcw-arcade-session').read_text()
        self.assertIn('selector.log', s)
        self.assertIn('selector.py', s)
    def test_diagnostico_incluido(self):
        self.assertTrue((ROOT/'debian/includes.chroot/usr/local/bin/tcw-diagnostico').is_file())
