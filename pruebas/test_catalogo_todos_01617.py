"""0.1.16.17: publicaciones oficiales, descarga con fallback y ZX128 sin alterar global."""
from pathlib import Path
import hashlib, importlib.util, json, os, subprocess, tempfile, unittest
from unittest.mock import patch
R=Path(__file__).resolve().parents[1]
M=json.loads((R/'MANIFIESTO_RETRO.json').read_text())
C=json.loads((R/'arcade/catalog.json').read_text())

class TestTodosLosJuegos01617(unittest.TestCase):
    def test_17_originales_y_7_openarcade_sin_duplicados(self):
        self.assertEqual(len(C),30)
        self.assertEqual(sum(i['section']=='coleccion' for i in C),19)
        self.assertEqual(sum(i['section']=='open_arcade' for i in C),11)
        self.assertEqual(len({i['id'] for i in C}),30)
        self.assertEqual(len({i['cover'] for i in C}),30)
        self.assertEqual(len(M['games']),11)
        for g in M['games']:
            self.assertTrue((R/'arcade/games'/g['id']/'start.sh').is_file(),g['id'])

    def test_neptuno_11_y_dos_publicaciones_nuevas_fijadas(self):
        gm={g['id']:g for g in M['games']}
        self.assertEqual(gm['neptuno_ataca_zx']['version'],'v1.1.4')
        self.assertEqual(gm['neptuno_ataca_zx']['rom_sha256'], '12fdfefec06d27e59363140cb7a3d5ce9b14862ff4f6083f95145506124840f0')
        self.assertEqual(gm['tarraco']['rom_sha256'], '29a5610d191d0888e870406d2bd96b778684fb902d2b7373b6e4b1624c72a66b')
        self.assertEqual(gm['contacto_2010_sms']['rom_sha256'], 'ed41974b331e041fd99650e3194fb32a63b416e35b332d8b0a82528461ca27d9')
        self.assertEqual(gm['tarraco']['platform'], 'ZX SPECTRUM 128K')
        self.assertEqual(gm['contacto_2010_sms']['file'],'juego.sms')
        for k in ('neptuno_ataca_zx','tarraco','contacto_2010_sms'):
            self.assertEqual(len(gm[k]['rom_fallback_urls']),1)
            self.assertIn(gm[k]['version'], gm[k]['rom_url'])
            self.assertIn('raw.githubusercontent.com',gm[k]['rom_fallback_urls'][0])

    def test_sin_roms_comerciales_y_configuracion_xz128_aislada(self):
        common=(R/'arcade/retroarch/retroarch-core-options.cfg').read_text()
        zx128=(R/'arcade/retroarch/retroarch-core-options-128k.cfg').read_text()
        self.assertIn('fuse_machine = "Spectrum 48K"',common)
        self.assertIn('fuse_machine = "Spectrum 128K"',zx128)
        self.assertEqual(zx128.replace('fuse_machine = "Spectrum 128K"','fuse_machine = "Spectrum 48K"'),common)
        launch=(R/'arcade/retroarch/lanzar.sh').read_text()
        self.assertIn('if [[ "$KIND" == zx128 ]]',launch)
        self.assertIn('TMP_CFG=',launch)
        self.assertNotIn('xrandr',launch)
        self.assertIn('config_save_on_exit = "false"',launch)
        self.assertIn('"zx128"',(R/'arcade/games/tarraco/start.sh').read_text())
        self.assertIn('"sms"',(R/'arcade/games/contacto_2010_sms/start.sh').read_text())

    def test_descarga_verificada_fallback_tras_http22_y_no_acepta_archivos_falsos(self):
        spec=importlib.util.spec_from_file_location('tcw_retro17',R/'PREPARAR_RETRO.py')
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as td:
            data=b'\x00' * 40 + b'TAP DE PRUEBA'
            info={'id':'test_official','rom_name':'test.tap','rom_url':'https://example.invalid/404',
                  'rom_fallback_urls':['https://example.invalid/ok'],
                  'rom_sha256':hashlib.sha256(data).hexdigest()}
            cache=Path(td)
            with patch.object(mod,'CACHE',cache):
                def fake_curl(argv,check):
                    if argv[-1].endswith('/404'):
                        return subprocess.CompletedProcess(argv,22)
                    Path(argv[argv.index('--output')+1]).write_bytes(data)
                    return subprocess.CompletedProcess(argv,0)
                with patch.object(mod.subprocess,'run',side_effect=fake_curl) as run:
                    p=mod.download_one(info,'rom')
                    self.assertEqual(p.read_bytes(),data)
                    self.assertEqual(run.call_count,2)
                p.unlink()
                with patch.object(mod.subprocess,'run',side_effect=lambda argv,check: (Path(argv[argv.index('--output')+1]).write_bytes(b'NO VALIDO'), subprocess.CompletedProcess(argv,0))[1]):
                    with self.assertRaises(RuntimeError):mod.download_one(info,'rom')
                    self.assertFalse(p.exists())

    def test_constructor_comprueba_las_nuevas_roms_y_portadas(self):
        b=(R/'construir_iso.sh').read_text()
        hook=(R/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        for name in ('tarraco/juego.tap','contacto_2010_sms/juego.sms'):
            self.assertIn(name,b)
            self.assertIn(name.split('/')[0],hook)
        self.assertIn('len(files)==30',hook)
        self.assertIn('0.1.16.19-amd64.hybrid.iso',b)
        self.assertIn('PREPARAR_RETRO.py instalar', (R/'CONSTRUIR_EN_BAZZITE.sh').read_text())

if __name__=='__main__':unittest.main()
