"""Modelo opcional para Windows x64. No inicia procesos en segundo plano."""
import hashlib, urllib.request, zipfile, subprocess, os, sys, shutil
from pathlib import Path

WINDOWS = os.name == 'nt'
ROOT=Path(__file__).resolve().parents[1]/'.local'/'model'
FILES=[
 ('https://github.com/ggml-org/llama.cpp/releases/download/b13516/llama-b13516-bin-win-cpu-x64.zip','a8aa31500ff71da837b6ce96bdebccb782f6b4cded65f0f2c5008ad196cc288e'),
 ('https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf','74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db')]
def installed(url,digest,install):
    p=ROOT/url.rsplit('/',1)[1]
    if install and not p.exists():
        print('Descargando',p.name,flush=True)
        with urllib.request.urlopen(url,timeout=120) as r,p.with_suffix('.part').open('xb') as w:
            if not r.geturl().startswith('https://'): raise ValueError
            shutil.copyfileobj(r,w)
        p.with_suffix('.part').rename(p)
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError
    return p

def prepare(install=False):
    if not WINDOWS:
        raise ValueError('El motor local descargable solo está verificado para Windows x64. En Linux usa Ollama o un servidor compatible.')
    ROOT.mkdir(exist_ok=True,parents=True)
    archive=installed(*FILES[0],install)
    with zipfile.ZipFile(archive) as z:
        for file in z.namelist():
            name=Path(file).name
            optional=install and name=='llama-completion.exe'
            if name!='llama-server.exe' and not optional and not name.endswith('.dll'):continue
            target=ROOT/name
            if install and not target.exists():target.write_bytes(z.read(file))
            if target.read_bytes()!=z.read(file):raise ValueError
    return installed(*FILES[1],install)

def program(name):
    return ROOT/(name+'.exe' if os.name=='nt' else name)

def command(model):
    return [str(program('llama-server')),'-m',str(model),'--host','127.0.0.1','--port','47902','--alias','qwen-local','-t','3','-c','2048','-np','1','--no-webui','--offline','--no-agent','--cors-origins','http://127.0.0.1:47835','--no-cors-credentials','--no-warmup','--log-disable']
if __name__=='__main__':
    try:
        install='--preparar' in sys.argv
        model=prepare(install)
        if install:print('Motor y modelo verificados.')
        else:
            print('Modelo local en http://127.0.0.1:47902/v1 · Ctrl+C para detener.',flush=True)
            sys.path.insert(0,str(Path(__file__).resolve().parent))
            import platform_support as platform
            sys.exit(subprocess.call(command(model),cwd=ROOT,env=platform.worker_env()))
    except (OSError,ValueError) as e:sys.exit('Revisar archivos, integridad o red. '+type(e).__name__)
