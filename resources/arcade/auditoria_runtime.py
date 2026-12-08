#!/usr/bin/env python3
# OAOS LibreQuake QuakeSpasm SDL2 R1.9
"""Se ejecuta DENTRO de la raíz Xubuntu terminada, con sus comandos reales."""
import json,sys,os,struct,subprocess,shutil
from pathlib import Path
from launch import command,BASE,SYSTEM_PKG,SYSTEM_DEB
D=json.loads((BASE/'catalog.json').read_text())
errs=[];warn=[]
def bad(s):errs.append(s)
def elf(path,what):
 try:
  b=path.read_bytes()[:20]
  if len(b)<20 or b[:4]!=b'\x7fELF' or b[4]!=2 or b[18:20]!=b'\x3e\x00':bad(what+': no es ELF x86_64')
 except OSError as e:bad(what+': '+str(e))
for g in D:
 cmd,cwd=command(g)
 id=g['id']
 if not cmd:bad(id+': no se encuentra ejecutable exacto');continue
 executable=cmd[0]
 if id in SYSTEM_PKG:
  # Los binarios de juegos Ubuntu suelen vivir en /usr/games (no en PATH).
  # Frozen-Bubble es un script Perl: no imponer cabecera ELF a un script válido.
  package=SYSTEM_DEB[id]
  status=subprocess.run(['dpkg-query','-W','-f=${Status}',package],
                        capture_output=True,text=True)
  if status.returncode or 'install ok installed' not in status.stdout:
   bad(id+': no está instalado el paquete DEB '+package)
  p=Path(executable)
  if not p.is_file():bad(id+': falta ejecutable real '+executable)
  elif not os.access(p,os.X_OK):bad(id+': sin bit ejecutable '+executable)
  else:
   try:
    header=p.open('rb').read(4)
    if header!=b'\x7fELF' and not header.startswith(b'#!'):
     bad(id+': ni ELF ni script con intérprete '+executable)
   except OSError as e:bad(id+': '+str(e))
 elif executable.startswith('/'):
  p=Path(executable)
  if not p.is_file():bad(id+': falta '+executable)
  else:
   elf(p,id)
   if not os.access(p,os.X_OK):bad(id+': sin bit ejecutable')
 else:
  if not shutil.which(executable):bad(id+': falta paquete/comando '+executable)
 if not cwd.is_dir():bad(id+': directorio de trabajo inexistente '+str(cwd))
 if id=='open_librequake':
  if '-basedir' not in cmd:
   bad('LibreQuake: falta -basedir del motor QuakeSpasm')
  else:
   basedir=Path(cmd[cmd.index('-basedir')+1])
   for name in ('pak0.pak','pak1.pak'):
    pak=basedir/'id1'/name
    if not pak.is_file() or pak.stat().st_size<1000:
     bad('LibreQuake: falta '+str(pak))
    elif pak.open('rb').read(4)!=b'PACK':
     bad('LibreQuake: fichero PAK inválido '+str(pak))
 if executable=='retroarch':
  core=Path(cmd[cmd.index('-L')+1]);rom=Path(cmd[-1]);cfg=Path(cmd[2])
  if not core.is_file():bad(id+': núcleo ausente '+str(core))
  else:elf(core,id+' core')
  if not rom.is_file() or rom.stat().st_size<100:bad(id+': ROM ausente '+str(rom))
  if not cfg.is_file() or 'system_directory' not in cfg.read_text():bad(id+': RetroArch sin system_directory')
 if executable.endswith('.AppImage'):
  if id=='openlf2':
   if not Path(cmd[-1]).is_file():bad('OpenLF2: faltan datos LF2 oficiales')
   else:warn.append('OpenLF2: --installer debe validarse en sesión gráfica, no se ha probado CLI')
  # AppImage puede tener dependencias dinámicas o FUSE: se usa APPIMAGE_EXTRACT_AND_RUN=1
for c in sorted((BASE/'retroarch/cores').glob('*.so')):
 elf(c,c.name)
 result=subprocess.run(['ldd',str(c)],capture_output=True,text=True)
 if 'not found' in result.stdout+result.stderr:bad(c.name+': librerías ausentes: '+(result.stdout+result.stderr))
if not (BASE/'retroarch/system/Machines').is_dir() or not (BASE/'retroarch/system/Databases').is_dir():
 bad('blueMSX: faltan Machines/Databases')
for id in ('open_freedoom_1','open_freedoom_2'):
 wad=BASE/'open_arcade/freedoom'/('freedoom1.wad' if id.endswith('1') else 'freedoom2.wad')
 if not wad.is_file() or wad.read_bytes()[:4]!=b'IWAD':bad(id+': IWAD inválido')
if not shutil.which('retroarch'):bad('RetroArch: ejecutable no instalado')
print('AUDITORÍA DESTINO: ',len(D),'juegos;',len(errs),'errores;',len(warn),'avisos')
for e in errs:print('ERROR:',e)
for e in warn:print('AVISO:',e)
sys.exit(bool(errs))
