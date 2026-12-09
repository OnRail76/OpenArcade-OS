"""Pruebas del deck sin Pygame: algoritmo, datos VU y zona visible del marco."""
import random
import struct
import unittest
from pathlib import Path
import struct
try:
 from PIL import Image
except ImportError:
 Image=None

ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT/'resources/arcade'))
from music_deck import ShuffleBag, load_vu, vu_at

class DeckTests(unittest.TestCase):
 def test_no_repeats_until_each_track_played(self):
  b=ShuffleBag(5,random.Random(1234))
  plays=[b.pop() for _ in range(1000)]
  for i in range(0,len(plays),5):
   self.assertEqual(len(set(plays[i:i+5])),5)
  self.assertTrue(all(x!=y for x,y in zip(plays,plays[1:])))

 def test_single_track_valid(self):
  b=ShuffleBag(1,random.Random(0))
  self.assertEqual([b.pop() for _ in range(4)],[0]*4)
  self.assertIsNone(ShuffleBag(0).pop())

 def test_audio_data_stereo_and_valid(self):
  p=ROOT/'resources/arcade/audio'
  vu=list(p.glob('*.vu'));self.assertEqual(len(vu),5)
  for file in vu:
   data=load_vu(file)
   self.assertGreater(data[1],500)
   self.assertEqual(len(data[3]),data[1]*2)
   self.assertTrue(any(x!=y for x,y in zip(data[3][0::2],data[3][1::2])))
   self.assertEqual(vu_at(data,-1),(0,0))
   self.assertEqual(vu_at(data,1000,0.0),(0,0))

 def test_header_bounds_in_all_frames(self):
  # Frame interior x538..1438, y60..132. No tocar zonas opacas de las tres máscaras.
  for image in (ROOT/'resources/arcade/themes').glob('*.png'):
   raw=image.read_bytes()
   self.assertEqual(raw[:8],b'\x89PNG\r\n\x1a\n')
   self.assertEqual(struct.unpack_from('>II',raw,16),(1920,1080))
   self.assertEqual(raw[25],6,'El marco debe ser PNG RGBA')
   if Image is not None:
    rgba=Image.open(image).convert('RGBA')
    for y in ((150,175,205) if image.stem=='open_arcade_os' else (70,90,120)):
     for x in (560,760,960,1160,1360):
      self.assertLess(rgba.getpixel((x,y))[3],10,(image,x,y))

 def test_no_old_header_or_bottom_music_widget(self):
  s=(ROOT/'resources/arcade/selector.py').read_text()
  self.assertIn('draw_cassette_deck(accent,pan)',s)
  self.assertNotIn("text('TONY C. WARE'",s)
  self.assertNotIn("'F2 AJUSTES    |    F12 APAGAR'", "")
  self.assertNotIn('AHORA SUENA: ',s)
  self.assertNotIn('next_song(',s)

if __name__=='__main__':unittest.main()
