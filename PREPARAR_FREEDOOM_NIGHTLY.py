#!/usr/bin/env python3
"""Importa SOLO los dos IWAD de campaña desde el autobuild oficial de Freedoom.

La selección de compilación alpha se registra con SHA-256 completo de ZIP y WADs.
No se distribuye FreeDM, PWADs, datos comerciales ni el paquete Debian freedoom.
La construcción aborta ante problemas de red o formato, nunca finge un WAD.
"""
from __future__ import annotations
import hashlib, html.parser, json, re, sys, tempfile, urllib.request, zipfile
from pathlib import Path
from PERMISOS_OPEN_ARCADE import publicar_directorio
from urllib.parse import urljoin

ROOT=Path(__file__).resolve().parent
SOURCE='https://freedoom.soulsphere.org/'
DEST=ROOT/'arcade/open_arcade/freedoom'
CACHE=ROOT/'dist/cache/freedoom-nightly'
ALLOWED={'freedoom1.wad','freedoom2.wad'}
MAX_ARCHIVE=160*1024*1024

class Links(html.parser.HTMLParser):
    def __init__(self): super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            v=dict(attrs)
            if v.get('href'): self.links.append(v['href'])

def sha256(data): return hashlib.sha256(data).hexdigest()

def select(html):
    parser=Links();parser.feed(html)
    files=[s for s in parser.links if re.fullmatch(r'downloads/freedoom-0\.14\.0-alpha-[A-Za-z0-9._-]+\.zip',s) and 'freedm' not in s.lower()]
    if len(files)!=1: raise RuntimeError(f'Autobuild sin una ZIP de campaña inequívoca: {files}')
    commits=re.findall(r'https://github\.com/freedoom/freedoom/commit/([0-9a-f]{40})',html)
    if len(commits)!=1: raise RuntimeError('No se puede fijar commit oficial')
    return urljoin(SOURCE,files[0]), commits[0]

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'TCW-Arcade-OS/0.1.16.16'}),timeout=90) as r:
        data=r.read(MAX_ARCHIVE+1)
    if len(data)>MAX_ARCHIVE: raise RuntimeError('Archivo demasiado grande')
    return data

def unpack(data):
    import io
    found={}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for entry in z.infolist():
            name=Path(entry.filename).name.lower()
            if name in ALLOWED:
                if name in found: raise RuntimeError('IWAD de campaña duplicado')
                if entry.file_size>90*1024*1024 or entry.file_size<1024*1024: raise RuntimeError('Tamaño IWAD inválido')
                body=z.read(entry)
                if body[:4]!=b'IWAD': raise RuntimeError('WAD no es IWAD válido')
                found[name]=body
    if set(found)!=ALLOWED: raise RuntimeError('El nightly no incluye exactamente Phase 1 y 2')
    return found

def check():
    origin=DEST/'NIGHTLY_ORIGEN.json'
    if not origin.is_file(): raise RuntimeError('Falta manifiesto nocturno')
    rec=json.loads(origin.read_text())
    if rec['source']!=SOURCE or set(rec['wads'])!=ALLOWED or not rec['version'].startswith('freedoom-0.14.0-alpha-'):
        raise RuntimeError('Metadatos de nightly incorrectos')
    for name in ALLOWED:
        p=DEST/name
        if not p.is_file() or p.stat().st_size<1024*1024 or p.read_bytes()[:4]!=b'IWAD':
            raise RuntimeError('No existe IWAD de campaña válido: '+name)
        if sha256(p.read_bytes())!=rec['wads'][name]:raise RuntimeError('Checksum IWAD incorrecto: '+name)
    if (DEST/'freedm.wad').exists():raise RuntimeError('No incluir FreeDM')
    if not (DEST/'COPYING.adoc').is_file():raise RuntimeError('Falta licencia BSD-3 de Freedoom')
    if sha256((DEST/'COPYING.adoc').read_bytes())!=rec['license_sha256']:raise RuntimeError('Licencia no verificada')
    return rec

def prepare():
    if (DEST/'NIGHTLY_ORIGEN.json').exists():
        rec=check()
        publicar_directorio(DEST)
        print('Freedoom nightly de campaña verificada (caché):',rec['version']);return
    page=get(SOURCE).decode('utf-8','replace')
    url,commit=select(page)
    blob=get(url)
    wads=unpack(blob)
    license_url=f'https://raw.githubusercontent.com/freedoom/freedoom/{commit}/COPYING.adoc'
    license_data=get(license_url)
    if b'Contributors to the Freedoom project' not in license_data or b'Redistribution and use' not in license_data:
        raise RuntimeError('Licencia oficial incompleta')
    rec={'source':SOURCE,'url':url,'version':url.rsplit('/',1)[-1].removesuffix('.zip'),
         'source_commit':commit,'archive_sha256':sha256(blob),
         'license_url':license_url,'license_sha256':sha256(license_data),
         'wads':{k:sha256(v) for k,v in sorted(wads.items())},
         'license':'BSD-3-Clause / Freedoom LICENSE (ver fuentes oficiales)',
         'excluded':'freedm.wad / paquetes de deathmatch / datos comerciales'}
    # Escribir primero en temporal, renombrar solo tras completar ambos IWADs.
    DEST.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent,prefix='.freedoom-preparando-') as td:
        tmp=Path(td)
        for name,body in wads.items():(tmp/name).write_bytes(body)
        (tmp/'COPYING.adoc').write_bytes(license_data)
        (tmp/'NIGHTLY_ORIGEN.json').write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n')
        if DEST.exists() and any(DEST.iterdir()):raise RuntimeError('Destino ocupado: no sobrescribir campaña')
        if DEST.exists():DEST.rmdir()
        publicar_directorio(tmp)
        tmp.rename(DEST)
    check()
    print('Freedoom nightly fijada:',rec['version'],'commit',commit,'SHA256',rec['archive_sha256'])

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('preparar','verificar'):
        raise SystemExit('uso: PREPARAR_FREEDOOM_NIGHTLY.py preparar|verificar')
    try:
        if sys.argv[1]=='preparar':prepare()
        else:print(json.dumps(check(),indent=2))
    except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as exc:
        raise SystemExit('FREEDOOM NIGHTLY ERROR: '+str(exc))
