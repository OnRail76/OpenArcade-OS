import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'resources/arcade'))
import launch
G={g['id']:g for g in json.loads((ROOT/'resources/arcade/catalog.json').read_text())}
class LibreQuakeR19(unittest.TestCase):
 def test_no_retroarch(self):
  cmd,_=launch.command(G['open_librequake'])
  self.assertIn('quakespasm',cmd[0]);self.assertIn('-basedir',cmd)
  self.assertNotIn('retroarch',' '.join(cmd));self.assertNotIn('tyrquake',' '.join(cmd))
 def test_ubuntu_package_installed(self):
  script=(ROOT/'scripts/remasterizar_en_ubuntu.sh').read_text()
  self.assertIn('powermanga quakespasm',script)
  self.assertEqual(launch.SYSTEM_DEB['open_librequake'],'quakespasm')
 def test_finds_nested_id1(self):
  with tempfile.TemporaryDirectory() as t:
   old=launch.BASE
   try:
    launch.BASE=Path(t)
    folder=Path(t)/'open_arcade/librequake/LibreQuake_v009'
    (folder/'id1').mkdir(parents=True)
    (folder/'id1/pak0.pak').write_bytes(b'PACK'+b'x'*1000)
    (folder/'id1/pak1.pak').write_bytes(b'PACK'+b'x'*1000)
    cmd,cwd=launch.command(G['open_librequake'])
    self.assertEqual(cmd[-1],str(folder))
    self.assertEqual(cwd,folder)
   finally:launch.BASE=old
 def test_no_required_tyrquake_core(self):
  s=(ROOT/'scripts/obtener_recursos.py').read_text()
  self.assertNotIn("'prboom','tyrquake']",s)
if __name__=='__main__':unittest.main()
