"""Catálogo de la consola: solo biblioteca estándar, sin necesitar pygame."""
from __future__ import annotations
import json
import shutil
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent


def juegos():
    data = json.loads((BASE / 'catalog.json').read_text(encoding='utf-8'))
    assert isinstance(data, list), 'El catálogo debe ser una lista'
    ids = set()
    for item in data:
        if not isinstance(item.get('id'), str) or item['id'] in ids:
            raise ValueError('Identificador repetido o inválido')
        ids.add(item['id'])
        if not isinstance(item.get('command'), list) or not item['command']:
            raise ValueError(f"Comando inválido: {item['id']}")
    return data


def ruta_archivo(relative):
    """Solo admite archivos bajo la carpeta de aplicación."""
    path = (BASE / relative).resolve()
    if not path.is_relative_to(BASE.resolve()):
        raise ValueError(f'Ruta fuera de la consola: {relative!r}')
    return path


def comando(item):
    dirname = (BASE / 'games' / item['id']).resolve()
    if not dirname.is_relative_to(BASE.resolve()):
        raise ValueError('ID fuera del directorio de juegos')
    return [str(part).replace('{game_dir}', str(dirname)).replace('{arcade_root}',str(BASE)) for part in item['command']]


def disponible(item):
    """Los faltantes o entradas inválidas no deben cerrar el selector.

    Una ruta requerida comprueba datos del paquete; los enlaces del venv a
    /usr/bin/python3 no se comprueban aquí. Se usa pyvenv.cfg como marcador
    local de que el entorno fue creado, y el lanzador valida el intérprete.
    """
    try:
        if not all(ruta_archivo(r).is_file() for r in item.get('required', [])):
            return False
        binary = comando(item)[0]
        if not (Path(binary).is_file() if '/' in binary else shutil.which(binary) is not None):
            return False
        # Solo OPEN ARCADE utiliza ejecutables de paquetes Debian y datos
        # externos: comprobar sin iniciar el juego, sin shell ni red.
        if item.get('probe_command'):
            probe=[str(part).replace('{arcade_root}',str(BASE)) for part in item['probe_command']]
            result = subprocess.run(probe,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,
                                    timeout=3,check=False,text=True,errors='replace')
            if result.returncode:
                print(f"OPEN ARCADE no disponible ({item['id']}, código {result.returncode}): "
                      f"{result.stderr[-500:].strip()}",flush=True)
            return result.returncode==0
        return True
    except (ValueError, OSError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        print(f'Entrada no disponible ({item.get("id", "?")}): {exc}')
        return False


def portada(item):
    file = item.get('cover')
    if not file:
        return None
    path = ruta_archivo(file)
    return path if path.is_file() else None
