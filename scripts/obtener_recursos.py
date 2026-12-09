#!/usr/bin/env python3
# OAOS LibreQuake QuakeSpasm SDL2 R1.9
"""Descargas nuevas verificadas desde GitHub/Libretro, sin directorios Debian antiguos.
Solo se almacena el material en este proyecto local; no se publican los juegos privados.
"""
import argparse,base64,hashlib,io,json,os,re,shutil,subprocess,sys,tarfile,urllib.request,urllib.error,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'resources/arcade'
CACHE=ROOT/'cache/downloads'
LOCK=ROOT/'cache/LOCK_RECIBOS.json'
SOURCES=json.loads((ROOT/'sources.json').read_text())
CAT=json.loads((ASSETS/'catalog.json').read_text())
CORE_NAMES=['fuse','bluemsx','atari800','gearsystem','gambatte','mednafen_pce_fast','prboom']
LOCKDATA=json.loads(LOCK.read_text()) if LOCK.exists() else {}
LOG=[]

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()

def cmd(*args,check=True,**kw):
 return subprocess.run(args,capture_output=True,text=True,check=check,**kw)

def api(path):
 p=cmd('gh','api','-H','Accept: application/vnd.github+json',path)
 return json.loads(p.stdout)

def download(url,path,expected='',headers=None):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.is_file() and path.stat().st_size>0:
  if expected and sha(path)!=expected:
   raise RuntimeError(f'La caché fue alterada: {path}. No se sobrescribe automáticamente.')
  return path
 tmp=path.with_name(path.name+'.parcial')
 if tmp.exists():tmp.unlink()
 req=urllib.request.Request(url,headers={'User-Agent':'TCW-Arcade-OS-2/1.0',**(headers or {})})
 try:
  with urllib.request.urlopen(req,timeout=120) as src,tmp.open('wb') as dst:
   while True:
    block=src.read(1024*1024)
    if not block:break
    dst.write(block)
 except Exception:
  tmp.unlink(missing_ok=True);raise
 if tmp.stat().st_size<1000:tmp.unlink();raise RuntimeError('Archivo demasiado pequeño: '+url)
 actual=sha(tmp)
 if expected and actual!=expected:
  tmp.unlink();raise RuntimeError(f'SHA incorrecto para {url}: {actual}, esperado {expected}')
 tmp.replace(path)
 LOCKDATA[str(path.relative_to(ROOT))]={'sha256':actual,'url':url,'bytes':path.stat().st_size}
 return path

def release_asset(rule, require_digest=False):
 repo,tag,name=rule['repo'],rule.get('release'),rule['asset']
 if not tag:
  d=api(f'repos/{repo}/releases/latest')
  tag=d['tag_name']
 else:d=api(f'repos/{repo}/releases/tags/{tag}')
 matches=[x for x in d['assets'] if x['name']==name]
 if len(matches)!=1:raise RuntimeError(f'Asset {repo}/{tag}/{name} ausente; no sustituir por otro')
 a=matches[0]; expected=rule.get('sha256') or ((a.get('digest') or '').removeprefix('sha256:') if (a.get('digest') or '').startswith('sha256:') else '')
 if require_digest and not expected:raise RuntimeError('Release sin SHA-256: '+repo+'/'+name)
 path=CACHE/'releases'/repo.replace('/','_')/tag/name
 if path.is_file():
  if expected and sha(path)!=expected:
   path.rename(path.with_name(path.name+'.rechazada-'+sha(path)[:12]))
  else:return path
 path.parent.mkdir(parents=True,exist_ok=True)
 # gh release download usa API autenticada para privados, y no pasa el token a Xubuntu/Podman.
 cmd('gh','release','download',tag,'--repo',repo,'--pattern',name,'--dir',str(path.parent),'--clobber')
 if not path.is_file() or path.stat().st_size<1000:raise RuntimeError('Descarga incompleta: '+name)
 actual=sha(path)
 if expected and actual!=expected:
  path.rename(path.with_name(path.name+'.rechazada-'+actual[:12]));raise RuntimeError(f'Digest inesperado {repo}/{name}: {actual}')
 LOCKDATA[str(path.relative_to(ROOT))]={'sha256':actual,'tag':tag,'repo':repo,'asset':name,'id':a['id']}
 return path

