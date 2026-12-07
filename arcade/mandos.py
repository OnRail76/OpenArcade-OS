"""Entradas de mandos para el selector. SDL/Pygame, sin teclados virtuales ni red.

Soporta d-pad (HAT), sticks analógicos, botones SDL GameController normalizados,
mandos joystick genéricos y conexión/desconexión en caliente. No impone un
fabricante ni configura el juego: RetroArch tiene perfiles propios.
"""
from __future__ import annotations
import time


class Mandos:
    def __init__(self, pg, clock=time.monotonic, logger=print):
        self.pg = pg
        self.clock = clock
        self.log = logger
        self.joysticks = {}
        self.controllers = {}
        self.controller_api = None
        self.last_action = {}
        self.axis_held = (0, 0)
        self.last_axes_at = 0.0
        self.repeticion = 0.22
        self.umbral = .53
        try:
            pg.joystick.init()
            try:
                from pygame._sdl2 import controller
                controller.init()
                self.controller_api = controller
            except (ImportError, AttributeError, pg.error) as exc:
                self.log(f'Mandos: SDL GameController no disponible: {exc}')
            self.scan()
        except (AttributeError, pg.error) as exc:
            self.log(f'Mandos: dispositivo de joystick no disponible: {exc}')

    def scan(self):
        pg = self.pg
        try:
            count = pg.joystick.get_count()
        except (AttributeError, pg.error):
            return
        active = set()
        for index in range(count):
            try:
                joy = pg.joystick.Joystick(index)
                joy.init()
                instance = joy.get_instance_id() if hasattr(joy, 'get_instance_id') else index
                active.add(instance)
                if instance not in self.joysticks:
                    self.joysticks[instance] = joy
                    self.log(f'Mando detectado: {joy.get_name()} (instancia {instance})')
                if self.controller_api is not None and instance not in self.controllers:
                    if self.controller_api.is_controller(index):
                        self.controllers[instance] = self.controller_api.Controller(index)
                        self.log(f'Mando SDL normalizado: {joy.get_name()}')
            except (OSError, ValueError, AttributeError, pg.error) as exc:
                self.log(f'Error al inicializar joystick {index}: {exc}')
        for instance in list(self.joysticks):
            if instance not in active:
                self.remove(instance)

    def remove(self, instance):
        c = self.controllers.pop(instance, None)
        if c is not None:
            try: c.quit()
            except (AttributeError, self.pg.error): pass
        j = self.joysticks.pop(instance, None)
        if j is not None:
            try: j.quit()
            except (AttributeError, self.pg.error): pass
        self.axis_held = (0, 0)
        self.log(f'Mando desconectado: {instance}')

    def _emit(self, dx=0, dy=0, act=False, back=False):
        now = self.clock()
        # Los dispositivos SDL GameController emiten a menudo un evento JOY y
        # otro CONTROLLER por la misma pulsación. Deduplicar sin perder teclado.
        key = (dx, dy, bool(act), bool(back))
        if not any(key):
            return (0, 0, False, False)
        if now - self.last_action.get(key, -100.) < .16:
            return (0, 0, False, False)
        self.last_action[key] = now
        return key

    def event(self, ev):
        pg = self.pg
        if ev.type in (getattr(pg, 'JOYDEVICEADDED', -101), getattr(pg, 'CONTROLLERDEVICEADDED', -102)):
            self.scan()
            return None
        if ev.type in (getattr(pg, 'JOYDEVICEREMOVED', -103), getattr(pg, 'CONTROLLERDEVICEREMOVED', -104)):
            instance = getattr(ev, 'instance_id', getattr(ev, 'which', None))
            if instance in self.joysticks: self.remove(instance)
            else: self.scan()
            return None
        if ev.type == getattr(pg, 'CONTROLLERBUTTONDOWN', -105):
            b = ev.button
            if b == getattr(pg, 'CONTROLLER_BUTTON_A', 0): return self._emit(act=True)
            if b == getattr(pg, 'CONTROLLER_BUTTON_B', 1): return self._emit(back=True)
            directions = {
                getattr(pg, 'CONTROLLER_BUTTON_DPAD_LEFT', 13): (-1,0),
                getattr(pg, 'CONTROLLER_BUTTON_DPAD_RIGHT', 14): (1,0),
                getattr(pg, 'CONTROLLER_BUTTON_DPAD_UP', 11): (0,-1),
                getattr(pg, 'CONTROLLER_BUTTON_DPAD_DOWN', 12): (0,1),
            }
            if b in directions: return self._emit(*directions[b])
            return None
        if ev.type == getattr(pg, 'JOYHATMOTION', -106):
            x, y = ev.value
            return self._emit(-1 if x < 0 else 1 if x > 0 else 0,
                              -1 if y > 0 else 1 if y < 0 else 0)
        if ev.type == getattr(pg, 'JOYBUTTONDOWN', -107):
            if ev.button == 0: return self._emit(act=True)
            if ev.button == 1: return self._emit(back=True)
            return None
        if ev.type in (getattr(pg, 'JOYAXISMOTION', -108), getattr(pg, 'CONTROLLERAXISMOTION', -109)):
            axis = getattr(ev, 'axis', None)
            value = getattr(ev, 'value', 0)
            # SDL Controller axes use int16; raw joysticks use -1..1 floats.
            if abs(value) > 2: value = value / 32767.0
            if axis == 0:
                dx = -1 if value < -self.umbral else 1 if value > self.umbral else 0
                return self._emit(dx=dx)
            if axis == 1:
                dy = -1 if value < -self.umbral else 1 if value > self.umbral else 0
                return self._emit(dy=dy)
        return None

    def poll(self):
        # Repetición deliberada si se mantiene una dirección analógica/cruceta.
        now = self.clock()
        if now - self.last_axes_at < self.repeticion:
            return None
        dx = dy = 0
        for joy in list(self.joysticks.values()):
            try:
                if joy.get_numaxes() >= 2:
                    x, y = joy.get_axis(0), joy.get_axis(1)
                    dx = -1 if x < -self.umbral else 1 if x > self.umbral else 0
                    dy = -1 if y < -self.umbral else 1 if y > self.umbral else 0
                if joy.get_numhats() > 0:
                    hx, hy = joy.get_hat(0)
                    dx = -1 if hx < 0 else 1 if hx > 0 else dx
                    dy = -1 if hy > 0 else 1 if hy < 0 else dy
                if dx or dy: break
            except (AttributeError, self.pg.error):
                continue
        if dx or dy:
            self.last_axes_at = now
            return self._emit(dx=dx, dy=dy)
        self.last_axes_at = now
        return None
