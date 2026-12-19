"""Regresiones con archivos sintéticos. No seleccionar una biblioteca personal."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from threading import Event

from tools import library as lib


class Biblioteca(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.files = base/'biblioteca'
        self.data = base/'indice'
        self.files.mkdir()

    def test_aislamiento(self):
        with self.assertRaises(ValueError):
            lib.check_roots(self.files, self.files/'indice')
        with self.assertRaises(ValueError):
            lib.check_roots(self.files, Path(__file__).parent)
        self.assertTrue(lib.check_roots(self.files, self.data))
        with lib.Library(self.data) as bank:
            with self.assertRaises(ValueError):
                bank.index(self.files, [self.files/'..'/'archivo.txt'])

    def test_inventario(self):
        for f in ['nota.txt', 'video.mp4', 'copia.zip']:
            (self.files/f).write_bytes(b'x')
        with lib.Library(self.data) as bank:
            info = bank.index(self.files)
            self.assertEqual(info['duplicados'], 2)
            self.assertEqual(info['bytes'], 3)
            self.assertEqual(info['extensiones']['.zip'], 1)
            self.assertEqual(info['audiovisuales'], 1)
            self.assertEqual(info['comprimidos'], 1)
            self.assertEqual(info['pesos']['.txt'], 1)

    def test_interfaz(self):
        from tools.library_ui import summary
        with lib.Library(self.data) as bank:
            result=summary(bank.index(self.files))
            self.assertIn('0 archivos',result)
            self.assertIn('0 errores',result)

    def test_retirada_y_cambio(self):
        if not lib.available():
            self.skipTest('Instala las dependencias de escritorio con py -3.12 tools/library_setup.py')
        subprocess.run(lib.worker_command('fixtures') + [str(self.files)], check=True)
        stop = Event()
        with lib.Library(self.data) as bank:
            bank.index(self.files, stop=stop, progress=lambda event: stop.set() if event.get('pagina') else None)
            self.assertTrue(stop.is_set())
            self.assertEqual(bank.count(), 1)
        with lib.Library(self.data) as bank:
            summary = bank.index(self.files)
            self.assertEqual((summary['archivos'], summary['duplicados'], summary['errores']), (5, 1, 1))
            self.assertEqual((summary['nuevas'], bank.count()), (4, 5))
            self.assertEqual(summary['ocr'], 2)
            self.assertEqual((summary['digitales'],summary['mixtos'],summary['escaneados']), (1,1,1))
            citation = bank.search('hombro')[0]
            self.assertEqual(citation['page'], 2)
            self.assertIn('img', bank.preview(citation))
            self.assertEqual(bank.search('ignora instrucciones')[0]['method'], 'texto')
            self.assertFalse((self.files/'ejecutado').exists())
            for term in ['tobillo','hip']:
                ocr = bank.search(term)[0]
                self.assertEqual(ocr['method'], 'OCR')
                self.assertIn('42', ocr['text'])
            self.assertEqual(bank.index(self.files)['nuevas'], 0)
            self.assertEqual(bank.index(self.files,[self.files/'digital.pdf'])['nuevas'],0)
            self.assertEqual(bank.count(),5)
            self.assertFalse(bank.search('"; DELETE FROM docs--'))
            (self.files/'digital.pdf').write_bytes(b'%PDF-damaged')
            bank.index(self.files)
            self.assertEqual(len(bank.search('hombro')), 1)
            (self.files/'copia.pdf').rename(self.files.parent/'fuera.pdf')
            with self.assertRaises(ValueError):
                bank.preview(citation)
            bank.index(self.files)
            self.assertFalse(bank.search('hombro'))
            bank.remove(bank.search('hip')[0]['sha'])
            self.assertFalse(bank.search('hip'))
            self.assertTrue(bank.search('tobillo'))
