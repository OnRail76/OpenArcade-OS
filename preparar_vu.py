#!/usr/bin/env python3
"""Precalcula envolventes estéreo reales desde los OGG suministrados.

Solo se usa durante la preparación de la release; NO se necesita NumPy en ARCADE OS.
Formato binario por canción: header <4sIII> magic TCWV, step_ms, nframes, duration_ms;
después parejas de bytes [izq, der] para cada ventana temporal.
"""
from pathlib import Path
import array
import math
import struct
import sys

TRACKS = ('Arcade Dreams','Past Times','Solitary Chord','Sunset Melody','Wistful Melody')
STEP_MS = 40
MAGIC = b'TCWV'


def prepare(source: Path, dest: Path) -> None:
    import soundfile as sf
    import numpy as np
    dest.mkdir(parents=True,exist_ok=True)
    for title in TRACKS:
        name=title+'.ogg'
        source_file=source/name
        if not source_file.is_file():
            raise FileNotFoundError(source_file)
        target=dest/(title+'.vu')
        values=bytearray()
        with sf.SoundFile(source_file) as ogg:
            if ogg.channels != 2 or ogg.samplerate < 22050:
                raise ValueError(f'La canción debe ser estéreo: {source_file}')
            frame_len=round(ogg.samplerate*STEP_MS/1000)
            duration_ms=round(ogg.frames*1000/ogg.samplerate)
            while True:
                chunk=ogg.read(frame_len,dtype='float32',always_2d=True)
                if not len(chunk): break
                # RMS real por canal a 40 ms; comprimido logarítmicamente en 0..255.
                rms=np.sqrt(np.mean(np.square(chunk.astype('float64')),axis=0))
                for v in rms:
                    db=20*math.log10(max(float(v),1e-7))
                    values.append(round(255*min(1,max(0,(db+54)/48))))
        target.write_bytes(struct.pack('<4sIII',MAGIC,STEP_MS,len(values)//2,duration_ms)+values)
        print(f'{title}: {len(values)//2} mediciones reales L/R; {duration_ms/1000:.1f} s')

if __name__=='__main__':
    base=Path(__file__).resolve().parent
    prepare(Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data'),base/'arcade'/'audio')