def github_file(repo,path,output):
 if output.is_file():return
 d=api(f'repos/{repo}/contents/{path}')
 if d.get('encoding')=='base64' and d.get('content'):
  payload=base64.b64decode(d['content']);output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(payload)
 else:
  url=d.get('download_url')
  if not url:raise RuntimeError('No se puede descargar '+repo+'/'+path)
  token=cmd('gh','auth','token').stdout.strip()
  download(url,output,headers={'Authorization':'Bearer '+token})
 LOCKDATA[str(output.relative_to(ROOT))]={'sha256':sha(output),'repo':repo,'path':path,'blob':d.get('sha')}

def safe_unpack(src,dst):
 dst.mkdir(parents=True,exist_ok=True)
 if zipfile.is_zipfile(src):
  with zipfile.ZipFile(src) as z:
   for e in z.infolist():
    p=Path(e.filename)
    if p.is_absolute() or '..' in p.parts:raise RuntimeError('ZIP con rutas inseguras')
    if e.is_dir():continue
    if e.file_size>600*1024*1024:raise RuntimeError('Entrada ZIP desmesurada')
    target=dst/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(e))
    if e.external_attr>>16 & 0o111:target.chmod(0o755)
 elif tarfile.is_tarfile(src):
  with tarfile.open(src) as t:
   for e in t.getmembers():
    p=Path(e.name)
    if p.is_absolute() or '..' in p.parts or not e.isfile():continue
    if e.size>600*1024*1024:raise RuntimeError('Entrada TAR desmesurada')
    target=dst/p;target.parent.mkdir(parents=True,exist_ok=True)
    if e.mode & 0o111: target.touch(exist_ok=True);target.chmod(0o755)
    f=t.extractfile(e)
    if f:
     with f,target.open('wb') as out:shutil.copyfileobj(f,out)
 else:raise RuntimeError('No es ZIP ni TAR: '+str(src))

def git_blob(repo, blob, target, expected=''):
 # GitHub blob API permits private assets without passing credentials downstream.
 def valid(p):
  if not p.is_file():return False
  body=p.read_bytes()
  return hashlib.sha1(f'blob {len(body)}\0'.encode()+body).hexdigest()==blob and (not expected or hashlib.sha256(body).hexdigest()==expected)
 if valid(target):return
 d=api(f'repos/{repo}/git/blobs/{blob}')
 if d.get('encoding')!='base64':raise RuntimeError('Blob sin base64: '+blob)
 body=base64.b64decode(d['content']);target.parent.mkdir(parents=True,exist_ok=True)
 tmp=target.with_name(target.name+'.parcial');tmp.write_bytes(body)
 if not valid(tmp):tmp.unlink();raise RuntimeError('Blob no coincide: '+blob)
 tmp.replace(target)
 LOCKDATA[str(target.relative_to(ROOT))]={'sha256':sha(target),'repo':repo,'blob':blob}

def quarantine(path):
 dest=ROOT/'cache/rechazados'/path.relative_to(ASSETS)
 dest=dest.with_name(dest.name+'.'+sha(path)[:16]);dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():path.unlink()
 else:path.replace(dest)
 LOG.append('Copia anterior apartada: '+str(dest))

def game_over_asset(rule):
 # R1.13: con SHA oficial fijado, no se permite compilación alternativa.
 if rule.get('sha256'):
  return release_asset(rule, require_digest=True)
 # Compatibilidad histórica con manifiestos sin release.
 releases=api(f'repos/{rule["repo"]}/releases?per_page=100')
 if any(x.get('tag_name')==rule['release'] and not x.get('draft') for x in releases):
  return release_asset(rule, require_digest=True)
 # Sin release: construir la revisión aprobada, sin publicar nada en GitHub.
 commit=rule['source_commit'];out=CACHE/'game-over-build'/commit/rule['asset']
 receipt=out.with_suffix('.sha256')
 if out.is_file() and receipt.is_file() and sha(out)==receipt.read_text().strip():return out
 out.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(['bash',str(ROOT/'scripts/compilar_game_over.sh'),commit,str(out)],check=True)
 if not out.is_file() or out.stat().st_size<10000:raise RuntimeError('Game Over: compilación sin AppImage')
 receipt.write_text(sha(out)+'\n')
 LOCKDATA[str(out.relative_to(ROOT))]={'sha256':sha(out),'repo':rule['repo'],'commit':commit,'origin':'local-build'}
 return out

