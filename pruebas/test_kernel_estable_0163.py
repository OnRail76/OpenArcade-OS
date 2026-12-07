"""Asegura que 0.1.16.3 no vuelve a imponer un kernel de Backports.

Estas pruebas son estáticas: el arranque final requiere prueba de ISO en hardware.
"""
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class TestKernelEstable(unittest.TestCase):
    def test_metapaquete_oficial_incluido(self):
        paquetes=(ROOT/'debian/arcade.list.chroot').read_text()
        self.assertRegex(paquetes, r'(?m)^linux-image-amd64$')
        self.assertNotIn('linux-image-6.18',paquetes)

    def test_hook_verifica_kernel_estable(self):
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn('dpkg-query -W',hook)
        self.assertIn('linux-image-amd64',hook)
        self.assertIn("-name 'vmlinuz-*'",hook)
        self.assertNotIn('apt-get install',hook)
        self.assertNotIn('trixie-backports',hook)
        self.assertNotIn('KERNEL_618',hook)

    def test_constructor_excluye_backports_antiguo_incluso_al_superponer_parche(self):
        build=(ROOT/'construir_iso.sh').read_text()
        self.assertIn('rm -f -- config/includes.chroot/etc/apt/sources.list.d/tcw-backports.sources',build)
        self.assertNotIn("grep -Eq '6\\.18|vmlinuz'",build)
        self.assertIn("grep -Eq 'vmlinuz'",build)

    def test_ningun_backports_en_imagen_base(self):
        self.assertFalse((ROOT/'debian/includes.chroot/etc/apt/sources.list.d/tcw-backports.sources').exists())

    def test_inalterados_firmware_y_cabeceras_sdl(self):
        p=(ROOT/'debian/arcade.list.chroot').read_text()
        for name in ['firmware-amd-graphics','firmware-intel-graphics','xserver-xorg-video-nouveau']:
            self.assertRegex(p,rf'(?m)^{name}$')
        patch=(ROOT/'parches/forzar_fullscreen.py').read_text()
        self.assertIn('0x2FFF0000,0x2FFF0000,1280,720,0x4|0x1001);',patch)

if __name__=='__main__':unittest.main()
