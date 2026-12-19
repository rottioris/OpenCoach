import json,unittest,tomllib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
class Contrato(unittest.TestCase):
    def test_perfiles(self):
        for name in ['clinica','android','intercambio']:
            t=tomllib.loads((P/'.codex/agents'/f'{name}.toml').read_text('utf8'))
            self.assertEqual(name,t['name'])
            self.assertIn(t['developer_instructions'],(P/'.opencode/agents'/f'{name}.md').read_text('utf8'))
    def test_criterios(self):
        a=json.loads((P/'ACEPTACION.json').read_text('utf8'))
        self.assertEqual([r['id'] for r in a],[f'A{i:02}' for i in range(1,32)])
        self.assertTrue(any('APK' in r['criterio'] for r in a))
    def test_instrucciones(self):
        for file in ['AGENTS.md','PROMPT_CODEX.md','RETOMAR.md','README.md']:
            s=(P/file).read_text('utf8')
            self.assertIn('docs/PRODUCTO.md',s)
            self.assertIn('sin cuentas',s)
            self.assertNotIn('sincronización emparejada',s)
    def test_fixtures(self):
        cases=json.loads((P/'tests/escenarios.json').read_text('utf8'))
        self.assertEqual(len({c['id'] for c in cases}),len(cases))
        self.assertTrue({'autor-ajeno','repetido','revision-anterior','sin-red','clave-erronea','reporte'}<=set(c['id'] for c in cases))
