"""Regresión de fallo real live-build 29/11/2026: OpenOMF libgpg-error.so.0.

Pruebas estáticas de receta/hook; requieren construcción para probar el chroot real.
"""
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class TestDependenciaOpenOMF(unittest.TestCase):
    def test_libgpg_error_instalada_expresamente_desde_debian(self):
        packages=(ROOT/'debian/arcade.list.chroot').read_text().splitlines()
        names=[line.strip() for line in packages if line.strip() and not line.lstrip().startswith('#')]
        self.assertEqual(names.count('libgpg-error0'),1)

    def test_hook_comprueba_dependencia_y_rechaza_enlaces_rotos(self):
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn('if [ ! -r /usr/lib/x86_64-linux-gnu/libgpg-error.so.0 ]; then',hook)
        self.assertIn('falta libgpg-error0 (libgpg-error.so.0)',hook)
        self.assertIn('ldd "$realexe"',hook)
        self.assertIn("grep -Eq 'not found|version .+ not found'",hook)
        self.assertIn('squashfs-root',hook)

    def test_openomf_sigue_usando_appimage_y_config_vsync_false(self):
        games=(ROOT/'OPEN_ARCADE_RELEASES.json').read_text()
        self.assertIn('"id": "openomf"',games)
        conf=(ROOT/'arcade/open_arcade/config/openomf.conf').read_text()
        self.assertIn('vsync=false',conf.replace(' ',''))

if __name__=='__main__':
    unittest.main()
