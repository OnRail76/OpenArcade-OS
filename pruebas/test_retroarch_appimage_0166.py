"""Pruebas estaticas de la integracion de RetroArch AppImage 1.22.2."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class TestAppImageRetroArch(unittest.TestCase):
    def test_descarga_oficial_y_cache_reproducible(self):
        src=(ROOT/'PREPARAR_RETROARCH_APPIMAGE.sh').read_text()
        self.assertIn('https://buildbot.libretro.com/stable/${VERSION}/linux/x86_64/RetroArch.7z',src)
        self.assertIn('VERSION=1.22.2',src)
        self.assertIn('7z t "$CACHE"',src)
        self.assertIn('sha256sum "$DEST"',src)
        self.assertIn('RetroArch-${VERSION}-x86_64.AppImage',src)
        self.assertIn('mapfile -t entries',src)
        self.assertIn('ELF',src)
    def test_invocacion_en_build_antes_de_live_iso(self):
        builder=(ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text()
        self.assertLess(builder.index('bash PREPARAR_RETROARCH_APPIMAGE.sh'),builder.index('bash ./construir_iso.sh'))
        # Paquetes movidos al instalador APT recuperable: sigue exigiendo 7zip.
        self.assertIn('bash ./INSTALAR_DEPENDENCIAS_CONTENEDOR.sh', builder)
        self.assertIn('7zip', (ROOT/'INSTALAR_DEPENDENCIAS_CONTENEDOR.sh').read_text())
        iso=(ROOT/'construir_iso.sh').read_text()
        self.assertIn('retroarch/appimage/RetroArch-1.22.2-x86_64.AppImage',iso)
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn('test -x "$APPIMAGE"',hook)
        self.assertIn('--appimage-version',hook)
        packages=(ROOT/'debian/arcade.list.chroot').read_text()
        self.assertIn('libfuse2t64',packages)
        self.assertIn('fuse3',packages)
    def test_ejecutable_explicito_y_cores_conservados(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        self.assertIn('frontend.sh',launcher)
        self.assertIn('RetroArch-1.22.2-x86_64.AppImage',(ROOT/'arcade/retroarch/frontend.sh').read_text())
        self.assertIn('exec "$BIN" --verbose --config "$CFG" --libretro "$CORE" "$ROM"',launcher)
        self.assertIn('DEBIAN=',(ROOT/'arcade/retroarch/frontend.sh').read_text())
        for name in ('fuse_libretro.so','gambatte_libretro.so','atari800_libretro.so','gearsystem_libretro.so'):
            self.assertIn(name,launcher)
        self.assertIn('retroarch.log',launcher)
        # Ningún juego nativo debe invocar el frontend Libretro
        for game in ('contacto_2010','circo_dimensional_2'):
            self.assertNotIn('RetroArch', (ROOT/'arcade/games'/game/'start.sh').read_text())

if __name__=='__main__':
    unittest.main()
