"""Pruebas reproducibles sin conexión para las nuevas ediciones oficiales y FPS."""
from pathlib import Path
from unittest.mock import patch
import hashlib,importlib.util,io,json,os,tempfile,unittest,zipfile
R=Path(__file__).resolve().parents[1]

def mod(name):
 spec=importlib.util.spec_from_file_location('tcw_'+name,R/name)
 x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x);return x

def zbytes(files):
 buff=io.BytesIO()
 with zipfile.ZipFile(buff,'w',zipfile.ZIP_DEFLATED) as z:
  for name,data in files.items():z.writestr(name,data)
 return buff.getvalue()

class Ampliacion01618(unittest.TestCase):
 def test_catalogo_29_originales_19_open_arcade_10(self):
  cat=json.loads((R/'arcade/catalog.json').read_text());m=json.loads((R/'MANIFIESTO_RETRO.json').read_text())
  self.assertEqual(len(cat),30);self.assertEqual(sum(x['section']=='coleccion' for x in cat),19)
  self.assertEqual(sum(x['section']=='open_arcade' for x in cat),11)
  for i in ('neptuno_ataca_sms','red_abyss_leviathan'):
   x=next(x for x in cat if x['id']==i)
   self.assertNotIn('probe_command',x,'La comprobación NUNCA puede arrancar RetroArch')
   self.assertTrue((R/x['required'][0].replace('games/','arcade/games/')).is_file())
  self.assertEqual(len(m['games']),11)
  for name,version,sha in [('neptuno_ataca_zx','v1.1.4','12fdfefec06d27e59363140cb7a3d5ce9b14862ff4f6083f95145506124840f0'),('escoria_sideral','v1.0.1','df2d7b596060ee42a675de0b748e14e2aa2ce9d8be9a2308e7f538df1240766e'),('tarraco','v1.0.1','29a5610d191d0888e870406d2bd96b778684fb902d2b7373b6e4b1624c72a66b')]:
   x=next(x for x in m['games'] if x['id']==name);self.assertEqual(x['version'],version);self.assertEqual(x['rom_sha256'],sha)

 def test_nuevos_juegos_zx128_y_sms_sin_modos_globales(self):
  for name,kind in [('red_abyss_leviathan','zx128'),('neptuno_ataca_sms','sms')]:
   sh=(R/'arcade/games'/name/'start.sh').read_text()
   self.assertIn(f'"{kind}"',sh);self.assertNotIn('xrandr',sh)
  self.assertIn('if [[ "$KIND" == zx128 ]]',(R/'arcade/retroarch/lanzar.sh').read_text())

 def test_tres_juegos_nuevos_tienen_pantalla_completa_y_salida(self):
  s=(R/'arcade/open_arcade/lanzar.sh').read_text()
  for text in ['frozen-bubble','quakespasm','-fullscreen','nzp/run.sh','wait "$pid"','--check','wmctrl']:
   self.assertIn(text,s)
  for pkg in ['frozen-bubble','quakespasm','libglu1-mesa']:
   self.assertIn('\n'+pkg+'\n','\n'+(R/'debian/arcade.list.chroot').read_text())
  for p in (R/'portadas_openarcade').glob('open_*.png'):
   self.assertTrue(p.stat().st_size>10000)

 def test_constructor_incluye_las_etapas_fijadas(self):
  s=(R/'CONSTRUIR_EN_BAZZITE.sh').read_text()
  for name in ['PREPARAR_LIBREQUAKE.py preparar','PREPARAR_NZP.py preparar','PREPARAR_FREEDOOM_NIGHTLY.py preparar','PREPARAR_CARATULAS.py']:
   self.assertIn(name,s)
  self.assertIn('0.1.16.19-amd64.hybrid.iso',(R/'PROBAR_ISO_EN_QEMU.sh').read_text())

 def test_librequake_lista_zip_rechaza_rutas_inseguras_y_paquetes_falsos(self):
  m=mod('PREPARAR_LIBREQUAKE.py');paks={'id1/pak0.pak':b'PACK'+b'x'*1024,'id1/pak1.pak':b'PACK'+b'y'*1024}
  with zipfile.ZipFile(io.BytesIO(zbytes(paks))) as z:self.assertEqual(set(m.safe_paks(z)),{'pak0.pak','pak1.pak'})
  with zipfile.ZipFile(io.BytesIO(zbytes({'../id1/pak0.pak':b'x',**paks}))) as z:
   with self.assertRaises(RuntimeError):m.safe_paks(z)
  with zipfile.ZipFile(io.BytesIO(zbytes({'id1/pak0.pak':b'x'}))) as z:
   with self.assertRaises(RuntimeError):m.safe_paks(z)

 def test_librequake_descarga_licencia_con_sha_git(self):
  m=mod('PREPARAR_LIBREQUAKE.py');payload=b'Licencia ejemplo ' * 25;h=m.git_blob_sha(payload)
  class F:
   def __enter__(self):return io.BytesIO(payload)
   def __exit__(self,*args):pass
  with patch.object(m.urllib.request,'urlopen',return_value=F()):
   self.assertEqual(m.download_license('https://example.test/',h),payload)
   with self.assertRaises(RuntimeError):m.download_license('https://example.test/','0'*40)

 def test_nzp_zip_inspeccion_seguridad_y_datos(self):
  m=mod('PREPARAR_NZP.py')
  files={'nzportable64':b'\x7fELF'+b'\x00'*128,'nzp/progs.dat':b'X'*50_100,'nzp/maps/safe.bsp':b'Z'*100}
  with zipfile.ZipFile(io.BytesIO(zbytes(files))) as z:self.assertEqual(m.inspect(z),'nzportable64')
  for bad in [{**files,'../../etc/evil':b'a'},{'nzportable64':files['nzportable64']}, {**files,'nzportable64-sdl':b'\x7fELF'}]:
   with zipfile.ZipFile(io.BytesIO(zbytes(bad))) as z:
    with self.assertRaises(RuntimeError):m.inspect(z)

 def test_nzp_verifica_binario_licencias_y_version_fijada(self):
  m=mod('PREPARAR_NZP.py')
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);d=root/'nzp';d.mkdir();(d/'nzp').mkdir();(d/'LICENCIAS').mkdir()
   binary=d/'nzportable64';binary.write_bytes(b'\x7fELF'+b'0'*100);binary.chmod(0o755)
   (d/'nzp/progs.dat').write_bytes(b'X'*51_000);(d/'run.sh').write_text('#!/bin/sh\nexit 0')
   license=b'Example license text'*10;(d/'LICENCIAS/ASSETS.md').write_bytes(license)
   data={'sha256':m.SPEC['sha256'],'executable':'nzportable64','licenses':{'ASSETS.md':hashlib.sha256(license).hexdigest()}}
   (d/'ORIGEN.json').write_text(json.dumps(data))
   with patch.object(m,'DEST',d):self.assertEqual(m.check(),data)
   (d/'LICENCIAS/ASSETS.md').write_bytes(b'bad')
   with patch.object(m,'DEST',d):
    with self.assertRaises(RuntimeError):m.check()

 def test_nzp_hash_y_librequake_pinning_sin_red_para_jugar(self):
  n=mod('PREPARAR_NZP.py');q=mod('PREPARAR_LIBREQUAKE.py')
  self.assertEqual(len(n.SPEC['sha256']),64);self.assertEqual(len(q.RECORD['sha256']),64)
  self.assertIn('/releases/download/nightly/nzportable-linux64.zip',n.SPEC['url'])
  self.assertIn('/releases/download/v0.09-beta/full.zip',q.RECORD['url'])
  script=(R/'arcade/open_arcade/lanzar.sh').read_text()
  self.assertNotIn('curl ',script);self.assertNotIn('wget ',script);self.assertNotIn('apt-get ',script)

if __name__=='__main__':unittest.main()
