"""Regresión: mover selección y aceptar no debe reiniciar el kiosco.

Extrae el método real de entrada mediante AST para probarlo sin instalar
pygame ni iniciar una sesión X11 en el equipo constructor.
"""
import ast
import types
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'arcade' / 'selector.py'


def cargar_handle():
    tree = ast.parse(SOURCE.read_text(encoding='utf-8'))
    selector = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Selector')
    handler = next(n for n in selector.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == 'handle')
    compiled = compile(ast.Module(body=[handler], type_ignores=[]), str(SOURCE), 'exec')
    pg = types.SimpleNamespace(
        QUIT=1, KEYDOWN=2, JOYHATMOTION=3, JOYBUTTONDOWN=4,
        K_LEFT=5, K_RIGHT=6, K_UP=7, K_DOWN=8,
        K_a=9, K_d=10, K_w=11, K_s=12,
        K_RETURN=13, K_SPACE=14, K_ESCAPE=15, K_F2=16, K_TAB=17,
    )
    ns = {'pg': pg}
    exec(compiled, ns)
    return ns['handle'], pg


class TestNavegacionSelector(unittest.TestCase):
    def setUp(self):
        self.handle, self.pg = cargar_handle()
        self.launches = []
        self.player = types.SimpleNamespace(on_event=lambda event: None, volume=.5,
             enabled=True, set_volume=lambda _: None, set_music=lambda _: None)
        def mando_event(ev):
            if ev.type == self.pg.JOYHATMOTION:
                return (1 if ev.value[0] > 0 else -1 if ev.value[0] < 0 else 0,
                        0, False, False)
            if ev.type == self.pg.JOYBUTTONDOWN:
                return (0,0,ev.button==0,ev.button==1)
            return None
        self.selector = types.SimpleNamespace(
            mandos=types.SimpleNamespace(event=mando_event),
            player=self.player, selected=0, items=['contacto', 'circo'],
            menu='library', option=0, confirm=False,
            sections=('coleccion','open_arcade'),section=0,
            selected_by_section={'coleccion':0,'open_arcade':0},
            visible_indices=lambda:[0,1],change_section=lambda d=1:None,
            launch=lambda: self.launches.append('launch'),
            show_retro_log=False, read_retro_log=lambda: None,
            _ready_to_launch=lambda: True,
        )

    def tecla(self, key):
        ev = types.SimpleNamespace(type=self.pg.KEYDOWN, key=key)
        return self.handle(self.selector, ev)

    def test_izquierda_derecha_repetidas_y_enter(self):
        for _ in range(12):
            self.tecla(self.pg.K_RIGHT)
            self.assertEqual(self.selector.selected, 1)
            self.tecla(self.pg.K_LEFT)
            self.assertEqual(self.selector.selected, 0)
        self.tecla(self.pg.K_RIGHT)
        self.tecla(self.pg.K_RETURN)
        self.assertEqual(self.selector.selected, 1)
        self.assertEqual(len(self.launches), 1)

    def test_esc_abre_opciones_y_vuelve_sin_reiniciar(self):
        self.tecla(self.pg.K_ESCAPE)
        self.assertEqual(self.selector.menu, 'options')
        self.tecla(self.pg.K_ESCAPE)
        self.assertEqual(self.selector.menu, 'library')

    def test_mando_direccion_sin_modificar_catalogo(self):
        ev = types.SimpleNamespace(type=self.pg.JOYHATMOTION, value=(1, 0))
        self.handle(self.selector, ev)
        self.assertEqual(self.selector.selected, 1)
        self.assertEqual(len(self.selector.items), 2)


if __name__ == '__main__':
    unittest.main()
