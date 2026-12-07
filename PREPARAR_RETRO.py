#!/usr/bin/env python3
"""Descarga verificable y ensamblado sin ROMs ajenas de nueve juegos propios.
Modos: descargar (Bazzite con red) e instalar (contenedor Debian con carátulas).
"""
from pathlib import Path
import hashlib, json, shutil, subprocess, sys

ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'MANIFIESTO_RETRO.json').read_text(encoding='utf-8'))
CACHE=ROOT/'descargas_verificadas'


def digest(path, info, prefix):
    raw=path.read_bytes()
    if prefix=='rom':
        return hashlib.sha256(raw).hexdigest()==info['rom_sha256']
    if 'cover_sha256' in info:
        return hashlib.sha256(raw).hexdigest()==info['cover_sha256']
    # Carátulas vinculadas a un árbol Git y etiqueta oficial; verificar SHA de Blob.
    # Comprobamos SHA del blob Git, sobre una revisión inmóvil del repositorio.
    blob=b'blob '+str(len(raw)).encode()+b'\0'+raw
    return hashlib.sha1(blob).hexdigest()==info['cover_git_blob_sha']


def formato_real_caratula(path):
    """Detecta por firma, NO por extensión. Evita aceptar HTML/404 como imagen.

    GitHub puede contener una portada legítima con extensión .png pero bytes
    JPEG/WebP. Se verifica antes el SHA-256 o el blob Git exacto; luego Pillow
    convertirá la imagen auténtica a PNG 600x846 dentro de Debian.
    No requiere instalar Pillow en Bazzite para la fase de descarga.
    """
    with path.open('rb') as source:
        signature=source.read(32)
    if signature.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'PNG'
    if signature.startswith(b'\xff\xd8\xff'):
        return 'JPEG'
    if signature[:4]==b'RIFF' and signature[8:12]==b'WEBP':
        return 'WEBP'
    if signature[:6] in (b'GIF87a',b'GIF89a'):
        return 'GIF'
    # Truevision TGA carece de firma inequívoca; verificar su cabecera estructural.
    # Algunas portadas de repositorios se publican como .png aunque son TGA.
    if (len(signature)>=18 and signature[1] in (0,1) and
            signature[2] in (1,2,3,9,10,11) and
            0<int.from_bytes(signature[12:14],'little')<=16384 and
            0<int.from_bytes(signature[14:16],'little')<=16384 and
            signature[16] in (8,16,24,32)):
        return 'TGA'
    if signature.startswith((b'II*\x00',b'MM\x00*')):
        return 'TIFF'
    if signature.startswith(b'BM'):
        return 'BMP'
    raise RuntimeError('Carátula con cabecera no reconocida (ni PNG, JPEG, WebP, GIF, TGA, TIFF o BMP)')


def download_one(info, prefix):
    name=info['id']+('_juego'+Path(info['rom_name']).suffix if prefix=='rom' else '_caratula'+Path(info['cover_name']).suffix.lower())
    path=CACHE/name
    urls=[info[prefix+'_url'],*info.get(prefix+'_fallback_urls',[])]
    if path.is_file() and digest(path,info,prefix):
        print('Verificado en caché:',name)
        return path
    path.unlink(missing_ok=True)
    tmp=path.with_name(name+'.part')
    errors=[]
    for url in urls:
        tmp.unlink(missing_ok=True)
        print('Descargando original autenticado:',name,url,flush=True)
        try:
            # --fail-with-body conserva el mensaje HTTP para distinguir 404, 403, 429 y 5xx.
            # -L mantiene los redirect al CDN; ningun origen se acepta sin digest correcto.
            result=subprocess.run(['curl','--fail','--location','--retry','4',
                         '--retry-delay','2','--connect-timeout','25',
                         '--max-time','180','--show-error','--silent',
                         '--output',str(tmp),url],check=False)
            if result.returncode:
                raise RuntimeError(f'curl código {result.returncode} (ver error HTTP anterior)')
            if not digest(tmp,info,prefix):
                raise RuntimeError('SHA-256/blob Git incorrecto: nunca se instalará este archivo')
            if prefix=='cover':
                fmt=formato_real_caratula(tmp)
                ext=Path(info['cover_name']).suffix.lower()
                compatible={'.png':'PNG','.jpg':'JPEG','.jpeg':'JPEG','.webp':'WEBP','.gif':'GIF'}
                if compatible.get(ext)!=fmt:
                    print('AVISO: la carátula oficial tiene formato real '+fmt+
                          ' aunque se publica con extensión '+ext+
                          '; SHA comprobado. La conversión final creará el PNG correcto.',flush=True)
            tmp.replace(path)
            print('Descarga auténtica:',name,flush=True)
            return path
        except RuntimeError as err:
            errors.append(f'{url}: {err}')
            print('Aviso: fallo de origen; intento alternativo si está disponible:',err,flush=True)
        finally:
            tmp.unlink(missing_ok=True)
    raise RuntimeError('No se pudo obtener y verificar '+name+'\n'+'\n'.join(errors))


def descargar():
    CACHE.mkdir(parents=True,exist_ok=True)
    for info in DATA['games']:
        download_one(info,'rom')
        download_one(info,'cover')


def instalar():
    for info in DATA['games']:
        src=CACHE/(info['id']+'_juego'+Path(info['rom_name']).suffix)
        if not src.is_file() or not digest(src,info,'rom'):
            raise RuntimeError('Falta o no coincide el juego '+info['id'])
        where=ROOT/'arcade/games'/info['id']
        where.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src, where/info['file'])
        # script pequeño idéntico por plataforma para evitar configuraciones individuales
        kind='zx128' if info['platform']=='ZX SPECTRUM 128K' else ('sms' if info['file'].endswith('.sms') else ('gb' if info['file'].endswith('.gb') else 'zx'))
        launch='#!/usr/bin/env bash\nset -Eeuo pipefail\nHERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"\nexec "$HERE/../../retroarch/lanzar.sh" "__KIND__" "$HERE/__FILE__"\n'
        (where/'start.sh').write_text(launch.replace('__KIND__',kind).replace('__FILE__',info['file']),encoding='utf-8')
        (where/'start.sh').chmod(0o755)
        print('Juego incorporado:',info['title'],info['version'])


if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('descargar','instalar'):
        raise SystemExit('Uso: PREPARAR_RETRO.py descargar|instalar')
    if sys.argv[1]=='descargar': descargar()
    else: instalar()
