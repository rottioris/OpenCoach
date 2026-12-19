"""Dos procesos Codex app-server aislados sin turno de inferencia."""
import subprocess as sp, json, secrets, os, shutil
from pathlib import Path
from check import bridge
base=Path(os.environ['LOCALAPPDATA'])/'OpenCoach'/'MemoriaDesarrollo'
def client(name,args):
    home=base/('codex-'+secrets.token_hex(4))
    home.mkdir()
    config='[mcp_servers.opencoach]\ncommand="py"\nargs=["-3","-B",'+json.dumps(str(bridge))+',"test"]\n'
    (home/'config.toml').write_text(config,encoding='utf8')
    env={k:os.environ[k] for k in ['USERPROFILE','LOCALAPPDATA','PATH','SystemRoot','TEMP','APPDATA']}
    env.update(CODEX_HOME=str(home))
    with sp.Popen([shutil.which('codex'),'app-server'],cwd=home,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL,env=env) as proc:
        def send(method,params,i=1):
            payload=dict(jsonrpc='2.0',method=method,params=params)
            if i:payload.update(id=i)
            proc.stdin.write(json.dumps(payload).encode()+b'\n')
            proc.stdin.flush()
            if not i:return
            for line in proc.stdout:
                msg=json.loads(line)
                if msg.get('id')==i:
                    if 'error' in msg:raise ValueError(method,msg['error']['code'])
                    return msg['result']
            raise EOFError
        try:
            send('initialize',dict(clientInfo=dict(name='oc-test',title='OC test',version='1'),capabilities=dict(experimentalApi=True)))
            send('initialized',{},0)
            thread=send('thread/start',dict(ephemeral=True,approvalPolicy='never',sandbox='read-only'),2)['thread']['id']
            state=send('mcpServerStatus/list',{},3)
            print('MCP anunciado',name in str(state),flush=True)
            return send('mcpServer/tool/call',dict(threadId=thread,server='opencoach',tool=name,arguments=args),4)
        finally:
            proc.stdin.close()
            try:proc.wait(timeout=4)
            except sp.TimeoutExpired:proc.terminate()
if __name__=='__main__':
    k,v=secrets.token_hex(16),secrets.token_hex(18)
    client('memory_save',dict(content=k+' '+v))
    assert v in str(client('memory_recall',dict(query=k)))
    print('OK Codex nuevo proceso sin historial')
