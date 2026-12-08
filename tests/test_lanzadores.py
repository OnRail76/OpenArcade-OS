import sys,unittest,json,tempfile,os,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'resources/arcade'))
from launch import command
DATA=json.loads((ROOT/'resources/arcade/catalog.json').read_text())
class LaunchTests(unittest.TestCase):
 def test_forty(self):self.assertEqual(len(DATA),40)
 def test_all_commands(self):
  for g in DATA:
   cmd,cwd=command(g)
   self.assertIsInstance(cmd,list)
   self.assertTrue(cwd.is_absolute(),g['id'])
 def test_spectrum_core(self):
  g=next(g for g in DATA if g['id']=='tarraco')
  cmd,_=command(g)
  self.assertIn('fuse_libretro.so',' '.join(cmd))
  self.assertIn('retroarch.cfg',' '.join(cmd))
 def test_msx(self):
  g=next(g for g in DATA if g['id']=='pastelito')
  cmd,_=command(g);self.assertIn('bluemsx_libretro.so',' '.join(cmd))
 def test_hucard(self):
  g=next(g for g in DATA if g['id']=='neptuno_hucard')
  cmd,_=command(g);self.assertIn('mednafen_pce_fast_libretro.so',' '.join(cmd))
 def test_openlf2(self):
  g=next(g for g in DATA if g['id']=='openlf2')
  cmd,_=command(g);self.assertIn('--installer',cmd)
 def test_freedoom_1_and_2(self):
  for id in ('open_freedoom_1','open_freedoom_2'):
   g=next(g for g in DATA if g['id']==id)
   cmd,_=command(g);self.assertIn('prboom_libretro.so',' '.join(cmd))
 def test_tcrisis_cwd(self):
  g=next(g for g in DATA if g['id']=='open_tcrisis4')
  cmd,cwd=command(g);self.assertTrue(str(cwd).endswith('tcrisis4/source'))
if __name__=='__main__':unittest.main()