def cover_for(g,rule):
 target=ASSETS/g['cover']
 # Si una Release oficial fija el SHA, jamás reutilizar una carátula vieja.
 official=rule.get('cover_sha256')
 if rule.get('cover_blob'):
  git_blob(rule['repo'],rule['cover_blob'],target);return
 if rule.get('cover_asset'):
  src=release_asset({'repo':rule['repo'],'release':rule['release'],'asset':rule['cover_asset'],'sha256':official},require_digest=True)
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,target);return
 if target.is_file() and target.stat().st_size>10000:
  if not official or sha(target)==official:return
  quarantine(target)
  LOG.append(g['id']+': descartada carátula anterior, recuperando la oficial')
 repo=rule.get('repo')
 if rule.get('cover_url'):
  try:
   download(rule['cover_url'],target,rule.get('cover_sha256',''))
   return
  except Exception as e:
   if rule.get('cover_sha256'):raise RuntimeError(f'Carátula oficial obligatoria no disponible para {g["id"]}: {e}') from e
   LOG.append(f'{g["id"]}: carátula de URL anterior: {e}')
 if not repo:return
 try:
  tag=rule.get('release')
  d=api(f'repos/{repo}/releases/tags/{tag}') if tag else api(f'repos/{repo}/releases/latest')
  pics=[x for x in d.get('assets',[]) if re.search(r'cover|caratula|carátula|portada',x['name'],re.I) and re.search(r'\.(png|webp|jpg|jpeg)$',x['name'],re.I)]
  if pics:
   prefs=sorted(pics,key=lambda x:(('oficial' not in x['name'].lower()),len(x['name'])))
   result=release_asset({'repo':repo,'release':d['tag_name'],'asset':prefs[0]['name']})
   shutil.copyfile(result,target);return
 except Exception as e:LOG.append(f'{g["id"]}: portada Release: {e}')
 # Autoría del usuario: recoger imágenes del repositorio original únicamente.
 try:
  meta=api(f'repos/{repo}')
  tree=api(f'repos/{repo}/git/trees/{meta["default_branch"]}?recursive=1')['tree']
  picks=[x['path'] for x in tree if x['type']=='blob' and re.search(r'caratula|carátula|cover|portada',x['path'],re.I) and re.search(r'\.(png|webp|jpg|jpeg)$',x['path'],re.I)]
  if picks:
   picks.sort(key=lambda x:(('oficial' not in x.lower()),('original' in x.lower()),len(x)))
   github_file(repo,picks[0],target)
 except Exception as e:LOG.append(f'{g["id"]}: carátula Repo: {e}')

def dest_for(g):
 id=g['id']
 if id.startswith('port_'):return ASSETS/'open_ports'/id.removeprefix('port_')/'juego.AppImage'
 if id.startswith('open_'):return ASSETS/'open_arcade'/id.removeprefix('open_')
 if id in ['zero_vortex','contacto_2010','circo_dimensional_2','openlf2']:return ASSETS/'games'/id/'juego.AppImage'
 ext={'ZX SPECTRUM':'.tap','ATARI':'.xex','GAME BOY':'.gb','MASTER SYSTEM':'.sms','MSX':'.rom','PC ENGINE':'.pce'}.get(next((k for k in ['ZX SPECTRUM','ATARI','GAME BOY','MASTER SYSTEM','MSX','PC ENGINE'] if k in g['platform']),''),'.tap')
 if id in ['neptuno_ataca_zx','red_abyss_leviathan']:ext='.dsk'
 if id in ['vortice_6','vortice_cero']:ext='.car'
 return ASSETS/'games'/id/('juego'+ext)

def reparar_ejecutables_nzp(dest):
 """Activa +x únicamente en ELF de 64 bits x86_64; devuelve rutas reparadas."""
 executables=[]
 for f in dest.rglob('*'):
  if not f.is_file() or f.is_symlink():continue
  with f.open('rb') as fd:head=fd.read(20)
  if len(head)>=20 and head[:5]==b'\x7fELF\x02' and head[18:20]==b'\x3e\x00':
   f.chmod(f.stat().st_mode | 0o111)
   executables.append(str(f.relative_to(dest)))
 return executables

