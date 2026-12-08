#!/usr/bin/env python3
import json,sys,unittest, tempfile,zipfile,stat,struct
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'resources/arcade'))
sys.path.insert(0,str(BASE/'scripts'))
from launch import command,SYSTEM_PKG,SYSTEM_DEB
from obtener_recursos import safe_unpack, reparar_ejecutables_nzp
CAT={g['id']:g for g in json.loads((BASE/'resources/arcade/catalog.json').read_text())}
class R16Regression(unittest.TestCase):
 def test_packages_have_explicit_games_paths(self):
  expected={'open_supertux':'/usr/games/supertux2',
            'open_frozen_bubble':'/usr/games/frozen-bubble',
            'open_powermanga':'/usr/games/powermanga'}
  for id,path in expected.items():
   self.assertEqual(command(CAT[id])[0][0],path)
   self.assertIn(id,SYSTEM_DEB)
 def test_old_supertux_alias_rejected(self):
  self.assertNotEqual(command(CAT['open_supertux'])[0][0],'supertux')
 def test_zip_elf_can_lack_executable_bit(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);arc=root/'nzp.zip';dest=root/'nzp'
   with zipfile.ZipFile(arc,'w') as z:
    e=zipfile.ZipInfo('linux/nzp');e.external_attr=0o100644<<16
    z.writestr(e,b'\x7fELF\x02'+b'\x00'*13+b'\x3e\x00'+b'\x00'*40)
    z.writestr('progs.dat',b'datos')
   safe_unpack(arc,dest)
   self.assertFalse(dest.joinpath('linux/nzp').stat().st_mode&stat.S_IXUSR)
   reparados=reparar_ejecutables_nzp(dest)
   self.assertEqual(reparados,['linux/nzp'])
   self.assertTrue(dest.joinpath('linux/nzp').stat().st_mode&stat.S_IXUSR)
   self.assertFalse(dest.joinpath('progs.dat').stat().st_mode&stat.S_IXUSR)
 def test_runtime_audit_handles_scripts(self):
  s=(BASE/'resources/arcade/auditoria_runtime.py').read_text()
  self.assertIn("id in SYSTEM_PKG",s)
  self.assertIn("header.startswith(b'#!')",s)
 def test_build_rechecks_nzp_permissions(self):
  s=(BASE/'scripts/remasterizar_en_ubuntu.sh').read_text()
  self.assertIn('[TCW] NZ:P:',s)
  self.assertIn('supertux:/usr/games/supertux2',s)
if __name__=='__main__':unittest.main()
