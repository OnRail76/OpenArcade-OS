"""Regresión 0.1.16.18: archivos gráficos verificados aunque extensión sea errónea.
Sin conexiones de red ni modificaciones a los ficheros originales.
"""
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from io import BytesIO
import hashlib, importlib.util, tempfile, subprocess, unittest

R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('tcw_retro_sms_hotfix',R/'PREPARAR_RETRO.py')
retro=importlib.util.module_from_spec(spec);spec.loader.exec_module(retro)
coverspec=importlib.util.spec_from_file_location('tcw_covers_sms_hotfix',R/'PREPARAR_CARATULAS.py')
covers=importlib.util.module_from_spec(coverspec);coverspec.loader.exec_module(covers)

def imgbytes(fmt):
    buffer=BytesIO()
    Image.new('RGB',(16,12),(230,35,42)).save(buffer,format=fmt)
    return buffer.getvalue()

def blobsha(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()

class HotfixPortadaSMS(unittest.TestCase):
    def test_jpg_original_publicado_como_png_se_convierte_sin_tocar_fuente(self):
        self.check_case(imgbytes('JPEG'),'JPEG')

    def test_webp_original_publicado_como_png_se_convierte_sin_tocar_fuente(self):
        self.check_case(imgbytes('WEBP'),'WEBP')

    def test_png_estandar_tambien_funciona(self):
        self.check_case(imgbytes('PNG'),'PNG')

    def test_tga_original_publicado_como_png_se_convierte_sin_tocar_fuente(self):
        self.check_case(imgbytes('TGA'),'TGA')

    def check_case(self,data,expected):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            info={'id':'neptuno_ataca_sms',
                  'cover_name':'caratula_oficial.png',
                  'cover_url':'https://example.invalid/caratula_oficial.png',
                  'cover_git_blob_sha':blobsha(data)}
            with patch.object(retro,'CACHE',folder):
                def curl(argv,check):
                    Path(argv[argv.index('--output')+1]).write_bytes(data)
                    return subprocess.CompletedProcess(argv,0)
                with patch.object(retro.subprocess,'run',side_effect=curl):
                    path=retro.download_one(info,'cover')
                self.assertEqual(retro.formato_real_caratula(path),expected)
                self.assertEqual(path.read_bytes(),data,'El original no se modifica')
                output=folder/'convertido.png'
                covers.convertir(path,output)
                self.assertEqual(output.read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
                with Image.open(output) as converted:
                    self.assertEqual(converted.size,(600,846))

    def test_no_acepta_html_aunque_el_hash_corresponda_a_los_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td);data=b'<html>403 Forbidden</html>'
            info={'id':'neptuno_ataca_sms','cover_name':'caratula_oficial.png',
                  'cover_url':'https://example.invalid/caratula_oficial.png',
                  'cover_git_blob_sha':blobsha(data)}
            with patch.object(retro,'CACHE',folder):
                def curl(argv,check):
                    Path(argv[argv.index('--output')+1]).write_bytes(data)
                    return subprocess.CompletedProcess(argv,0)
                with patch.object(retro.subprocess,'run',side_effect=curl):
                    with self.assertRaisesRegex(RuntimeError,'No se pudo obtener y verificar'):
                        retro.download_one(info,'cover')
                self.assertFalse((folder/'neptuno_ataca_sms_caratula.png').exists())

    def test_no_acepta_imagen_modificada_aunque_cabecera_sea_valida(self):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td);data=imgbytes('JPEG')
            info={'id':'neptuno_ataca_sms','cover_name':'caratula_oficial.png',
                  'cover_url':'https://example.invalid/caratula_oficial.png',
                  'cover_git_blob_sha':blobsha(data)}
            with patch.object(retro,'CACHE',folder):
                def curl(argv,check):
                    Path(argv[argv.index('--output')+1]).write_bytes(data+b'X')
                    return subprocess.CompletedProcess(argv,0)
                with patch.object(retro.subprocess,'run',side_effect=curl):
                    with self.assertRaisesRegex(RuntimeError,'SHA-256/blob Git incorrecto'):
                        retro.download_one(info,'cover')
                self.assertFalse((folder/'neptuno_ataca_sms_caratula.png').exists())

if __name__=='__main__':unittest.main()
