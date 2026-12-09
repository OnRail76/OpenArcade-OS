#!/usr/bin/env python3
"""Open Arcade OS: frontend X11 convencional, sin Plymouth ni cambio VT.
Modo test: TCW_TEST_MODE=1 python3 selector.py (no lanza juegos).
"""
from pathlib import Path
import json,os,math,random,signal,subprocess,sys,time
import pygame
from launch import command as game_launch
from music_deck import ShuffleBag, load_vu, vu_at
BASE=Path(__file__).resolve().parent
DATA=json.loads((BASE/'catalog.json').read_text())
HOME=Path.home()/'.config/tcw-arcade-os';HOME.mkdir(parents=True,exist_ok=True)
CFG=HOME/'settings.json'
try:SET=json.loads(CFG.read_text())
except (OSError,ValueError):SET={}
THEMES=['open_arcade_os','industrial_steel','classic_arcade','zx_heritage']
TITLES=['OPEN ARCADE OS','INDUSTRIAL STEEL','CLASSIC ARCADE','ZX HERITAGE']
COLORS=[((0,213,229),(8,11,16),(22,28,36)),((214,56,58),(14,20,27),(34,42,52)),((255,66,156),(15,12,25),(41,26,54)),((230,70,64),(9,10,14),(30,33,40))]
TRACKS=sorted((BASE/'audio').glob('*.ogg'))
SEC=['coleccion','open_arcade','open_ports']
SECNAME=['COLECCIÓN','OPEN ARCADE','OPEN PORTS']
pygame.init()
try:pygame.mixer.init(frequency=44100,channels=2,buffer=2048)
except pygame.error:pass
SW,SH=1920,1080
screen=pygame.display.set_mode((0,0),pygame.FULLSCREEN|pygame.DOUBLEBUF)
pygame.display.set_caption('Open Arcade OS')
canvas=pygame.Surface((SW,SH)).convert()
font_path='/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf'
if not Path(font_path).is_file():font_path=pygame.font.match_font('DejaVu Sans')
FONTS={sz:pygame.font.Font(font_path,sz) for sz in (17,20,23,26,30,37,48,62)}
SECTION=0;FOCUS=0;THEME=THEMES.index(SET.get('theme',THEMES[0])) if SET.get('theme',THEMES[0]) in THEMES else 0
TRACK=-1;NOW=time.monotonic();MUSIC=bool(SET.get('music',True));VOLUME=max(0.0,min(1.0,float(SET.get('volume',0.55))));SETTINGS=False
SONGS=ShuffleBag(len(TRACKS));VU_CACHE={};LAST_TRACK_START=0.0
selected_ids={s:0 for s in SEC}
COVER_CACHE={};BEZELS={};clock=pygame.time.Clock();joys=[];started={};blinks=0;LAST_ERROR=""

def save():
 SET.update(theme=THEMES[THEME],music=MUSIC,volume=VOLUME)
 CFG.write_text(json.dumps(SET,indent=2)+'\n')

def text(s,x,y,size=23,color=(240,242,245),align='left'):
 s=str(s)
 f=FONTS[size];r=f.render(s,True,color);dst=r.get_rect()
 if align=='center':dst.midtop=(x,y)
 elif align=='right':dst.topright=(x,y)
 else:dst.topleft=(x,y)
 canvas.blit(r,dst)

def wrap(s,width,size=23):
 words=s.split();lines=[];current=''
 for word in words:
  candidate=(current+' '+word).strip()
  if FONTS[size].size(candidate)[0]>width and current:lines.append(current);current=word
  else:current=candidate
 if current:lines.append(current)
 return lines

def rr(rect,fill,r=12,border=None,width=1):
 pygame.draw.rect(canvas,fill,rect,border_radius=r)
 if border:pygame.draw.rect(canvas,border,rect,width,border_radius=r)

