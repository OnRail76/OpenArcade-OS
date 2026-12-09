import unittest,json,sys
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
import obtener_recursos as o
class R113(unittest.TestCase):
 def test_circus(self):
  self.assertEqual(o.SOURCES['circus_tony']['release'],'v1.1')
  self.assertEqual(o.SOURCES['circus_tony']['sha256'],'ede7e3d6db12803d2fa5a378ceadbdea7b5c2b05bdad7cb5d1402c2b91cc9c66')
 def test_game_over_fail_closed(self):
  with patch.object(o,'release_asset',side_effect=RuntimeError('missing')),patch.object(o.subprocess,'run') as build:
   with self.assertRaises(RuntimeError):o.game_over_asset(o.SOURCES['port_game_over'])
   build.assert_not_called()
