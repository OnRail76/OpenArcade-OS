#!/usr/bin/env python3
# OAOS LibreQuake QuakeSpasm SDL2 R1.9
"""Auditoría real de 43 entradas antes de intentar descargar RPM/crear ISO."""
from pathlib import Path
import hashlib,json,sys,struct
R=Path(__file__).resolve().parents[1]
A=R/'resources/arcade'
S=json.loads((R/'sources.json').read_text())
G=json.loads((A/'catalog.json').read_text())
F=[]
def ensure(ok,msg):
 if not ok:F.append(msg)
def readmagic(p,expected,what):
 ensure(p.is_file() and p.stat().st_size>100 and p.read_bytes()[:len(expected)]==expected,f'{what}: cabecera/archivo invalido: {p}')
ensure(len(G)==43,'Catálogo incorrecto: '+str(len(G)))
ensure(len({g['id'] for g in G})==43,'IDs duplicados')
for g in G:
 id=g['id'];rule=S[id];cover=A/g['cover']
 ensure(cover.is_file() and cover.stat().st_size>10000,f'{id}: falta carátula {cover}')
 if rule.get('ubuntu_package') or id=='open_tcrisis4':continue
 if rule.get('freedoom'):
  readmagic(A/'open_arcade/freedoom'/('freedoom1.wad' if id.endswith('1') else 'freedoom2.wad'),b'IWAD',id)
  continue
 if id=='open_librequake':
  b=A/'open_arcade/librequake'
  ensure(any(f.name.lower()=='pak0.pak' for f in b.rglob('*.pak')) and any(f.name.lower()=='pak1.pak' for f in b.rglob('*.pak')),id+': faltan PAK')
  continue
 if id.startswith('open_') and id!='openlf2':
  d=A/'open_arcade'/id.removeprefix('open_')
  ensure(d.is_dir() and any(p.stat().st_size>200000 for p in d.rglob('*') if p.is_file()),id+': paquete vacío')
  continue
 from obtener_recursos import dest_for,sha
 f=dest_for(g)
 ensure(f.is_file() and f.stat().st_size>100,id+': ejecutable/ROM no encontrado: '+str(f))
 if f.is_file() and rule.get('sha256'):ensure(sha(f)==rule['sha256'],id+': SHA-256 incorrecto')
 if f.is_file() and f.suffix=='.AppImage':readmagic(f,b'\x7fELF',id)
 if id=='openlf2':ensure((f.parent/'LF2_v2.0a.exe').is_file(),id+': falta el instalador autorizado')
for n in ['fuse','bluemsx','atari800','gearsystem','gambatte','mednafen_pce_fast','prboom']:
 readmagic(A/'retroarch/cores'/(n+'_libretro.so'),b'\x7fELF','Core '+n)
ensure((A/'retroarch/system/Machines').is_dir() and (A/'retroarch/system/Databases').is_dir(),'blueMSX: faltan Machines/Databases')
ensure((A/'open_arcade/tcrisis4/source/makefile').is_file(),'T-Crisis 4: falta fuente descargada')
for n in ('open_arcade_os','industrial_steel','classic_arcade','zx_heritage'):
 readmagic(A/'themes'/(n+'.png'),b'\x89PNG\r\n\x1a\n','Bezel '+n)
for n in ('Arcade Dreams','Past Times','Solitary Chord','Sunset Melody','Wistful Melody'):
 ensure((A/'audio'/(n+'.ogg')).is_file(),'FutureDark: falta '+n)
report=R/'dist/PREFLIGHT.txt';report.parent.mkdir(parents=True,exist_ok=True)
report.write_text('\n'.join(F) if F else 'OK: 43 entradas, juegos descargados y núcleos presentes. Falta prueba runtime Xubuntu.\n')
print('PRE-FLIGHT:',len(G),'entradas,',len(F),'incidencias')
for e in F:print('  ERROR:',e)
print('Informe:',report)
return_code=int(bool(F))
def main():return return_code
if __name__=='__main__':sys.exit(main())
