"""Test end-to-end of the real launch scripts with a stub RetroArch executable.
Tests file configuration inheritance, persistence, and no forced per-core renderer.
"""
from pathlib import Path
import os, shutil, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[1]

class TestGlobalProfile0168(unittest.TestCase):
    def test_both_entrypoints_share_and_preserve_global_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            top=Path(tmp)
            ra=top/'arcade/retroarch'
            for sub in ('cores','appimage'):(ra/sub).mkdir(parents=True)
            for name in ('perfil_global.sh','frontend.sh','preflight.sh','configurar.sh','lanzar.sh','retroarch.cfg'):
                shutil.copy2(ROOT/'arcade/retroarch'/name,ra/name)
            (ra/'cores/fuse_libretro.so').write_bytes(b'fake-core')
            rom=top/'test.tap'; rom.write_bytes(b'real-file-placeholder')
            fake=ra/'appimage/RetroArch-1.22.2-x86_64.AppImage'
            fake.write_text('''#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$TEST_CALLED_ARGS"
exit 0
''')
            fake.chmod(0o755)
            home=top/'home';home.mkdir()
            calls=top/'called';env=os.environ.copy()
            env.update(HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),TEST_CALLED_ARGS=str(calls),TCW_RETROARCH_DEBIAN_BINARY=str(fake))
            # Abrir UI real (sustituida por stub), elegir preferencia y cerrar.
            cp=subprocess.run(['bash',str(ra/'configurar.sh')],env=env,text=True,capture_output=True)
            self.assertEqual(cp.returncode,0,cp.stderr)
            profile=home/'.config/retroarch/retroarch.cfg'
            self.assertTrue(profile.is_file())
            original=profile.read_text()
            self.assertIn('config_save_on_exit = "true"',original)
            self.assertNotIn('video_driver =',original)
            profile.write_text(original+'\\nvideo_driver = "vulkan"\\n')
            cp=subprocess.run(['bash',str(ra/'lanzar.sh'),'zx',str(rom)],env=env,text=True,capture_output=True)
            self.assertEqual(cp.returncode,0,cp.stderr)
            self.assertEqual(profile.read_text(),original+'\\nvideo_driver = "vulkan"\\n')
            args=calls.read_text().splitlines()
            self.assertEqual(len(args),2)
            self.assertIn(f'--config {profile}',args[0])
            self.assertIn(f'--config {profile}',args[1])
            self.assertIn('--libretro',args[1])
            self.assertNotIn('--libretro',args[0])
            # The user-adjusted global config must be kept when reopening.
            cp=subprocess.run(['bash',str(ra/'configurar.sh')],env=env,text=True,capture_output=True)
            self.assertEqual(cp.returncode,0,cp.stderr)
            self.assertIn('video_driver = "vulkan"',profile.read_text())

    def test_opciones_accesibles_con_mando_y_sin_apagar(self):
        import ast,types
        p=ROOT/'arcade/selector.py'
        tree=ast.parse(p.read_text())
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Selector')
        handle=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='handle')
        fn=compile(ast.Module(body=[handle],type_ignores=[]),str(p),'exec')
        pg=types.SimpleNamespace(KEYDOWN=2,K_F2=3,K_F3=4,K_ESCAPE=5,K_RETURN=6,K_SPACE=7,
                                 K_LEFT=8,K_RIGHT=9,K_UP=10,K_DOWN=11,K_a=12,K_d=13,K_w=14,K_s=15,QUIT=16)
        ns={'pg':pg};exec(fn,ns)
        called=[]
        obj=types.SimpleNamespace(player=types.SimpleNamespace(on_event=lambda e:None),
            option=2,menu='options',confirm=False,show_retro_log=False,
            configure_retroarch=lambda:called.append('config'),
            mandos=types.SimpleNamespace(event=lambda ev:None),
            )
        event=types.SimpleNamespace(type=pg.KEYDOWN,key=pg.K_RETURN)
        self.assertEqual(ns['handle'](obj,event),'launched')
        self.assertEqual(called,['config'])
        self.assertFalse(obj.confirm)
        obj.option=6
        self.assertIsNone(ns['handle'](obj,event))
        self.assertTrue(obj.confirm)

    def test_no_per_platform_renderer_overrides(self):
        launcher=(ROOT/'arcade/retroarch/lanzar.sh').read_text()
        for token in ('retro-video','SDL_RENDER_DRIVER=','export SDL_VIDEODRIVER=',
                      'awk -v video=','--set-video-driver'):
            self.assertNotIn(token,launcher)
        src=(ROOT/'arcade/selector.py').read_text()
        self.assertIn('AJUSTES RETROARCH',src)
        self.assertIn('self.option=(self.option+dy)%7',src)
        self.assertIn('return \'launched\'',src)
        pkg=(ROOT/'debian/arcade.list.chroot').read_text()
        self.assertIn('mesa-vulkan-drivers',pkg)
        self.assertIn('vulkan-tools',pkg)
if __name__=='__main__':unittest.main()
