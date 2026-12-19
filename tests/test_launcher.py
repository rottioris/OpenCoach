from pathlib import Path
import unittest, threading, urllib.request, urllib.error
from tools.launcher import serve
class Arranque(unittest.TestCase):
    def test_aislamiento(self):
        root=Path(__file__).resolve().parents[1]/'frontend/dist'
        if not (root/'index.html').exists():self.skipTest('Requiere build')
        with serve(root,0) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                url='http://127.0.0.1:'+str(server.server_port)
                with urllib.request.urlopen(url) as r:
                    self.assertIn(b'OpenCoach',r.read())
                for item in ['/../AGENTS.md','/.env','/assets/','/OpenCoach_Inicio_v6.txt','/assets/../index.html']:
                    with self.assertRaises(urllib.error.HTTPError) as exc:
                        urllib.request.urlopen(url+item)
                    exc.exception.close()
            finally:
                server.shutdown()
                thread.join()
