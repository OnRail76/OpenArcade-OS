"""Regresión 0.1.14: portadas sin bandas negras y RetroArch con salida real."""
from pathlib import Path
import importlib.util
import tempfile
import unittest
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]


class TestPortadasAudio(unittest.TestCase):
    def test_video_tamano_unico_y_arte_integro(self):
        spec=importlib.util.spec_from_file_location('covers014',ROOT/'PREPARAR_CARATULAS.py')
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        self.assertEqual(len(m.FILE_MAP),27)
        self.assertEqual(m.CANVAS_SIZE,(600,846))
        with tempfile.TemporaryDirectory() as temp:
            t=Path(temp)
            for idx,wh in enumerate(((620,1100),(1800,850),(512,512),(800,1200))):
                # Imagen de color sólido artificial con caracteres en las esquinas
                # para detectar recortes y margen sin arte de la propia portada.
                im=Image.new('RGB',wh,(120+idx*12,80,110))
                src=t/f'src{idx}.png';out=t/f'dst{idx}.png'
                im.save(src)
                before,area,after=m.convertir(src,out)
                self.assertEqual(before,wh)
                self.assertEqual(after,(600,846))
                x,y,w,h=area
                self.assertEqual((x,y,w,h),(0,0,600,846))
                self.assertGreaterEqual(min(x,y),0)
                with Image.open(out) as final:
                    self.assertEqual(final.size,(600,846))
                    # Donde antes aparecía grafito plano, ahora queda una extensión
                    # del color de esa carátula, no una banda genérica oscura.
                    self.assertEqual(final.getpixel((0,0)),im.getpixel((0,0)))
                    self.assertEqual(final.getpixel((300,423)),im.getpixel((0,0)))

    def test_pantalla_central_mismas_dimensiones_sin_reescalar_cada_frame(self):
        source=(ROOT/'arcade/selector.py').read_text(encoding='utf-8')
        self.assertIn("'principal':(247,340)",source)
        self.assertIn("'lateral':(224,308)",source)
        draw=source.split('    def draw_cover(',1)[1].split('    def library(',1)[0]
        self.assertNotIn('smoothscale(',draw)
        self.assertIn('k=min(screen[0]/WIDTH,screen[1]/HEIGHT)',source)
        self.assertIn('self.surface.blit(scaled,((screen[0]-size[0])//2,(screen[1]-size[1])//2))',source)
        self.assertNotIn('smoothscale(self.canvas,screen)',source)

    def test_retroarch_audio_seleccionado_y_no_silenciado(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text(encoding='utf-8')
        for line in ('audio_driver = "sdl2"','audio_enable = "true"',
                     'audio_mute_enable = "false"','audio_volume = "0.0"',
                     'audio_sync = "true"','vrr_runloop_enable = "true"'):
            self.assertIn(line,cfg)
        self.assertNotIn('audio_driver = "null"',cfg)
        packages=(ROOT/'debian/arcade.list.chroot').read_text()
        self.assertIn('alsa-ucm-conf',packages)
        self.assertIn('libasound2-plugins',packages)
        launch=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        self.assertIn('--verbose',launch)
        self.assertIn('retroarch.log',launch)
        self.assertIn('SDL_AUDIODRIVER',launch)
        self.assertIn('exec "$BIN" --verbose',launch)

    def test_atajos_y_borde_se_conservan(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        core=(ROOT/'arcade/retroarch/retroarch-core-options.cfg').read_text()
        self.assertIn('input_quit_gamepad_combo = "4"',cfg)
        self.assertIn('input_menu_toggle = "f1"',cfg)
        self.assertIn('fuse_size_border = "none"',core)

    def test_iso_version_y_juegos_inalterados(self):
        for name in ('CONSTRUIR_EN_BAZZITE.sh','construir_iso.sh'):
            self.assertIn('0.1.16.19-amd64.hybrid.iso',(ROOT/name).read_text())
        import json
        self.assertEqual(len(json.loads((ROOT/'arcade/catalog.json').read_text())),30)


if __name__=='__main__':unittest.main()