def image(path,dimension):
 key=(str(path),dimension)
 if key not in COVER_CACHE:
  try:
   img=pygame.image.load(str(path)).convert_alpha()
   img=pygame.transform.smoothscale(img,dimension)
  except (pygame.error,OSError):
   img=pygame.Surface(dimension,pygame.SRCALPHA);img.fill((45,46,57));pygame.draw.rect(img,(105,106,120),img.get_rect(),2)
  COVER_CACHE[key]=img
 return COVER_CACHE[key]

def items():return [g for g in DATA if g.get('section')==SEC[SECTION]]

def chosen():
 a=items();return a[selected_ids[SEC[SECTION]]%len(a)] if a else None

def update_music(force=False):
 """Reproducción autónoma: aleatorio sin repetición hasta agotar las pistas."""
 global TRACK,LAST_TRACK_START
 if not pygame.mixer.get_init() or not TRACKS:return
 if not MUSIC:
  pygame.mixer.music.stop()
  return
 if not force and pygame.mixer.music.get_busy():return
 # Evitar bucle de errores de carga o pequeños huecos entre reproducción y get_busy.
 if not force and time.monotonic()-LAST_TRACK_START<1.0:return
 for _ in range(len(TRACKS)):
  candidate=SONGS.pop()
  if candidate is None:return
  try:
   pygame.mixer.music.load(str(TRACKS[candidate]))
   pygame.mixer.music.set_volume(VOLUME)
   pygame.mixer.music.play()
   TRACK=candidate
   LAST_TRACK_START=time.monotonic()
   return
  except pygame.error as exc:
   print(f'[Open Arcade OS] Error al cargar la pista {TRACKS[candidate].name}: {exc}',file=sys.stderr)
 LAST_TRACK_START=time.monotonic()

def set_theme(v):
 global THEME
 THEME=(THEME+v)%len(THEMES);save()

def game_command(g):
 return game_launch(g)[0]

