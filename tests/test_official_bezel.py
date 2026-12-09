import ast, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class OfficialBezel(unittest.TestCase):
 def test_theme_default_and_four_choices(self):
  tree=ast.parse((ROOT/'resources/arcade/selector.py').read_text())
  vals={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('THEMES','TITLES','COLORS')}
  self.assertEqual(vals['THEMES'][0],'open_arcade_os')
  self.assertEqual(len(vals['THEMES']),4)
  self.assertEqual(len(vals['COLORS']),4)
  self.assertEqual(len(vals['TITLES']),4)
 def test_safe_area(self):
  try:from PIL import Image
  except ImportError:self.skipTest('Pillow no instalado')
  im=Image.open(ROOT/'resources/arcade/themes/open_arcade_os.png')
  self.assertEqual(im.mode,'RGBA');self.assertEqual(im.size,(1920,1080))
  self.assertEqual(im.getchannel('A').crop((240,148,1680,973)).getextrema(),(0,0))
  self.assertEqual(im.getpixel((960,70))[3],255)
