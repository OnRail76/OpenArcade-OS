#!/usr/bin/env python3
import json,subprocess,re
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def api(path):
 return json.loads(subprocess.check_output(['gh','api',path],text=True))
s=json.loads((R/'sources.json').read_text()); pins={}
for k,v in s.items():
 repo=v.get('repo'); tag=v.get('release'); asset=v.get('asset')
 if not repo:
  m=re.match(r'https://github.com/(OnRail76/[^/]+)/releases/download/([^/]+)/([^/]+)$',v.get('url',''))
  if m:repo,tag,asset=m.groups()
 if repo and repo.startswith('OnRail76/'):pins[repo]=(k,tag,asset,v.get('sha256'))
repos=[]; page=1
while True:
 batch=api(f'user/repos?affiliation=owner&per_page=100&page={page}')
 repos.extend(x for x in batch if x['owner']['login'].lower()=='onrail76')
 if len(batch)<100:break
 page+=1
lines=[];errors=0
for r in sorted(repos,key=lambda x:x['full_name'].lower()):
 repo=r['full_name']; pin=pins.get(repo); prefix=repo+' | '
 try:
  releases=api(f'repos/{repo}/releases?per_page=100')
  stable=[x for x in releases if not x['draft'] and not x['prerelease']]
  if not stable:msg='sin release estable'
  else:
   latest=api(f'repos/{repo}/releases/latest');tag=latest['tag_name'];msg='latest '+tag
   if not pin:msg+=' | fuera del catálogo: revisar manualmente'
   else:
    k,old,asset,digest=pin
    if old!=tag:msg+=f' | NUEVA VERSION (fijada {old})'
    elif not asset:msg+=' | blob fijado, conservar formato'
    else:
     a=next((x for x in latest['assets'] if x['name']==asset),None)
     msg+=' | '+('OK' if a and a.get('digest')=='sha256:'+str(digest) else 'REVISAR ASSET/SHA')
 except Exception as e:msg='ERROR DE CONSULTA';errors+=1
 line=prefix+msg;print(line,flush=True);lines.append(line)
missing=set(pins)-{r['full_name'] for r in repos}
for repo in sorted(missing):lines.append(repo+' | NO ACCESIBLE');errors+=1
(R/'dist').mkdir(exist_ok=True);(R/'dist/REVISION_REPOSITORIOS.txt').write_text('\n'.join(lines)+'\n');raise SystemExit(bool(errors))
