"""Regresión 0.1.16.15: Fastfetch F6 y dos nuevas releases Spectrum.

Estas pruebas no sustituyen construir ISO ni jugar en la GPU real.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[1]
BIN=ROOT/'debian/includes.chroot/usr/local/bin'
PROFILE=ROOT/'debian/includes.chroot/usr/local/share/tcw-arcade/fastfetch-hardware.jsonc'
LOGO=PROFILE.with_name('fastfetch-logo.txt')
CAT=ROOT/'arcade/catalog.json'
MANIFEST=ROOT/'MANIFIESTO_RETRO.json'

class TestFastfetchYNuevasReleases(unittest.TestCase):
    def test_fastfetch_solo_info_hardware(self):
        data=json.loads(PROFILE.read_text())
        types=[m['type'] for m in data['modules']]
        self.assertEqual(types,['host','cpu','gpu','memory','display','physicaldisk'])
        self.assertNotIn('publicip',types)
        self.assertNotIn('kernel',types)
        self.assertNotIn('os',types)
        self.assertNotIn('uptime',types)
        self.assertEqual(data['logo']['type'],'file')
        self.assertEqual(data['logo']['source'],'/usr/local/share/tcw-arcade/fastfetch-logo.txt')
        self.assertEqual(data['display']['color'],{'keys':'red'})
        self.assertEqual(data['logo']['color']['1'],'white')
        self.assertEqual(data['logo']['color']['2'],'red')
        self.assertIn('TONY C. WARE',LOGO.read_text())
        self.assertIn('ARCADEOS',LOGO.read_text().replace(' ',''))
        self.assertNotIn('http',PROFILE.read_text()+LOGO.read_text())
    def test_f6_info_con_servicio_bash_de_rescate(self):
        rescue=(BIN/'tcw-rescue-shell').read_text()
        hardware=(BIN/'tcw-hardware-info').read_text()
        self.assertIn('/usr/local/bin/tcw-hardware-info',rescue)
        self.assertIn('exec /bin/bash --noprofile --norc -i',rescue)
        self.assertIn('fastfetch --config "$config"',hardware)
        self.assertNotIn('xrandr',hardware+rescue)
        self.assertNotIn('sudo ', '\n'.join(x for x in (hardware+rescue).splitlines() if not x.lstrip().startswith('#')))
        self.assertNotIn('journalctl -b -f\n',rescue)
        self.assertIn('fastfetch',(ROOT/'debian/arcade.list.chroot').read_text().splitlines())
        self.assertEqual(subprocess.run(['bash','-n',str(BIN/'tcw-rescue-shell')]).returncode,0)
        self.assertEqual(subprocess.run(['bash','-n',str(BIN/'tcw-hardware-info')]).returncode,0)
    def test_nuevos_roms_caratulas_y_checksum_oficiales(self):
        games=json.loads(MANIFEST.read_text())['games']
        new={x['id']:x for x in games if x['id'] in ('neptuno_ataca_zx','escoria_sideral')}
        self.assertEqual(len(games),11)
        self.assertEqual(set(new),{'neptuno_ataca_zx','escoria_sideral'})
        expected={
          'neptuno_ataca_zx':('12fdfefec06d27e59363140cb7a3d5ce9b14862ff4f6083f95145506124840f0',
                              'a8ee75d1331bd7712c3972623b8b41982dd918e8'),
          'escoria_sideral':('df2d7b596060ee42a675de0b748e14e2aa2ce9d8be9a2308e7f538df1240766e',
                            'e7c4b8c7a3918af3e3dbf91c1a4d3ad772817dee')
        }
        for k,g in new.items():
            with self.subTest(k=k):
                self.assertEqual((g['rom_sha256'],g['cover_git_blob_sha']),expected[k])
                self.assertEqual(g['version'],'v1.1.4' if k=='neptuno_ataca_zx' else 'v1.0.1')
                self.assertTrue(g['rom_url'].endswith('.tap'))
                self.assertIn('/'+g['version']+'/',g['rom_url'])
                self.assertIn('/'+g['version']+'/',g['cover_url'])
                self.assertEqual(g['file'],'juego.tap')
                self.assertTrue((ROOT/'arcade/games'/k/'start.sh').is_file())
                self.assertIn('"zx"', (ROOT/'arcade/games'/k/'start.sh').read_text())
    def test_verificador_sha_de_git_blob_y_rom_distingue_archivos(self):
        spec=importlib.util.spec_from_file_location('retro01615',ROOT/'PREPARAR_RETRO.py')
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        with tempfile.TemporaryDirectory() as td:
            file=Path(td)/'cover.png';file.write_bytes(b'\x89PNG\r\n\x1a\nprueba')
            data=file.read_bytes()
            sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
            info={'cover_git_blob_sha':sha,'rom_sha256':hashlib.sha256(data).hexdigest()}
            self.assertTrue(m.digest(file,info,'cover'))
            self.assertTrue(m.digest(file,info,'rom'))
            file.write_bytes(data+b'!')
            self.assertFalse(m.digest(file,info,'cover'))
            self.assertFalse(m.digest(file,info,'rom'))
    def test_catalogo_cubierta_y_originales_preservados(self):
        cats=json.loads(CAT.read_text())
        self.assertEqual(len(cats),30)
        self.assertEqual(sum(x['section']=='coleccion' for x in cats),19)
        self.assertEqual(sum(x['section']=='open_arcade' for x in cats),11)
        self.assertEqual([x['id'] for x in cats[19:22]], ['open_taisei','open_opentyrian','open_openomf'])
        self.assertEqual(len({x['cover'] for x in cats}),30)
        new=[x for x in cats if x['id'] in ('neptuno_ataca_zx','escoria_sideral')]
        self.assertTrue(all(x['required']==[f"games/{x['id']}/juego.tap"] for x in new))
        self.assertTrue(all(x['platform']=='ZX SPECTRUM 48K' for x in new))
    def test_constructor_offline_sin_cambios_globales(self):
        builder=(ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text()
        iso=(ROOT/'construir_iso.sh').read_text()
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn('PREPARAR_RETRO.py instalar',builder)
        self.assertIn('PREPARAR_RETRO.py" descargar', (ROOT/'DESCARGAR_JUEGOS_OFICIALES.sh').read_text())
        for name in ('neptuno_ataca_zx','escoria_sideral'):
            self.assertIn(f'games/{name}/juego.tap',iso)
            self.assertIn(name,hook)
        self.assertIn('len(files)==30',hook)
        self.assertIn('command -v fastfetch',hook)
        self.assertIn('TCW-Arcade-OS-0.1.16.19-amd64.hybrid.iso',iso)
        self.assertNotIn('fastfetch',(ROOT/'debian/includes.chroot/usr/local/bin/tcw-arcade-session').read_text())

if __name__=='__main__':unittest.main()
