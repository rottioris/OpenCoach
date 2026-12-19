import unittest,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
class Coach(unittest.TestCase):
    def test_sources(self):
        data=json.loads((P/'fuentes/iniciales.json').read_text('utf8'))
        src={x['id']:x for x in data['sources']}
        self.assertEqual(src['pedro']['mode'],'manual')
        self.assertEqual(src['scholar']['mode'],'manual')
        self.assertEqual(src['pubmed']['mode'],'api')
        self.assertTrue(all(x['url'].startswith('https://') for x in src.values()))
        self.assertEqual(len({x['pmid'] for x in data['papers']}),3)
        self.assertTrue(all(x['status']=='reference_only' for x in data['papers']))
    def test_contract(self):
        for f in ['AGENTS.md','INICIO.txt','PROMPT_CODEX.md','RETOMAR.md']:
            self.assertIn('docs/COACH.md',(P/f).read_text('utf8'))
