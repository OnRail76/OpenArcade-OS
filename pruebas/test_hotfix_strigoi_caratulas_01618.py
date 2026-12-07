"""Regresión: las portadas locales extraídas a PNG se referencian como PNG.

La portada Strigoi dentro del ZIP es .jpg; PREPARAR_JUEGOS_LOCALES.py
la autentica y convierte a .png. PREPARAR_CARATULAS nunca debe buscar
strigoi_caratula.jpg dentro de descargas_verificadas.
"""
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location('test_tcw_' + name, ROOT / name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class HotfixStrigoi(unittest.TestCase):
    def test_six_local_covers_match_real_installer_output(self):
        covers = load('PREPARAR_CARATULAS.py')
        games = json.loads((ROOT / 'MANIFIESTO_JUEGOS_LOCALES.json').read_text())['local_games']
        self.assertEqual(len(games), 6)
        self.assertEqual(len(covers.FILE_MAP), 27)
        for game in games:
            actual_name = game['id'] + '_caratula.png'
            self.assertEqual(covers.FILE_MAP[actual_name], game['id'] + '.png')
        self.assertNotIn('strigoi_caratula.jpg', covers.FILE_MAP)

    def test_strigoi_original_is_jpeg_but_output_is_png(self):
        games = json.loads((ROOT / 'MANIFIESTO_JUEGOS_LOCALES.json').read_text())['local_games']
        strigoi = next(g for g in games if g['id'] == 'strigoi')
        self.assertEqual(Path(strigoi['cover_name']).suffix.lower(), '.jpg')
        game_installer = load('PREPARAR_JUEGOS_LOCALES.py')
        # Verify the original game's SHA and artwork SHA from the ZIP, without network.
        original = next(t for t in game_installer.verify() if t[0]['id'] == 'strigoi')
        from PIL import Image
        from io import BytesIO
        with Image.open(BytesIO(original[2])) as image:
            self.assertEqual(image.format, 'JPEG')
        self.assertIn("+'_caratula.png'", (ROOT / 'PREPARAR_JUEGOS_LOCALES.py').read_text())

    def test_converting_all_local_covers_matches_manifest(self):
        """Emulate actual install and cover converter; no downloaded releases needed."""
        local = load('PREPARAR_JUEGOS_LOCALES.py')
        cover = load('PREPARAR_CARATULAS.py')
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            outputs = root / 'descargas_verificadas'
            targets = root / 'arcade/covers'
            # Populate the exact PNG files that the local installer creates.
            from PIL import Image, ImageOps
            from io import BytesIO
            for game, _rom, original_cover in local.verify():
                with Image.open(BytesIO(original_cover)) as image:
                    converted = ImageOps.exif_transpose(image).convert('RGBA')
                    outputs.mkdir(parents=True, exist_ok=True)
                    converted.save(outputs / (game['id'] + '_caratula.png'), 'PNG')
            for game in json.loads((ROOT / 'MANIFIESTO_JUEGOS_LOCALES.json').read_text())['local_games']:
                src = outputs / (game['id'] + '_caratula.png')
                dst = targets / (game['id'] + '.png')
                self.assertEqual(cover.FILE_MAP[src.name], dst.name)
                _before, _area, dims = cover.convertir(src, dst)
                self.assertEqual(dims, (600, 846))
                with Image.open(dst) as image:
                    self.assertEqual(image.format, 'PNG')
                    self.assertEqual(image.size, (600, 846))


if __name__ == '__main__':
    unittest.main()
