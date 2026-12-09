import unittest,json,sys,tempfile,hashlib
from pathlib import Path
from unittest.mock import patch
from collections import Counter
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'scripts'),str(R/'resources/arcade')]
import obtener_recursos as o
import launch
C=json.loads((R/'resources/arcade/catalog.json').read_text());S=json.loads((R/'sources.json').read_text())
G={g['id']:g for g in C}
class R111(unittest.TestCase):
 def test_counts(self):
  self.assertEqual(Counter(g['section'] for g in C),{'coleccion':26,'open_arcade':12,'open_ports':5})
  self.assertEqual(set(G),set(S));self.assertEqual(len(G),43)
 def test_new_launch_paths(self):
  for id in ('hk98_sms','port_silent_shadow','port_game_over'):
   cmd,cwd=launch.command(G[id]);dest=o.dest_for(G[id]);self.assertEqual(Path(cmd[-1]),dest)
   if id=='hk98_sms':self.assertIn('gearsystem_libretro.so',' '.join(cmd))
   else:self.assertEqual(cwd,dest.parent)
 def test_official_pins(self):
  for id,tag in [('zero_vortex','V1.0.2'),('hk98_sms','v1.0'),('port_silent_shadow','v1.1'),('willow_sms','v1.0')]:
   self.assertEqual(S[id]['release'],tag);self.assertRegex(S[id]['sha256'],r'^[a-f0-9]{64}$')
  self.assertEqual(S['willow_sms']['repo'],'OnRail76/Willow-s-Flatulent-Adventure')
  self.assertEqual(S['sdi86']['repo'],'OnRail76/SDI-86-PROTOCOLO-FINAL')
 def test_fast_disk(self):
  p=o.dest_for(G['red_abyss_leviathan']);self.assertEqual(p.suffix,'.dsk');self.assertIn('juego.dsk',launch.command(G['red_abyss_leviathan'])[0][-1])
  if p.exists():self.assertEqual(o.sha(p),S['red_abyss_leviathan']['sha256'])
 def test_game_over_published_release_preferred(self):
  with patch.object(o,'api',return_value=[{'tag_name':'v1.0','draft':False}]),patch.object(o,'release_asset',return_value=Path('/official.AppImage')) as fn:
   self.assertEqual(o.game_over_asset(S['port_game_over']),Path('/official.AppImage'));fn.assert_called_once_with(S['port_game_over'],require_digest=True)
 def test_game_over_build_cached(self):
  with tempfile.TemporaryDirectory() as d,patch.object(o,'CACHE',Path(d)),patch.object(o,'api',return_value=[]),patch.object(o.subprocess,'run') as fn:
   p=Path(d)/'game-over-build'/S['port_game_over']['source_commit']/S['port_game_over']['asset'];p.parent.mkdir(parents=True);p.write_bytes(b'local-test');p.with_suffix('.sha256').write_text(o.sha(p))
   self.assertEqual(o.game_over_asset(dict(S['port_game_over'],sha256='')),p);fn.assert_not_called()
 def test_private_art_pinned(self):
  for id in ('port_silent_shadow','port_game_over','hk98_sms'):
   self.assertRegex(S[id]['cover_blob'],r'^[a-f0-9]{40}$')
 def test_publication_privacy(self):
  p=(R/'PUBLICAR_EN_GITHUB_BAZZITE.sh').read_text();self.assertIn("--exclude '/resources/arcade/open_ports/'",p);self.assertIn("--exclude '/resources/arcade/covers/port_*.png'",p);self.assertIn('git push origin "$OLD:refs/heads/$BACKUP"',p)
if __name__=='__main__':unittest.main()
