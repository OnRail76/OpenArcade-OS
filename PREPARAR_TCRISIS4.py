#!/usr/bin/env python3
"""Construcción nativa y empaquetado offline de T-Crisis 4 4.3.1 (MIT).

El checkout usa un SHA de commit explícito. Nunca usa "main" cambiante.
La validación de usuario arcade ocurre en el hook de live-build.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
COMMIT='1c63e8efc00a254b6d21abe0eda08cf274cd5fcd'
REPO='https://github.com/savantsavior/t-crisis4.git'
BUNDLE=ROOT/'arcade/open_arcade/tcrisis4'
CACHE=ROOT/('descargas_verificadas/tcrisis4-src-'+COMMIT)

def run(cmd,cwd=None):
    p=subprocess.run(cmd,cwd=cwd,check=True,text=True)
    return p

def git_checkout():
    source=CACHE
    if source.is_dir():
        p=subprocess.run(['git','-C',str(source),'rev-parse','HEAD'],text=True,capture_output=True)
        if p.returncode==0 and p.stdout.strip()==COMMIT and (source/'data/visuals/T-C-4-Logo.png').is_file():
            dirty=subprocess.run(['git','-C',str(source),'diff','--quiet','HEAD','--'],capture_output=True)
            if dirty.returncode!=0: raise RuntimeError('Código cacheado modificado; no compilar fuentes alteradas')
            return source
        raise RuntimeError('Caché del código no coincide con commit fijado: revisa '+str(source))
    source.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.tc4-git-',dir=source.parent) as tmp:
        t=Path(tmp)
        run(['git','init','-q',str(t)])
        run(['git','-C',str(t),'remote','add','origin',REPO])
        # Git verifica hashes de objetos descargados; nunca selecciona un tag movible.
        run(['git','-C',str(t),'fetch','--depth','1','origin',COMMIT])
        run(['git','-C',str(t),'checkout','--detach','-q','FETCH_HEAD'])
        sha=subprocess.check_output(['git','-C',str(t),'rev-parse','HEAD'],text=True).strip()
        if sha!=COMMIT: raise RuntimeError('SHA de GitHub incorrecto; se cancela la construcción')
        if not (t/'data/fonts/Font-01.ttf').is_file() or not (t/'data/visuals/T-C-4-Logo.png').is_file():
            raise RuntimeError('T-Crisis 4 sin assets oficiales completos')
        # Copiar el checkout validado a una caché persistente sin mover el TMP.
        shutil.copytree(t,source)
    return source

def shafile(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def check():
    rec=BUNDLE/'ORIGEN.json'
    if not rec.is_file(): raise RuntimeError('Falta manifest T-Crisis4')
    j=json.loads(rec.read_text())
    if j.get('commit')!=COMMIT or j.get('version')!='4.3.1':raise RuntimeError('Procedencia de T-Crisis 4 no coincide')
    for rel,sha in j['sha256_files'].items():
        p=BUNDLE/rel
        if not p.is_file() or p.is_symlink() or shafile(p)!=sha:raise RuntimeError('Archivo alterado T-Crisis4: '+rel)
    if not os.access(BUNDLE/'run.sh',os.X_OK) or not os.access(BUNDLE/'tc4-tribute3',os.X_OK):
        raise RuntimeError('T-Crisis 4: ejecutable sin permiso')
    print('[TCW] OK: T-Crisis 4 4.3.1 fuente MIT verificada')

def prepare():
    source=git_checkout()
    run(['make','-j2'],cwd=source)
    exe=source/'tc4-tribute3'
    if not exe.is_file() or exe.stat().st_size<10000 or exe.open('rb').read(4)!=b'\x7fELF':
        raise RuntimeError('T-Crisis 4: el make no produjo binario Linux ELF válido')
    stage=BUNDLE.with_name('.tcrisis4-nuevo')
    if stage.exists():shutil.rmtree(stage)
    stage.mkdir(parents=True,mode=0o755)
    shutil.copyfile(exe,stage/'tc4-tribute3')
    shutil.copytree(source/'data',stage/'data')
    shutil.copy2(source/'license.txt',stage/'license.txt')
    (stage/'run.sh').write_text("""#!/usr/bin/env bash
set -Eeuo pipefail
DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd -- "$DIR"
exec "$DIR/tc4-tribute3" "$@"
""")
    # No copiar un directorio con permisos de tmp; usuario arcade tiene que recorrerlo.
    from PERMISOS_OPEN_ARCADE import publicar_directorio
    publicar_directorio(stage,('run.sh','tc4-tribute3'))
    hashes={str(p.relative_to(stage)):shafile(p) for p in (stage/'data').rglob('*') if p.is_file()}
    for item in ('tc4-tribute3','license.txt','run.sh'):hashes[item]=shafile(stage/item)
    if len(hashes)<60: raise RuntimeError('Datos T-Crisis 4 incompletos; no publicar')
    j={'game':'T-Crisis 4 110% A.I. Turbo Remix','version':'4.3.1',
       'commit':COMMIT,'repository':REPO,'license':'MIT','build':'make -j2 (Debian 13)',
       'sha256_files':hashes}
    (stage/'ORIGEN.json').write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
    if BUNDLE.exists():shutil.rmtree(BUNDLE)
    stage.rename(BUNDLE)
    check()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['preparar','verificar']);a=p.parse_args()
    try:
        if a.action=='preparar':prepare()
        else:check()
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as exc:
        print('ERROR T-Crisis 4:',exc,file=sys.stderr);sys.exit(1)
