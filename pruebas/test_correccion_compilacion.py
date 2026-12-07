import pathlib
import re
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
class TestCorreccionHookCompilacion(unittest.TestCase):
    def test_no_autocopia_install_en_hook(self):
        texto=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertNotIn('install -m 0755 /usr/local/bin/tcw-arcade-autostart /usr/local/bin/tcw-arcade-autostart',texto)
        self.assertIn('chmod 0755 /usr/local/bin/tcw-arcade-autostart',texto)
        self.assertTrue((ROOT/'debian/includes.chroot/usr/local/bin/tcw-arcade-autostart').is_file())
    def test_reutilizacion_respetuosa(self):
        texto=(ROOT/'construir_iso.sh').read_text()
        self.assertIn('lb clean',texto)
        self.assertNotIn('rm -rf "$BUILD', texto.split('lb config')[0])
        self.assertIn('lb clean ||', texto)
        self.assertIn('TCW-Arcade-OS-0.1.16.19-amd64.hybrid.iso',texto)
    def test_constructor_no_bloquea_reintentos(self):
        texto=(ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text()
        self.assertNotIn('ERROR: hay una construcción anterior',texto)
        self.assertIn('bash ./construir_iso.sh', texto)
if __name__=='__main__': unittest.main()
