"""Hardware regression 0.1.16.13: first launch, exit, second launch.
No SDL2/GPU required; explicit input events and backend time are simulated.
"""
import ast
import os
import subprocess
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
TREE=ast.parse((ROOT/'arcade/selector.py').read_text(encoding='utf-8'))
SEL=next(n for n in TREE.body if isinstance(n,ast.ClassDef) and n.name=='Selector')

def method(name,globals_):
    m=next(n for n in SEL.body if isinstance(n,ast.FunctionDef) and n.name==name)
    ns=dict(globals_)
    exec(compile(ast.Module(body=[m],type_ignores=[]),name,'exec'),ns)
    return ns[name]

class TestSelectorRearm(unittest.TestCase):
    def test_cannot_start_in_initial_400ms_but_can_start_a_second_game(self):
        now={'t':200}
        clock=types.SimpleNamespace(monotonic=lambda:now['t'])
        h=types.SimpleNamespace(launch_guard=False,launch_guard_until=0)
        ready=method('_ready_to_launch',{'time':clock})
        self.assertTrue(ready(h))  # first game
        h.launch_guard=True;h.launch_guard_until=200.4  # return from game
        now['t']=200.1
        self.assertFalse(ready(h))  # leftover event
        now['t']=200.7
        self.assertTrue(ready(h))  # NEW INTRO must work
        self.assertTrue(ready(h))  # third game too

    def test_new_pressed_button_does_not_create_permanent_lock(self):
        # Old implementation rejected KEYDOWN because key.get_pressed() is True.
        now={'t':15}
        h=types.SimpleNamespace(launch_guard=True,launch_guard_until=10.4)
        fn=method('_ready_to_launch',{'time':types.SimpleNamespace(monotonic=lambda:now['t'])})
        self.assertTrue(fn(h))
        self.assertFalse(h.launch_guard)

    def test_openomf_first_run_preset_preserves_customization(self):
        cfg=(ROOT/'arcade/open_arcade/config/openomf.conf').read_text()
        expected={'renderer = "OpenGL3"','screen_w = 1920','screen_h = 1080',
                  'framerate_limit = 0','fb_scale = 4','scaling_mode = 0',
                  'vsync = false','aspect = 1','fullscreen = true'}
        self.assertTrue(expected.issubset(set(cfg.splitlines())))
        source=(ROOT/'PREPARAR_OPEN_ARCADE_OFICIAL.py').read_text()
        self.assertIn('config-defaults/openomf.conf',source)
        self.assertIn('if [[ ! -e "$OPENOMF_CONFIG_PATH/openomf.conf" ]]',source)
        self.assertIn('shutil.copyfile(preset',source)
        self.assertNotIn('xrandr',source)

    def test_user_settings_not_overwritten_twice(self):
        import importlib.util, hashlib
        from unittest.mock import patch
        spec=importlib.util.spec_from_file_location('preparar_test_01613',ROOT/'PREPARAR_OPEN_ARCADE_OFICIAL.py')
        prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);bundle=d/'bundles'; archive=d/'appimage'
            archive.write_text('''#!/bin/sh
set -eu
[ "$1" = --appimage-extract ]
mkdir -p squashfs-root/usr/bin squashfs-root/usr/share/games/openomf/resources
printf '#!/bin/sh\\nexit 0\\n' > squashfs-root/AppRun
chmod +x squashfs-root/AppRun
printf '#!/bin/sh\\nexit 0\\n' > squashfs-root/usr/bin/openomf
truncate -s 2048 squashfs-root/usr/bin/openomf
chmod +x squashfs-root/usr/bin/openomf
truncate -s 700000 squashfs-root/usr/share/games/openomf/resources/ARENA.DAT
''');archive.chmod(0o755)
            rec={'id':'openomf','name':'OpenOMF','version':'test','format':'appimage',
                 'url':'https://github.com/omf2097/openomf','sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
                 'executable':'openomf'}
            with patch.object(prep,'TARGET',bundle):
                prep.prepare_one(rec,archive);prep.verify_one(rec)
            home=d/'home'; env={**os.environ, 'HOME':str(home),
                'XDG_CONFIG_HOME':str(home/'.config'),'XDG_STATE_HOME':str(home/'.local/state')}
            run=bundle/'openomf/run.sh'
            a=subprocess.run(['bash',str(run)],env=env,capture_output=True,text=True,timeout=10)
            self.assertEqual(a.returncode,0,a.stderr)
            config=home/'.config/openomf/openomf.conf'
            self.assertIn('fullscreen = true',config.read_text())
            config.write_text('fullscreen = false\n')
            b=subprocess.run(['bash',str(run)],env=env,capture_output=True,text=True,timeout=10)
            self.assertEqual(b.returncode,0,b.stderr)
            self.assertEqual(config.read_text(),'fullscreen = false\n')

if __name__=='__main__':unittest.main()
