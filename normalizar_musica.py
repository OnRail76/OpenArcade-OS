#!/usr/bin/env python3
"""Masterización técnica sin cambiar fuentes: loudnorm EBU R128, dos pasadas.

Se ejecuta en el equipo constructor, nunca durante el uso de la consola.
Solo se procesan las cinco pistas originales; las otras músicas de los juegos no se tocan.
"""
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

TRACKS = ('Arcade Dreams', 'Past Times', 'Solitary Chord', 'Sunset Melody', 'Wistful Melody')
TARGET_I = -17.0
TARGET_TP = -1.5
TARGET_LRA = 11.0


def call(cmd):
    r = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode:
        raise RuntimeError(f"Error ejecutando {' '.join(cmd)}\n{r.stderr[-3000:]}")
    return r.stderr


def stats(path, *args):
    log = call(['ffmpeg', '-hide_banner', '-nostats', '-v', 'info', '-i', str(path),
               '-af', 'loudnorm=I=-17:TP=-1.5:LRA=11'+(':'+':'.join(args) if args else '')+':print_format=json',
               '-f', 'null', '-'])
    matches = re.findall(r'\{\s*"input_i"\s*:[\s\S]*?\}', log)
    if not matches:
        raise RuntimeError('ffmpeg no devolvió estadísticas loudnorm: '+log[-1500:])
    return json.loads(matches[-1])


def run_one(title, origin, output):
    src = origin/(title+'.ogg')
    dst = output/(title+'.ogg')
    if not src.is_file(): raise FileNotFoundError(src)
    before = stats(src)
    af = (f'loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:'
          f'measured_I={before["input_i"]}:measured_TP={before["input_tp"]}:'
          f'measured_LRA={before["input_lra"]}:measured_thresh={before["input_thresh"]}:'
          f'offset={before["target_offset"]}:linear=true:print_format=summary')
    call(['ffmpeg','-hide_banner','-nostats','-y','-v','warning','-i',str(src),
          '-map','0:a:0','-af',af,'-c:a','libvorbis','-q:a','6','-ar','44100','-ac','2',str(dst)])
    after = stats(dst)
    integrated = float(after['input_i'])
    peak = float(after['input_tp'])
    if abs(integrated-TARGET_I)>1.5 or peak > TARGET_TP + 0.4:
        raise ValueError(f'Normalización fuera de tolerancia: {title}, {integrated} LUFS, {peak} dBTP')
    return {'cancion':title,'antes_lufs':float(before['input_i']),
            'antes_pico_dbTP':float(before['input_tp']),
            'despues_lufs':integrated,'despues_pico_dbTP':peak,
            'duracion_s':float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(dst)],text=True)),
            'bytes':dst.stat().st_size}


def main():
    base = Path(__file__).resolve().parent
    origin = Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data')
    dest = base/'arcade'/'audio'
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        raise RuntimeError('Se necesitan ffmpeg y ffprobe EN EL EQUIPO CONSTRUCTOR, no en ARCADE OS')
    dest.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda title: run_one(title,origin,dest),TRACKS))
    report={'metodo':'EBU R128 loudnorm de dos pasadas, OGG Vorbis estéreo a 44.1kHz',
            'objetivo_LUFS':TARGET_I,'objetivo_pico_dBTP':TARGET_TP,'canciones':results}
    (base/'NORMALIZACION_AUDIO.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for row in results:
        print(f"{row['cancion']}: {row['antes_lufs']:.1f} -> {row['despues_lufs']:.1f} LUFS, pico {row['despues_pico_dbTP']:.1f} dBTP")
    print('Las pistas originales no se han alterado.')

if __name__=='__main__':main()
