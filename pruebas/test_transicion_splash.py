import pathlib
import unittest
import struct

ROOT = pathlib.Path(__file__).resolve().parents[1]
INC = ROOT / 'debian/includes.chroot'
THEME = INC / 'usr/share/plymouth/themes/tcw-arcade'

class TestTransicionSplash(unittest.TestCase):
    def test_quiet_live_and_installed(self):
        live = (ROOT / 'construir_iso.sh').read_text()
        installed = (INC / 'etc/default/grub.d/80-tcw-splash.cfg').read_text()
        for options in (live, installed):
            for token in ('quiet splash','systemd.show_status=false',
                          'rd.systemd.show_status=false','udev.log_level=0',
                          'vt.global_cursor_default=0'):
                self.assertIn(token,options)

    def test_releases_plymouth_before_x11_and_does_not_mask_wait(self):
        p = INC / 'etc/systemd/system/plymouth-quit.service.d/tcw-handoff.conf'
        override = p.read_text()
        self.assertIn('TCW_BOOT_HANDOFF', override)
        self.assertIn('ExecStart=-/usr/bin/plymouth quit', override)
        self.assertNotIn('--retain-splash', override)
        self.assertNotIn('mask', override.split('[Service]',1)[1])

    def test_end_bar_only_on_handoff(self):
        scr = (THEME / 'tcw-arcade.script').read_text()
        self.assertIn('fraction = Math.Clamp(fraction, 0, 0.98)', scr)
        self.assertIn('if (msg == "TCW_BOOT_HANDOFF")', scr)
        self.assertIn('paint_progress(1.0)', scr)

    def test_image_bridge_pixel_composition(self):
        complete = (THEME / 'splash-complete.png').read_bytes()
        self.assertTrue(complete.startswith(b'\x89PNG\r\n\x1a\n'))
        self.assertEqual(struct.unpack('>II', complete[16:24]), (1920,1080))
        self.assertGreater(len(complete), 100000)

    def test_x11_bridge_before_selector(self):
        s = (INC / 'usr/local/bin/tcw-arcade-session').read_text()
        self.assertLess(s.index('feh --no-fehbg'),s.index('/usr/bin/python3 /opt/tcw-arcade-os/selector.py'))
        self.assertIn('feh', (ROOT / 'debian/arcade.list.chroot').read_text().splitlines())
        self.assertIn('fgconsole',s)
        self.assertIn('xprop -root',s)
        selector=(ROOT / 'arcade/selector.py').read_text()
        self.assertIn('TCW_VIDEO primera imagen enviada',selector)
        self.assertIn('TCW_VIDEO ventana=',selector)

if __name__ == '__main__': unittest.main()
