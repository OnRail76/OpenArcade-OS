import sys
import unittest
import tempfile
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'arcade'))
import catalogo
from catalogo import juegos, comando, disponible, ruta_archivo

class CatalogoTest(unittest.TestCase):
    def test_catalogo(self):
        entries=juegos()
        self.assertEqual(len(entries),30)
        self.assertEqual(sum(x.get('section','coleccion')=='coleccion' for x in entries),19)
        self.assertEqual(sum(x.get('section')=='open_arcade' for x in entries),11)
        self.assertEqual(len({e['id'] for e in entries}),len(entries))

    def test_solo_dos_juegos_nativos(self):
        self.assertEqual(sum(x.get('section','coleccion')=='coleccion' for x in juegos()),19)

    def test_lanzadores_oficiales(self):
        for e in juegos():
            if e.get('section','coleccion')=='coleccion':
                self.assertTrue((Path(__file__).resolve().parents[1]/'arcade'/'games'/e['id']/'start.sh').exists())
                self.assertIn('start.sh',comando(e)[0])
            else:
                self.assertIn('open_arcade/lanzar.sh',comando(e)[0])

    def test_ruta_relativa_seguros(self):
        with self.assertRaises(ValueError):
            ruta_archivo('../../etc/shadow')

    def test_regresion_circo_venv_interprete_sistema(self):
        """El venv de Debian apunta a /usr/bin; navegar no debe reiniciar X11."""
        with tempfile.TemporaryDirectory() as dirname:
            base=Path(dirname)
            game=base/'games'/'circo_dimensional_2'
            (game/'runtime').mkdir(parents=True)
            (game/'venv'/'bin').mkdir(parents=True)
            (game/'runtime'/'main.py').write_text('# juego de prueba\n')
            (game/'venv'/'pyvenv.cfg').write_text('home = /usr/bin\n')
            (game/'venv'/'bin'/'python3').symlink_to('/usr/bin/python3')
            (game/'start.sh').write_text('#!/bin/sh\nexit 0\n')
            with patch.object(catalogo,'BASE',base):
                item=next(e for e in juegos_from_source() if e['id']=='circo_dimensional_2')
                self.assertTrue(disponible(item))

    def test_catalogo_invalido_no_cierra_selector(self):
        with tempfile.TemporaryDirectory() as dirname:
            with patch.object(catalogo,'BASE',Path(dirname)):
                invalid={'id':'bug','required':['../../etc/passwd'], 'command':['/bin/true']}
                self.assertFalse(disponible(invalid))

def juegos_from_source():
    path=Path(__file__).resolve().parents[1]/'arcade'/'catalog.json'
    import json
    return json.loads(path.read_text(encoding='utf-8'))