def run_game(g):
 cmd,cwd=game_launch(g)
 if not cmd or (Path(cmd[0]).is_absolute() and not Path(cmd[0]).is_file()):
  return 'Falta ejecutable preparado para '+g['title']
 if cmd[0]=='retroarch' and not Path(cmd[-1]).is_file():return 'Falta ROM o contenido: '+cmd[-1]
 try:pygame.mixer.music.fadeout(600)
 except pygame.error:pass
 pygame.display.iconify()
 env=os.environ.copy();env['APPIMAGE_EXTRACT_AND_RUN']='1';env['SDL_VIDEODRIVER']='x11'
 logdir=HOME/'games';logdir.mkdir(parents=True,exist_ok=True)
 logfile=(logdir/(g['id']+'.log')).open('a')
 logfile.write('\n[TCW] Ejecutando: '+repr(cmd)+'\n');logfile.flush()
 try:p=subprocess.Popen(cmd,cwd=str(cwd),env=env,start_new_session=True,stdout=logfile,stderr=subprocess.STDOUT)
 except OSError as e:logfile.close();return str(e)
 finally:logfile.close()
 hold=None
 while p.poll() is None:
  pygame.event.pump()
  active=False
  for j in joys:
   try:
    if j.get_numbuttons()>7 and j.get_button(6) and j.get_button(7):active=True
   except pygame.error:pass
  if active:
   if hold is None:hold=time.monotonic()
   if time.monotonic()-hold>1.8:
    try:os.killpg(p.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:p.wait(timeout=3)
    except subprocess.TimeoutExpired:
     try:os.killpg(p.pid,signal.SIGKILL)
     except ProcessLookupError:pass
    break
  else:hold=None
  pygame.time.wait(40)
 pygame.display.set_mode((0,0),pygame.FULLSCREEN|pygame.DOUBLEBUF)
 update_music(True)
 return None

def shutdown():
 # Polkit local: rule authorizes active local arcade only, never remote sessions.
 try:subprocess.Popen(['systemctl','poweroff'])
 except OSError:pass

def cover(g,w,h):return image(BASE/g.get('cover',''),(w,h))

def real_vu():
 """Niveles L/R reales del OGG, con valores independientes y sin animación ficticia."""
 if TRACK<0 or not MUSIC or not pygame.mixer.get_init() or not pygame.mixer.music.get_busy():return 0,0
 path=TRACKS[TRACK].with_suffix('.vu')
 try:
  if path not in VU_CACHE:VU_CACHE[path]=load_vu(path)
  return vu_at(VU_CACHE[path],pygame.mixer.music.get_pos(),VOLUME)
 except (OSError,ValueError,TypeError):return 0,0


def draw_cassette_deck(accent,pan):
 """Deck compacto en la zona interior superior de los tres marcos 1920x1080."""
 # Seguro dentro de los tres marcos: x=540..1434, y=62..132.
 x,y,w,h=538,60,900,72
 rr((x,y,w,h),(17,20,27),11,(91,94,105),2)
 pygame.draw.line(canvas,accent,(x+13,y+3),(x+w-13,y+3),2)
 # Chasis y ventanilla de cassette: no contiene controles interactivos.
 rr((x+12,y+10,321,53),(41,45,53),8,(130,132,140))
 rr((x+98,y+18,208,37),(10,15,20),6,(89,94,105))
 text('FUTUREDARK',x+21,y+19,17,(236,237,240))
 text('TAPE',x+33,y+39,17,accent)
 is_playing=MUSIC and TRACK>=0 and pygame.mixer.get_init() and pygame.mixer.music.get_busy()
 pos=pygame.mixer.music.get_pos() if is_playing else 0
 duration=1
 try:
  if TRACK>=0:
   path=TRACKS[TRACK].with_suffix('.vu')
   if path not in VU_CACHE:VU_CACHE[path]=load_vu(path)
   duration=VU_CACHE[path][2]
 except (OSError,ValueError):pass
 progress=max(0.0,min(1.0,max(0,pos)/duration))
 spin=(time.monotonic()*3.8) if is_playing else 0.0
 # Bobinas con tres radios y cinta desplazándose entre ellas.
 for index,cx in enumerate((x+157,x+252)):
  cy=y+36
  winding=(1.0-progress) if index==0 else progress
  radius=11+4*winding
  pygame.draw.circle(canvas,(109,105,98),(cx,cy),round(radius)+5,3)
  pygame.draw.circle(canvas,(184,184,179),(cx,cy),round(radius),2)
  pygame.draw.circle(canvas,(64,67,73),(cx,cy),5)
  for arm in range(3):
   a=spin+arm*2*math.pi/3
   dx,dy=math.cos(a),math.sin(a)
   pygame.draw.line(canvas,(180,186,192),(round(cx+dx*4),round(cy+dy*4)),(round(cx+dx*10),round(cy+dy*10)),2)
 pygame.draw.line(canvas,(129,123,105),(x+169,y+22),(x+239,y+22),1)
 pygame.draw.line(canvas,(129,123,105),(x+169,y+51),(x+239,y+51),1)
 if is_playing:
  # Reflejos que se desplazan sobre la cinta: movimiento sutil, no luces aleatorias.
  offset=int(time.monotonic()*20)%16
  for mark in range(x+173+offset,x+234,16):
   pygame.draw.line(canvas,(210,174,102),(mark,y+22),(min(mark+5,x+238),y+22),2)
 # Nombre de la canción, sin botones de reproducción, pausa ni salto.
 track=TRACKS[TRACK].stem if TRACK>=0 else 'Sin música'
 text('AHORA SUENA',x+350,y+9,17,accent)
 title=track
 while title and FONTS[20].size(title)[0]>260:title=title[:-1]
 if title!=track:title=title.rstrip()+'…'
 text(title,x+350,y+34,20)
 # Dos canales independientes: VU derivados de la forma de onda original.
 l,r=real_vu()
 text('L',x+640,y+11,17)
 text('R',x+640,y+37,17)
 for row,level in enumerate((l,r)):
  active=min(20,int(level*20/255))
  for i in range(20):
   if THEME==0:c=(34,44,51) if i>=active else ((229,0,126) if i>=17 else (0,213,229))
   elif i>=active:c=(49,56,60)
   elif i>=17:c=(220,76,58)
   elif i>=13:c=(228,185,69)
   else:c=(89,207,122)
   pygame.draw.rect(canvas,c,(x+668+i*11,y+10+row*26,8,16),border_radius=1)

def render():
 global blinks
 accent,bg,pan=COLORS[THEME];blinks+=1
 canvas.fill(bg)
 # industrial/light arcade/Zx shapes and a thin progressive background stripe
 for y in range(0,SH,7):pygame.draw.line(canvas,tuple(min(255,v+1) for v in bg),(0,y),(SW,y),1)
 # Cabecera anterior retirada. Cassette compacto bajo la zona transparente del marco.
 draw_cassette_deck(accent,pan)
 if SETTINGS:
  rr((220,175,1480,675),pan,18,accent,2)
  text('AJUSTES  /  APARIENCIA',285,218,48)
  for i,name in enumerate(TITLES):
   selected=i==THEME
   rr((290,300+i*100,1320,82),((58,60,67) if selected else (29,31,37)),12,accent if selected else (70,70,78),3 if selected else 1)
   text(name,340,319+i*100,37,accent if selected else (230,232,238))
  text('← →  TEMA  |  +/- VOLUMEN  |  M MÚSICA  |  ESC VOLVER',315,736,23)
 else:
  for i,n in enumerate(SECNAME):
   active=i==SECTION;rr((144+i*348,145,320,58),accent if active else pan,9,accent if active else (75,77,85))
   text(n,304+i*348,159,26,((8,11,16) if THEME==0 else (255,255,255)) if active else (200,205,216),'center')
  rr((1215,145,495,58),pan,9,(75,77,85));text('F2 AJUSTES    |    F12 APAGAR',1240,160,20)
  g=chosen()
  if g:
   rr((147,229,583,590),pan,18,accent,2)
   canvas.blit(cover(g,380,535),(250,252))
   text(g['title'][:29],445,788,23,(255,255,255),'center')
   rr((755,229,950,590),pan,18,(83,86,96))
   text(g['title'][:31],805,266,48)
   pygame.draw.line(canvas,accent,(807,333),(1650,333),4)
   y=360
   # Sinopsis pendientes de aprobación: no mostrar metadatos técnicos como AppImage.
   text('SISTEMA',810,490,20,accent)
   for line in wrap(g['platform'],760,23):text(line,810,524,23)
   text('MANDO: CRUCETA / STICK  ·  A: JUGAR',810,628,23)
   text('SELECT + START (2 s): VOLVER DE UN JUEGO',810,676,20,(201,210,218))
   text(f'JUEGO {selected_ids[SEC[SECTION]]+1:02d}/{len(items()):02d}',810,740,26,accent)
  if LAST_ERROR:text('ERROR: '+LAST_ERROR[:100],195,823,20,(255,115,110))
  text('◀  ANTERIOR',182,836,20);text('SIGUIENTE  ▶',1663,836,20,align='right')
  if items():
   j=selected_ids[SEC[SECTION]]
   for k in range(min(7,len(items()))):
    p=items()[(j+k)%len(items())];x=340+k*185
    thumb=cover(p,112,148);canvas.blit(thumb,(x,859))
 # OAOS: reserve the emblem header and footer; fit the entire UI including deck.
 if THEME==0:
  content=canvas.subsurface((0,60,1920,950)).copy()
  canvas.fill(bg)
  fit_w=round(SW*825/950)
  canvas.blit(pygame.transform.smoothscale(content,(fit_w,825)),((SW-fit_w)//2,148))
 bezel=THEMES[THEME]
 if bezel not in BEZELS:
  try:BEZELS[bezel]=pygame.transform.smoothscale(pygame.image.load(str(BASE/'themes'/(bezel+'.png'))).convert_alpha(),(SW,SH))
  except pygame.error:BEZELS[bezel]=pygame.Surface((SW,SH),pygame.SRCALPHA)
 canvas.blit(BEZELS[bezel],(0,0))
 pygame.transform.smoothscale(canvas,screen.get_size(),screen);pygame.display.flip()

def main():
 global SECTION,SETTINGS,MUSIC,VOLUME,LAST_ERROR
 for i in range(pygame.joystick.get_count()):
  try:j=pygame.joystick.Joystick(i);j.init();joys.append(j)
  except pygame.error:pass
 update_music(True)
 lastaxis=0;start=time.monotonic()
 while True:
  for ev in pygame.event.get():
   if ev.type==pygame.QUIT:return
   if ev.type==pygame.KEYDOWN:
    if ev.key==pygame.K_ESCAPE:
     if SETTINGS:SETTINGS=False
     continue
    if ev.key==pygame.K_F2:SETTINGS=not SETTINGS;continue
    if ev.key==pygame.K_F12:shutdown();continue
    if ev.key==pygame.K_m:MUSIC=not MUSIC;save();update_music(True);continue
    if ev.key in (pygame.K_PLUS,pygame.K_EQUALS,pygame.K_KP_PLUS,pygame.K_MINUS,pygame.K_KP_MINUS):
     VOLUME=max(0.0,min(1.0,VOLUME+(0.05 if ev.key in (pygame.K_PLUS,pygame.K_EQUALS,pygame.K_KP_PLUS) else -0.05)))
     if pygame.mixer.get_init():pygame.mixer.music.set_volume(VOLUME)
     save();continue
    if ev.key in (pygame.K_TAB,pygame.K_PAGEUP,pygame.K_PAGEDOWN) and not SETTINGS:
     SECTION=(SECTION+(1 if ev.key!=pygame.K_PAGEUP else -1))%3;continue
    if ev.key in (pygame.K_LEFT,pygame.K_RIGHT,pygame.K_UP,pygame.K_DOWN):
     delta=(-1 if ev.key in (pygame.K_LEFT,pygame.K_UP) else 1)
     if SETTINGS:set_theme(delta)
     else:selected_ids[SEC[SECTION]]=(selected_ids[SEC[SECTION]]+delta)%len(items())
    elif ev.key in (pygame.K_RETURN,pygame.K_SPACE) and not SETTINGS:
     err=run_game(chosen());LAST_ERROR=err or ''
     if err:print(err,file=sys.stderr)
   elif ev.type==pygame.JOYBUTTONDOWN:
    if ev.button in (0,1):
     if SETTINGS:SETTINGS=False
     else:
      err=run_game(chosen());LAST_ERROR=err or ''
    elif ev.button in (4,5):
     if SETTINGS:set_theme(-1 if ev.button==4 else 1)
     else:SECTION=(SECTION+(-1 if ev.button==4 else 1))%3
    elif ev.button==3:SETTINGS=not SETTINGS
   elif ev.type==pygame.JOYHATMOTION:
    dx,dy=ev.value;delta=dx if dx else -dy
    if delta:
     if SETTINGS:set_theme(delta)
     else:selected_ids[SEC[SECTION]]=(selected_ids[SEC[SECTION]]+delta)%len(items())
   elif ev.type==pygame.JOYAXISMOTION and ev.axis in (0,1):
    if time.monotonic()-lastaxis>.18 and abs(ev.value)>.75:
     delta=1 if ev.value>0 else -1
     if SETTINGS:set_theme(delta)
     else:selected_ids[SEC[SECTION]]=(selected_ids[SEC[SECTION]]+delta)%len(items())
     lastaxis=time.monotonic()
  update_music()
  render();clock.tick(30)
if __name__=='__main__':
 try:main()
 finally:save();pygame.quit()
