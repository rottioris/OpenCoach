import urllib.request, subprocess, shutil, time, os, socket
from local_model import prepare,command,ROOT

model=prepare()
with socket.socket() as check:
    check.bind(('127.0.0.1',47902))
with subprocess.Popen(command(model),cwd=ROOT,env={k:os.environ[k] for k in ['SystemRoot','TEMP','USERPROFILE']},creationflags=subprocess.CREATE_NO_WINDOW) as process:
    try:
        for _ in range(40):
            if process.poll() is not None: raise SystemExit('Servidor no disponible')
            try:
                with urllib.request.urlopen('http://127.0.0.1:47902/health',timeout=2) as response:
                    if response.status==200:break
            except OSError:time.sleep(.5)
        else: raise SystemExit('Modelo sin iniciar')
        subprocess.run([shutil.which('node'),'frontend/tests/coach.mjs','--real'],check=True)
    finally:
        process.terminate()
        process.wait(timeout=10)
