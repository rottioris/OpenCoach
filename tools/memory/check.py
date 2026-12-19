"""Test de dos procesos lectores, sin transmitir el valor de prueba al lector."""
from pathlib import Path
import secrets, subprocess, sys, json

bridge = Path(__file__).with_name('bridge.py')
def rpc(store, name, **arguments):
    request = dict(id=1,jsonrpc="2.0",method="tools/call",params=dict(name=name,arguments=arguments))
    result=subprocess.run([sys.executable,'-B',str(bridge),store],input=json.dumps(request)+'\n',text=True,capture_output=True,timeout=25,check=True)
    response=json.loads(result.stdout)['result']
    assert not response.get('isError')
    return response['content'][0]['text']

if __name__=='__main__':
    key,value=secrets.token_hex(16),secrets.token_hex(18)
    rpc('test','memory_save',content=key+' '+value)
    assert value in rpc('test','memory_recall',query=key)
    assert value not in rpc('negative','memory_recall',query=key)
    print('OK reinicio, coincidencia y aislamiento')
