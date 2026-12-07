import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class TestNativos(unittest.TestCase):
    def test_catalogo_dos_nativos_y_cinco_retro(self):
        entries=[x for x in json.loads((ROOT/'arcade/catalog.json').read_text()) if x.get('section')=='coleccion']
        self.assertEqual({x['id'] for x in entries}, {'contacto_2010','circo_dimensional_2','circo_dimensional','grit_claymore','halcones_zx','error_2026','halcones_gb','strigoi','sdi86','vortice_5','vortice_6','zak_attack','willow_sms','neptuno_ataca_zx','escoria_sideral','tarraco','contacto_2010_sms','neptuno_ataca_sms','red_abyss_leviathan'})
        self.assertEqual(len(entries),19)
        for item in entries:
            self.assertEqual(item['cover'],'covers/'+item['id']+'.png')
            self.assertIn('start.sh',item['command'][0])
        c={x['id']:x for x in entries}
        self.assertIn('runtime/CONTACTO_2010_LINUX',c['contacto_2010']['required'][0])
        self.assertIn('runtime/main.py',c['circo_dimensional_2']['required'][0])
        self.assertIn('venv/pyvenv.cfg',c['circo_dimensional_2']['required'][1])

    def test_fuentes_fijados_a_commits_reales(self):
        script=(ROOT/'PREPARAR_NATIVOS_FULLSCREEN.sh').read_text()
        for content in ('v1.3','v1.0.0',
                        'c840186df3c4896961fea117a252db05d79c4664',
                        '596321be11ae19bd143a5606ccca7a225e9a9b46',
                        'git -C "$output" rev-parse HEAD',
                        'forzar_fullscreen.py', 'desarrollo/COMPILAR_LINUX.sh',
                        "'pygame-ce==2.5.8'"):
            self.assertIn(content,script)

    def test_carátulas_oficiales_verificadas(self):
        script=(ROOT/'DESCARGAR_JUEGOS_OFICIALES.sh').read_text()
        self.assertIn('sha256sum --check',script)
        self.assertIn('9311af409463db1649bd5d618df78b383d75d3d0b0e312ac2c4726abf8e8e86f',script)
        self.assertIn('2c66f203a60a8d2779396f4bf47188dfc773159d3ff448300c6586bcf956d0d0',script)

    def test_manifiesto_de_releases_coincide_con_constructor(self):
        manifest=json.loads((ROOT/'FUENTES_PINNED.json').read_text())
        self.assertEqual(manifest['verified_at'], '2026-11-22')
        sources=(ROOT/'PREPARAR_NATIVOS_FULLSCREEN.sh').read_text()
        covers=(ROOT/'DESCARGAR_JUEGOS_OFICIALES.sh').read_text()
        self.assertEqual(len(manifest['repos']),2)
        for item in manifest['repos']:
            self.assertIn(item['tag'],sources)
            self.assertIn(item['commit'],sources)
            self.assertIn(item['cover_sha256'],covers)
            self.assertIn(item['cover'],covers)
        self.assertIn('TCW-Arcade-OS-0.1.16.19-amd64.hybrid.iso',
                      (ROOT/'PROBAR_ISO_EN_QEMU.sh').read_text())

    def test_arranque_sin_appimage_ni_modo_ventana(self):
        contacto=(ROOT/'arcade/games/contacto_2010/start.sh').read_text()
        circo=(ROOT/'arcade/games/circo_dimensional_2/start.sh').read_text()
        self.assertIn('CONTACTO_2010_LINUX',contacto)
        self.assertIn('/venv/bin/python3',circo)
        self.assertNotIn('AppImage',contacto+circo)
        self.assertIn('python3-venv',(ROOT/'debian/arcade.list.chroot').read_text())
        self.assertIn('pygame-ce==2.5.8',(ROOT/'debian/0990-tcw-kiosk.hook.chroot').read_text())

if __name__=='__main__':unittest.main()
