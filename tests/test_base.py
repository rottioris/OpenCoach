import unittest,tempfile,subprocess
from pathlib import Path
from tools import preparar_base as base
class Base(unittest.TestCase):
    def test_seleccion(self):
        for p in ('frontend/src/components/RestTimer.jsx','frontend/android/gradlew.bat','LICENSE','NOTICE.md','frontend/package.json'):
            self.assertTrue(base.permitido(p),p)
        for p in ('catalogue/media/a.gif','frontend/src/../secret','frontend/.env','frontend/public/img.webp','frontend/src/skills/SKILL.md','api/AGENTS.md','frontend/src/file:stream','frontend/src/.git/config','frontend/src/App.tsx.exe'):
            self.assertFalse(base.permitido(p),p)
    def test_copia(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=Path(tmp); repo=r/'repo'; salida=r/'fuente'
            subprocess.run(['git','init','-q',str(repo)],check=True)
            for p in ('frontend/package.json','frontend/src/test.js','catalogue/media/a.gif','LICENSE','NOTICE.md'):
                f=repo/p; f.parent.mkdir(exist_ok=True,parents=True); f.write_text('ejemplo')
            subprocess.run(['git','add','.'],cwd=repo,check=True)
            subprocess.run(['git','-c','user.name=Test','-c','user.email=test@example.org','commit','-qm','fixture'],cwd=repo,check=True)
            base.exportar(repo,'HEAD',salida)
            self.assertTrue((salida/'frontend/src/test.js').exists())
            self.assertFalse((salida/'catalogue/media/a.gif').exists())
            self.assertFalse((salida/'.git').exists())
            with self.assertRaises(FileExistsError):base.exportar(repo,'HEAD',salida)
