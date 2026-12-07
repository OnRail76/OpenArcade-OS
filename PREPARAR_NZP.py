#!/usr/bin/env python3
"""NZ:P Linux x86_64 nightly oficial congelada con SHA-256 de GitHub.

Solo un ZIP completo del hub NZ:P. No se recompila Vril ni se mezclan builds;
no se necesita Quake comercial ni Internet en la consola. Aísla preferencias.
"""
from __future__ import annotations
import hashlib,json,os,shutil,stat,tempfile,urllib.request,zipfile
from pathlib import Path,PurePosixPath
from PERMISOS_OPEN_ARCADE import publicar_directorio
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'arcade/open_arcade/nzp'
CACHE=ROOT/'dist/cache/open-arcade/nzportable-linux64-20261126.zip'
SPEC={'name':'Nazi Zombies: Portable','version':'nightly 2.0.0-indev, 2026-11-26',
      'release_published':'2026-11-26T17:41:15Z',
      'url':'https://github.com/nzp-team/nzportable/releases/download/nightly/nzportable-linux64.zip',
      'sha256':'daf9f505f0926decc5a9ca7971704903db5a5d6d9b355906091412af17f60a62',
      'source':'https://github.com/nzp-team/nzportable','engine':'Vril/SDL2 Linux x86_64',
      'build_policy':'versión verificada, no actualizaciones automáticas'}
LICENSE_SOURCES={
 'ASSETS_CC-BY-SA-4.0.md':'https://raw.githubusercontent.com/nzp-team/assets/763a233a420fa11dfdfb3b0a1eead1d1332fce23/LICENSE.md',
 'VRIL_GPL':'https://raw.githubusercontent.com/nzp-team/vril-engine/7b8aaea293cda37280325e17311b6f29cc073544/LICENSE',
 'QUAKEC_GPL':'https://raw.githubusercontent.com/nzp-team/quakec/f922835d3bb49313cadee23454ee60df6f774547/LICENSE'}
BIN_NAMES=('nzportable64-sdl','nzportable64')
MAX_ARCHIVE=150*1024*1024;MAX_UNPACKED=500*1024*1024

def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for c in iter(lambda:f.read(1024*1024),b''):h.update(c)
 return h.hexdigest()
def get_bytes(url,limit):
 req=urllib.request.Request(url,headers={'User-Agent':'TCW-Arcade-OS/0.1.16.18'})
 with urllib.request.urlopen(req,timeout=120) as r:d=r.read(limit+1)
 if len(d)>limit:raise RuntimeError('Descarga superior al límite: '+url)
 return d

def fetch():
 if CACHE.is_file() and digest(CACHE)==SPEC['sha256']:print('NZ:P nightly oficial en caché');return CACHE
 CACHE.parent.mkdir(parents=True,exist_ok=True)
 if CACHE.exists():CACHE.unlink()
 part=CACHE.with_suffix('.zip.part');part.unlink(missing_ok=True)
 try:
  req=urllib.request.Request(SPEC['url'],headers={'User-Agent':'TCW-Arcade-OS/0.1.16.18'})
  with urllib.request.urlopen(req,timeout=120) as r,part.open('wb') as f:
   while c:=r.read(1024*1024):
    f.write(c)
    if f.tell()>MAX_ARCHIVE:raise RuntimeError('Nightly NZ:P demasiado grande')
  if digest(part)!=SPEC['sha256']:raise RuntimeError('NZ:P: SHA-256 oficial incorrecto; nightly cambió')
  part.replace(CACHE);return CACHE
 finally:part.unlink(missing_ok=True)

def inspect(z):
 total=0;seen=set();found_bin=[];has_progs=False
 for entry in z.infolist():
  p=PurePosixPath(entry.filename)
  if p.is_absolute() or '..' in p.parts or '\\' in entry.filename:raise RuntimeError('NZ:P ZIP contiene ruta insegura')
  if entry.is_dir():continue
  if (entry.external_attr>>16)&0o170000==0o120000:raise RuntimeError('NZ:P ZIP contiene symlink')
  total+=entry.file_size
  if total>MAX_UNPACKED:raise RuntimeError('NZ:P ZIP excede límite descomprimido')
  if str(p) in seen:raise RuntimeError('NZ:P ZIP ruta duplicada')
  seen.add(str(p))
  if p.name in BIN_NAMES:found_bin.append(str(p))
  if p.name=='progs.dat' and 'nzp' in p.parts and entry.file_size>50_000:has_progs=True
 if len(found_bin)!=1:raise RuntimeError('NZ:P ZIP debe contener exactamente un binario Linux64 (nzportable64-sdl o nzportable64): '+str(found_bin))
 if not has_progs:raise RuntimeError('NZ:P ZIP no incluye la campaña QuakeC (nzp/progs.dat)')
 return found_bin[0]

