"""Comprueba el paquete PC y construye desde fuentes sin herramientas de IA."""
import subprocess,sys,tempfile,zipfile,threading,urllib.request,hashlib
from pathlib import Path

root=Path(__file__).resolve().parents[1]
folder=Path(tempfile.mkdtemp(dir=root/'.local',prefix='install-'))
print('Copia limpia',folder.name,flush=True)
for name,dest in [('OpenCoach-Windows.zip','pc'),('fuentes.zip','src')]:
    with zipfile.ZipFile(root/'entregas'/name) as z:
        for n in z.namelist():
            assert not any(p in n.split('/') for p in ('openGym-src','.local','node_modules','.git','privado'))
        z.extractall(folder/dest)
pc=folder/'pc'
sys.path.insert(0,str(pc/'tools'))
import launcher
assert launcher.ROOT==pc/'frontend/dist'
with launcher.serve(launcher.ROOT,0) as server:
    worker=threading.Thread(target=server.serve_forever,daemon=True)
    worker.start()
    try:
        for name in ['/','/fuentes.zip','/app.webmanifest','/icon512.png','/sw.js']:
            with urllib.request.urlopen('http://127.0.0.1:'+str(server.server_port)+name) as response:
                assert response.status==200 and response.read(12)
    finally:
        server.shutdown()
        worker.join()
print('PC sin editores ni módulos de desarrollo OK',flush=True)
client=folder/'src/frontend'
subprocess.run(['npm.cmd','ci','--ignore-scripts','--no-fund','--no-audit','--offline'],check=True,cwd=client)
subprocess.run(['npm.cmd','run','build'],check=True,cwd=client)
for p in launcher.ROOT.rglob('*'):
    if p.is_file():
        assert p.read_bytes()==(client/'dist'/p.relative_to(launcher.ROOT)).read_bytes(),p.name
print('Build idéntico a distribución',flush=True)
(client.parent/'.local').mkdir(exist_ok=True)
subprocess.run(['node','tests/journey.mjs',str(launcher.ROOT)],check=True,cwd=client)
