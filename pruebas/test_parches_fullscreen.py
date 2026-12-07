import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PATCH=ROOT/'parches/forzar_fullscreen.py'

class Parches(unittest.TestCase):
    def test_circo_fullscreen_siempre(self):
        original='''        self.fullscreen = False
        self.window = pg.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE))
    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN)
        else:
            self.window = pg.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE))
            if ev.key == pg.K_F11:
                self.toggle_fullscreen()
                continue
        ('PANTALLA', 'F11 alterna pantalla completa'),
'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'circo/game.py';p.parent.mkdir();p.write_text(original)
            subprocess.run([sys.executable,str(PATCH),'circo',d],check=True,capture_output=True)
            result=p.read_text()
            self.assertIn('pg.FULLSCREEN',result)
            self.assertIn('self.fullscreen = True',result)
            self.assertNotIn('self.fullscreen = False',result)
            self.assertNotIn('self.window = pg.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE))',result)
            self.assertNotIn('self.toggle_fullscreen()\n',result)
            self.assertIn('if ev.key == pg.K_F11:\n                continue',result)
            self.assertNotIn('F11 alterna',result)

    def test_contacto_fullscreen_desktop_siempre(self):
        original='''bool running=true,fullscreen=false,pause=false,confirmHeld=false;
win=SDL_CreateWindow("CONTACTO 2010 · V1.2 · Tony C. Ware",0x2FFF0000,0x2FFF0000,1280,720,0x4|0x20);
static constexpr int MENU_ITEMS=5;
const char* names[]={"EMPEZAR","PANTALLA COMPLETA","OPCIONES","REPRODUCTOR MUSICAL","SALIR"};
text(std::string(names[i])+(i==1?(fullscreen?" · SÍ":" · NO"):""),480,y+6,21);
WASD / CURSORES / MANDO · ENTER / A · F11 COMPLETA
void toggleFullscreen(){fullscreen=!fullscreen;int ret=SDL_SetWindowFullscreen(win,fullscreen?0x1001:0);if(ret){fullscreen=!fullscreen;std::cerr<<"Pantalla completa: "<<SDL_GetError()<<"\\n";}}
if(code==1073741892){toggleFullscreen();return;} // F11
     case 0:start(1);break;
     case 1:toggleFullscreen();break;
     case 2:mode=AUDIO_OPTIONS;menuOption=0;stateTime=0;break;
     case 3:mode=JUKEBOX;playerIndex=0;playingIndex=-1;stateTime=0;jukebox_stop();break;
     case 4:running=false;break;
    bool wrapUp=menuIndex==4;
    key(1073741905);key(1073741905);
    key(13);bool audioMenu=mode==AUDIO_OPTIONS;
    for(int i=0;i<3;i++)key(1073741905);
    std::cout<<"MENÚ LIMPIO: "<<(ok?"OK":"ERROR")<<" 5 opciones="<<MENU_ITEMS;
'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fuentes/contacto_native.cpp';p.parent.mkdir();p.write_text(original)
            subprocess.run([sys.executable,str(PATCH),'contacto',d],check=True,capture_output=True)
            result=p.read_text()
            self.assertIn('0x2FFF0000,0x2FFF0000,1280,720,0x4|0x1001);',result)
            self.assertNotIn('0,0,1920,1080,0x4|0x10);',result)
            self.assertNotIn('SDL_GetCurrentDisplayMode',result)
            self.assertNotIn('SDL_SetWindowPosition',result)
            self.assertNotIn('SDL_DisplayMode',result)
            self.assertIn('static constexpr int MENU_ITEMS=4;',result)
            self.assertNotIn('PANTALLA COMPLETA',result)
            self.assertNotIn('case 4:running=false',result)
            self.assertIn('case 3:running=false',result)
            self.assertIn('bool wrapUp=menuIndex==3;',result)
            self.assertIn('for(int i=0;i<2;i++)key(1073741905);',result)
            self.assertIn('<<" 4 opciones="<<MENU_ITEMS',result)

    def test_parche_falla_si_el_codigo_original_cambia(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'circo/game.py';p.parent.mkdir();p.write_text('print("cambio en fuente")')
            r=subprocess.run([sys.executable,str(PATCH),'circo',d],capture_output=True,text=True)
            self.assertNotEqual(r.returncode,0)
            self.assertEqual(p.read_text(),'print("cambio en fuente")')

if __name__=='__main__':unittest.main()
