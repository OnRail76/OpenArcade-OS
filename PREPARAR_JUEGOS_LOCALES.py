#!/usr/bin/env python3
"""Install ONLY the user-supplied Atari/SMS games, verify their original bytes."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'MANIFIESTO_JUEGOS_LOCALES.json').read_text(encoding='utf-8'))
ORIGINAL=ROOT/'juegos_aportados_originales'
CACHE=ROOT/'descargas_verificadas'

def sha(s):return hashlib.sha256(s).hexdigest()

def verify():
    zfile=ORIGINAL/'Atari_8_bits_originales.zip'
    if not zfile.is_file() or sha(zfile.read_bytes())!=DATA['atari_zip_sha256']:
        raise ValueError('Archivo original de Atari modificado o ausente')
    result=[]
    with ZipFile(zfile) as z:
        for item in DATA['local_games']:
            if item['source']=='atari_zip':
                raw_game=z.read(item['rom_name'])
                raw_cover=z.read(item['cover_name'])
            else:
                raw_game=(ORIGINAL/item['rom_name']).read_bytes()
                raw_cover=(ORIGINAL/item['cover_name']).read_bytes()
            if sha(raw_game)!=item['rom_sha256'] or sha(raw_cover)!=item['cover_sha256']:
                raise ValueError('SHA256 no coincide: '+item['id'])
            ext=item['rom_ext']
            if ext=='xex' and raw_game[:2]!=b'\xff\xff':
                raise ValueError('XEX sin cabecera: '+item['id'])
            if ext=='car' and (raw_game[:8]!=b'CART\x00\x00\x00*' or len(raw_game)!=1048592):
                raise ValueError('Cartucho de Atari inesperado: '+item['id'])
            if ext=='sms' and len(raw_game)%16384:
                raise ValueError('SMS no tiene longitud esperada')
            result.append((item,raw_game,raw_cover))
    return result

def install():
    from PIL import Image,ImageOps  # Solo dentro de Debian, no en el host Bazzite.
    validated=verify()  # Abort before copying anything on invalid input.
    CACHE.mkdir(parents=True,exist_ok=True)
    for item,raw_game,raw_cover in validated:
        where=ROOT/'arcade/games'/item['id']
        where.mkdir(parents=True,exist_ok=True)
        extension=item['rom_ext'];src=where/('juego.'+extension)
        src.write_bytes(raw_game)
        typ='atari' if item['kind']=='atari' else 'sms'
        script=f"""#!/usr/bin/env bash
set -Eeuo pipefail
HERE="$(cd -- "$(dirname -- "${{BASH_SOURCE[0]}}")" && pwd -P)"
exec "$HERE/../../retroarch/lanzar.sh" "{typ}" "$HERE/juego.{extension}"
"""
        s=where/'start.sh';s.write_text(script,encoding='utf8');s.chmod(0o755)
        # source originals remain untouched; source image converted if needed to PNG for the shared converter.
        from io import BytesIO
        with Image.open(BytesIO(raw_cover)) as image:
            im=ImageOps.exif_transpose(image).convert('RGBA')
            im.save(CACHE/(item['id']+'_caratula.png'),format='PNG',optimize=True)
        print('Integrado:',item['id'],len(raw_game),'bytes')

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('verificar','instalar'):
        raise SystemExit('Uso: PREPARAR_JUEGOS_LOCALES.py verificar|instalar')
    if sys.argv[1]=='verificar':
        for i,*_ in verify():print('OK',i['id'])
    else:install()
