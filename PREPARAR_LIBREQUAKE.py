#!/usr/bin/env python3
"""LibreQuake 0.09-beta FULL, oficial y fijado por SHA-256. Datos, nunca Quake comercial.

El motor se instala desde Debian 13 como paquete quakespasm; la ISO resultante
no necesita red. Solo se extrae el directorio id1 con pak0.pak / pak1.pak.
"""
from __future__ import annotations
import hashlib, json, os, shutil, tempfile, urllib.request, zipfile
from pathlib import Path, PurePosixPath
from PERMISOS_OPEN_ARCADE import publicar_directorio

ROOT=Path(__file__).resolve().parent
DEST=ROOT/'arcade/open_arcade/librequake'
CACHE=ROOT/'dist/cache/open-arcade/librequake-v0.09-beta-full.zip'
RECORD={'name':'LibreQuake','version':'v0.09-beta',
        'source_repo':'https://github.com/lavenderdotpet/LibreQuake',
        'url':'https://github.com/lavenderdotpet/LibreQuake/releases/download/v0.09-beta/full.zip',
        'sha256':'623e463b35811216244f9ba15e0c45abc1765288650b5e3d36a899b35e4bcf3d',
        'engine':'quakespasm (Debian 13 stable)',
        'game_data':'full.zip, únicamente originales libres; sin pak comercial de id Software'}
LICENSE_FILES={
 'COPYING':('https://raw.githubusercontent.com/lavenderdotpet/LibreQuake/v0.09-beta/docs/COPYING','42e21db929f1ed49d2f7d394ca3c11ced8f4cdf4'),
 'CREDITS':('https://raw.githubusercontent.com/lavenderdotpet/LibreQuake/v0.09-beta/docs/CREDITS','3fb4507629caf084c56afe924a5f947704cbd2af'),
 'README-IMPORTANT-LICENCE-INFO':('https://raw.githubusercontent.com/lavenderdotpet/LibreQuake/v0.09-beta/docs/README-IMPORTANT-LICENCE-INFO','9cd8605cd80e043b29a405d8618c31d625a41504')}

def git_blob_sha(data):
 return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def download_license(url,expected):
 req=urllib.request.Request(url,headers={'User-Agent':'TCW-Arcade-OS/0.1.16.18'})
 with urllib.request.urlopen(req,timeout=60) as response:data=response.read(12_001)
 if not 100<len(data)<12_000 or git_blob_sha(data)!=expected:
  raise RuntimeError('Licencia LibreQuake ausente o Git blob incorrecto')
 return data

MAX_UNPACKED=700*1024*1024

def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
 return h.hexdigest()

def fetch():
 if CACHE.is_file() and digest(CACHE)==RECORD['sha256']:
  print('LIBREQUAKE: caché oficial verificada');return CACHE
 CACHE.parent.mkdir(parents=True,exist_ok=True)
 part=CACHE.with_name(CACHE.name+'.part');part.unlink(missing_ok=True)
 try:
  req=urllib.request.Request(RECORD['url'],headers={'User-Agent':'TCW-Arcade-OS/0.1.16.18'})
  with urllib.request.urlopen(req,timeout=120) as r,part.open('wb') as f:
   while c:=r.read(1024*1024): f.write(c)
  if digest(part)!=RECORD['sha256']:raise RuntimeError('LibreQuake SHA256 oficial incorrecto')
  part.replace(CACHE);return CACHE
 finally: part.unlink(missing_ok=True)

def safe_paks(z):
 pairs={}; size=0
 for entry in z.infolist():
  p=PurePosixPath(entry.filename)
  if entry.is_dir():continue
  if p.is_absolute() or '..' in p.parts:raise RuntimeError('Ruta insegura en ZIP LibreQuake')
  size+=entry.file_size
  if size>MAX_UNPACKED:raise RuntimeError('ZIP LibreQuake sobre límite de extracción')
  if p.name.lower() in ('pak0.pak','pak1.pak') and any(part.lower() in ('id1','lq1') for part in p.parts[:-1]):
   name=p.name.lower()
   if name in pairs:raise RuntimeError('PAK de LibreQuake duplicado')
   pairs[name]=entry
 if set(pairs)!={'pak0.pak','pak1.pak'}:raise RuntimeError('ZIP oficial sin los dos archivos pak0.pak y pak1.pak de LibreQuake')
 return pairs

def check():
 j=DEST/'ORIGEN.json'
 if not j.is_file():raise RuntimeError('LibreQuake sin manifiesto ORIGEN.json')
 r=json.loads(j.read_text())
 if r['sha256']!=RECORD['sha256'] or r['version']!=RECORD['version'] or set(r['paks'])!={'pak0.pak','pak1.pak'}:
  raise RuntimeError('LibreQuake versión inesperada')
 if set(r['licenses'])!=set(LICENSE_FILES):raise RuntimeError('LibreQuake sin licencias completas')
 for name,expected in r['licenses'].items():
  p=DEST/'LICENCIAS'/name
  if not p.is_file() or digest(p)!=expected:raise RuntimeError('LibreQuake licencia ausente o corrupta: '+name)
 for name,expected in r['paks'].items():
  p=DEST/'id1'/name
  if not p.is_file() or p.stat().st_size<1024*1024 or p.open('rb').read(4)!=b'PACK' or digest(p)!=expected:
   raise RuntimeError('LibreQuake PAK ausente o corrupto: '+name)
 return r

def prepare():
 if (DEST/'ORIGEN.json').exists():
  rec=check();publicar_directorio(DEST);return rec
 archive=fetch()
 DEST.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=DEST.parent,prefix='.librequake-') as td:
  stage=Path(td);(stage/'id1').mkdir()
  with zipfile.ZipFile(archive) as z:
   pak=safe_paks(z)
   shas={}
   for name,entry in pak.items():
    p=stage/'id1'/name
    with z.open(entry) as src,p.open('wb') as f:shutil.copyfileobj(src,f)
    if p.stat().st_size<1024*1024 or p.open('rb').read(4)!=b'PACK':raise RuntimeError('LibreQuake PAK inválido')
    shas[name]=digest(p)
  licenses={};(stage/'LICENCIAS').mkdir()
  for name,(url,expected_git_blob) in LICENSE_FILES.items():
   payload=download_license(url,expected_git_blob)
   (stage/'LICENCIAS'/name).write_bytes(payload)
   licenses[name]=hashlib.sha256(payload).hexdigest()
  r=dict(RECORD,paks=shas,licenses=licenses,archived_file=archive.name)
  (stage/'ORIGEN.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  if DEST.exists() and any(DEST.iterdir()):raise RuntimeError('Carpeta destino LibreQuake ocupada')
  if DEST.exists():DEST.rmdir()
  # os.rename al mismo filesystem; el directorio temporal se desmonta vacío.
  publicar_directorio(stage)
  stage.rename(DEST)
 check();print('LIBREQUAKE: juegos originales oficiales verificados y listos para QuakeSpasm')

if __name__=='__main__':
 import sys
 if len(sys.argv)!=2 or sys.argv[1] not in ('preparar','verificar'):raise SystemExit('Uso: PREPARAR_LIBREQUAKE.py preparar|verificar')
 try:
  if sys.argv[1]=='preparar':prepare()
  else:print(json.dumps(check(),ensure_ascii=False,indent=2))
 except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as e:raise SystemExit('LIBREQUAKE ERROR: '+str(e))
