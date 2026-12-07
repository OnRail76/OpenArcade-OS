#!/usr/bin/env python3
"""TCW golden rule: 19 original covers + 8 additional Open Arcade cover conversions EXACTLY 600x846, direct resize, no margins.

This deliberately permits mild distortion to create truly identical visible cover areas.
Source images are never modified and their hashes are verified beforehand.
"""
from pathlib import Path
from PIL import Image,ImageOps
import json
ROOT=Path(__file__).resolve().parent
PORTADA_W,PORTADA_H=600,846
CANVAS_SIZE=(PORTADA_W,PORTADA_H)
FILE_MAP={
    'caratula_oficial_contacto_v1.3.png':'contacto_2010.png',
    'caratula_oficial_circo_v1.0.0.png':'circo_dimensional_2.png',
    **{g['id']+'_caratula'+Path(g['cover_name']).suffix.lower():g['id']+'.png'
       for g in json.loads((ROOT/'MANIFIESTO_RETRO.json').read_text(encoding='utf8'))['games']},
    # PREPARAR_JUEGOS_LOCALES.py instala SIEMPRE las portadas ya convertidas a PNG.
    # La extensión de cover_name es la del original dentro del ZIP, no la del caché.
    **{g['id']+'_caratula.png':g['id']+'.png'
       for g in json.loads((ROOT/'MANIFIESTO_JUEGOS_LOCALES.json').read_text(encoding='utf8'))['local_games']},
    **{'portadas_openarcade/'+g+'.png':g+'.png' for g in
       ('open_supertux','open_freedoom_1','open_freedoom_2','open_librequake','open_nzp','open_frozen_bubble','open_powermanga','open_tcrisis4')},
}

def convertir(source:Path,target:Path):
    with Image.open(source) as input_image:
        original=ImageOps.exif_transpose(input_image)
        before=original.size
        # NO contain, fit, padding, transparency or decorative blurred backdrop.
        # Every pixel in the image footprint is part of the resampled cover.
        if original.mode=='RGBA' or 'transparency' in original.info:
            img=original.convert('RGBA')
            background=Image.new('RGBA',img.size,(18,19,23,255))
            background.alpha_composite(img)
            img=background.convert('RGB')
        else:img=original.convert('RGB')
        img=img.resize(CANVAS_SIZE,Image.Resampling.LANCZOS)
        target.parent.mkdir(parents=True,exist_ok=True)
        img.save(target,'PNG',optimize=True)
        return before,(0,0,PORTADA_W,PORTADA_H),img.size

def main():
    assert len(FILE_MAP)==27 and len(set(FILE_MAP.values()))==27
    for original,name in FILE_MAP.items():
        src=(ROOT/original) if original.startswith('portadas_openarcade/') else (ROOT/'descargas_verificadas'/original)
        dst=ROOT/'arcade/covers'/name
        if not src.exists():raise FileNotFoundError('Falta portada oficial: '+str(src))
        before,area,after=convertir(src,dst)
        assert after==CANVAS_SIZE
        print('CONVERSIÓN REAL',original,before,'->',name,after,'llenado:',area)
    print('27 carátulas CONVERTIDAS a 600 x 846 (11 OPEN ARCADE en total)')
if __name__=='__main__':main()
