#!/usr/bin/env python3
"""Publica datos verificados de OPEN ARCADE para el usuario arcade.

TemporaryDirectory crea su raíz con 0700. Tras renombrarla a /opt, root puede
verificar el hash, pero el selector sin privilegios no puede recorrerla.
No se cambia contenido ni SHA-256; solo bits POSIX. Rechaza enlaces simbólicos.
"""
from __future__ import annotations
from pathlib import Path


def publicar_directorio(root: Path, ejecutables=()) -> None:
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise RuntimeError(f'Directorio OPEN ARCADE inválido: {root}')
    ejecutables = {str(Path(x)) for x in ejecutables}
    # Comprobar todos los tipos antes de cambiar permisos: no seguir symlinks.
    paths = [root] + sorted(root.rglob('*'))
    for p in paths:
        if p.is_symlink() or not (p.is_dir() or p.is_file()):
            raise RuntimeError(f'Elemento inseguro en OPEN ARCADE: {p}')
    for p in paths:
        if p.is_dir():
            p.chmod(0o755)
        elif str(p.relative_to(root)) in ejecutables:
            p.chmod(0o755)
        else:
            p.chmod(0o644)
