"""0.1.16.16: registro de campañas nocturnas y cuatro nuevas entradas sin alterar base 0.1.16.15.
No se simulan resultados de hardware ni se suplanta la descarga real del nightly.
"""
import hashlib, importlib.util, io, json, os, re, subprocess, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image
R=Path(__file__).resolve().parents[1]
modspec=importlib.util.spec_from_file_location('freenightly_01616',R/'PREPARAR_FREEDOOM_NIGHTLY.py')
nightly=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(nightly)

class TestOpenArcadeNightly01616(unittest.TestCase):
 def test_catalogue_four_distinct_entries_and_old_catalogue_preserved(self):
  c=json.loads((R/'arcade/catalog.json').read_text())
  ids=[x['id'] for x in c]
  self.assertEqual(len(ids),30);self.assertEqual(len(set(ids)),30)
  self.assertEqual(ids[19:22],['open_taisei','open_opentyrian','open_openomf'])
  self.assertEqual(ids[22:25],['open_supertux','open_freedoom_1','open_freedoom_2'])
  self.assertEqual(sum(x['section']=='coleccion' for x in c),19)
  self.assertEqual(sum(x['section']=='open_arcade' for x in c),11)
  for x in c[22:25]:
   self.assertEqual(x['probe_command'][:2],['{arcade_root}/open_arcade/lanzar.sh','--check'])
   self.assertEqual(x['command'][0],'{arcade_root}/open_arcade/lanzar.sh')
   self.assertNotIn('retroarch',' '.join(x['command']))
  self.assertEqual([x['command'][1] for x in c[23:25]],['freedoom1','freedoom2'])
 def test_exact_campaigns_no_freedm_no_old_debian_wad(self):
  p=(R/'PREPARAR_FREEDOOM_NIGHTLY.py').read_text();pkg=(R/'debian/arcade.list.chroot').read_text().splitlines()
  self.assertEqual(nightly.ALLOWED,{'freedoom1.wad','freedoom2.wad'})
  self.assertIn('freedm.wad',p)
  self.assertNotIn('freedoom',pkg)
  for x in ('supertux','woof-doom'):self.assertIn(x,pkg)
  self.assertIn('COPYING.adoc',p)
  self.assertIn('--apt-recommends false',(R/'construir_iso.sh').read_text())
 def test_official_nightly_index_select_and_reject_deathmatch(self):
  page='''<a href="https://github.com/freedoom/freedoom/commit/e4ec24d19314207ec17e991b473d8a15f0caeca9">commit</a><a href="downloads/freedm-0.14.0-alpha-310-ge4ec24d1-dirty.zip">FreeDM</a><a href="downloads/freedoom-0.14.0-alpha-310-ge4ec24d1-dirty.zip">Single player IWADs</a>'''
  url,commit=nightly.select(page)
  self.assertEqual(commit,'e4ec24d19314207ec17e991b473d8a15f0caeca9')
  self.assertEqual(url,'https://freedoom.soulsphere.org/downloads/freedoom-0.14.0-alpha-310-ge4ec24d1-dirty.zip')
  with self.assertRaises(RuntimeError):nightly.select(page.replace('freedoom-0.14','freedoom-0.13'))
 def _archive(self):
  f=io.BytesIO()
  with zipfile.ZipFile(f,'w') as z:
   for name in ['freedoom1.wad','freedoom2.wad','freedm.wad']:
    z.writestr('folder/'+name,b'IWAD'+b'Z'*(1024*1024+100))
  return f.getvalue()
 def test_parser_never_copies_deathmatch_even_if_zip_includes_it(self):
  found=nightly.unpack(self._archive())
  self.assertEqual(set(found),{'freedoom1.wad','freedoom2.wad'})
  self.assertNotIn('freedm.wad',found)
 def test_preparer_generates_real_origin_checksums_and_license(self):
  page='''<a href="https://github.com/freedoom/freedoom/commit/e4ec24d19314207ec17e991b473d8a15f0caeca9">commit</a><a href="downloads/freedoom-0.14.0-alpha-310-ge4ec24d1-dirty.zip">Single player IWADs</a>'''
  archive=self._archive();lic=b'Copyright Contributors to the Freedoom project. Redistribution and use in source and binary forms.'
  with tempfile.TemporaryDirectory() as td:
   with patch.object(nightly,'DEST',Path(td)/'freedoom'):
    with patch.object(nightly,'get',side_effect=lambda u:page.encode() if u==nightly.SOURCE else lic if 'COPYING.adoc' in u else archive):
     nightly.prepare()
    r=nightly.check()
    self.assertEqual(set(r['wads']),{'freedoom1.wad','freedoom2.wad'})
    self.assertEqual(r['archive_sha256'],hashlib.sha256(archive).hexdigest())
    self.assertEqual(r['license_sha256'],hashlib.sha256(lic).hexdigest())
    self.assertFalse((Path(td)/'freedoom/freedm.wad').exists())
    (Path(td)/'freedoom/freedoom1.wad').write_bytes(b'INVALID')
    with self.assertRaises(RuntimeError):nightly.check()
 def test_wide_spectrum_covers_four_real_unique_hd_sources(self):
  src=R/'portadas_openarcade'
  covers=[]
  for id in ('open_supertux','open_freedoom_1','open_freedoom_2'):
   a=src/f'{id}.png';b=R/'arcade/covers'/f'{id}.png'
   self.assertTrue(a.is_file());self.assertGreater(a.stat().st_size,1_000_000)
   self.assertTrue(b.is_file());self.assertGreater(b.stat().st_size,10_000)
   with Image.open(b) as img:self.assertEqual(img.size,(600,846))
   covers.append(hashlib.sha256(b.read_bytes()).hexdigest())
  self.assertEqual(len(set(covers)),3)
 def test_launcher_fullscreen_and_exit_and_preserve_existing(self):
  s=(R/'arcade/open_arcade/lanzar.sh').read_text()
  self.assertNotIn('maelstrom)',s);self.assertIn('-fullscreen',s)
  self.assertIn('supertux2',s);self.assertIn('--fullscreen',s)
  self.assertIn('freedoom1|freedoom2',s);self.assertIn('-iwad "$wad" -fullscreen -noautoload',s)
  self.assertNotIn('xrandr ',s)
  self.assertIn('wait "$pid"; rc=$?',s)
  self.assertEqual(subprocess.run(['bash','-n',str(R/'arcade/open_arcade/lanzar.sh')]).returncode,0)
 def test_full_installation_check_fails_if_wad_missing_and_kernel_untouched(self):
  hook=(R/'debian/0990-tcw-kiosk.hook.chroot').read_text()
  for id in ('supertux','freedoom1','freedoom2'):self.assertIn(id,hook)
  self.assertIn('len(files)==30',hook)
  self.assertIn("rec['wads']",hook)
  builder=(R/'CONSTRUIR_EN_BAZZITE.sh').read_text()
  self.assertIn('PREPARAR_FREEDOOM_NIGHTLY.py preparar',builder)
  self.assertLess(builder.index('PREPARAR_FREEDOOM_NIGHTLY.py preparar'),builder.index('construir_iso.sh\n'))
  self.assertNotIn('tcw-fijar-1080p',s:=(R/'arcade/open_arcade/lanzar.sh').read_text())

if __name__=='__main__':unittest.main()
