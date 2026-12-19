import json, subprocess, unittest, tomllib
from pathlib import Path

root = Path(__file__).resolve().parents[1]

class Continuidad(unittest.TestCase):
    def test_perfiles(self):
        perfiles=list(root.glob('.codex/agents/*.toml'))
        self.assertEqual(len(perfiles),8)
        for p in perfiles:
            cfg=tomllib.loads(p.read_text('utf8'))
            self.assertIn(cfg['developer_instructions'],(root/'.opencode/agents'/f'{p.stem}.md').read_text('utf8'))

    def test_privado(self):
        if not (root/'.git').is_dir():
            self.skipTest('Exportación sin repositorio')
        for path in ['OpenCoach_Inicio_v6.txt','.codex/config.toml','archives/demo.ocbackup','openGym-src/LICENSE','a.jks','.env']:
            self.assertEqual(subprocess.run(['git','check-ignore','--no-index','-q',path],cwd=root).returncode,0,path)

    def test_retomar(self):
        for doc in ['AGENTS.md','RETOMAR.md','MANTENIMIENTO.md']:
            self.assertIn('docs/PRUEBAS_MEMORIA.md',(root/doc).read_text('utf8'))
        for doc in ['docs/DECISIONES.md','docs/PRUEBAS_MEMORIA.md','ESTADO.md']:
            self.assertTrue((root/doc).stat().st_size)
        self.assertIn('py -3 -B -m unittest discover -s tests -v',(root/'ESTADO.md').read_text('utf8'))
