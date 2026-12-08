"""Reproducción FutureDark: bolsa aleatoria y niveles L/R del audio original.

Sin dependencias de interfaz: las pruebas no necesitan Pygame ni tarjeta de sonido.
"""
from pathlib import Path
import random
import struct


class ShuffleBag:
    """Cada pista suena una vez por vuelta, sin repetición entre vueltas."""
    def __init__(self, total, rng=None):
        if total < 0:
            raise ValueError('Número de pistas negativo')
        self.total = total
        self.rng = rng if rng is not None else random.Random()
        self.pending = []
        self.last = None

    def pop(self):
        if not self.total:
            return None
        if not self.pending:
            batch = list(range(self.total))
            self.rng.shuffle(batch)
            if self.total > 1 and batch[0] == self.last:
                batch[0], batch[1] = batch[1], batch[0]
            self.pending = batch[::-1]
        index = self.pending.pop()
        self.last = index
        return index


def load_vu(path):
    """Lee magnitudes reales por canal L/R calculadas desde el OGG.

    Encabezado TCWV: intervalo ms, número de muestras, duración ms.
    Cada muestra ocupa dos bytes: magnitud izquierda y derecha.
    """
    raw = Path(path).read_bytes()
    if len(raw) < 16:
        raise ValueError('VU incompleto')
    magic, step, count, duration = struct.unpack_from('<4sIII', raw)
    if magic != b'TCWV' or step == 0 or count == 0 or duration == 0:
        raise ValueError('VU sin cabecera válida')
    if len(raw) != 16 + 2 * count:
        raise ValueError('VU con tamaño incorrecto')
    return (step, count, duration, raw[16:])


def vu_at(data, position_ms, gain=1.0):
    if not data or position_ms < 0:
        return 0, 0
    step, count, _duration, samples = data
    i = max(0, min(count - 1, int(position_ms // step))) * 2
    gain = max(0.0, min(1.0, float(gain)))
    return round(samples[i] * gain), round(samples[i + 1] * gain)
