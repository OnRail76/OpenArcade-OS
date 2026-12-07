#!/usr/bin/env python3
"""Validación real de llamadas SDL usadas por CONTACTO y declaradas por GRIT NOVA.

El motor incluye una ABI SDL2 limitada (no <SDL2/SDL.h>). Si un parche usa
nuevas funciones sin declararlas, la compilación fallará. Detectarlo ANTES.
"""
import re
import sys
from pathlib import Path


def revisar(raiz: Path) -> None:
    cpp = (raiz / "fuentes/contacto_native.cpp").read_text(encoding="utf-8")
    hpp = (raiz / "motor/grit_nova_engine.hpp").read_text(encoding="utf-8")
    funcion = re.compile(r"\b(SDL_[A-Za-z0-9_]+)\s*\(")
    usadas = set(funcion.findall(cpp))
    declaradas = set(funcion.findall(hpp))
    faltan = sorted(usadas - declaradas)
    # A diferencia de una función, esta estructura debe existir como tipo C++.
    tipos_sdl = set(re.findall(r"\b(SDL_[A-Z][A-Za-z0-9_]+)\s+[a-zA-Z_]\w*\s*[;{=]", cpp))
    tipos_publicados = set(re.findall(r"\b(?:struct|class)\s+(SDL_[A-Za-z0-9_]+)\b", hpp))
    # El motor también declara tipos mediante typedef uint32_t SDL_AudioDeviceID;
    tipos_publicados.update(re.findall(r"\btypedef\s+[^;]+?\b(SDL_[A-Za-z0-9_]+)\s*;", hpp))
    faltan_tipos = sorted(tipos_sdl - tipos_publicados)
    if faltan or faltan_tipos:
        raise SystemExit(
            "ERROR: CONTACTO usa SDL2 fuera de la ABI de GRIT NOVA: "
            f"funciones={faltan} tipos={faltan_tipos}. "
            "Corregir el parche antes de lanzar g++."
        )
    print(f"CONTACTO: API SDL verificada, {len(usadas)} funciones declaradas por GRIT NOVA.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Uso: verificar_api_sdl.py RUTA_CODIGO_CONTACTO")
    revisar(Path(sys.argv[1]))
