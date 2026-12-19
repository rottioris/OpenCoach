"""Servidor estático local con lista de archivos permitidos y origen estable."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import webbrowser, sys, re

ROOT=Path(__file__).resolve().parents[1]/'frontend/dist'
TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css',
       '.svg':'image/svg+xml','.webmanifest':'application/manifest+json','.png':'image/png','.zip':'application/zip'}
def serve(root,port):
    class Web(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def do_GET(self):
            if self.headers.get('Host')!='127.0.0.1:'+str(self.server.server_port):
                return self.send_error(403)
            name='index.html' if self.path=='/' else self.path[1:]
            if name=='fuentes.zip':
                archive=root.parents[1]/'entregas/fuentes.zip'
                if not archive.is_file():return self.send_error(404)
                self.send_response(200)
                self.send_header('Content-Type','application/zip')
                self.send_header('Content-Length',str(archive.stat().st_size))
                self.end_headers()
                self.wfile.write(archive.read_bytes())
                return
            if not re.fullmatch(r'index\.html|sw\.js|icon(?:\.svg|192\.png|512\.png)|app\.webmanifest|assets/[\w-]+\.(?:js|css)',name):
                return self.send_error(404)
            path=(root/name).resolve()
            if not path.is_relative_to(root.resolve()) or not path.is_file():
                return self.send_error(404)
            data=path.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type',TYPES[path.suffix])
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-cache')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; object-src 'none'; frame-ancestors 'none'; style-src 'self' 'unsafe-inline'; connect-src 'self' https: http://127.0.0.1:* http://localhost:*; base-uri 'none'")
            self.end_headers()
            self.wfile.write(data)
    return ThreadingHTTPServer(('127.0.0.1',port),Web)

if __name__=='__main__':
    if not (ROOT/'index.html').is_file():
        sys.exit('Falta la web. Usa el paquete de tu sistema o compila según README.md.')
    try:
        server=serve(ROOT,47835)
    except OSError:
        sys.exit('Puerto local 47835 ocupado. Revisa si ya abriste OpenCoach.')
    with server:
        url='http://127.0.0.1:47835/'
        print(url,' · Cierra esta ventana o usa Ctrl+C para detener el servidor.',flush=True)
        if '--sin-abrir' not in sys.argv:
            webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
