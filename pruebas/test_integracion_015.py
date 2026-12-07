"""Regression suite for 13-game catalog and no floating RA notifications."""
import hashlib,importlib.util,json,re,tempfile,unittest
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]

class NewArcadeRules(unittest.TestCase):
    def test_six_local_games_are_authentic(self):
        spec=importlib.util.spec_from_file_location('local015',ROOT/'PREPARAR_JUEGOS_LOCALES.py')
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        checked=m.verify()
        self.assertEqual(len(checked),6)
        self.assertEqual({x[0]['rom_ext'] for x in checked},{'xex','car','sms'})
        for game,rom,cover in checked:
            self.assertEqual(hashlib.sha256(rom).hexdigest(),game['rom_sha256'])
            self.assertEqual(hashlib.sha256(cover).hexdigest(),game['cover_sha256'])
    def test_covers_are_directly_resized_not_contained(self):
        spec=importlib.util.spec_from_file_location('covers015',ROOT/'PREPARAR_CARATULAS.py')
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        self.assertEqual(len(m.FILE_MAP),27)
        with tempfile.TemporaryDirectory() as td:
            t=Path(td)
            for wh in [(160,200),(4000,1200),(1500,2500),(750,845)]:
                image=Image.new('RGB',wh,(91,128,76))
                src=t/'old.png';dst=t/'new.png';image.save(src)
                before,rect,after=m.convertir(src,dst)
                self.assertEqual(before,wh)
                self.assertEqual(rect,(0,0,600,846))
                self.assertEqual(after,(600,846))
                with Image.open(dst) as out:
                    self.assertEqual(out.getpixel((0,0)),(91,128,76))
                    self.assertEqual(out.getpixel((599,845)),(91,128,76))
    def test_13_games_and_native_stable(self):
        cat=json.loads((ROOT/'arcade/catalog.json').read_text())
        self.assertEqual(len(cat),30)
        self.assertEqual(sum(x.get('section')=='coleccion' for x in cat),19)
        self.assertEqual(len({x['id'] for x in cat}),30)
        self.assertEqual(len({x['cover'] for x in cat}),30)
        self.assertEqual(len([x for x in cat if 'ATARI 130XE' in x['platform']]),5)
        self.assertEqual(len([x for x in cat if 'SEGA MASTER' in x['platform']]),3)
        self.assertEqual(len([x for x in cat if 'LINUX NATIVO' in x['platform']]),2)
    def test_atari_gearsystem_launchers_and_build(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        cfg=(ROOT/'arcade/retroarch/retroarch-core-options.cfg').read_text()
        for item in ('atari800_libretro.so','gearsystem_libretro.so','atari)','sms)'):
            self.assertIn(item,launcher)
        for setting in ('atari800_system = "130XE (128K)"','atari800_os_xl = "AltirraOS"',
                        'gearsystem_system = "Master System / Mark III"','gearsystem_bios_sms = "Disabled"'):
            self.assertIn(setting,cfg)
        build=(ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text()
        self.assertIn('PREPARAR_JUEGOS_LOCALES.py instalar',build)
        self.assertIn('PREPARAR_NUCLEOS_ADICIONALES.sh',build)
        self.assertIn('PREPARAR_CARATULAS.py',build)
        self.assertLess(build.index('PREPARAR_JUEGOS_LOCALES.py instalar'),build.index('PREPARAR_CARATULAS.py'))
    def test_no_floating_notifications_or_last_disc(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        values=dict(re.findall(r'^([a-z_]+)\s*=\s*"([^\"]+)"',cfg,re.M))
        self.assertEqual(values['video_font_enable'],'false')
        self.assertEqual(values['global_core_options'],'true')
        self.assertEqual(values['game_specific_options'],'false')
        self.assertEqual(values['menu_enable_widgets'],'false')
        self.assertEqual(values['initial_disk_change_enable'],'false')
        for k,v in values.items():
            if k.startswith('notification_show_'):self.assertEqual(v,'false')
        self.assertEqual(values['input_menu_toggle'],'f1')
        self.assertEqual(values['input_quit_gamepad_combo'],'4')
        self.assertEqual(values['audio_driver'],'sdl2')
        self.assertEqual(values['audio_enable'],'true')
        self.assertEqual(values['audio_mute_enable'],'false')
    def test_13_covers_fill_exact_frame(self):
        sel=(ROOT/'arcade/selector.py').read_text()
        self.assertIn("'principal':(247,340)",sel)
        self.assertIn("'lateral':(224,308)",sel)
        self.assertIn('self.canvas.blit(image,',sel)
        self.assertIn('self.rect(RED if chosen else LINE,(x,y,w,h)',sel)
        self.assertNotIn('ImageOps.contain', (ROOT/'PREPARAR_CARATULAS.py').read_text())
        self.assertNotIn('GaussianBlur', (ROOT/'PREPARAR_CARATULAS.py').read_text())
if __name__=='__main__':unittest.main()
