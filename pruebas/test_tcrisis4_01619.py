"""T-Crisis 4 Native: commit pin, actual SDL dependencies, full assets and arcade user checks."""
import importlib.util,json,subprocess,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class NativeTcrisis(unittest.TestCase):
 def test_manifest(self):
  c=json.loads((R/'arcade/catalog.json').read_text())
  self.assertEqual(len(c),30)
  self.assertEqual(sum(x['section']=='coleccion' for x in c),19)
  self.assertEqual(sum(x['section']=='open_arcade' for x in c),11)
  entry=next(x for x in c if x['id']=='open_tcrisis4')
  self.assertEqual(entry['command'],['{arcade_root}/open_arcade/lanzar.sh','tcrisis4'])
  self.assertEqual(entry['probe_command'][-1],'tcrisis4')
  self.assertNotIn('open_maelstrom',[x['id'] for x in c])
 def test_pinned_source(self):
  spec=importlib.util.spec_from_file_location('tc4',R/'PREPARAR_TCRISIS4.py')
  mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  self.assertEqual(mod.COMMIT,'1c63e8efc00a254b6d21abe0eda08cf274cd5fcd')
  self.assertIn('fetch',Path(spec.origin).read_text())
  self.assertIn('publicar_directorio',Path(spec.origin).read_text())
  self.assertEqual(str(mod.CACHE.name),'tcrisis4-src-'+mod.COMMIT)
 def test_runtime_libs_and_hook(self):
  deps=(R/'INSTALAR_DEPENDENCIAS_CONTENEDOR.sh').read_text()
  pkgs=(R/'debian/arcade.list.chroot').read_text()
  for name in ('libsdl2-image-dev','libsdl2-mixer-dev','libsdl2-ttf-dev'):
   self.assertIn(name,deps)
  for name in ('libsdl2-image-2.0-0','libsdl2-ttf-2.0-0'):
   self.assertIn(name,pkgs)
  hook=(R/'debian/0990-tcw-kiosk.hook.chroot').read_text()
  self.assertIn('runuser -u arcade -- /opt/tcw-arcade-os/open_arcade/lanzar.sh --check tcrisis4',hook)
  self.assertIn('sha256_files',hook)
  self.assertIn('ldd /opt/tcw-arcade-os/open_arcade/tcrisis4/tc4-tribute3',hook)
 def test_shell_syntax(self):
  for p in (R/'CONSTRUIR_EN_BAZZITE.sh',R/'construir_iso.sh',R/'arcade/open_arcade/lanzar.sh'):
   self.assertEqual(subprocess.run(['bash','-n',str(p)]).returncode,0)
 def test_poster_and_fullscreen(self):
  p=R/'portadas_openarcade/open_tcrisis4.png'
  self.assertGreater(p.stat().st_size,500000)
  from PIL import Image
  with Image.open(R/'arcade/covers/open_tcrisis4.png') as im:
   self.assertEqual(im.size,(600,846))
  launcher=(R/'arcade/open_arcade/lanzar.sh').read_text()
  self.assertIn('tcrisis4)',launcher)
  self.assertIn('wmctrl',launcher)
  self.assertNotIn('xrandr ',launcher)
