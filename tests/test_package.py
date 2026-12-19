from tools.package import approved, bundle
from pathlib import Path
import tempfile, unittest
class Publico(unittest.TestCase):
    def test_permisos(self):
        for p in ('OpenCoach_Inicio_v6.txt','.env','tools/origen.json','tools/estado.json','docs/Personal/nota.md','openGym-src/LICENSE','demo.ocplan','privado/data.txt','frontend/node_modules/react/package.json','tools/memory/notes.sqlite','demo.jks','a.pdf','a.mp4','frontend/android/app/build/output','opencode.json','.codex/config.toml','a.p12','../demo.txt','frontend/public/clip.gif'):
            self.assertFalse(approved(p),p)
        for p in ('frontend/public/icon512.png','frontend/src/lib/plan.js','AGENTS.md','docs/PRODUCTO.md','tools/launcher.py'):
            self.assertTrue(approved(p),p)
    def test_reproducible(self):
        self.assertEqual(bundle({'a':b'1','b':b'2'}),bundle({'b':b'2','a':b'1'}))