def resolve_game(g):
 id=g['id'];rule=SOURCES[id];dest=dest_for(g)
 if id=='port_game_over':
  src=game_over_asset(rule)
  if dest.is_file() and sha(dest)!=sha(src):quarantine(dest)
  dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);dest.chmod(0o755);return
 if rule.get('git_blob'):
  if dest.is_file() and sha(dest)!=rule['sha256']:quarantine(dest)
  git_blob(rule['repo'],rule['git_blob'],dest,rule['sha256']);return
 if dest.is_file() and dest.stat().st_size>100:
  if rule.get('sha256') and sha(dest)!=rule['sha256']:
   quarantine(dest)
  elif rule.get('sha256') or not rule.get('asset'):
   if dest.suffix=='.AppImage':dest.chmod(0o755)
   return
  # Sin SHA fijado, consultar release en vez de aceptar archivo local antiguo.
 if 'ubuntu_package' in rule or 'freedoom' in rule or id=='open_tcrisis4':return
 if id=='open_librequake':
  zip_path=download(rule['url'],CACHE/'official'/'librequake-full.zip',rule.get('sha256',''))
  dest.mkdir(parents=True,exist_ok=True);safe_unpack(zip_path,dest)
  if not sum(p.name.lower().startswith('pak') for p in dest.rglob('*.pak'))>=2:raise RuntimeError('LibreQuake: faltan pak0/pak1')
  return
 if id=='open_nzp':
  zip_path=release_asset(rule);dest.mkdir(parents=True,exist_ok=True);safe_unpack(zip_path,dest)
  if not any(x.name=='progs.dat' for x in dest.rglob('*')):raise RuntimeError('NZP sin progs.dat')
  # Algunos ZIP de NZ:P no contienen los bits Unix de ejecución.
  executables=reparar_ejecutables_nzp(dest)
  if not executables:raise RuntimeError('NZP sin binario ELF x86_64 ejecutable')
  LOG.append('NZP: permiso de ejecución corregido: '+', '.join(executables))
  return
 if id in ('open_taisei','open_opentyrian'):
  archive=release_asset(rule);dest.mkdir(parents=True,exist_ok=True);safe_unpack(archive,dest)
  exe='taisei' if id=='open_taisei' else 'opentyrian'
  for f in dest.rglob(exe):
   if f.is_file() and f.read_bytes()[:4]==b'\x7fELF':f.chmod(0o755)
  return
 if id=='open_openomf':
  src=release_asset(rule);dest.mkdir(parents=True,exist_ok=True)
  output=dest/'openomf.AppImage';shutil.copyfile(src,output);output.chmod(0o755);return
 if 'url' in rule:
  download(rule['url'],dest,rule.get('sha256',''))
 elif 'asset' in rule:
  src=release_asset(rule)
  dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 else:raise RuntimeError('Sin fuente oficial: '+id)
 if dest.suffix=='.AppImage':dest.chmod(0o755)
 if id=='openlf2':
  data=rule['data'];download(data['url'],dest.with_name('LF2_v2.0a.exe'),data['sha256'])

def cores():
 out=ASSETS/'retroarch/cores';out.mkdir(parents=True,exist_ok=True)
 for name in CORE_NAMES:
  d=out/(name+'_libretro.so')
  if d.is_file() and d.stat().st_size>10000:continue
  url='https://buildbot.libretro.com/nightly/linux/x86_64/latest/'+name+'_libretro.so.zip'
  z=download(url,CACHE/'libretro'/(name+'_libretro.so.zip'))
  with zipfile.ZipFile(z) as f:
   files=[a for a in f.namelist() if Path(a).name==d.name]
   if len(files)!=1:raise RuntimeError('Núcleo no encontrado: '+name)
   d.write_bytes(f.read(files[0]))
  if d.stat().st_size<10000 or d.read_bytes()[:4]!=b'\x7fELF':raise RuntimeError('Core invalido: '+name)
  LOCKDATA[str(d.relative_to(ROOT))]={'sha256':sha(d),'source_zip_sha256':sha(z),'buildbot':url}

def bluemsx_support():
 # El núcleo no puede funcionar sin Machines/Databases; en absoluto asumir que el .so basta.
 dest=ASSETS/'retroarch/system'
 if (dest/'Machines').is_dir() and (dest/'Databases').is_dir():return
 url='https://buildbot.libretro.com/assets/system/blueMSX.zip'
 z=download(url,CACHE/'libretro/blueMSX.zip')
 with zipfile.ZipFile(z) as src:
  for m in src.infolist():
   p=Path(m.filename)
   if p.is_absolute() or '..' in p.parts or m.is_dir():continue
   ix=next((i for i,s in enumerate(p.parts) if s in ('Machines','Databases')),None)
   if ix is None:continue
   t=dest/Path(*p.parts[ix:]);t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(src.read(m))
 if not (dest/'Machines').is_dir() or not (dest/'Databases').is_dir():raise RuntimeError('blueMSX sin Machines y Databases')

