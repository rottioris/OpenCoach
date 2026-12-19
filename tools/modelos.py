"""Consulta voluntaria de un catálogo compatible. Sin prompts, redirecciones ni impresión de claves."""
import json,os,sys,urllib.parse,urllib.request,urllib.error

def destino(base):
    u=urllib.parse.urlsplit(base)
    if not u.hostname or u.username is not None or u.password is not None or u.query or u.fragment:
        raise ValueError
    local=u.hostname in ('localhost','127.0.0.1','::1')
    if u.scheme!='https' and not (local and u.scheme=='http'):
        raise ValueError
    if not u.path.rstrip('/').endswith('/v1'):
        raise ValueError
    return base.rstrip('/')+'/models'

class SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def main():
    key=os.environ.get('FREELLM_API_KEY','')
    if not key: sys.exit('Falta FREELLM_API_KEY en la sesión.')
    try:
        url=destino(os.environ.get('FREELLM_BASE_URL',''))
        req=urllib.request.Request(url,headers={'Authorization':'Bearer '+key})
        with urllib.request.build_opener(SinRedireccion).open(req,timeout=12) as res:
            payload=json.loads(res.read(4_000_000))
        ids=sorted({x['id'] for x in payload['data'] if isinstance(x.get('id'),str) and x['id']})
        print(json.dumps([x for x in ids if key not in x],ensure_ascii=True,indent=2))
        if not ids: sys.exit('Catálogo vacío.')
    except urllib.error.HTTPError as err:
        sys.exit('HTTP '+str(err.code)+'. Revisa ruta, autorización y cuota.')
    except (ValueError,KeyError,TypeError,AttributeError,OSError):
        sys.exit('Revisa URL base /v1, red, TLS y formato del catálogo.')
if __name__=='__main__': main()
