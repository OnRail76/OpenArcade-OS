#!/usr/bin/env python3
"""Regresión: no volver a introducir CD2 de un jugador en el constructor."""
import json, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class CD2ReleaseTest(unittest.TestCase):
 def test_release_asset_y_sha_oficial(self):
  rule=json.loads((ROOT/'sources.json').read_text())['circo_dimensional_2']
  self.assertEqual(rule['repo'],'OnRail76/Circo-Dimensional-2')
  self.assertEqual(rule['release'],'v1.1.1')
  self.assertEqual(rule['asset'],'Circo_Dimensional_2_v1.1.1_x86_64.AppImage')
  self.assertEqual(rule['sha256'],'be43d3c567bfe304306d04f6ecc43ebc598c12334642a673c75aecbd05b56e23')
 def test_catalogo_indica_cooperativo(self):
  cd=next(g for g in json.loads((ROOT/'resources/arcade/catalog.json').read_text()) if g['id']=='circo_dimensional_2')
  self.assertIn('v1.1.1',cd['description'])
  self.assertIn('Cooperativo',cd['description'])
  self.assertNotIn('v1.0.0',cd['description'])
if __name__=='__main__': unittest.main()
