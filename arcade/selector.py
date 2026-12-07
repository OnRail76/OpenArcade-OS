#!/usr/bin/env python3
"""TONY C. WARE ARCADE OS — selector minimalista grafito/rojo.

Carga carátulas una sola vez, música OGG con VU de canales reales, y lanza
los juegos como procesos independientes, sin shell ni escritorio.
"""
from __future__ import annotations
import os
import subprocess
import time
import traceback
from pathlib import Path

import pygame as pg
from catalogo import BASE, juegos, disponible, comando, portada
from reproductor import MusicPlayer, TRACKS
from mandos import Mandos

BG=(15,17,21)
PANEL=(24,27,33)
PANEL2=(35,38,46)
LINE=(57,62,71)
RED=(198,48,59)
WHITE=(236,237,239)
SOFT=(160,166,174)
MUTED=(109,116,125)
GREEN=(67,166,111)
GOLD=(211,165,67)
WIDTH,HEIGHT=1280,720


def short(text,max_chars):
    return text if len(text)<=max_chars else text[:max_chars-1].rstrip()+'…'


class Selector:
    def __init__(self,items):
        pg.mixer.pre_init(44100,-16,2,1024)
        pg.init()
        self.items=items
        self.selected=0
        # Secciones independientes: coleccion retro y juegos Linux abiertos.
        self.sections=('coleccion','open_arcade')
        self.section=0
        self.selected_by_section={section:next((i for i,e in enumerate(items) if e.get('section','coleccion')==section),0)
                                  for section in self.sections}
        self.availability={item['id']:disponible(item) for item in items}
        self.menu='library' 
        self.option=0
        self.deck_selected=0
        self.deck_control=1  # PLAY/PAUSE
        self.confirm=False
        self.message=''
        self.message_until=0
        # No volver a iniciar un juego por una pulsación anterior al retorno.
        self.launch_guard=False
        self.launch_guard_until=0.0
        self.show_retro_log=False
        self.retro_log_lines=[]
        self.clock=pg.time.Clock()
        self.surface=None
        self.canvas=None
        self.fonts={}
        self.covers={}
        self.player=MusicPlayer(pg,BASE/'audio')
        self.open_screen()
        pg.mouse.set_visible(False)
        self._load_covers()
        self.mandos=Mandos(pg)

    def open_screen(self):
        pg.display.init()
        pg.display.set_caption('TONY C. WARE ARCADE OS')
        self.surface=pg.display.set_mode((0,0),pg.FULLSCREEN)
        self.canvas=pg.Surface((WIDTH,HEIGHT)).convert()
        # Datos de campo para detectar SDL renderizando en un VT no visible.
        try:
            print('TCW_VIDEO ventana=%s driver=%s display=%s activo=%s' % (
                self.surface.get_size(), pg.display.get_driver(),
                os.environ.get('DISPLAY', 'none'), pg.display.get_active()), flush=True)
        except Exception as exc:
            print('TCW_VIDEO diagnostico: %s' % exc, flush=True)

    def _load_covers(self):
        # Todas las carátulas oficiales se convierten a 600x846 con RESIZE
        # directo y sin márgenes. La superficie ocupa todo el marco del carrusel.
        # Dos miniaturas cacheadas; nada de escalados en el bucle de dibujo.
        sizes={'principal':(247,340),'lateral':(224,308)}
        for item in self.items:
            p=portada(item)
            if p:
                try:
                    im=pg.image.load(str(p)).convert()
                    if im.get_size()!=(600,846):
                        # Protección ante datos externos mal convertidos.
                        print('Carátula fuera de formato 600x846:',p)
                        continue
                    self.covers[item['id']]={
                        key:pg.transform.smoothscale(im,size)
                        for key,size in sizes.items()
                    }
                except (pg.error,OSError,ValueError) as exc:
                    print('Carátula no disponible:',exc)

    def font(self,size,bold=False):
        key=(size,bold)
        if key not in self.fonts:
            f=pg.font.Font('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf' if Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf').exists() else None,size)
            f.set_bold(bold)
            self.fonts[key]=f
        return self.fonts[key]

    def text(self,msg,size,x,y,color=WHITE,bold=False,center=False):
        surf=self.font(size,bold).render(str(msg),True,color)
        if center:x-=surf.get_width()//2
        self.canvas.blit(surf,(int(x),int(y)))

    def rect(self,color,rect,radius=0,border=0):
        pg.draw.rect(self.canvas,color,rect,border,border_radius=radius)

    def vu(self,x,y,label,amount,peak):
        self.text(label,12,x,y+1,SOFT,True)
        n=18
        bright=int(min(n,max(0,round(amount*21))))
        for i in range(n):
            col=(42,47,52)
            if i<bright:col=GREEN if i<12 else GOLD if i<16 else RED
            self.rect(col,(x+22+i*9,y,6,13),2)
        pk=min(n-1,max(0,int(peak*21)))
        self.rect(WHITE,(x+22+pk*9,y-2,6,2))

    def base(self):
        self.canvas.fill(BG)
        self.rect(PANEL,(0,0,WIDTH,101))
        self.rect(RED,(0,98,WIDTH,3))
        self.text('TONY C. WARE',28,33,19,WHITE,True)
        self.text('ARCADE OS',13,35,63,RED,True)
        self.text('AHORA SUENA:',12,799,19,SOFT,True)
        song = ('DETENIDO — '+self.player.name) if self.player.deck_stopped else (self.player.name if self.player.enabled else 'MÚSICA DESACTIVADA')
        self.text(short(song or 'SIN PISTA',27),18,799,39,WHITE,True)
        self.vu(1052,24,'L',self.player.level_l,self.player.level_peak_l)
        self.vu(1052,56,'R',self.player.level_r,self.player.level_peak_r)
        self.rect(LINE,(30,665,1220,1))
        self.text('← → JUEGO · ↑ ↓ / TAB ZONA · INTRO/A JUGAR · ESC/B OPCIONES · F2 LOG · F3 RA · F4 MOTOR · F5 VÍDEO · F6 RESCATE',11,WIDTH//2,679,SOFT,center=True)

    def draw_cover(self,item,x,y,w,h,chosen=False):
        self.rect(PANEL,(x,y,w,h),8)
        photos=self.covers.get(item['id'])
        if photos:
            image=photos['principal' if chosen else 'lateral']
            # Todas las imágenes de cada categoría comparten medidas exactas.
            # La imagen convertida cubre la caja exacta; sin inset, relleno ni bandas.
            self.canvas.blit(image,(x+(w-image.get_width())//2,y+(h-image.get_height())//2))
        else:
            self.text('CARÁTULA',16,x+w//2,y+h//2-18,SOFT,center=True)
            self.text('PENDIENTE',13,x+w//2,y+h//2+7,MUTED,center=True)
        self.rect(RED if chosen else LINE,(x,y,w,h),8,3 if chosen else 1)

    def visible_indices(self):
        section=self.sections[self.section]
        return [i for i,e in enumerate(self.items) if e.get('section','coleccion')==section]

    def change_section(self,direction=1):
        self.selected_by_section[self.sections[self.section]]=self.selected
        self.section=(self.section+direction)%len(self.sections)
        indices=self.visible_indices()
        if indices:
            target=self.selected_by_section[self.sections[self.section]]
            self.selected=target if target in indices else indices[0]

    def library(self):
        indices=self.visible_indices()
        if not indices:return
        if self.selected not in indices:self.selected=indices[0]
        pos=indices.index(self.selected)
        item=self.items[self.selected]
        section=self.sections[self.section]
        self.text('COLECCIÓN TONY C. WARE' if section=='coleccion' else 'OPEN ARCADE',17,39,122,RED if section=='open_arcade' else SOFT,True)
        self.text(f'{len(indices)} JUEGOS  ·  ZONA {self.section+1}/2',12,1157,126,MUTED,center=True)
        for offset,x in [(-1,259),(0,516),(1,775)]:
            here=pos+offset
            if 0<=here<len(indices):
                it=self.items[indices[here]]
                y=168 if offset==0 else 192
                self.draw_cover(it,x,y,247 if offset==0 else 224,340 if offset==0 else 308,offset==0)
        self.text(short(item['title'],37),26,WIDTH//2,529,WHITE,True,True)
        self.text(item['platform'],13,WIDTH//2,568,SOFT,center=True)
        ready=self.availability.get(item['id'],False)
        self.text('LISTO PARA JUGAR' if ready else 'PENDIENTE DE INTEGRAR',13,WIDTH//2,592,GREEN if ready else GOLD,center=True)
        self.text(short(item.get('description',''),100),13,WIDTH//2,624,SOFT,center=True)

    def options(self):
        self.text('OPCIONES',23,WIDTH//2,157,WHITE,True,True)
        self.rect(PANEL,(370,178,540,438),12)
        labels=['VOLUMEN', 'MÚSICA DE FONDO', 'SOUND TEST / FUTUREDARK', 'AJUSTES RETROARCH', 'MOTOR RETROARCH', 'RECUPERAR VÍDEO GL', 'TERMINAL DE RESCATE', 'APAGAR SISTEMA']
        for i,label in enumerate(labels):
            y=192+i*50
            if i==self.option:self.rect((65,32,39),(390,y-7,500,47),8)
            self.text(label,17,421,y,WHITE if i==self.option else SOFT,i==self.option)
            if i==0:
                pct=round(self.player.volume*100)
                self.text(f'{pct} %',16,809,y,WHITE,center=True)
                self.rect(LINE,(628,y+31,211,7),3)
                self.rect(RED,(628,y+31,round(211*self.player.volume),7),3)
            elif i==1:self.text('SÍ' if self.player.enabled else 'NO',18,811,y,GREEN if self.player.enabled else MUTED,True,True)
            elif i==2:self.text('DECK',16,810,y,GOLD,True,True)
            elif i==3:self.text('ABRIR',16,810,y,GREEN,True,True)
            elif i==4:self.text(self.retro_frontend_mode().upper(),14,810,y,GREEN,True,True)
            elif i==5:self.text('GL',16,810,y,GOLD,True,True)
            elif i==6:self.text('ABRIR',16,810,y,GOLD,True,True)
            else:self.text('⏻',24,812,y,RED,True,True)
        self.text('↑ ↓ SELECCIONAR    ·    ← → CAMBIAR    ·    ESC VOLVER',12,WIDTH//2,625,SOFT,center=True)
        if self.confirm:
            self.rect((12,13,18),(400,276,480,160),10)
            self.rect(RED,(400,276,480,160),10,2)
            self.text('¿APAGAR LA CONSOLA?',23,WIDTH//2,303,WHITE,True,True)
            self.text('INTRO CONFIRMAR   ·   ESC CANCELAR',14,WIDTH//2,372,SOFT,center=True)

    def deck(self):
        """Sound Test FutureDark: deck 80s independiente del carrusel."""
        self.text('FUTUREDARK  /  CASSETTE DECK',23,WIDTH//2,117,WHITE,True,True)
        self.rect(PANEL,(112,151,1056,482),15)
        self.rect(LINE,(128,168,1024,445),10,2)
        self.rect((8,10,14),(161,192,955,247),10)
        # Cinta con carretes y movimiento dependiente de la reproducción.
        moving=self.player.enabled and self.player.name and not self.player.deck_paused and not self.player.deck_stopped
        phase=(pg.time.get_ticks()/360.0 if moving else 0.0)
        import math
        for cx in (370,910):
            pg.draw.circle(self.canvas,(78,84,89),(cx,310),94)
            pg.draw.circle(self.canvas,(30,34,40),(cx,310),81)
            pg.draw.circle(self.canvas,GOLD,(cx,310),18,2)
            for i in range(6):
                angle=phase+i*math.pi/3
                x=int(cx+58*math.cos(angle));y=int(310+58*math.sin(angle))
                pg.draw.circle(self.canvas,(150,156,162),(x,y),10)
        self.rect((35,38,43),(466,245,348,119),9)
        self.text('FUTUREDARK',22,WIDTH//2,257,WHITE,True,True)
        self.text(short(self.player.name or 'SIN PISTA',30),18,WIDTH//2,294,GOLD,True,True)
        ms=self.player.position_ms()
        def fmt(ms):return f'{ms//60000:02d}:{(ms//1000)%60:02d}'
        self.text(fmt(ms)+' / '+fmt(self.player.duration),17,WIDTH//2,331,WHITE,center=True)
        # Medidores reales, procedentes de los datos PCM L/R precalculados.
        self.vu(421,394,'L',self.player.level_l,self.player.level_peak_l)
        self.vu(685,394,'R',self.player.level_r,self.player.level_peak_r)
        for i,name in enumerate(TRACKS):
            x=150+i*197
            chosen=i==self.deck_selected
            self.rect((69,35,42) if chosen else PANEL2,(x,470,185,45),6)
            self.text(f'{i+1:02d} {short(name,17)}',12,x+92,485,WHITE if chosen else SOFT,chosen,True)
        buttons=('|<','PLAY/PAUSE','STOP','>|')
        for i,label in enumerate(buttons):
            x=309+i*173
            selected=i==self.deck_control
            self.rect(RED if selected else PANEL2,(x,536,158,48),7)
            self.text(label,14,x+79,552,WHITE,True,True)
        self.text('← → PISTA  ·  ↑ ↓ CONTROL  ·  A/INTRO ACCIÓN  ·  B/ESC VOLVER',12,WIDTH//2,598,SOFT,center=True)

    def deck_action(self):
        if self.deck_control==0:self.deck_selected=(self.deck_selected-1)%len(TRACKS);self.player.play_track(TRACKS[self.deck_selected])
        elif self.deck_control==1:
            if self.player.name!=TRACKS[self.deck_selected]:self.player.play_track(TRACKS[self.deck_selected])
            else:self.player.toggle_pause()
        elif self.deck_control==2:self.player.stop_track()
        elif self.deck_control==3:self.deck_selected=(self.deck_selected+1)%len(TRACKS);self.player.play_track(TRACKS[self.deck_selected])

    def draw_retro_log(self):
        # Diagnóstico legible desde el mando, sin consola ni acceso al disco Live.
        self.canvas.fill(BG)
        self.text('RETROARCH — DIAGNÓSTICO DE BLOQUEO',22,32,22,WHITE,True)
        self.rect(RED,(30,64,1220,3))
        self.text('Último intento; fotografía esta pantalla si se queda negro o falla RetroArch.',13,35,79,SOFT)
        self.text('VÍDEO GLOBAL: '+self.retro_video_mode().upper(),13,1080,79,GREEN,True,True)
        lines=self.retro_log_lines[-23:] or ['Todavía no hay registro de RetroArch.']
        for i,line in enumerate(lines):
            self.text(short(line.replace('\t','  '),153),11,37,114+i*22,WHITE)
        self.rect(LINE,(30,653,1220,1))
        self.text('B / INTRO / ESC: VOLVER   ·   F3: RETROARCH   ·   F4: MOTOR   ·   F5: RESTAURAR GL',13,WIDTH//2,679,SOFT,center=True)

    def draw(self):
        if self.show_retro_log:
            self.draw_retro_log()
        else:
            self.base()
            if self.menu=='library':self.library()
            elif self.menu=='deck':self.deck()
            else:self.options()
        if not self.show_retro_log and self.message and time.monotonic()<self.message_until:
            self.rect((63,35,39),(190,641,900,28),5)
            self.text(short(self.message,110),12,WIDTH//2,649,WHITE,center=True)
        if self.surface.get_size()==(WIDTH,HEIGHT):self.surface.blit(self.canvas,(0,0))
        else:
            # El selector no tiene gráficos animados pesados: 30 Hz máximo.
            screen=self.surface.get_size()
            # IMPORTANTE: jamás estirar todo el launcher a una proporción ajena
            # a 16:9. Boxes puede anunciar resoluciones 4:3, 5:4 o 16:10.
            # Antes aplastábamos también las carátulas, aunque el PNG fuera
            # normalizado. Centrar el lienzo con bandas uniformes discretas.
            k=min(screen[0]/WIDTH,screen[1]/HEIGHT)
            size=(max(1,round(WIDTH*k)),max(1,round(HEIGHT*k)))
            self.surface.fill(BG)
            scaled=pg.transform.smoothscale(self.canvas,size)
            self.surface.blit(scaled,((screen[0]-size[0])//2,(screen[1]-size[1])//2))
        pg.display.flip()
        if not getattr(self, '_first_frame_logged', False):
            self._first_frame_logged = True
            print('TCW_VIDEO primera imagen enviada a SDL/X11; visible en monitor NO verificado', flush=True)

    def status(self,text):
        self.message=text;self.message_until=time.monotonic()+5

    @staticmethod
    def retro_video_file():
        return Path(os.environ.get('XDG_CONFIG_HOME', str(Path.home()/'.config')))/'retroarch/retroarch.cfg'

    def retro_video_mode(self):
        # Mostrar la eleccion global actual del usuario, nunca sobreescribirla.
        try:
            import re
            contents=self.retro_video_file().read_text(encoding='utf-8')
            matches=re.findall(r'^\s*video_driver\s*=\s*"([^"]+)"',contents,re.MULTILINE)
            return matches[-1] if matches else 'auto'
        except OSError:
            return 'auto'

    def read_retro_log(self):
        logfile=Path.home()/'.local/state/tcw-arcade/retroarch.log'
        try:
            content=logfile.read_text(encoding='utf-8',errors='replace').splitlines()
            start=max((i for i,line in enumerate(content) if line.startswith('=== RetroArch ')),default=0)
            attempt=content[start:]
            # La captura anterior omitía la versión y el vídeo al enseñar solo
            # las últimas 23 líneas. Conservar la cabecera + los marcadores.
            header=attempt[:1]
            markers=[line for line in attempt if line.startswith('[TCW] MOTOR=') or
                     line.startswith('[TCW PREVUELO] Gestor de ventanas:') or
                     'OpenGL renderer string:' in line or 'OpenGL vendor string:' in line]
            selected=(header+markers)[-3:]
            self.retro_log_lines=selected+attempt[-(23-len(selected)):]
            if not self.retro_log_lines:
                self.retro_log_lines=[f'Sin contenido en {logfile}']
        except OSError as exc:
            self.retro_log_lines=[f'No se ha podido leer {logfile}: {exc}']

    def _ready_to_launch(self):
        # La protección solo debe bloquear eventos residuales inmediatamente
        # después de volver. Una pulsación NUEVA de INTRO ya está físicamente
        # presionada cuando recibe KEYDOWN: no consultarla con get_pressed(),
        # porque eso bloqueaba TODOS los lanzamientos posteriores.
        # Tras el plazo, el siguiente KEYDOWN/JOYBUTTONDOWN es legítimo.
        if not self.launch_guard:
            return True
        if time.monotonic() < self.launch_guard_until:
            return False
        self.launch_guard = False
        return True

    def run_external(self,args,workdir,title):
        if self.player.enabled and self.player.mixer_ready:
            self.player.ramp(0,0.6)
            until=time.monotonic()+0.62
            while time.monotonic()<until:
                pg.event.pump()
                self.player.update(self.clock.tick(30)/1000)
                self.draw()
        self.player.pause_for_game()
        pg.display.quit()
        try:
            env=os.environ.copy()
            cp=subprocess.run(args,cwd=str(workdir),env=env,check=False)
            if cp.returncode and (title=='Ajustes RetroArch' or cp.returncode in (-11,139) or 'retroarch' in str(args).lower()):
                self.read_retro_log()
                self.show_retro_log=True
                self.status(f'RetroArch terminó con código {cp.returncode}; ver F2')
            elif cp.returncode:
                self.status(f'{title} terminó con código {cp.returncode}')
        except OSError as exc:self.status(f'No se pudo abrir {title}: {exc}')
        finally:
            self.open_screen()
            self.mandos.scan()
            # Descartar eventos del juego anterior, no bloquear entradas nuevas.
            pg.event.clear()
            self.player.resume_after_game()
            self.launch_guard=True
            self.launch_guard_until=time.monotonic()+0.4

    def launch(self):
        item=self.items[self.selected]
        if not self.availability.get(item['id'],False):
            self.status('Juego todavía sin ejecutable/datos verificables en esta ISO')
            return
        workdir=BASE/'games'/item['id']
        if not workdir.is_dir():workdir=BASE
        self.run_external(comando(item),workdir,item['title'])

    def retro_frontend_mode(self):
        try:
            p=Path(os.environ.get('XDG_CONFIG_HOME',str(Path.home()/'.config')))/'tcw-arcade/retroarch-frontend'
            mode=p.read_text(encoding='utf-8').strip()
            return mode if mode in ('appimage','debian') else 'debian'
        except OSError:return 'debian'

    def toggle_retro_frontend(self):
        script=BASE/'retroarch/frontend.sh'
        cp=subprocess.run(['bash',str(script),'--toggle'],capture_output=True,text=True,check=False)
        if cp.returncode:
            self.status('No se pudo cambiar de motor RetroArch')
        else:
            self.status('RetroArch global: '+cp.stdout.strip().upper()+' (F3 para probar)')

    def recover_retro_video(self):
        script=BASE/'retroarch/recuperar_video.sh'
        cp=subprocess.run(['bash',str(script)],capture_output=True,text=True,check=False)
        if cp.returncode:
            self.status('No se pudo recuperar el vídeo; consulta selector.log')
            print(cp.stderr)
        else:
            self.status('Vídeo global RetroArch restaurado a GL; F3 para probar')

    def configure_retroarch(self):
        # El usuario cambia el controlador desde la UI real de RetroArch.
        script=BASE/'retroarch/configurar.sh'
        self.run_external(['bash',str(script)],BASE,'Ajustes RetroArch')

    def rescue_terminal(self):
        # Terminal X11 liviana, sin arrancar un escritorio ni cambiar pantalla.
        self.run_external(['/usr/bin/xterm','-fa','DejaVu Sans Mono',
                           '-fs','12','-title','TCW Arcade OS - Rescate',
                           '-e','/usr/local/bin/tcw-rescue-shell'],BASE,'Terminal de rescate')

    def handle(self,ev):
        self.player.on_event(ev)
        if ev.type==pg.KEYDOWN and ev.key==getattr(pg,'K_F6',-1):
            self.show_retro_log=False
            self.rescue_terminal()
            return 'launched'
        if ev.type==pg.KEYDOWN and ev.key==getattr(pg,'K_TAB',-1) and self.menu=='library':
            self.change_section()
            return
        if ev.type==pg.KEYDOWN and ev.key==getattr(pg,'K_F4',-1):
            self.toggle_retro_frontend()
            return
        if ev.type==pg.KEYDOWN and ev.key==getattr(pg,'K_F5',-1):
            self.recover_retro_video()
            return
        if ev.type==pg.KEYDOWN and ev.key==getattr(pg,'K_F3',-1):
            self.show_retro_log=False
            self.configure_retroarch()
            return 'launched'
        if ev.type==pg.KEYDOWN and ev.key==pg.K_F2:
            self.read_retro_log()
            self.show_retro_log=not self.show_retro_log
            return
        if self.show_retro_log:
            if ev.type==pg.KEYDOWN and ev.key in (pg.K_ESCAPE,pg.K_RETURN,pg.K_SPACE):
                self.show_retro_log=False
            else:
                result=self.mandos.event(ev)
                if result and (result[2] or result[3]):
                    self.show_retro_log=False
            return
        if ev.type==pg.QUIT:self.menu='options';return
        dx=dy=0;act=back=False
        if ev.type==pg.KEYDOWN:
            dx=(-1 if ev.key in (pg.K_LEFT,pg.K_a) else 1 if ev.key in (pg.K_RIGHT,pg.K_d) else 0)
            dy=(-1 if ev.key in (pg.K_UP,pg.K_w) else 1 if ev.key in (pg.K_DOWN,pg.K_s) else 0)
            act=ev.key in (pg.K_RETURN,pg.K_SPACE)
            back=ev.key==pg.K_ESCAPE
        else:
            result=self.mandos.event(ev)
            if result is None:return
            dx,dy,act,back=result
        if self.confirm:
            if back:self.confirm=False
            elif act:return 'poweroff'
            return
        if back:
            self.menu='options' if self.menu=='deck' else ('library' if self.menu=='options' else 'options')
            return
        if self.menu=='deck':
            if dx:self.deck_selected=(self.deck_selected+dx)%len(TRACKS)
            if dy:self.deck_control=(self.deck_control+dy)%4
            if act:self.deck_action()
        elif self.menu=='library':
            if dy:self.change_section(dy)
            elif dx:
                visible=self.visible_indices()
                if visible:
                    pos=visible.index(self.selected) if self.selected in visible else 0
                    self.selected=visible[(pos+dx)%len(visible)]
                    self.selected_by_section[self.sections[self.section]]=self.selected
            elif act and self._ready_to_launch():
                self.launch()
                return 'launched'
        else:
            if dy:self.option=(self.option+dy)%8
            if self.option==0 and dx:self.player.set_volume(round(min(1,max(0,self.player.volume+dx*.05)),2))
            if self.option==1 and (act or dx):self.player.set_music(not self.player.enabled)
            if self.option==2 and act:
                self.deck_selected=TRACKS.index(self.player.name) if self.player.name in TRACKS else 0
                self.menu='deck'
            if self.option==3 and act:
                self.configure_retroarch()
                return 'launched'
            if self.option==4 and (act or dx):self.toggle_retro_frontend()
            if self.option==5 and act:self.recover_retro_video()
            if self.option==6 and act:
                self.rescue_terminal()
                return 'launched'
            if self.option==7 and act:self.confirm=True

    def run(self):
        while True:
            dt=self.clock.tick(30)/1000.0
            for ev in pg.event.get():
                try:
                    action=self.handle(ev)
                    if action=='launched':
                        # pg.event.get() es una lista ya recogida: descartar el resto,
                        # incluidos los JOY/CONTROLLER duplicados del botón de inicio.
                        break
                    if action=='poweroff':
                        # systemd detendrá procesos y sincronizará los sistemas de archivos.
                        rc=subprocess.run(['systemctl','poweroff'],check=False).returncode
                        if rc:
                            self.confirm=False
                            self.status('No se pudo apagar: consulte el registro del sistema')
                            continue
                        self.player.shutdown()
                        pg.quit()
                        return 0
                except Exception:
                    # Errores de catálogo/entrada: mantener viva la sesión X11.
                    traceback.print_exc()
                    self.status('Error al procesar la entrada. Consulta selector.log')
            # Stick/cruceta sostenida: repetir sin depender de emitir eventos.
            try:
                held=self.mandos.poll()
                if held:
                    dx,dy,act,back=held
                    if not self.confirm and (dx or dy):
                        if self.menu=='library':
                            if dy:self.change_section(dy)
                            elif dx:
                                indices=self.visible_indices()
                                if indices:
                                    pos=indices.index(self.selected) if self.selected in indices else 0
                                    self.selected=indices[(pos+dx)%len(indices)]
                                    self.selected_by_section[self.sections[self.section]]=self.selected
                        elif self.menu=='deck' and dy:self.deck_control=(self.deck_control+dy)%4
                        elif self.menu=='options' and dy:self.option=(self.option+dy)%8
            except Exception:
                traceback.print_exc()
            self.player.update(dt)
            self.draw()


def main():
    items=juegos()
    if not items:raise RuntimeError('Catálogo vacío')
    return Selector(items).run()

if __name__=='__main__':raise SystemExit(main())