def freedoom():
 out=ASSETS/'open_arcade/freedoom';out.mkdir(parents=True,exist_ok=True)
 if all((out/n).is_file() for n in ('freedoom1.wad','freedoom2.wad')):return
 a=api('repos/freedoom/freedoom/actions/artifacts?per_page=100')
 arr=[x for x in a['artifacts'] if re.fullmatch(r'freedoom-0\.14\.0-alpha-[A-Za-z0-9._-]+',x['name']) and not x['expired']]
 if not arr:raise RuntimeError('Freedoom sin artefactos disponibles')
 item=max(arr,key=lambda x:x['created_at'])
 # nightly.link es un enlace público para obtener el mismo artefacto de GitHub Actions.
 url=f'https://nightly.link/freedoom/freedoom/actions/artifacts/{item["id"]}.zip'
 z=download(url,CACHE/'official'/('freedoom-'+str(item['id'])+'.zip'))
 with zipfile.ZipFile(z) as f:
  for n in ('freedoom1.wad','freedoom2.wad'):
   matches=[i for i in f.namelist() if Path(i).name.lower()==n]
   if len(matches)!=1:raise RuntimeError('Faltan IWAD de campaña '+n)
   body=f.read(matches[0]);
   if body[:4]!=b'IWAD':raise RuntimeError('Cabecera IWAD inválida '+n)
   (out/n).write_bytes(body)
 (out/'ORIGEN.json').write_text(json.dumps({'artifact_id':item['id'],'name':item['name'],'sha256':sha(z)},indent=2))

def tcrisis_source():
 out=ASSETS/'open_arcade/tcrisis4/source'
 if (out/'makefile').is_file():return
 out.parent.mkdir(parents=True,exist_ok=True)
 # Source original MIT. Se compila en Xubuntu, no se usa el ejecutable Debian.
 cmd('git','clone','--filter=blob:none','https://github.com/savantsavior/t-crisis4.git',str(out))
 cmd('git','-C',str(out),'checkout','1c63e8efc00a254b6d21abe0eda08cf274cd5fcd')

def main():
 p=argparse.ArgumentParser();p.add_argument('--solo-auditoria',action='store_true');args=p.parse_args()
 if args.solo_auditoria:from preflight import main as check;sys.exit(check())
 if not shutil.which('gh'):raise SystemExit('Falta gh (GitHub CLI). En Bazzite instala gh o usa toolbox; es imprescindible para OPEN PORTS privados.')
 if cmd('gh','auth','status',check=False).returncode:raise SystemExit('Inicia sesión con gh auth login; necesitamos tus repos privados.')
 errors=[]
 for g in CAT:
  try:
   print('[RECURSOS]',g['id'],flush=True)
   resolve_game(g)
   cover_for(g,SOURCES[g['id']])
  except Exception as e:
   errors.append(g['id']+': '+str(e));print('[ERROR]',errors[-1],file=sys.stderr)
 for label,fun in [('libretro',cores),('blueMSX Machines/Databases',bluemsx_support),('Freedoom Nightly',freedoom),('T-Crisis 4 fuentes',tcrisis_source)]:
  try:print('[RECURSOS]',label,flush=True);fun()
  except Exception as e:errors.append(label+': '+str(e));print('[ERROR]',errors[-1],file=sys.stderr)
 LOCK.parent.mkdir(parents=True,exist_ok=True);LOCK.write_text(json.dumps(LOCKDATA,indent=2,ensure_ascii=False)+'\n')
 report=ROOT/'dist/AUDITORIA_DESCARGAS.txt';report.parent.mkdir(parents=True,exist_ok=True)
 report.write_text('\n'.join(errors+LOG)+'\n' if errors or LOG else 'Recursos descargados. Falta validacion en Xubuntu.\n')
 if errors:raise SystemExit(f'ERROR: {len(errors)} descargas o componentes pendientes; ver dist/AUDITORIA_DESCARGAS.txt')
 from preflight import main as check
 sys.exit(check())
if __name__=='__main__':main()
