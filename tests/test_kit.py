import unittest,tempfile
from pathlib import Path
from tools.inventario import inventario
from tools.modelos import destino
class Pruebas(unittest.TestCase):
    def test_urls(self):
        self.assertEqual(destino('http://localhost:3001/v1/'),'http://localhost:3001/v1/models')
        self.assertEqual(destino('https://example.org/api/v1'),'https://example.org/api/v1/models')
    def test_error(self):
        for s in ('http://public.example/v1','https://key@a.example/v1','https://a.example/v1?key=a','file:///etc',''):
            with self.assertRaises(ValueError): destino(s)
    def test_archivos(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'a.PDF').write_bytes(b'abc')
            (p/'b.pdf').write_bytes(b'abc')
            (p/'c.pdf').write_bytes(b'xyz')
            r=inventario(p)
            self.assertEqual((r['total'],r['bytes'],r['pdf'],len(r['duplicados'])),(3,9,3,1))
            self.assertEqual(len(list(p.iterdir())),3)

class Entrega(unittest.TestCase):
    def test_entrega(self):
        import json
        from tools.entrega import revisar,ROOT
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            a=p/'ACEPTACION.json'
            rows=json.loads((ROOT/a.name).read_text(encoding='utf-8'))
            for r in rows:r.update(estado='verificado',prueba='ensayo',resultado='ok',archivo='prueba.txt')
            a.write_text(json.dumps(rows))
            self.assertEqual(len(revisar(p)),31)
            (p/'prueba.txt').write_text('datos ficticios')
            self.assertEqual(revisar(p),[])
            rows[0]['archivo']='../fuera.txt'
            a.write_text(json.dumps(rows))
            self.assertEqual(revisar(p),['A01'])
            a.write_text('[]')
            with self.assertRaises(ValueError):revisar(p)
