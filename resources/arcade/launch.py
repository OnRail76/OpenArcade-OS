# OAOS LibreQuake QuakeSpasm SDL2 R1.9
"""Única fuente de verdad de lanzamientos: selector + auditoría."""
from pathlib import Path
import shutil
BASE=Path(__file__).resolve().parent
CORE={'ZX SPECTRUM':'fuse','MSX':'bluemsx','ATARI':'atari800',
      'GAME BOY':'gambatte','MASTER SYSTEM':'gearsystem','PC ENGINE':'mednafen_pce_fast'}
EX={'ZX SPECTRUM':'.tap','MSX':'.rom','ATARI':'.xex','GAME BOY':'.gb','MASTER SYSTEM':'.sms','PC ENGINE':'.pce'}
NATIVE={'contacto_2010','circo_dimensional_2','zero_vortex','openlf2'}
# R1.6: rutas de los paquetes Debian/Ubuntu, no nombres en PATH.
# Los juegos empaquetados en Ubuntu se instalan en /usr/games, que no
# figura necesariamente en PATH de chroot/autostart. SuperTux se llama supertux2.
SYSTEM_PKG={'open_librequake':['/usr/games/quakespasm'],
            'open_supertux':['/usr/games/supertux2','--fullscreen'],
            'open_frozen_bubble':['/usr/games/frozen-bubble'],
            'open_powermanga':['/usr/games/powermanga']}
SYSTEM_DEB={'open_librequake':'quakespasm',
            'open_supertux':'supertux',
            'open_frozen_bubble':'frozen-bubble',
            'open_powermanga':'powermanga'}

def executable_in_dir(folder, name, require_elf=True):
    if not folder.is_dir():return None
    arr=[]
    for p in folder.rglob(name):
        if p.is_file():
            try:
                if require_elf and p.open('rb').read(4)!=b'\x7fELF':continue
                arr.append(p)
            except OSError:pass
    return sorted(arr,key=lambda p:(len(p.parts),str(p)))[0] if arr else None

def command(g):
    id=g['id']
    if id in NATIVE:
        folder=BASE/'games'/id
        cmd=[str(folder/'juego.AppImage')]
        if id=='openlf2':cmd+=['--installer',str(folder/'LF2_v2.0a.exe')]
        return cmd,folder
    if id.startswith('port_'):
        folder=BASE/'open_ports'/id[5:]
        return [str(folder/'juego.AppImage')],folder
    if id=='open_librequake':
        # LibreQuake requiere un Quake moderno, NO un PAK pasado a TyrQuake.
        # QuakeSpasm SDL2 es el motor usado por la distribución Flatpak de LibreQuake,
        # con sticks, gatillos y menú por mando documentados.
        folder=BASE/'open_arcade/librequake'
        paks=sorted(x for x in folder.rglob('pak0.pak')
                    if x.parent.name.lower()=='id1' and (x.parent/'pak1.pak').is_file()) if folder.is_dir() else []
        basedir=paks[0].parent.parent if paks else folder
        exe=next((str(x) for x in (Path('/usr/games/quakespasm'),Path('/usr/bin/quakespasm')) if x.is_file()),'/usr/games/quakespasm')
        return [exe,'-basedir',str(basedir)],basedir
    if id in SYSTEM_PKG:return SYSTEM_PKG[id],BASE
    if id in ('open_taisei','open_opentyrian','open_openomf','open_nzp','open_tcrisis4'):
        folder=BASE/'open_arcade'/id[5:]
        if id=='open_openomf':return [str(folder/'openomf.AppImage')],folder
        if id=='open_tcrisis4':
            folder=folder/'source'
            return [str(folder/'tc4-tribute3')],folder
        if id=='open_nzp':
            choices=[]
            for p in folder.rglob('*') if folder.is_dir() else []:
                if p.is_file() and p.stat().st_size>10000 and p.open('rb').read(4)==b'\x7fELF':
                    choices.append(p)
            choices.sort(key=lambda p:('nzp' not in p.name.lower(),len(p.parts),str(p)))
            return ([str(choices[0])] if choices else []),(choices[0].parent if choices else folder)
        n='taisei' if id=='open_taisei' else 'opentyrian'
        exe=executable_in_dir(folder,n)
        return ([str(exe)] if exe else []),(exe.parent if exe else folder)
    if id=='open_freedoom_1':core='prboom';rom=BASE/'open_arcade/freedoom/freedoom1.wad'
    elif id=='open_freedoom_2':core='prboom';rom=BASE/'open_arcade/freedoom/freedoom2.wad'
    else:
        core=next((v for k,v in CORE.items() if k in g['platform']),None)
        ext=next((v for k,v in EX.items() if k in g['platform']),'.tap')
        if id in ('neptuno_ataca_zx','red_abyss_leviathan'):ext='.dsk'
        if id in ('vortice_cero','vortice_6'):ext='.car'
        rom=BASE/'games'/id/('juego'+ext)
    if not core:return [],BASE
    cfg=BASE/'retroarch/retroarch.cfg'
    cmd=['retroarch','--config',str(cfg)]
    if 'MSX' in g['platform'].upper():
        cmd+=['--appendconfig',str(BASE/'retroarch/msx-no-fastforward.cfg')]
    cmd+=['--fullscreen','-L',str(BASE/'retroarch/cores'/(core+'_libretro.so')),str(rom)]
    return cmd,BASE
