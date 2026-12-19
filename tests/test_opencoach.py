import unittest,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class KitOpenCoach(unittest.TestCase):
    def test_ub(self):
        for name,h in [('SKILL.md','4120873db2e3681ea9b7de4d7105fc9d3406657c9ada91ce77b9b3c4962f3202'),('LICENSE','cf496364b10d049ba2b04ac4c04f29ab1a34b54be96209cb32666fac9eba6bf3')]:
            self.assertEqual(hashlib.sha256((ROOT/'.agents/skills/ub-mode'/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),h)
    def test_inicio(self):
        for name in ['AGENTS.md','PROMPT_CODEX.md','RETOMAR.md']:
            data=(ROOT/name).read_text(encoding='utf-8')
            for word in ['openGym','.agents/skills/ub-mode/SKILL.md','OpenCoach']:
                self.assertIn(word,data)
