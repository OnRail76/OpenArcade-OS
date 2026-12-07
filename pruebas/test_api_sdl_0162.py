"""La API SDL pública de GRIT NOVA no equivale a SDL.h completo."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'parches/verificar_api_sdl.py'
PATCH = ROOT / 'parches/forzar_fullscreen.py'


class CompatibilidadSDL(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for p in ('fuentes', 'motor'):
            (self.root / p).mkdir()
        self.cpp = self.root/'fuentes/contacto_native.cpp'
        self.hpp = self.root/'motor/grit_nova_engine.hpp'
        self.hpp.write_text('extern "C" {\nstruct SDL_Window;\nSDL_Window* SDL_CreateWindow(const char*,int,int,int,int,unsigned);\n}\n')

    def _check(self):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.root)], capture_output=True, text=True)

    def test_ventana_1080p_sin_declaraciones_extra(self):
        self.cpp.write_text('''void inicio(){ SDL_CreateWindow("CONTACTO",0,0,1920,1080,0x4|0x10); }''')
        result = self._check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_acepta_typedef_sdl_audio_device_del_motor_original(self):
        self.hpp.write_text(self.hpp.read_text() + 'typedef unsigned SDL_AudioDeviceID;\n')
        self.cpp.write_text('SDL_AudioDeviceID auddev=0; void init(){ SDL_CreateWindow("A",0,0,1920,1080,20); }')
        result=self._check()
        self.assertEqual(result.returncode,0,result.stderr)

    def test_rechaza_las_tres_apis_que_fallaron_en_bazzite(self):
        self.cpp.write_text('''void inicio(){\nSDL_DisplayMode modoActual{};\nSDL_GetCurrentDisplayMode(0,&modoActual);\nSDL_SetWindowPosition(nullptr,0,0);\n}''')
        result = self._check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('SDL_GetCurrentDisplayMode', result.stderr)
        self.assertIn('SDL_SetWindowPosition', result.stderr)
        self.assertIn('SDL_DisplayMode', result.stderr)

    def test_constructor_verifica_api_y_compila_nativos_antes_del_resto(self):
        prepare = (ROOT/'PREPARAR_NATIVOS_FULLSCREEN.sh').read_text()
        self.assertLess(prepare.index('forzar_fullscreen.py" contacto'),prepare.index('verificar_api_sdl.py'))
        self.assertLess(prepare.index('verificar_api_sdl.py'),prepare.index('desarrollo/COMPILAR_LINUX.sh'))
        build = (ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text()
        self.assertLess(build.index('STAGE=nativos_contacto_circo'),build.index('STAGE=nucleo_fuse'))
        self.assertLess(build.index('STAGE=nucleo_fuse'),build.index('STAGE=nucleos_atari_master'))

    @unittest.skipUnless(shutil.which('g++'), 'sin g++')
    def test_sintaxis_cpp_ventana_1080p_con_cabecera_restringida(self):
        # No sustituye la compilación completa con motor/audio, pero reproduce
        # la interfaz limitada que rompía la build 0.1.16.1.
        p=self.root/'mini.cpp'
        p.write_text('''
extern "C" { struct SDL_Window; SDL_Window* SDL_CreateWindow(const char*,int,int,int,int,unsigned); }
void init(){ SDL_Window* win=SDL_CreateWindow("CONTACTO 2010",0,0,1920,1080,0x4|0x10); (void)win; }
''')
        result=subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-fsyntax-only',str(p)],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)


if __name__=='__main__': unittest.main()
