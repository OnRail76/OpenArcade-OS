import pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
SCRIPT=(ROOT/'scripts'/'remasterizar_en_ubuntu.sh').read_text(encoding='utf-8')

class TestPlymouthOpenArcade(unittest.TestCase):
    def test_theme_is_installed(self):
        self.assertIn('open-arcade-os.plymouth', SCRIPT)
        self.assertIn('open_arcade_os_boot_logo.png', SCRIPT)
    def test_theme_is_activated(self):
        self.assertTrue('plymouth-set-default-theme -R open-arcade-os' in SCRIPT or 'update-alternatives --set default.plymouth' in SCRIPT)

if __name__ == '__main__':
    unittest.main()
