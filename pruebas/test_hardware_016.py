"""Regresiones de hardware real: mandos, RGB 1080, firmware, sin red."""
import importlib.util
import os
from pathlib import Path
import types
import unittest

ROOT=Path(__file__).resolve().parents[1]


def modulo(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Joystick:
    axes=[0.,0.]
    hats=[(0,0)]
    def __init__(self,index):self.index=index
    def init(self):pass
    def get_instance_id(self):return self.index+10
    def get_name(self):return 'Mando simulado'
    def get_numaxes(self):return len(self.axes)
    def get_axis(self,index):return self.axes[index]
    def get_numhats(self):return len(self.hats)
    def get_hat(self,index):return self.hats[index]
    def quit(self):pass


class TestHardwareReal(unittest.TestCase):
    def setUp(self):
        self.time=[10.]
        self.logs=[]
        pg=types.SimpleNamespace(
            error=RuntimeError,
            JOYHATMOTION=4, JOYBUTTONDOWN=5, JOYAXISMOTION=6,
            JOYDEVICEADDED=7, JOYDEVICEREMOVED=8,
            CONTROLLERDEVICEADDED=20, CONTROLLERDEVICEREMOVED=21,
            CONTROLLERBUTTONDOWN=22, CONTROLLERAXISMOTION=23,
            CONTROLLER_BUTTON_A=0, CONTROLLER_BUTTON_B=1,
            CONTROLLER_BUTTON_DPAD_LEFT=13, CONTROLLER_BUTTON_DPAD_RIGHT=14,
            CONTROLLER_BUTTON_DPAD_UP=11, CONTROLLER_BUTTON_DPAD_DOWN=12,
            joystick=types.SimpleNamespace(init=lambda:None,get_count=lambda:1,Joystick=Joystick),
        )
        self.pg=pg
        self.module=modulo(ROOT/'arcade/mandos.py','mandos_unit')
        self.router=self.module.Mandos(pg,clock=lambda:self.time[0],logger=self.logs.append)

    def test_hotplug_and_joystick_fallback(self):
        self.assertEqual(len(self.router.joysticks),1)
        self.assertTrue(any('Mando detectado' in x for x in self.logs))
        self.router.remove(10)
        self.assertFalse(self.router.joysticks)
        self.router.event(types.SimpleNamespace(type=self.pg.JOYDEVICEADDED))
        self.assertEqual(len(self.router.joysticks),1)

    def test_cruceta_normalizada_y_botones(self):
        ev=types.SimpleNamespace(type=self.pg.JOYHATMOTION,value=(1,0))
        self.assertEqual(self.router.event(ev),(1,0,False,False))
        self.assertEqual(self.router.event(ev),(0,0,False,False))
        self.time[0]+=.3
        ev=types.SimpleNamespace(type=self.pg.CONTROLLERBUTTONDOWN,button=0)
        self.assertEqual(self.router.event(ev),(0,0,True,False))
        self.time[0]+=.3
        ev=types.SimpleNamespace(type=self.pg.CONTROLLERBUTTONDOWN,button=1)
        self.assertEqual(self.router.event(ev),(0,0,False,True))

    def test_stick_analogico_en_ambos_ejes(self):
        self.time[0]+=.4
        ev=types.SimpleNamespace(type=self.pg.JOYAXISMOTION,axis=0,value=-.9)
        self.assertEqual(self.router.event(ev),(-1,0,False,False))
        self.time[0]+=.3
        ev=types.SimpleNamespace(type=self.pg.CONTROLLERAXISMOTION,axis=1,value=25000)
        self.assertEqual(self.router.event(ev),(0,1,False,False))
        self.time[0]+=.3
        joy=self.router.joysticks[10]
        joy.axes=[-.9,0.0]
        self.assertEqual(self.router.poll(),(-1,0,False,False))

    def test_firmware_amd_intel_nouveau_sin_nvidia_privativo(self):
        pkg=(ROOT/'debian/arcade.list.chroot').read_text()
        for package in ('firmware-amd-graphics','firmware-intel-graphics','firmware-sof-signed',
                        'mesa-vulkan-drivers','libgl1-mesa-dri','xserver-xorg-video-nouveau','bluez'):
            self.assertRegex(pkg,rf'(?m)^{package}$')
        self.assertNotIn('nvidia-driver',pkg)
        net=(ROOT/'debian/includes.chroot/usr/local/sbin/tcw-no-network').read_text()
        self.assertIn('rfkill block wlan',net)
        self.assertIn('rfkill unblock bluetooth',net)
        self.assertNotIn('rfkill block all',net)

    def test_1080p_previa_a_selector_y_video_sdl_nativo(self):
        sess=(ROOT/'debian/includes.chroot/usr/local/bin/tcw-arcade-session').read_text()
        self.assertNotIn('/usr/local/bin/tcw-fijar-1080p',sess)
        patch=(ROOT/'parches/forzar_fullscreen.py').read_text()
        self.assertIn('0x4|0x1001',patch)   # SDL_WINDOW_FULLSCREEN_DESKTOP
        self.assertIn('pg.FULLSCREEN',patch)
        self.assertNotIn('0,0,1920,1080,0x4|0x10);',patch)

    def test_kernel_estable_debian_y_perfiles_offline(self):
        hook=(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text()
        self.assertIn('linux-image-amd64',hook)
        self.assertNotIn('linux-image-6.18.',hook)
        self.assertNotIn('trixie-backports',hook)
        build=(ROOT/'CONSTRUIR_EN_BAZZITE.sh').read_text()
        self.assertIn('PREPARAR_PERFILES_MANDOS.sh',build)
        cfg=(ROOT/'arcade/retroarch/retroarch.cfg').read_text()
        self.assertNotIn('input_joypad_driver = "udev"',cfg)
        self.assertNotIn('input_driver = "udev"',cfg)
        self.assertIn('input_quit_gamepad_combo = "4"',cfg)


if __name__=='__main__':unittest.main()
