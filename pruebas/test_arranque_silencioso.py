import pathlib, unittest, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
class TestArranqueSilencioso(unittest.TestCase):
 def test_live_and_installed_silence(self):
  for name in ('construir_iso.sh','debian/includes.chroot/etc/default/grub.d/80-tcw-splash.cfg'):
   s=(ROOT/name).read_text()
   for token in ('quiet','splash','loglevel=0','systemd.show_status=false','rd.systemd.show_status=false','rd.udev.log_level=0','udev.log_level=0','vt.global_cursor_default=0'):
    self.assertIn(token,s,(name,token))
 def test_sysctl_and_journal(self):
  s=(ROOT/'debian/includes.chroot/etc/sysctl.d/90-tcw-console-silent.conf').read_text()
  self.assertIn('kernel.printk = 0 4 1 7',s)
  s=(ROOT/'debian/includes.chroot/etc/systemd/journald.conf.d/90-tcw-diagnostics.conf').read_text()
  for k in ('ForwardToConsole=no','ForwardToKMsg=no','ForwardToWall=no'):
   self.assertIn(k,s)
  self.assertIn('Storage=auto',s)
if __name__=='__main__':unittest.main()