def check():
 r=json.loads((DEST/'ORIGEN.json').read_text())
 if r['sha256']!=SPEC['sha256']:raise RuntimeError('NZ:P versión no coincide con la nightly oficial')
 bin=DEST/r['executable'];game=DEST/'nzp/progs.dat'
 if not bin.is_file() or not os.access(bin,os.X_OK) or bin.open('rb').read(4)!=b'\x7fELF':raise RuntimeError('NZ:P ejecutable Linux corrupto')
 if not game.is_file() or game.stat().st_size<50_000:raise RuntimeError('NZ:P faltan datos de juego')
 if not (DEST/'run.sh').is_file():raise RuntimeError('NZ:P no tiene launcher')
 for name,expected in r['licenses'].items():
  p=DEST/'LICENCIAS'/name
  if not p.is_file() or digest(p)!=expected:raise RuntimeError('NZ:P licencia incompleta')
 return r

def prepare():
 if (DEST/'ORIGEN.json').exists():
  rec=check();publicar_directorio(DEST,('run.sh',rec['executable']));return rec
 archive=fetch();DEST.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=DEST.parent,prefix='.nzp-') as tmp:
  folder=Path(tmp)
  with zipfile.ZipFile(archive) as z:
   binary=inspect(z)
   for info in z.infolist():
    if info.is_dir():continue
    dest=folder/PurePosixPath(info.filename)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with z.open(info) as s,dest.open('wb') as d:shutil.copyfileobj(s,d)
  exe=folder/binary
  if exe.open('rb').read(4)!=b'\x7fELF':raise RuntimeError('NZ:P Linux binary no es ELF')
  exe.chmod(exe.stat().st_mode|stat.S_IXUSR|stat.S_IXGRP|stat.S_IXOTH)
  lic=folder/'LICENCIAS';lic.mkdir()
  hashes={}
  for name,url in LICENSE_SOURCES.items():
   payload=get_bytes(url,200_000)
   if len(payload)<100:raise RuntimeError('NZ:P licencia demasiado pequeña: '+name)
   (lic/name).write_bytes(payload);hashes[name]=sha_bytes(payload)
  wrapper='''#!/usr/bin/env bash
set -Eeuo pipefail
DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
export SDL_VIDEODRIVER=x11
# Datos de juego solo lectura dentro de /opt; configuración de partidas en HOME.
export FTEHOME="${XDG_DATA_HOME:-$HOME/.local/share}/tcw-arcade/nzp"
mkdir -p -- "$FTEHOME/nzp"
exec "$DIR/__BINARY__" -basedir "$DIR" -usehome +vid_fullscreen 1 "$@"
'''.replace('__BINARY__',binary)
  (folder/'run.sh').write_text(wrapper);(folder/'run.sh').chmod(0o755)
  rec=dict(SPEC,executable=binary,licenses=hashes,archive_name=archive.name)
  (folder/'ORIGEN.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
  if DEST.exists() and any(DEST.iterdir()):raise RuntimeError('NZ:P destino ya ocupado')
  if DEST.exists():DEST.rmdir()
  publicar_directorio(folder,('run.sh',binary))
  folder.rename(DEST)
 check();print('NZ:P nightly Linux64 completa y aislada')

if __name__=='__main__':
 import sys
 if len(sys.argv)!=2 or sys.argv[1] not in ('preparar','verificar'):raise SystemExit('Uso: PREPARAR_NZP.py preparar|verificar')
 try:
  if sys.argv[1]=='preparar':prepare()
  else:print(json.dumps(check(),ensure_ascii=False,indent=2))
 except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as e:raise SystemExit('NZP ERROR: '+str(e))
