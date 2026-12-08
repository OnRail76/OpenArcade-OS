from pathlib import Path
import subprocess, tempfile, unittest, os

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/normalizar_apt_live.sh'

class AptChrootTests(unittest.TestCase):
    def make_root(self, top, codename='resolute'):
        root=top/'rootfs'; a=root/'etc/apt/sources.list.d'; a.mkdir(parents=True)
        (root/'etc/os-release').write_text('ID=ubuntu\nVERSION_CODENAME='+codename+'\n')
        key=root/'usr/share/keyrings/ubuntu-archive-keyring.gpg'; key.parent.mkdir(parents=True);key.write_bytes(b'fake_test_key')
        partial=root/'var/lib/apt/lists/partial';partial.mkdir(parents=True)
        (root/'var/lib/apt/lists/old').write_text('stale cdrom metadata')
        return root, a

    def run_script(self,root,top):
        return subprocess.run(['bash',str(SCRIPT),str(root),str(top/'backups')],capture_output=True,text=True)

    def test_cdrom_deb822_and_legacy_removed(self):
        with tempfile.TemporaryDirectory() as d:
            top=Path(d);root,a=self.make_root(top)
            (a/'cdrom.sources').write_text('Types: deb\nURIs: file:/cdrom\nSuites: resolute\n')
            (a/'ubuntu.sources').write_text('Types: deb\nURIs: http://old.mirror/ubuntu\n')
            (root/'etc/apt/sources.list').write_text('deb cdrom:[Installer]/ resolute main\n')
            r=self.run_script(root,top)
            self.assertEqual(r.returncode,0,r.stderr)
            active=(a/'ubuntu.sources').read_text()
            self.assertIn('security.ubuntu.com/ubuntu',active)
            self.assertIn('Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg',active)
            self.assertNotIn('file:/cdrom',active)
            self.assertFalse((a/'cdrom.sources').exists())
            self.assertFalse((root/'etc/apt/sources.list').exists())
            self.assertTrue((top/'backups/sources.list.d/cdrom.sources').exists())
            self.assertTrue((top/'backups/sources.list').exists())
            self.assertFalse((root/'var/lib/apt/lists/old').exists())

    def test_ubuntu_cdrom_filename_variant(self):
        with tempfile.TemporaryDirectory() as d:
            top=Path(d);root,a=self.make_root(top)
            (a/'ubuntu-cdrom.sources').write_text('URIs: file:/cdrom\n')
            r=self.run_script(root,top)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertFalse((a/'ubuntu-cdrom.sources').exists())

    def test_reject_wrong_codename_without_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            top=Path(d);root,a=self.make_root(top,'noble')
            (a/'cdrom.sources').write_text('URIs: file:/cdrom\n')
            r=self.run_script(root,top)
            self.assertNotEqual(r.returncode,0)
            self.assertTrue((a/'cdrom.sources').exists())

    def test_reject_missing_key_without_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            top=Path(d);root,a=self.make_root(top)
            (root/'usr/share/keyrings/ubuntu-archive-keyring.gpg').unlink()
            (a/'cdrom.sources').write_text('URIs: file:/cdrom\n')
            r=self.run_script(root,top)
            self.assertNotEqual(r.returncode,0)
            self.assertTrue((a/'cdrom.sources').exists())

if __name__ == '__main__':unittest.main()
