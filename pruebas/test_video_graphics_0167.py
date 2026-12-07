"""Regresiones retro: los drivers de video YA NO se controlan por F3.

El flujo experimental 0.1.16.7 queda reemplazado en 0.1.16.8.
"""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]

class TestVideoGlobal(unittest.TestCase):
    def test_sin_video_impuesto_por_core(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        self.assertNotIn('video_driver =',cfg)
        self.assertIn('config_save_on_exit = "true"',cfg)
        self.assertIn('audio_driver = "sdl2"',cfg)
    def test_perfil_global_y_menu_comun(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        menu=(ROOT/'arcade/retroarch/configurar.sh').read_text()
        self.assertIn('perfil_global.sh',launcher)
        self.assertIn('perfil_global.sh',menu)
        self.assertNotIn('retro-video',launcher)
        self.assertNotIn('SDL_RENDER_DRIVER',launcher.split('exec ')[-1])
        self.assertIn('exec "$BIN"',launcher)
    def test_f3_abre_menu_sin_reintentos(self):
        selector=(ROOT/'arcade/selector.py').read_text()
        self.assertIn('def configure_retroarch(self):',selector)
        self.assertIn("getattr(pg,'K_F3',-1)",selector)
        self.assertIn("self.configure_retroarch()",selector)
        self.assertNotIn('self.cycle_retro_video()',selector)
        self.assertEqual(selector.count('cp=subprocess.run(args'),1)
    def test_core_paths_and_native_games(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        for core in ('fuse_libretro.so','gambatte_libretro.so','atari800_libretro.so','gearsystem_libretro.so'):
            self.assertIn(core,launcher)
        for name in ('contacto_2010','circo_dimensional_2'):
            self.assertTrue((ROOT/'arcade/games'/name/'start.sh').is_file())

if __name__=='__main__': unittest.main()
