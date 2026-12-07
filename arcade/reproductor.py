"""Jukebox ligero: 5 OGG normalizados y VU L/R medido del PCM real.

.vu precalculado al generar la ISO, tras normalización de sonoridad;
ni NumPy ni análisis FFT en tiempo de ejecución.
"""
from __future__ import annotations
import json
import random
import struct
from pathlib import Path

TRACKS = ('Arcade Dreams', 'Past Times', 'Solitary Chord', 'Sunset Melody', 'Wistful Melody')
MAGIC = b'TCWV'


def load_vu(path: Path):
    data = path.read_bytes()
    if len(data) < 16: raise ValueError('VU incompleto')
    magic, step, frames, duration = struct.unpack_from('<4sIII', data)
    if magic != MAGIC or step < 10 or step > 200 or frames == 0 or len(data) != 16 + 2 * frames:
        raise ValueError('VU con cabecera o tamaño incorrecto')
    if abs(frames*step-duration) > step*3:
        raise ValueError('VU con duración incompatible')
    return step, duration, data[16:]


class MusicPlayer:
    def __init__(self, pg, audio_dir: Path, options_dir: Path | None = None, rng=None):
        self.pg = pg
        self.audio_dir = Path(audio_dir)
        self.rng = rng or random.Random()
        self.options_file = (options_dir or (Path.home()/'.config'/'tcw-arcade'))/'opciones.json'
        self.enabled = True
        self.volume = 0.65  # nivel voluntario; masters = -17 LUFS
        self.name = ''
        self.last_name = ''
        self.step = 40
        self.duration = 0
        self.vu = b''
        self.mixer_ready = False
        self.paused_for_game = False
        self.deck_paused = False
        self.deck_stopped = False
        self.play_start_ms = 0
        self.gain = 1.0
        self.ramp_target = 1.0
        self.ramp_duration = 0.0
        self.level_l = self.level_r = 0.0
        self.level_peak_l = self.level_peak_r = 0.0
        self._read_options()
        try:
            if not self.pg.mixer.get_init():
                self.pg.mixer.init(frequency=44100,size=-16,channels=2,buffer=1024)
            self.mixer_ready = True
            self.pg.mixer.music.set_endevent(self.pg.USEREVENT + 14)
            if self.enabled: self.next_track()
        except (self.pg.error, OSError) as exc:
            print(f'Audio deshabilitado: {exc}')

    def _read_options(self):
        try:
            v=json.loads(self.options_file.read_text(encoding='utf-8'))
            self.enabled=bool(v.get('music', True))
            self.volume=min(1.0,max(0.0,float(v.get('volume',0.65))))
        except (OSError, ValueError, TypeError): pass

    def save_options(self):
        try:
            self.options_file.parent.mkdir(parents=True,exist_ok=True)
            tmp=self.options_file.with_suffix('.tmp')
            tmp.write_text(json.dumps({'music':self.enabled,'volume':round(self.volume,3)}),encoding='utf-8')
            tmp.replace(self.options_file)
        except OSError as exc:
            print(f'No se guardaron opciones: {exc}')

    def _volume(self):
        if self.mixer_ready:
            self.pg.mixer.music.set_volume(min(1.,max(0.,self.volume*self.gain)))

    def next_track(self):
        if not self.mixer_ready or not self.enabled: return
        available=[x for x in TRACKS if (self.audio_dir/(x+'.ogg')).is_file() and (self.audio_dir/(x+'.vu')).is_file()]
        pool=[x for x in available if x!=self.last_name] or available
        if not pool: return
        # Fallo en una pista: continuar con otras sin encadenar bucles infinitos.
        self.rng.shuffle(pool)
        for chosen in pool:
            try:
                step,duration,values=load_vu(self.audio_dir/(chosen+'.vu'))
                self.pg.mixer.music.load(str(self.audio_dir/(chosen+'.ogg')))
                self.name=chosen;self.last_name=chosen
                self.deck_paused=self.deck_stopped=False
                self.step=step;self.duration=duration;self.vu=values
                self.level_l=self.level_r=self.level_peak_l=self.level_peak_r=0.0
                self.gain=1.0;self.ramp_target=1.0;self.ramp_duration=0.0
                self.play_start_ms=0
                self._volume()
                self.pg.mixer.music.play()
                return
            except (OSError,ValueError,self.pg.error) as exc:
                print(f'No se pudo reproducir {chosen}: {exc}')
        self.name=''

    def play_track(self, name):
        """Selección explícita del deck sin mezclar otra fuente de audio."""
        if name not in TRACKS or not self.mixer_ready:
            return False
        try:
            step,duration,values=load_vu(self.audio_dir/(name+'.vu'))
            self.pg.mixer.music.load(str(self.audio_dir/(name+'.ogg')))
            self.name=self.last_name=name
            self.step,self.duration,self.vu=step,duration,values
            self.play_start_ms=0
            self.deck_paused=self.deck_stopped=False
            self.level_l=self.level_r=self.level_peak_l=self.level_peak_r=0.0
            if not self.enabled:
                self.enabled=True
                self.save_options()
            self.gain=1.0;self.ramp_target=1.0
            self._volume()
            self.pg.mixer.music.play()
            return True
        except (OSError,ValueError,self.pg.error) as exc:
            print(f'Deck: no se pudo abrir {name}: {exc}')
            return False

    def toggle_pause(self):
        if not self.mixer_ready or not self.enabled:return
        if self.deck_stopped or not self.name:
            self.play_track(self.name or TRACKS[0])
        elif self.deck_paused:
            self.pg.mixer.music.unpause()
            self.deck_paused=False
        else:
            self.pg.mixer.music.pause()
            self.deck_paused=True

    def stop_track(self):
        if not self.mixer_ready:return
        self.pg.mixer.music.stop()
        self.deck_paused=False
        self.deck_stopped=True
        self.play_start_ms=0
        self.level_l=self.level_r=self.level_peak_l=self.level_peak_r=0.0

    def position_ms(self):
        if self.deck_stopped or not self.mixer_ready:return 0
        pos=self.pg.mixer.music.get_pos()
        return min(self.duration,max(0,self.play_start_ms+max(0,pos)))

    def on_event(self,ev):
        if self.mixer_ready and ev.type==self.pg.USEREVENT+14 and self.enabled and not self.paused_for_game and not self.deck_stopped:
            self.next_track()

    def set_music(self,enabled):
        self.enabled=bool(enabled)
        self.save_options()
        if not self.mixer_ready:return
        if not enabled:
            self.pg.mixer.music.stop()
            self.name=''
            self.deck_paused=self.deck_stopped=False
            self.vu=b''
            self.level_l=self.level_r=self.level_peak_l=self.level_peak_r=0.0
        else:self.next_track()

    def set_volume(self,value):
        self.volume=min(1.0,max(0.0,float(value)))
        self._volume()
        self.save_options()

    def ramp(self,to,duration_s):
        self.ramp_target=float(to)
        self.ramp_duration=max(0.02,duration_s)

    def update(self,dt):
        if self.mixer_ready and self.enabled and self.name and self.gain != self.ramp_target:
            change=max(0.0,dt)/self.ramp_duration
            if self.gain < self.ramp_target:self.gain=min(self.ramp_target,self.gain+change)
            else:self.gain=max(self.ramp_target,self.gain-change)
            self._volume()
        l=r=0.0
        if self.enabled and self.mixer_ready and self.name and not self.paused_for_game and not self.deck_paused and not self.deck_stopped and self.vu:
            pos=self.pg.mixer.music.get_pos()
            if pos>=0:
                idx=min((pos+self.play_start_ms)//self.step, len(self.vu)//2-1)
                if idx>=0:
                    l=self.vu[idx*2]/255.0*self.gain*self.volume
                    r=self.vu[idx*2+1]/255.0*self.gain*self.volume
        decay=min(1.0,max(0.0,dt)*5)
        self.level_l += (l-self.level_l)*(min(1,dt*22) if l>self.level_l else decay)
        self.level_r += (r-self.level_r)*(min(1,dt*22) if r>self.level_r else decay)
        self.level_peak_l=max(self.level_l,self.level_peak_l-max(0,dt)*0.38)
        self.level_peak_r=max(self.level_r,self.level_peak_r-max(0,dt)*0.38)

    def pause_for_game(self):
        # El juego debe poseer en exclusiva el dispositivo de audio (ALSA/SDL).
        # Se guarda el punto de reproducción para retomarlo al regresar.
        if self.mixer_ready:
            if self.name and self.enabled and not self.deck_stopped:
                pos=self.pg.mixer.music.get_pos()
                self.play_start_ms += max(0,pos)
                self.paused_for_game=True
            self.pg.mixer.music.stop()
            self.pg.mixer.quit()
            self.mixer_ready=False
        self.gain=0.0
        self.ramp_target=0.0

    def resume_after_game(self):
        try:
            if not self.pg.mixer.get_init():
                self.pg.mixer.init(frequency=44100,size=-16,channels=2,buffer=1024)
            self.mixer_ready=True
            self.pg.mixer.music.set_endevent(self.pg.USEREVENT+14)
            if self.enabled and self.name and self.paused_for_game:
                self.pg.mixer.music.load(str(self.audio_dir/(self.name+'.ogg')))
                self.gain=0.0
                self._volume()
                self.pg.mixer.music.play(start=self.play_start_ms/1000.0)
                self.ramp(1.0,1.2)
                if self.deck_paused:self.pg.mixer.music.pause()
            elif self.enabled and not self.deck_stopped:
                self.next_track()
        except (self.pg.error,OSError) as exc:
            self.mixer_ready=False
            print(f'No se pudo recuperar el sonido: {exc}')
        finally:
            self.paused_for_game=False

    def shutdown(self):
        if self.mixer_ready:
            self.pg.mixer.music.stop()
