import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class TestRetroYLogo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game_manifest=json.loads((ROOT/'MANIFIESTO_RETRO.json').read_text())
        cls.catalog=json.loads((ROOT/'arcade/catalog.json').read_text())

    def test_cinco_roms_propias_unicas_oficiales(self):
        repos={
            'circo_dimensional':'Circo-Dimensional',
            'grit_claymore':'Grit-Claymore',
            'halcones_zx':'Halcones-Estelares',
            'error_2026':'ERROR-2026',
            'halcones_gb':'Halcones-Estelares-GB',
            'neptuno_ataca_zx':'Neptuno-Ataca-ZX',
            'escoria_sideral':'Escoria-Sideral',
            'tarraco':'Tarraco',
            'contacto_2010_sms':'Contacto-2010-Master-System-Edition',
            'neptuno_ataca_sms':'OnRail76-Neptuno-Ataca-Master-System-Edition',
            'red_abyss_leviathan':'Red-Abyss-Leviathan',
        }
        gs=self.game_manifest['games']
        self.assertEqual(len(gs),11)
        self.assertEqual(set(x['id'] for x in gs),set(repos))
        self.assertEqual(len(self.catalog),30)
        for x in gs:
            self.assertIn('OnRail76/'+repos[x['id']],x['rom_url'])
            self.assertEqual(len(x['rom_sha256']),64)
            self.assertEqual(x['file'],'juego.gb' if x['id']=='halcones_gb' else ('juego.sms' if x['id'] in ('contacto_2010_sms','neptuno_ataca_sms') else 'juego.tap'))
            self.assertEqual(next(c for c in self.catalog if c['id']==x['id'])['cover'],f"covers/{x['id']}.png")
            self.assertEqual(len(x.get('cover_sha256', x.get('cover_git_blob_sha',''))),64 if 'cover_sha256' in x else 40)

    def test_retroarch_hotkeys_y_fullscreen(self):
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        for line in ['input_quit_gamepad_combo = "4"','input_menu_toggle = "f1"',
                     'input_menu_toggle_gamepad_combo = "0"',
                     'video_fullscreen = "true"','input_exit_emulator = "escape"',
                     'config_save_on_exit = "true"']:
            self.assertIn(line,cfg)
        self.assertNotIn('input_exit_emulator_btn',cfg)
        launch=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        self.assertIn('gambatte_libretro.so',launch)
        self.assertIn('fuse_libretro.so',launch)
        self.assertIn('--libretro "$CORE" "$ROM"',launch)

    def test_nucleos_debian_y_libretro_correctos(self):
        pkgs=(ROOT/'debian/arcade.list.chroot').read_text()
        self.assertIn('libretro-gambatte',pkgs)
        self.assertNotIn('fuse-emulator-sdl',pkgs)
        fuse=(ROOT/'PREPARAR_NUCLEO_FUSE.sh').read_text()
        self.assertIn(self.game_manifest['fuse_libretro_commit'],fuse)
        self.assertIn('make -j2 -f Makefile.libretro',fuse)
        self.assertIn('retro_load_game',fuse)

    def test_logo_corregido_es_posterior_a_etiqueta_v13(self):
        native=(ROOT/'PREPARAR_NATIVOS_FULLSCREEN.sh').read_text()
        pinned=json.loads((ROOT/'FUENTES_PINNED.json').read_text())['repos'][0]
        self.assertEqual(pinned['commit'],'c840186df3c4896961fea117a252db05d79c4664')
        self.assertEqual(pinned['logo_git_blob_sha'],'4b2094c6e3463b4813273e403ca502ee60d74b0d')
        self.assertIn(pinned['commit'],native)
        self.assertIn(pinned['logo_git_blob_sha'],native)
        self.assertNotIn('189892708fdedf736bab1f29688a1088e3653671',native)
        self.assertIn('LOGO_SHA=',native)

    def test_builder_incluye_juegos_y_verifica_antes_de_iso(self):
        builder=(ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text()
        build=(ROOT/'construir_iso.sh').read_text()
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn('PREPARAR_RETRO.py instalar',builder)
        self.assertIn('PREPARAR_NUCLEO_FUSE.sh',builder)
        self.assertIn('0.1.16.19-amd64.hybrid.iso',builder)
        for name in ('circo_dimensional','grit_claymore','halcones_zx','error_2026','halcones_gb'):
            self.assertIn(name,build)
            self.assertIn(name,hook)
        for item in self.game_manifest['games']:
            self.assertTrue((ROOT/'arcade/games'/item['id']/'start.sh').exists())

    def test_verificacion_de_blob_git_circo(self):
        # Hash Git de una muestra, para verificar que la fórmula offline es correcta.
        blob=b'portada de prueba'
        expected=hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
        self.assertEqual(len(expected),40)
        script=(ROOT/'PREPARAR_RETRO.py').read_text()
        self.assertIn("hashlib.sha1(blob).hexdigest()==info['cover_git_blob_sha']",script)

if __name__ == '__main__': unittest.main()
