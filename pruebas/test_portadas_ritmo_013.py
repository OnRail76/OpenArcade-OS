"""Reglas de la versión 0.1.13: 7 carátulas idénticas, 1x y sin borde ZX."""
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]

def cargar_convertidor():
    spec=importlib.util.spec_from_file_location('preparar_caratulas_013',ROOT/'PREPARAR_CARATULAS.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class TestRitmoPortadas(unittest.TestCase):
    def test_ajustes_sincronismo_por_core(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        for line in ['audio_sync = "true"','video_vsync = "true"',
                     'video_swap_interval = "1"','video_threaded = "false"',
                     'vrr_runloop_enable = "true"', 'fastforward_ratio = "1.0"',
                     'input_toggle_fast_forward = "nul"','input_hold_fast_forward = "nul"',
                     'input_quit_gamepad_combo = "4"', 'input_menu_toggle = "f1"']:
            self.assertIn(line,cfg)

    def test_fuse_borde_oculto_y_48k(self):
        cfg=(ROOT/'arcade/retroarch/retroarch-core-options.cfg').read_text()
        self.assertIn('fuse_size_border = "none"',cfg)
        self.assertIn('fuse_emulation_speed = "100"',cfg)
        self.assertIn('fuse_fast_load = "enabled"',cfg)
        self.assertIn('fuse_load_sound = "disabled"',cfg)
        self.assertIn('fuse_machine = "Spectrum 48K"',cfg)
        self.assertNotIn('fuse_hide_border',cfg)
        self.assertNotIn('fuse_size_border = "full"',cfg)

    def test_siete_carátulas_en_el_mismo_lienzo(self):
        m=cargar_convertidor()
        self.assertEqual((m.PORTADA_W,m.PORTADA_H),(600,846))
        self.assertEqual(len(m.FILE_MAP),27)
        sizes=[(400,650),(1300,600),(720,720),(1200,2200),(612,846),(250,1250),(950,1280)]
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for i,size in enumerate(sizes):
                src=root/f'original_{i}.png';dst=root/f'normalizada_{i}.png'
                Image.new('RGB',size,(150,40,70)).save(src)
                before,area,after=m.convertir(src,dst)
                self.assertEqual(before,size)
                self.assertEqual(after,(600,846))
                self.assertEqual(Image.open(dst).size,(600,846))
                x,y,w,h=area
                self.assertGreater(w,0);self.assertGreater(h,0)
                self.assertLessEqual(x+w,600);self.assertLessEqual(y+h,846)
                # No se descarta contenido: ambas dimensiones se encajan dentro del lienzo.
                self.assertEqual((x,y,w,h),(0,0,600,846))

    def test_el_selector_cachea_miniaturas(self):
        s=(ROOT/'arcade/selector.py').read_text()
        self.assertIn("'principal':(247,340)",s)
        self.assertIn("'lateral':(224,308)",s)
        cover=s.split('    def draw_cover(',1)[1].split('    def library(',1)[0]
        self.assertNotIn('pg.transform.smoothscale',cover)

    def test_archivos_retienen_siete_juegos(self):
        cats=json.loads((ROOT/'arcade/catalog.json').read_text())
        self.assertEqual(len(cats),30)
        self.assertEqual(len({c['cover'] for c in cats}),30)

if __name__=='__main__':unittest.main()
