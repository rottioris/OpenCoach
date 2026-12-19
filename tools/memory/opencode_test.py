"""Diagnóstico sin claves ni llamadas a proveedores. Solo estado del cliente."""
import os, shutil, subprocess, json
from pathlib import Path
home=Path(os.environ['LOCALAPPDATA'])/'OpenCoach'/'MemoriaDesarrollo'/'open-code-test'
home.mkdir(parents=True,exist_ok=True)
exe=Path(shutil.which('opencode.cmd')).parent/'node_modules/@opencode/cli/bin/opencode.exe'
env={k:os.environ[k] for k in ['SystemRoot','TEMP','TMP','PATH','PATHEXT','LOCALAPPDATA','COMSPEC']}
env.update(USERPROFILE=str(home),APPDATA=str(home/'app'),HOME=str(home),OPENCODE_DISABLE_AUTOUPDATE='true',OPENCODE_DISABLE_MODELS_FETCH='true')
for key in ['DATA_HOME','CACHE_HOME','CONFIG_HOME','STATE_HOME']:
    env['XDG_'+key]=str(home/key)
def run(*args):
    return subprocess.run([exe,*args,'--standalone'],env=env,capture_output=True,timeout=35)
if __name__=='__main__':
    conf=json.loads(run('debug','config').stdout)
    print('Configuración leída',any('opencoach' in x.get('info',{}).get('mcp',{}).get('servers',{}) for x in conf))
    status=run('mcp','list')
    print('MCP detectado',b'opencoach' in status.stdout,'conectado',b'connected' in status.stdout,'sin servidores',b'No MCP' in status.stdout)
    if not b'connected' in status.stdout:raise SystemExit(1)
