#!/usr/bin/env python3
"""Auditoría estática independiente, sin afirmar que los juegos se hayan ejecutado."""
from pathlib import Path
import json,sys,struct,argparse,collections
R=Path(__file__).resolve().parents[1]
A=R/'resources/arcade'
G=json.loads((A/'catalog.json').read_text())
S=json.loads((R/'sources.json').read_text())
p=argparse.ArgumentParser();p.add_argument('--estructura',action='store_true');p.add_argument('--recursos',action='store_true');a=p.parse_args()
errs=[];warn=[]
def check(ok,msg):
 if not ok:errs.append(msg)
def read_elf(path):
 try:
  b=path.read_bytes()[:20]
  return len(b)>=20 and b[:4]==b'\x7fELF' and b[4]==2 and b[18:20]==b'\x3e\x00'
 except OSError:return False
check(len(G)==43,'Catálogo: se esperan 43 juegos')
check(len(set(x['id'] for x in G))==43,'Hay IDs duplicados')
check({x['id'] for x in G}==set(S),'Fuentes y catálogo no coinciden')
check(collections.Counter(x['section'] for x in G)=={'coleccion':26,'open_arcade':12,'open_ports':5},'Distribución 26/12/5 incorrecta')
for n in ('selector.py','launch.py','auditoria_runtime.py'):
 check((A/n).is_file(),'Falta '+n)
for n in ('open_arcade_os','industrial_steel','classic_arcade','zx_heritage'):
 f=A/'themes'/(n+'.png')
 try:
  z=f.read_bytes();check(z[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',z[16:24])==(1920,1080),n+': falta PNG 1920x1080')
 except OSError:check(False,n+': archivo ausente')
for n in ('Arcade Dreams','Past Times','Solitary Chord','Sunset Melody','Wistful Melody'):
 og=A/'audio'/(n+'.ogg');vu=og.with_suffix('.vu')
 try:check(og.read_bytes()[:4]==b'OggS',n+': OGG inválido')
 except OSError:check(False,n+': OGG ausente')
 try:
  z=vu.read_bytes();magic,step,frames,dur=struct.unpack_from('<4sIII',z)
  check(magic==b'TCWV' and len(z)==16+frames*2 and step in (20,40,50,100),n+': VU inválido')
 except (OSError,ValueError,struct.error):check(False,n+': VU ausente')
if a.recursos:
 sys.path.insert(0,str(R/'scripts'))
 from obtener_recursos import dest_for,CORE_NAMES,sha
 for g in G:
  id=g['id'];rule=S[id]
  cover=A/g['cover']
  check(cover.is_file() and cover.stat().st_size>10000,f'{id}: carátula ausente')
  if 'ubuntu_package' in rule or id=='open_tcrisis4':continue
  if rule.get('freedoom'):
   f=A/'open_arcade/freedoom'/('freedoom1.wad' if id.endswith('1') else 'freedoom2.wad')
   check(f.is_file() and f.read_bytes()[:4]==b'IWAD',id+': IWAD ausente');continue
  if id=='open_librequake':
   f=A/'open_arcade/librequake'
   check(any(x.name.lower()=='pak0.pak' for x in f.rglob('*.pak')) and any(x.name.lower()=='pak1.pak' for x in f.rglob('*.pak')),id+': PAK0/PAK1 ausentes');continue
  if id in ('open_taisei','open_opentyrian','open_nzp'):
   f=A/'open_arcade'/id[5:]
   check(f.is_dir() and any(x.is_file() and x.stat().st_size>100000 for x in f.rglob('*')),id+': fichero extraído ausente');continue
  if id=='open_openomf':
   check(read_elf(A/'open_arcade/openomf/openomf.AppImage'),id+': AppImage ausente o ELF inválido');continue
  f=dest_for(g)
  check(f.is_file() and f.stat().st_size>100,id+': faltan datos '+str(f))
  if f.is_file() and rule.get('sha256'):check(sha(f)==rule['sha256'],id+': SHA-256 incorrecto')
  if f.suffix=='.AppImage':check(read_elf(f),id+': AppImage no es ELF x86_64')
  if id=='openlf2':
   check((f.parent/'LF2_v2.0a.exe').is_file(),id+': instalador de datos original ausente')
 for core in CORE_NAMES:
  p=A/'retroarch/cores'/(core+'_libretro.so');check(read_elf(p),'Core '+core+': ausente o no x86_64')
 check((A/'retroarch/system/Machines').is_dir() and (A/'retroarch/system/Databases').is_dir(),'blueMSX: Machine/Databases ausentes')
 check((A/'open_arcade/tcrisis4/source/makefile').is_file(),'T-Crisis 4: falta makefile de fuentes')
 # Esta prueba solo comprueba descargas/formatos, no bibliotecas ni apertura de juegos.
 warn.append('La ejecución de los 43 juegos requiere validación posterior dentro de Xubuntu Live')
report=R/'dist'/'AUDITORIA_ESTÁTICA.txt'
report.parent.mkdir(parents=True,exist_ok=True)
report.write_text('\n'.join(['ERRORES:']+errs+['AVISOS:']+warn)+'\n')
print('AUDITORÍA ESTÁTICA:',len(G),'entradas,',len(errs),'errores,',len(warn),'avisos')
for e in errs:print('ERROR:',e)
for e in warn:print('AVISO:',e)
print('Informe:',report)
sys.exit(bool(errs))
