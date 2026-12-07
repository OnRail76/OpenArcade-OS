#!/usr/bin/env python3
"""Parches delimitados a fullscreen para versiones fijadas de los juegos.

No cambian las versiones generales de GitHub, solo los sources en el constructor.
Abortan si el codigo fuente deja de coincidir con las cadenas revisadas.
"""
from pathlib import Path
import sys


def replace_once(source: str, old: str, new: str, label: str) -> str:
    found = source.count(old)
    if found != 1:
        raise RuntimeError(f'{label}: se esperaban 1 coincidencia; encontradas {found}. No se aplicó el parche.')
    return source.replace(old, new, 1)


def contacto(root: Path) -> None:
    p = root / 'fuentes/contacto_native.cpp'
    source = p.read_text(encoding='utf-8')
    source = replace_once(source,
        'bool running=true,fullscreen=false,pause=false,confirmHeld=false;',
        'bool running=true,fullscreen=true,pause=false,confirmHeld=false;', 'contacto: estado fullscreen')
    # SDL_WINDOW_FULLSCREEN_DESKTOP (0x1001) crea fullscreen al inicio,
    # sin seleccionar ni imponer un modo de pantalla de Xorg. La ABI del motor
    # es SDL2 reducida; la constante SDL2 numérica evita añadir funciones.
    source = replace_once(source,
        '0x2FFF0000,0x2FFF0000,1280,720,0x4|0x20);',
        '0x2FFF0000,0x2FFF0000,1280,720,0x4|0x1001);',
        'contacto: fullscreen desktop SDL2 independiente de xrandr')
    source = replace_once(source,
        'static constexpr int MENU_ITEMS=5;',
        'static constexpr int MENU_ITEMS=4;', 'contacto: cuatro opciones')
    source = replace_once(source,
        'const char* names[]={"EMPEZAR","PANTALLA COMPLETA","OPCIONES","REPRODUCTOR MUSICAL","SALIR"};',
        'const char* names[]={"EMPEZAR","OPCIONES","REPRODUCTOR MUSICAL","SALIR"};',
        'contacto: menu sin modo ventana')
    source = replace_once(source,
        'std::string(names[i])+(i==1?(fullscreen?" · SÍ":" · NO"):"")',
        'std::string(names[i])', 'contacto: estado fullscreen menu')
    source = replace_once(source,
        'WASD / CURSORES / MANDO · ENTER / A · F11 COMPLETA',
        'WASD / CURSORES / MANDO · ENTER / A', 'contacto: ayuda del titulo')
    source = replace_once(source,
        'void toggleFullscreen(){fullscreen=!fullscreen;int ret=SDL_SetWindowFullscreen(win,fullscreen?0x1001:0);if(ret){fullscreen=!fullscreen;std::cerr<<"Pantalla completa: "<<SDL_GetError()<<"\\n";}}',
        'void toggleFullscreen(){ /* ARCADE OS: la pantalla completa es obligatoria. */ }',
        'contacto: desactivar cambio')
    source = replace_once(source,
        'if(code==1073741892){toggleFullscreen();return;} // F11',
        'if(code==1073741892){return;} // F11 deshabilitada en ARCADE OS',
        'contacto: F11 deshabilitada')
    source = replace_once(source,
        'case 0:start(1);break;\n     case 1:toggleFullscreen();break;\n     case 2:mode=AUDIO_OPTIONS;menuOption=0;stateTime=0;break;\n     case 3:mode=JUKEBOX;playerIndex=0;playingIndex=-1;stateTime=0;jukebox_stop();break;\n     case 4:running=false;break;',
        'case 0:start(1);break;\n     case 1:mode=AUDIO_OPTIONS;menuOption=0;stateTime=0;break;\n     case 2:mode=JUKEBOX;playerIndex=0;playingIndex=-1;stateTime=0;jukebox_stop();break;\n     case 3:running=false;break;',
        'contacto: menu sin tecla de fullscreen')
    # La versión oficial v1.3 conserva una autoprueba del menú de 5 opciones.
    # Ajustarla para que también compruebe el menú de 4 opciones del kiosco.
    # Se aplica solo cuando la fuente incluye esta prueba; versiones anteriores
    # y muestras reducidas de tests pueden no incluirla.
    menu_selftest = 'bool wrapUp=menuIndex==4;'
    if menu_selftest in source:
        source = replace_once(source, menu_selftest,
            'bool wrapUp=menuIndex==3;', 'contacto: autoprueba circular del menú')
        source = replace_once(source,
            'key(1073741905);key(1073741905);\n    key(13);bool audioMenu=',
            'key(1073741905);\n    key(13);bool audioMenu=',
            'contacto: autoprueba menú audio')
        source = replace_once(source,
            'for(int i=0;i<3;i++)key(1073741905);',
            'for(int i=0;i<2;i++)key(1073741905);',
            'contacto: autoprueba reproductor')
        source = replace_once(source,
            '<<" 5 opciones="<<MENU_ITEMS',
            '<<" 4 opciones="<<MENU_ITEMS',
            'contacto: autoprueba número de opciones')
    # El código público sigue mostrando V1.2 en el título de ventana,
    # aunque la etiqueta fuente v1.3 es la edición oficial. Solo en el kiosco
    # adecuamos el título, sin cambiar gráficos ni mecánicas.
    old_title = 'win=SDL_CreateWindow("CONTACTO 2010 · V1.2 · Tony C. Ware"'
    if old_title in source:
        source = replace_once(source, old_title,
            'win=SDL_CreateWindow("CONTACTO 2010 · V1.3 · Tony C. Ware"',
            'contacto: título de ventana acorde a release')
    p.write_text(source, encoding='utf-8')
    print('CONTACTO 2010: SDL fullscreen desktop propio, sin xrandr ni resolución forzada; F11 ignorada.')


def circo(root: Path) -> None:
    p = root / 'circo/game.py'
    source = p.read_text(encoding='utf-8')
    source = replace_once(source,
        'self.fullscreen = False\n        self.window = pg.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE))',
        '''# ARCADE OS: sin modo ventana. Tamaño nativo de escritorio sin
        # cambio de resolucion. En Xorg kiosco no necesitamos gestor de ventanas.
        self.fullscreen = True
        self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN)''',
        'circo: abrir a tamaño del escritorio sin bordes')
    source = replace_once(source,
        '''    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN)
        else:
            self.window = pg.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE))''',
        '''    def toggle_fullscreen(self):
        # ARCADE OS: no alterar el modo de pantalla desde el juego.
        return''',
        'circo: desactivar cambio de modo')
    source = replace_once(source,
        '''            if ev.key == pg.K_F11:
                self.toggle_fullscreen()
                continue''',
        '''            if ev.key == pg.K_F11:
                continue  # ARCADE OS: sin alternancia a ventana''',
        'circo: ignorar F11')
    source = replace_once(source,
        "('PANTALLA', 'F11 alterna pantalla completa'),",
        "('PANTALLA', 'Completa en ARCADE OS'),",
        'circo: ayuda sin F11')
    p.write_text(source, encoding='utf-8')
    print('CIRCO DIMENSIONAL 2: Pygame FULLSCREEN nativo desde el inicio, F11 ignorada.')


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('contacto', 'circo'):
        raise SystemExit('Uso: python3 forzar_fullscreen.py contacto|circo RUTA_CODIGO_ORIGINAL')
    root = Path(sys.argv[2]).resolve()
    if sys.argv[1] == 'contacto': contacto(root)
    else: circo(root)
