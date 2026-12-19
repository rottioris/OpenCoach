"""Una petición por proceso autónomo. Sin captura de contexto, red ni entorno del editor."""
import os, sys, shutil, msvcrt, subprocess, json, re
from pathlib import Path

modules=Path(__file__).resolve().parent/'node_modules'
node=shutil.which('node')
allowed={'memory_save':'content','memory_recall':'query'}

def run(request,store):
    if store not in {'test','negative','notes'}: raise ValueError
    home=Path(os.environ['LOCALAPPDATA'])/'OpenCoach'/'MemoriaDesarrollo'/store
    home.mkdir(exist_ok=True,parents=True)
    db=home/'standalone.json'
    env=dict(SystemRoot=os.environ['SystemRoot'],HOME=str(home),USERPROFILE=str(home),
             AGENTMEMORY_ENV_FILE=str(home/'unused.env'),AGENTMEMORY_DATA_DIR=str(home),
             STANDALONE_PERSIST_PATH=str(db))
    args=[node,'--permission','--allow-fs-read='+str(modules),'--allow-fs-read='+str(home),
          '--allow-fs-write='+str(home),str(modules/'@agentmemory/agentmemory/dist/standalone.mjs')]
    if int(subprocess.check_output([node,'-p','process.versions.node.split(".")[0]'],env=env))<26:
        raise ValueError
    with (home/'writer.lock').open('a+b') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_LOCK,1)
        if db.exists() and not isinstance(json.loads(db.read_bytes()),dict): raise ValueError
        out=subprocess.run(args,input=json.dumps(request).encode()+b'\n',cwd=home,env=env,
                           capture_output=True,timeout=12,check=True)
        result=json.loads(out.stdout)['result']
        if b'Persist failed' in out.stderr: raise OSError
        return result

def reply(req,store):
    method=req['method']
    if method=='ping': return {}
    if method=='tools/call':
        params=req['params']
        field=allowed[params['name']]
        content=params['arguments'][field]
        if not isinstance(content,str) or not 1<=len(content)<=1000 or re.search(
            r'(:\\|/Users/|/home/|@|[\r\n]|sk-|bearer |api.key|password|paciente:)',content,re.I): raise ValueError
        req={**req,'params':{'name':params['name'],'arguments':{field:content}}}
    elif method not in {'initialize','tools/list'}: raise ValueError
    result=run(req,store)
    if method=='tools/list':
        result['tools']=[t for t in result['tools'] if t['name'] in allowed]
        for tool in result['tools']:
            field=allowed[tool['name']]
            tool['description']='OpenCoach. Solo notas técnicas públicas explícitas, sin datos personales.'
            tool['inputSchema']=dict(type='object',required=[field],properties={field:dict(type='string',maxLength=1000)})
    return result

if __name__=='__main__':
    for line in sys.stdin.buffer:
        msg={'jsonrpc':'2.0','id':None}
        try:
            req=json.loads(line)
            if 'id' not in req: continue
            msg['id']=req['id']
            msg['result']=reply(req,sys.argv[1] if len(sys.argv)>1 else 'notes')
        except Exception:
            msg['error']=dict(code=-32603,message='Memoria no disponible o entrada no permitida')
        print(json.dumps(msg),flush=True)
