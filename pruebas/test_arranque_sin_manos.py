import pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
INC=ROOT/'debian/includes.chroot'
class TestArranqueSinManos(unittest.TestCase):
 def test_systemd_starts_without_getty_login(self):
  unit=(INC/'etc/systemd/system/tcw-arcade-kiosk.service').read_text()
  for token in ('User=arcade','PAMName=login','TTYPath=/dev/tty1','StandardInput=tty',
                'StandardOutput=journal','ExecStart=/usr/local/bin/tcw-arcade-autostart',
                'Restart=always','Conflicts=getty@tty1.service'):
   self.assertIn(token,unit)
  hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
  self.assertIn('systemctl mask getty@tty1.service',hook)
  self.assertIn('systemctl enable tcw-arcade-kiosk.service',hook)
  self.assertFalse((INC/'etc/systemd/system/getty@tty1.service.d/override.conf').exists())
 def test_supervisor_never_writes_visible_tty(self):
  s=(INC/'usr/local/bin/tcw-arcade-autostart').read_text()
  for token in ('while :; do','startx /usr/local/bin/tcw-arcade-session','arranque.log','sleep 4'):
   self.assertIn(token,s)
  self.assertNotIn('> /dev/tty1',s)
 def test_diagnostic_only_on_tty3(self):
  p=INC/'etc/systemd/system/getty@tty3.service.d/override.conf'
  self.assertIn('--autologin arcade',p.read_text())
  self.assertIn('systemctl enable getty@tty3.service',(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text())
 def test_pygame_and_xorg_required(self):
  s=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
  self.assertIn('command -v Xorg',s)
  self.assertIn('import pygame',s)
 def test_xserver_wrapper_packages(self):
  pkgs=(ROOT/'debian/arcade.list.chroot').read_text().splitlines()
  self.assertTrue(set(('xauth','xserver-xorg-legacy','dbus-x11')) <= set(pkgs))
if __name__=='__main__': unittest.main()
