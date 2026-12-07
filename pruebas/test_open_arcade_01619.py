"""Regresión de fallo real en LIVE: bloqueo 0700, carátulas oficiales y Powermanga."""
import importlib.util,io,json,os,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1]
class OpenArcade01619(unittest.TestCase):
 def test_catalogue_29_19_10(self):
  c=json.loads((R/'arcade/catalog.json').read_text())
  self.assertEqual(len(c),30)
  self.assertEqual(sum(x['section']=='coleccion' for x in c),19)
  self.assertEqual(sum(x['section']=='open_arcade' for x in c),11)
  self.assertEqual(len({x['id'] for x in c}),30)
  self.assertEqual(c[-1]['id'],'open_tcrisis4')
 def test_covers_are_genuine_and_expected_size(self):
  for game in ('open_nzp','open_frozen_bubble','open_powermanga'):
   p=R/'portadas_openarcade'/f'{game}.png'
   out=R/'arcade/covers'/f'{game}.png'
   self.assertGreater(p.stat().st_size,1_000_000)
   with Image.open(p) as im: self.assertGreater(im.size[1],1600)
   with Image.open(out) as im: self.assertEqual(im.size,(600,846))
 def test_powermanga_system_install_and_launch(self):
  pkg=(R/'debian/arcade.list.chroot').read_text()
  self.assertIn('\npowermanga\n',pkg)
  hook=(R/'debian/0990-tcw-kiosk.hook.chroot').read_text()
  self.assertIn('powermanga',hook)
  src=(R/'arcade/open_arcade/lanzar.sh').read_text()
  self.assertIn('powermanga)',src)
  self.assertIn('cmd=("$bin" --fullscreen)',src)
  self.assertIn('runuser -u arcade',hook)
  self.assertNotIn('xrandr ',src)
  self.assertEqual(subprocess.run(['bash','-n',str(R/'arcade/open_arcade/lanzar.sh')]).returncode,0)
 def test_maelstrom_is_completely_excluded(self):
  src=(R/'arcade/open_arcade/lanzar.sh').read_text()
  self.assertNotIn('maelstrom)',src)
  self.assertNotIn('maelstrom|',src)
  self.assertNotIn('/usr/games/Maelstrom',src)
  self.assertNotIn('\nmaelstrom\n',(R/'debian/arcade.list.chroot').read_text())
  self.assertNotIn('open_maelstrom', [x['id'] for x in json.loads((R/'arcade/catalog.json').read_text())])
  self.assertFalse((R/'arcade/covers/open_maelstrom.png').exists())
  self.assertFalse((R/'portadas_openarcade/open_maelstrom.png').exists())
  self.assertNotIn('open_maelstrom',(R/'PREPARAR_CARATULAS.py').read_text())
  self.assertNotIn('for game in maelstrom',(R/'debian/0990-tcw-kiosk.hook.chroot').read_text())
 def test_permissions_are_repaired_without_changing_content(self):
  spec=importlib.util.spec_from_file_location('perm',R/'PERMISOS_OPEN_ARCADE.py')
  m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'game';p.mkdir(mode=0o700)
   (p/'nested').mkdir(mode=0o700)
   f=p/'nested/data.pak';f.write_bytes(b'PACKdata');f.chmod(0o600)
   exe=p/'run.sh';exe.write_text('#!/bin/sh\nexit 0\n');exe.chmod(0o600)
   before=(f.read_bytes(),exe.read_bytes())
   m.publicar_directorio(p,('run.sh',))
   self.assertEqual((p.stat().st_mode&0o777),(0o755))
   self.assertEqual((f.stat().st_mode&0o777),(0o644))
   self.assertEqual((exe.stat().st_mode&0o777),(0o755))
   self.assertEqual((f.read_bytes(),exe.read_bytes()),before)
   (p/'bad').symlink_to('/tmp')
   with self.assertRaises(RuntimeError):m.publicar_directorio(p)
 def test_permission_fix_on_all_three_preparers(self):
  for s in ('PREPARAR_FREEDOOM_NIGHTLY.py','PREPARAR_NZP.py','PREPARAR_LIBREQUAKE.py'):
   self.assertIn('publicar_directorio', (R/s).read_text())
