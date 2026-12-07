from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
class TestVideoRetroarch(unittest.TestCase):
    def test_video_driver_gl_tras_diagnostico(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        self.assertNotIn('video_driver =',cfg)
        self.assertIn('video_fullscreen = "true"',cfg)
        self.assertIn('video_windowed_fullscreen = "true"',cfg)
    def test_x11_y_software_solo_opcional(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        self.assertNotIn('export SDL_VIDEODRIVER=',launcher)
        self.assertNotIn('export SDL_RENDER_DRIVER=',launcher)
        self.assertIn('exec "$BIN" --verbose',launcher)
    def test_core_paths_unchanged(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        for core in ('fuse_libretro.so','gambatte_libretro.so','atari800_libretro.so','gearsystem_libretro.so'):
            self.assertIn(core,launcher)
    def test_real_hardware_logs(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        self.assertIn('retroarch.log',launcher)
        self.assertTrue((ROOT/'debian/includes.chroot/usr/local/bin/tcw-ver-retroarch').exists())
    def test_sound_and_gamepad_preserved(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        for line in ('audio_driver = "sdl2"','input_quit_gamepad_combo = "4"'):
            self.assertIn(line,cfg)
