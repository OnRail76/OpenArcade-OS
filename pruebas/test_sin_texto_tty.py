import pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
INC=ROOT/'debian/includes.chroot'
class TestSinTextoTTY(unittest.TestCase):
 def test_no_login_shell_autoexec(self):
  self.assertFalse((INC/'etc/profile.d/tcw-kiosk.sh').exists())
  self.assertFalse((ROOT/'arcade/config/profile-arcade.sh').exists())
  hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
  self.assertNotIn('install -m 0644 /opt/tcw-arcade-os/config/profile-arcade.sh',hook)
 def test_recovery_and_logs(self):
  auto=(INC/'usr/local/bin/tcw-arcade-autostart').read_text()
  self.assertNotIn('> /dev/tty1',auto)
  self.assertIn('exec >>"$LOG" 2>&1',auto)
  unit=(INC/'etc/systemd/system/tcw-arcade-kiosk.service').read_text()
  self.assertIn('StandardError=journal',unit)
  self.assertIn('TTYVTDisallocate=no',unit)
 def test_plymouth_released(self):
  handoff=(INC/'etc/systemd/system/plymouth-quit.service.d/tcw-handoff.conf').read_text()
  self.assertIn('ExecStart=-/usr/bin/plymouth quit',handoff)
  self.assertNotIn('--retain-splash',handoff)
if __name__=='__main__': unittest.main()
