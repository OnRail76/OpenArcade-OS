"""Regresiones de entrada: abandonar un juego no vuelve a iniciarlo dos veces."""
import ast
import types
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE=Path(__file__).resolve().parents[1] / 'arcade/selector.py'
TREE=ast.parse(SOURCE.read_text(encoding='utf-8'))
SEL=next(n for n in TREE.body if isinstance(n,ast.ClassDef) and n.name=='Selector')

def method(name,globals_):
    m=next(n for n in SEL.body if isinstance(n,ast.FunctionDef) and n.name==name)
    ns=dict(globals_)
    exec(compile(ast.Module(body=[m],type_ignores=[]),str(SOURCE),'exec'),ns)
    return ns[name]

class TestRegresoDeJuego(unittest.TestCase):
    def test_only_one_launch_per_event_batch(self):
        pg=types.SimpleNamespace(KEYDOWN=1,K_F2=50,K_RETURN=13,K_SPACE=32,
                                 K_ESCAPE=27,K_LEFT=37,K_RIGHT=39,K_UP=38,K_DOWN=40,
                                 K_a=97,K_d=100,K_w=119,K_s=115,QUIT=99)
        events=[types.SimpleNamespace(type=pg.KEYDOWN,key=pg.K_RETURN),
                types.SimpleNamespace(type=pg.KEYDOWN,key=pg.K_RETURN)]
        pg.event=types.SimpleNamespace(get=lambda:events)
        times=[0]
        def tick(_):
            times[0]+=1
            if times[0]>1:raise StopIteration
            return 17
        launches=[]
        h=types.SimpleNamespace(
            player=types.SimpleNamespace(on_event=lambda ev:None,update=lambda dt:None),
            clock=types.SimpleNamespace(tick=tick),
            items=['uno','dos'], selected=0, menu='library',option=0,confirm=False,
            show_retro_log=False, mandos=types.SimpleNamespace(poll=lambda:None),
            _ready_to_launch=lambda:True,
            launch=lambda:launches.append('go'),
            draw=lambda:None,
        )
        h.handle=types.MethodType(method('handle',{'pg':pg}),h)
        run=method('run',{'pg':pg,'traceback':__import__('traceback')})
        with self.assertRaises(StopIteration):run(h)
        self.assertEqual(launches,['go'])

    def test_armed_launch_is_restored_for_next_keydown(self):
        # Regresión observada en hardware 25/11/2026: tras salir de un juego
        # Intro no funcionaba jamás. get_pressed() ya está a True en KEYDOWN,
        # de modo que no puede utilizarse para desbloquear el selector.
        state={'now':10.1}
        h=types.SimpleNamespace(launch_guard=True, launch_guard_until=10.4)
        ready=method('_ready_to_launch',{'time':types.SimpleNamespace(monotonic=lambda:state['now'])})
        self.assertFalse(ready(h))
        state['now']=10.6
        self.assertTrue(ready(h))
        self.assertFalse(h.launch_guard)
        self.assertTrue(ready(h))

    def test_crash_diagnostic_is_visible_on_tv(self):
        src=SOURCE.read_text(encoding='utf-8')
        self.assertIn('cp.returncode in (-11,139)',src)
        self.assertIn('self.show_retro_log=True',src)
        self.assertIn("if action=='launched':",src)
        self.assertIn('self.launch_guard_until=time.monotonic()+0.4',src)

if __name__=='__main__':unittest.main()
