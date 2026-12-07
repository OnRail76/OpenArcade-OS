"""Regresiones nuevas: WM X11 real, motores intercambiables y rescate global."""
from pathlib import Path
import os, re, shutil, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[1]
RA=ROOT/'arcade/retroarch'

class TestReparacionX11(unittest.TestCase):
    def test_x11_fullscreen_con_gestor_ventanas(self):
        packages=(ROOT/'debian/arcade.list.chroot').read_text()
        for package in ('openbox','x11-utils','libgl1','libegl1','libvulkan1'):
            self.assertRegex(packages, rf'(?m)^{re.escape(package)}$')
        session=(ROOT/'debian/includes.chroot/usr/local/bin/tcw-arcade-session').read_text()
        self.assertIn('openbox --sm-disable',session)
        self.assertIn('_NET_SUPPORTING_WM_CHECK',session)
        self.assertIn('video_windowed_fullscreen = "true"',(RA/'retroarch.cfg').read_text())

    @unittest.skipUnless(shutil.which('xvfb-run') and shutil.which('openbox') and shutil.which('xprop'),
                         'La comprobación X11 necesita Xvfb y Openbox instalados en el host de pruebas')
    def test_openbox_real_publica_el_protocolo_ewmh(self):
        cmd=['xvfb-run','-a','-s','-screen 0 800x600x24',
             'bash','-c','openbox --sm-disable >/dev/null 2>&1 & p=$!; trap "kill $p 2>/dev/null || true" EXIT; sleep 0.7; xprop -root _NET_SUPPORTING_WM_CHECK']
        result=subprocess.run(cmd,text=True,capture_output=True,timeout=10)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertRegex(result.stdout,r'window id # 0x[0-9a-f]+')

    def test_dos_motores_comparten_config_y_no_depende_del_core(self):
        with tempfile.TemporaryDirectory() as d:
            top=Path(d); ra=top/'arcade/retroarch';ra.mkdir(parents=True)
            for name in ('perfil_global.sh','retroarch.cfg','frontend.sh','configurar.sh','preflight.sh','lanzar.sh'):
                shutil.copy2(RA/name,ra/name)
            (ra/'cores').mkdir();(ra/'cores/fuse_libretro.so').write_bytes(b'fake')
            (ra/'appimage').mkdir()
            calls=top/'calls'
            for name in ('RetroArch-1.22.2-x86_64.AppImage','retroarch-debian'):
                binfile=ra/'appimage'/name
                binfile.write_text('#!/bin/sh\nprintf "%s %s\\n" "$(basename "$0")" "$*" >> "$TCW_CALLS"\n')
                binfile.chmod(0o755)
            rom=top/'game.tap'; rom.write_bytes(b'game')
            env=os.environ.copy(); env.update(HOME=str(top/'home'),
                XDG_CONFIG_HOME=str(top/'home/.config'),
                XDG_STATE_HOME=str(top/'home/.state'),
                TCW_CALLS=str(calls),
                TCW_RETROARCH_DEBIAN_BINARY=str(ra/'appimage/retroarch-debian'))
            (top/'home').mkdir()
            def run(args):return subprocess.run(args,env=env,text=True,capture_output=True,timeout=15)
            self.assertEqual(run(['bash',str(ra/'configurar.sh')]).returncode,0)
            cfg=top/'home/.config/retroarch/retroarch.cfg'
            self.assertNotIn('video_driver =',cfg.read_text())
            # Cambiar el video desde la interfaz (emulada) debe prevalecer en ambos motores.
            cfg.write_text(cfg.read_text()+'\nvideo_driver = "vulkan"\n')
            self.assertEqual(run(['bash',str(ra/'lanzar.sh'),'zx',str(rom)]).returncode,0)
            self.assertEqual(run(['bash',str(ra/'frontend.sh'),'--toggle']).stdout.strip(),'appimage')
            self.assertEqual(run(['bash',str(ra/'configurar.sh')]).returncode,0)
            self.assertEqual(run(['bash',str(ra/'lanzar.sh'),'zx',str(rom)]).returncode,0)
            log=calls.read_text().splitlines()
            self.assertEqual(len(log),4)
            self.assertTrue(log[0].startswith('retroarch-debian'))
            self.assertTrue(log[1].startswith('retroarch-debian'))
            self.assertTrue(log[2].startswith('RetroArch-1.22.2'))
            self.assertTrue(log[3].startswith('RetroArch-1.22.2'))
            self.assertTrue(all(f'--config {cfg}' in line for line in log))
            self.assertIn('video_driver = "vulkan"',cfg.read_text())
            self.assertTrue(all('--libretro' in line for line in [log[1],log[3]]))
            self.assertTrue(all('--libretro' not in line for line in [log[0],log[2]]))

    def test_recuperacion_gl_no_borra_otros_ajustes(self):
        with tempfile.TemporaryDirectory() as d:
            top=Path(d);ra=top/'arcade/retroarch';ra.mkdir(parents=True)
            for name in ('perfil_global.sh','retroarch.cfg','recuperar_video.sh'):
                shutil.copy2(RA/name,ra/name)
            home=top/'home';home.mkdir()
            env=os.environ.copy();env.update(HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'))
            result=subprocess.run(['bash',str(ra/'perfil_global.sh')],env=env,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            cfg=home/'.config/retroarch/retroarch.cfg'
            cfg.write_text(cfg.read_text()+'\nvideo_driver = "vulkan"\n'+'\ninput_max_users = "3"\n')
            result=subprocess.run(['bash',str(ra/'recuperar_video.sh')],env=env,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(len(re.findall(r'(?m)^video_driver = ',cfg.read_text())),1)
            self.assertIn('video_driver = "gl"',cfg.read_text())
            self.assertIn('input_max_users = "3"',cfg.read_text())
            self.assertIn('video_driver = "vulkan"',(home/'.config/retroarch/retroarch.cfg.pre-recuperacion').read_text())

if __name__=='__main__':unittest.main()
