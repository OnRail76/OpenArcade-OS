import json,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'resources/arcade'))
from launch import command
class OpenArcadeUpdates(unittest.TestCase):
 def test_msx_input_space_is_not_hotkey(self):
  games=json.loads((ROOT/'resources/arcade/catalog.json').read_text())
  m=[g for g in games if 'MSX' in g['platform']]
  self.assertTrue(m)
  self.assertTrue(all('OPENMSX' not in x['platform'] for x in m))
  for g in m:
   cmd,_=command(g)
   self.assertIn('--appendconfig',cmd)
   cfg=Path(cmd[cmd.index('--appendconfig')+1]);self.assertTrue(cfg.is_file())
   text=cfg.read_text()
   self.assertIn('input_toggle_fast_forward = "nul"',text)
   self.assertIn('input_hold_fast_forward = "nul"',text)
  for g in games:
   if 'MSX' not in g['platform']:
    self.assertNotIn('--appendconfig',command(g)[0])
 def test_contacto_official_cover(self):
  s=json.loads((ROOT/'sources.json').read_text())['contacto_2010']
  self.assertIn('v1.3/CONTACTO_2010_CARATULA_OFICIAL_4K.png',s['cover_url'])
  self.assertEqual(len(s['cover_sha256']),64)
 def test_clean_header(self):
  text=(ROOT/'resources/arcade/selector.py').read_text()
  self.assertNotIn("text('TONY C. WARE'",text)
  self.assertNotIn('XUBUNTU XFCE  •  RETROARCH',text)
  self.assertIn("set_caption('Open Arcade OS')",text)
 def test_boot_sequence(self):
  s=(ROOT/'scripts/remasterizar_en_ubuntu.sh').read_text()
  self.assertIn('-rm /md5sum.txt --',s)
  self.assertIn(' -boot_image any replay -commit -end',s)
 def test_librequake(self):
  games=json.loads((ROOT/'resources/arcade/catalog.json').read_text())
  g=next(x for x in games if x['id']=='open_librequake')
  cmd,_=command(g)
  self.assertIn('quakespasm',cmd[0]);self.assertIn('-basedir',cmd)
if __name__=='__main__': unittest.main()
