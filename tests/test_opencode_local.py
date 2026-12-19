import unittest,json
from tools.opencode_local import config,parse_catalog

class ProveedorOpenCode(unittest.TestCase):
    def test_formato_dos(self):
        doc=config(['modelo-local'],'modelo-local')
        self.assertEqual(doc['model'],'freellmapi/modelo-local')
        adapter=doc['providers']['freellmapi']
        self.assertEqual(adapter['settings']['baseURL'],'http://127.0.0.1:3001/v1')
        self.assertEqual(adapter['env'],['FREELLM_API_KEY'])
        self.assertNotIn('apiKey',json.dumps(doc))
    def test_sin_inyeccion(self):
        rows={'data':[{'id':'prueba'},{'id':'prueba'},{'id':'test/otro'},{'id':'x\ninvalid'},{'id':'sintetica'},{'id':'a;ls'}]}
        self.assertEqual(parse_catalog(rows,'sintetica'),['prueba','test/otro'])
        with self.assertRaises(ValueError):config(['abc'],'def')
