import json
import random
import struct
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'arcade'))
from reproductor import MusicPlayer, TRACKS, load_vu

ROOT=Path(__file__).resolve().parents[1]

class FakeAudio:
    def __init__(self):self.track=None;self.position=60000;self.volume=None;self.playstart=0
    def set_endevent(self,event):self.ev=event
    def load(self,path):self.track=path
    def set_volume(self,vol):self.volume=vol
    def play(self,start=0):self.playstart=start
    def stop(self):pass
    def get_pos(self):return self.position
    def pause(self):pass
    def unpause(self):pass

class FakeMixer:
    def __init__(self):self.music=FakeAudio();self.active=True
    def get_init(self):return self.active
    def init(self,**k):self.active=True
    def quit(self):self.active=False

class FakePg:
    class error(Exception):pass
    USEREVENT=20
    def __init__(self):self.mixer=FakeMixer()

class TestAudio(unittest.TestCase):
    def test_report(self):
        r=json.loads((ROOT/'NORMALIZACION_AUDIO.json').read_text())
        self.assertEqual(len(r['canciones']),5)
        for c in r['canciones']:
            self.assertLessEqual(abs(c['despues_lufs']+17),0.2)
            self.assertLessEqual(c['despues_pico_dbTP'],-1.5)
            self.assertGreater(c['duracion_s'],180)

    def test_real_vu_normalizado_por_canal(self):
        for name in TRACKS:
            path=ROOT/'arcade/audio'/(name+'.vu')
            step,duration,raw=load_vu(path)
            self.assertEqual(step,40)
            self.assertGreater(duration,180000)
            self.assertGreater(len(set(raw[::2])),20)
            self.assertGreater(len(set(raw[1::2])),20)
        self.assertNotEqual((ROOT/'arcade/audio/Arcade Dreams.vu').read_bytes(),
                            (ROOT/'arcade/audio/Solitary Chord.vu').read_bytes())

    def test_sound_test_deck_cinco_pistas_y_controles(self):
        with tempfile.TemporaryDirectory() as temp:
            pg=FakePg()
            player=MusicPlayer(pg,ROOT/'arcade/audio',Path(temp),rng=random.Random(3))
            for name in TRACKS:
                self.assertTrue(player.play_track(name))
                self.assertEqual(player.name,name)
                self.assertFalse(player.deck_stopped)
                player.toggle_pause()
                self.assertTrue(player.deck_paused)
                player.toggle_pause()
                self.assertFalse(player.deck_paused)
                player.stop_track()
                self.assertTrue(player.deck_stopped)
                self.assertEqual(player.position_ms(),0)
                player.toggle_pause()
                self.assertFalse(player.deck_stopped)
                self.assertEqual(player.name,name)
            player.shutdown()

    def test_jukebox_sin_repeticion_y_con_fundidos(self):
        with tempfile.TemporaryDirectory() as temp:
            pg=FakePg()
            player=MusicPlayer(pg,ROOT/'arcade/audio',Path(temp),rng=random.Random(123))
            self.assertIn(player.name,TRACKS)
            before=player.name
            player.next_track()
            self.assertNotEqual(player.name,before)
            player.update(.04)
            self.assertTrue(player.level_l>0 or player.level_r>0)
            player.ramp(0,0.6)
            for i in range(16):player.update(.04)
            self.assertEqual(player.gain,0)
            player.pause_for_game()
            self.assertFalse(pg.mixer.active)
            player.resume_after_game()
            self.assertTrue(pg.mixer.active)
            self.assertEqual(player.ramp_target,1)
            self.assertGreater(pg.mixer.music.playstart,0)
            player.set_volume(.4)
            player.set_music(False)
            self.assertFalse(player.enabled)
            self.assertEqual(json.loads(player.options_file.read_text())['music'],False)

if __name__=='__main__':unittest.main()
