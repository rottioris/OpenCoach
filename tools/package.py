"""Empaque determinista de archivos versionados. Sin credenciales ni acceso a Internet."""
import hashlib, io, json, re, subprocess, zipfile, sys
from pathlib import Path, PurePosixPath

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'entregas'
DIRS={'docs','frontend','tools','tests','fuentes','.agents','.opencode','.codex'}
FILES={'.gitignore','.gitattributes','LICENSE','INICIO.txt','opencode.example.json','ACEPTACION.json',
       'OpenCode-FreeLLMAPI.cmd','Biblioteca.cmd','Ciencia.cmd','Modelo.cmd','OpenCoach.cmd','THIRD_PARTY_NOTICES',
       'OpenCoach.sh','Biblioteca.sh','Ciencia.sh','Modelo.sh'}
EXT={'.md','.js','.jsx','.mjs','.py','.json','.xml','.css','.html','.webmanifest','.svg','.java',
     '.properties','.gradle','.bat','.sh','.tsv','.toml'}
def approved(name):
    p=PurePosixPath(name)
    if not p.parts or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:return False
    if any(x.lower() in {'private','privado','personal','biblioteca','media','node_modules','build','dist','.local','.git','data','backups'} for x in p.parts):return False
    if p.name.startswith('.env') or p.name.lower() in {'origen.json','estado.json','config.toml','opencode.json','local.properties'}:return False
    if len(p.parts)==1:return name in FILES or p.suffix=='.md'
    return p.parts[0] in DIRS and (p.suffix in EXT or p.name=='LICENSE' or name in {
        'frontend/public/icon192.png','frontend/public/icon512.png','docs/INVESTIGAR_GITHUB.txt',
        'tools/library-requirements.txt','tools/library-requirements-linux.txt'})
def bundle(files):
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            info=zipfile.ZipInfo(name,date_time=(2026,12,19,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,files[name])
    return output.getvalue()

def gather():
    files={}
    raw=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT)
    for name in raw.decode().strip('\0').split('\0'):
        path=ROOT/name
        if not approved(name) or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise ValueError('Revisar '+name)
        data=path.read_bytes()
        if re.search(rb'(?i)([A-Z]:[\\/]Users[\\/]|-----BEGIN (?:RSA |EC )?PRIVATE KEY-----|sk-[A-Za-z0-9]{35,})',data):
            raise ValueError('Posible contenido privado en '+name)
        files[name]=data
    return files

def web():
    dist=ROOT/'frontend/dist'
    files={p.relative_to(dist).as_posix():p.read_bytes() for p in dist.rglob('*') if p.is_file()}
    for name,data in files.items():
        if not re.fullmatch(r'index\.html|sw\.js|icon(?:\.svg|192\.png|512\.png)|app\.webmanifest|assets/[\w-]+\.(?:js|css)',name):
            raise ValueError(name)
        if re.search(rb'(?i)(gymvisual|catalogue/media|exercise-media|umami|[a-z]:[\\/]Users[\\/]|\.gguf|agentmemory)',data):
            raise ValueError('Contenido ajeno en '+name)
    if not {'index.html','sw.js','app.webmanifest'}<=files.keys():raise ValueError('Falta compilar la web')
    return files
def build():
    src=gather()
    assets=web()
    artifacts={'fuentes.zip':bundle(src)}
    common={k:src[k] for k in ['LICENSE','NOTICE.md','THIRD_PARTY_NOTICES','README.md','README_LINUX.md']}
    artifacts['OpenCoach-web.zip']=bundle({**assets,**common,'fuentes.zip':artifacts['fuentes.zip']})
    pc={name:data for name,data in src.items() if (name.endswith(('.cmd','.sh')) and name!='OpenCode-FreeLLMAPI.cmd') or name.startswith(('tools/library','tools/science','docs/usuarios/')) or name in {'tools/local_model.py','tools/launcher.py','tools/platform_support.py','docs/soporte.md','docs/CIENCIA.md','docs/BIBLIOTECA.md','docs/APK.md','docs/PRUEBAS.md','docs/ARQUITECTURA.md','docs/RECURSOS.md','SECURITY.md'}}
    artifacts['OpenCoach-Windows.zip']=bundle({**common,**pc,**{'frontend/dist/'+k:v for k,v in assets.items()},'entregas/fuentes.zip':artifacts['fuentes.zip']})
    for mode,name in [('debug','app-debug.apk'),('release','app-release-unsigned.apk')]:
        apk=ROOT/'frontend/android/app/build/outputs/apk'/mode/name
        with zipfile.ZipFile(apk) as z:
            for key,data in assets.items():
                if z.read('assets/public/'+key)!=data:raise ValueError('APK desactualizada')
        artifacts[name]=apk.read_bytes()
    TARGET.mkdir(exist_ok=True)
    hashes=[]
    for name,data in artifacts.items():
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if z.testzip() is not None:raise ValueError('ZIP dañado')
            print(name,len(z.namelist()),'entradas',len(data),'bytes')
        (TARGET/name).write_bytes(data)
        hashes.append(hashlib.sha256(data).hexdigest()+'  '+name)
    (TARGET/'SHA256SUMS.txt').write_text('\n'.join(hashes)+'\n',encoding='ascii')
if __name__=='__main__':build()
