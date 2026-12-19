"""OpenCode 2 en un perfil aislado con FreeLLMAPI. Clave temporal, sin argumentos secretos."""
import getpass, http.client, json, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
URL='http://127.0.0.1:3001/v1'
def safe(name):
    return isinstance(name,str) and re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_./:-]{0,149}',name) and not re.search(r'(?:freellmapi-|sk-)[a-zA-Z0-9_-]{16,}',name,re.I)

def parse_catalog(result,key):
    ids=[item.get('id') for item in result['data'] if isinstance(item,dict)]
    return list(dict.fromkeys(i for i in ids if safe(i) and key not in i))[:2000]

def config(ids,selected):
    if selected not in ids or not all(safe(i) for i in ids):raise ValueError
    spec={'name':'FreeLLMAPI local','env':['FREELLM_API_KEY'],
          'package':'@opencode/ai/providers/openai-compatible','settings':{'baseURL':URL},
          'models':{i:{'name':i} for i in ids}}
    return {'providers':{'freellmapi':spec},'model':'freellmapi/'+selected}

def catalog(key):
    conn=http.client.HTTPConnection('127.0.0.1',3001,timeout=12)
    try:
        conn.request('GET','/v1/models',headers={'Authorization':'Bearer '+key})
        res=conn.getresponse()
        if res.status!=200:raise SystemExit('FreeLLMAPI HTTP '+str(res.status)+'. Revisa la clave local y el router.')
        ids=parse_catalog(json.loads(res.read(4_000_000)),key)
        if not ids:raise ValueError
        return ids
    finally:conn.close()

def environment(folder):
    env={k:os.environ[k] for k in ('SystemRoot','WINDIR','COMSPEC','TEMP','TMP','PATH','PATHEXT','USERPROFILE','LOCALAPPDATA','APPDATA','TERM','COLORTERM','WT_SESSION','LANG') if k in os.environ}
    for name in ('CONFIG_HOME','STATE_HOME','DATA_HOME','CACHE_HOME'):
        env['XDG_'+name]=str(folder/name)
    env.update(OPENCODE_DISABLE_AUTOUPDATE='true',OPENCODE_DISABLE_MODELS_FETCH='true')
    return env

def launch(test=False):
    exe=Path(shutil.which('opencode.cmd') or '').parent/'node_modules/@opencode/cli/bin/opencode.exe'
    if not exe.is_file():raise SystemExit('OpenCode 2 de npm no se encontró.')
    home=Path(os.environ['LOCALAPPDATA'])/'OpenCoach'/('PruebaOpenCode' if test else 'TerminalOpenCode')
    env=environment(home)
    if test:
        ids=['prueba-local']
        selected=ids[0]
        key='credencial-ficticia'
    else:
        if not sys.stdin.isatty():raise SystemExit('Abre este iniciador en tu terminal.')
        print('OpenCode · FreeLLMAPI local. Solo para mantenimiento posterior a la aceptación.')
        print('El router puede reenviar la conversación. No incluyas documentos privados o expedientes.')
        key=getpass.getpass('Clave NUEVA de FreeLLMAPI (oculta, solo esta sesión): ').strip()
        if not key or not key.isascii() or not key.isprintable():raise ValueError
        ids=catalog(key)
        print('Modelos anunciados. Verifica que el modelo admita herramientas y no tenga coste.')
        for n,i in enumerate(ids,1):print(n,i)
        idx=int(input('Número del modelo: '))
        if not 1<=idx<=len(ids):raise ValueError
        selected=ids[idx-1]
    settings=Path(env['XDG_CONFIG_HOME'])/'opencode'/'opencode.json'
    settings.parent.mkdir(parents=True,exist_ok=True)
    settings.write_text(json.dumps(config(ids,selected),indent=2),encoding='utf8')
    env['FREELLM_API_KEY']=key
    if test:
        result=subprocess.run([exe,'models','--standalone'],cwd=ROOT,env=env,capture_output=True,timeout=55)
        detected=b'freellmapi/prueba-local' in result.stdout
        print('CLI detecta proveedor y modelo sintéticos:',detected)
        if not detected:raise SystemExit(1)
    else:
        raise SystemExit(subprocess.call([exe,'--standalone'],cwd=ROOT,env=env))

if __name__=='__main__':
    try:launch('--test' in sys.argv)
    except (ValueError,KeyError,TypeError,OSError,http.client.HTTPException,subprocess.SubprocessError):
        sys.exit('No se pudo iniciar. Revisa que FreeLLMAPI esté activo en 127.0.0.1:3001, la clave y el modelo.')
    except KeyboardInterrupt:sys.exit('Inicio cancelado.')
