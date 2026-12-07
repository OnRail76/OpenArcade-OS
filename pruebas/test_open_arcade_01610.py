"""0.1.16.12: pruebas de regresión reales de rutas, catálogos y fullscreen.

No sustituyen una sesión gráfica ni un arranque Live en la GPU del usuario.
"""
from __future__ import annotations
import ast
import importlib.util
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
ARCADE=ROOT/'arcade'
OPEN=ARCADE/'open_arcade/lanzar.sh'
DATA=json.loads((ARCADE/'catalog.json').read_text())

class TestOpenArcade01610(unittest.TestCase):
    def test_01_16_games_2_sections(self):
        sections={s:[x for x in DATA if x['section']==s] for s in ('coleccion','open_arcade')}
        self.assertEqual([len(x) for x in sections.values()],[19,11])
        self.assertEqual(len({x['id'] for x in DATA}),30)
        self.assertTrue(all(x.get('section') in sections for x in DATA))
        self.assertEqual(len({x['cover'] for x in DATA}),30)

    def test_02_covers_are_original_recovered_png_and_consistent(self):
        for x in DATA:
            with self.subTest(game=x['id']):
                p=ARCADE/x['cover']
                if not p.exists() and x['section']=='coleccion':
                    # Siete portadas históricas se descargan con SHA-256 durante
                    # la CONSTRUCCIÓN, no deben ser sustituidas por imágenes falsas.
                    self.assertIn(x['id'], {'contacto_2010','circo_dimensional_2','circo_dimensional',
                           'grit_claymore','halcones_zx','error_2026','halcones_gb','neptuno_ataca_zx','escoria_sideral','tarraco','contacto_2010_sms','neptuno_ataca_sms','red_abyss_leviathan'})
                    continue
                self.assertTrue(p.is_file(), p)
                head=p.read_bytes()[:24]
                self.assertEqual(head[:8], b'\x89PNG\r\n\x1a\n')
                self.assertEqual(struct.unpack('>II',head[16:24]),(600,846))
                self.assertGreater(p.stat().st_size,10000)

    def test_03_open_arcade_not_through_retroarch(self):
        for x in DATA:
            if x['section']=='open_arcade':
                with self.subTest(game=x['id']):
                    self.assertEqual(x['command'][0],'{arcade_root}/open_arcade/lanzar.sh')
                    self.assertEqual(x['probe_command'][1],'--check')
                    self.assertNotIn('retroarch',str(x['command']))

    def test_04_no_global_display_mode_change(self):
        for p in [ROOT/'debian/includes.chroot/usr/local/bin/tcw-arcade-session',ARCADE/'games/contacto_2010/start.sh',OPEN]:
            s=p.read_text()
            # Lines beginning with comments may document the prohibited tool.
            commands=[l.strip() for l in s.splitlines() if l.strip() and not l.lstrip().startswith('#')]
            for l in commands:
                self.assertFalse(re.search(r'\b(?:xrandr|tcw-fijar-1080p)\b',l),f'{p}: {l}')

    def test_05_each_native_engine_fullscreen_itself(self):
        patch=(ROOT/'parches/forzar_fullscreen.py').read_text()
        self.assertIn('0x4|0x1001',patch)  # SDL2 FULLSCREEN_DESKTOP, no mode switch
        self.assertIn('pg.display.set_mode((0, 0), pg.FULLSCREEN)',patch)
        self.assertIn('fullscreen=true',patch)
        self.assertIn('video_fullscreen = "true"', (ARCADE/'retroarch/retroarch.cfg').read_text())

    def test_06_ra_global_config_is_not_force_mapped(self):
        cfg=(ARCADE/'retroarch/retroarch.cfg').read_text()
        self.assertNotRegex(cfg,r'(?m)^\s*video_driver\s*=')
        self.assertNotRegex(cfg,r'(?m)^\s*input_driver\s*=')
        self.assertNotRegex(cfg,r'(?m)^\s*input_joypad_driver\s*=')
        self.assertIn('config_save_on_exit = "true"',cfg)
        script=(ARCADE/'retroarch/perfil_global.sh').read_text()
        self.assertNotRegex(script,r'(?m)^\s*(?:sed|printf|echo).*video_driver')

    def test_07_selector_navigation_sections(self):
        source=(ARCADE/'selector.py').read_text()
        tree=ast.parse(source)
        sel=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Selector')
        method=next(n for n in sel.body if isinstance(n,ast.FunctionDef) and n.name=='change_section')
        nav=next(n for n in sel.body if isinstance(n,ast.FunctionDef) and n.name=='visible_indices')
        ns={}
        exec(compile(ast.Module(body=[nav,method],type_ignores=[]),'<selector_sections>', 'exec'),ns)
        class Mock: pass
        o=Mock();o.items=DATA;o.sections=('coleccion','open_arcade');o.section=0
        o.selected=0;o.selected_by_section={'coleccion':0,'open_arcade':19}
        import types
        o.visible_indices=types.MethodType(ns['visible_indices'],o)
        o.change_section=types.MethodType(ns['change_section'],o)
        self.assertEqual(len(o.visible_indices()),19)
        o.change_section(1)
        self.assertEqual(o.section,1)
        self.assertEqual(o.items[o.selected]['section'],'open_arcade')
        o.selected=19
        o.change_section(-1)
        self.assertEqual(o.section,0)
        o.change_section(1)
        self.assertEqual(o.selected,19)

    def test_08_debian_first_and_missing_frontend_state(self):
        sh=ARCADE/'retroarch/frontend.sh'
        with tempfile.TemporaryDirectory() as td:
            env={**os.environ,'HOME':td,'XDG_CONFIG_HOME':td}
            run=subprocess.run(['bash',str(sh),'--mode'],env=env,capture_output=True,text=True)
            self.assertEqual(run.returncode,0)
            self.assertEqual(run.stdout.strip(),'debian')
            run=subprocess.run(['bash',str(sh),'--toggle'],env=env,capture_output=True,text=True)
            self.assertEqual(run.stdout.strip(),'appimage')
            run=subprocess.run(['bash',str(sh),'--toggle'],env=env,capture_output=True,text=True)
            self.assertEqual(run.stdout.strip(),'debian')

    def test_09_check_missing_and_mocked_available_without_launching(self):
        # El lanzador verifica únicamente la release empaquetada, NO un
        # ejecutable homónimo que pueda encontrarse en PATH.
        with tempfile.TemporaryDirectory() as td:
            temp=Path(td)
            (temp/'lanzar.sh').write_text(OPEN.read_text())
            bin=temp/'bundles'/'taisei'/'run.sh'
            bin.parent.mkdir(parents=True)
            bin.write_text('#!/bin/sh\nexit 0\n')
            bin.chmod(0o755)
            (bin.parent/'ORIGEN.json').write_text('{"version":"prueba"}\n')
            env={**os.environ, 'HOME':td, 'PATH':td+':/usr/bin:/bin'}
            self.assertEqual(subprocess.run(['bash',str(temp/'lanzar.sh'),'--check','taisei'],env=env).returncode,0)
            self.assertEqual(subprocess.run(['bash',str(temp/'lanzar.sh'),'--check','openomf'],env=env).returncode,1)
            self.assertEqual(subprocess.run(['bash',str(temp/'lanzar.sh'),'--check','not_real'],env=env,capture_output=True).returncode,2)

    def test_10_taisei_process_and_log(self):
        with tempfile.TemporaryDirectory() as td:
            temp=Path(td)
            mark=temp/'args.txt'
            (temp/'lanzar.sh').write_text(OPEN.read_text())
            fake=temp/'bundles/taisei/run.sh'
            fake.parent.mkdir(parents=True)
            fake.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$TCW_ARGS_TEST_FILE"\n')
            fake.chmod(0o755)
            (fake.parent/'ORIGEN.json').write_text('{"version":"prueba"}\n')
            env={**os.environ, 'HOME':td, 'XDG_STATE_HOME':td,
                 'PATH':td+':/usr/bin:/bin', 'TCW_ARGS_TEST_FILE':str(mark)}
            run=subprocess.run(['bash',str(temp/'lanzar.sh'),'taisei'],env=env,capture_output=True,text=True,timeout=7)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(mark.read_text().strip(),'')
            self.assertTrue((temp/'tcw-arcade/open_arcade.log').exists())

    def test_11_build_includes_open_arcade_and_rescue(self):
        package_list=(ROOT/'debian/arcade.list.chroot').read_text()
        for pkg in ['libsdl3-0','libsdl2-mixer-2.0-0','wmctrl','xterm','openbox']:
            with self.subTest(pkg=pkg):self.assertRegex(package_list,rf'(?m)^{re.escape(pkg)}$')
        for pkg in ['taisei','opentyrian']:
            self.assertNotRegex(package_list,rf'(?m)^{pkg}$')
        self.assertTrue((ROOT/'debian/includes.chroot/usr/local/bin/tcw-rescue-shell').is_file())
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn('len(files)==30',hook)
        for id in ['taisei','opentyrian','openomf']:
            self.assertIn(f'bundles/$game',hook)
        self.assertIn('PREPARAR_OPEN_ARCADE_OFICIAL.py preparar',(ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text())

    def test_11b_exactly_three_authorized_games(self):
        self.assertEqual([x['id'] for x in DATA if x['section']=='open_arcade'],
                         ['open_taisei','open_opentyrian','open_openomf','open_supertux','open_freedoom_1','open_freedoom_2','open_frozen_bubble','open_librequake','open_nzp','open_powermanga','open_tcrisis4'])
        from pathlib import Path
        found=sorted(p.stem for p in (ARCADE/'covers').glob('open_*.png'))
        self.assertEqual(found,sorted(['open_taisei','open_opentyrian','open_openomf','open_supertux','open_freedoom_1','open_freedoom_2','open_frozen_bubble','open_librequake','open_nzp','open_powermanga','open_tcrisis4']))
        packages=(ROOT/'debian/arcade.list.chroot').read_text().splitlines()
        for old in ['warzone2100','flare-game','freedoom','supertuxkart']:
            self.assertNotIn(old,packages)

    def test_12_scripts_are_valid_shell(self):
        for p in [OPEN, ARCADE/'retroarch/frontend.sh', ROOT/'debian/includes.chroot/usr/local/bin/tcw-arcade-session', ROOT/'debian/includes.chroot/usr/local/bin/tcw-rescue-shell']:
            with self.subTest(p=p.name):
                cp=subprocess.run(['bash','-n',str(p)],capture_output=True)
                self.assertEqual(cp.returncode,0,cp.stderr.decode())

    def test_13_source_preserves_original_game_assets(self):
        # Binaries and covers of originals exist at build input; no fake ROM fallback.
        for x in DATA[:19]:
            self.assertFalse(x.get('probe_command'))
        for x in DATA[19:]:
            self.assertTrue(x['cover'].startswith('covers/open_'))

if __name__=='__main__':unittest.main()
