"""Obtiene código fuente de openGym sin ejecutar el proyecto, publicar o importar sus medios."""
from pathlib import Path
import subprocess, tempfile, shutil
ROOT = Path(__file__).resolve().parents[1]
URL='https://github.com/RobbertSC/openGym.git'
SHA='b6cfe2bbd3f099523ffbf2677438864e9a09a06f'
def permitido(p):
    partes=p.split('/')
    if any(not x or x.startswith('.') or x.endswith((' ','.')) or x.split('.')[0].upper() in {'CON','AUX','NUL','PRN'} or any(ord(c)<32 or c in ':*?<>|"\\' for c in x) for x in partes):
        return False
    if p in ('LICENSE','NOTICE.md','package.json','package-lock.json'): return True
    if partes[0] not in ('frontend','api','scripts','catalogue'): return False
    if any(x.lower() in {'media','assets','images','animations','skills','node_modules','data','build','dist'} for x in partes):return False
    if partes[-1].lower() in {'agents.md','skill.md','claude.md','gemini.md'}:return False
    return Path(p).suffix.lower() in {'.js','.jsx','.ts','.tsx','.mjs','.cjs','.java','.kt','.css','.json','.html','.xml','.gradle','.kts','.properties','.swift','.sql','.sh','.bat','.py','.md','.webmanifest','.txt'} or partes[-1]=='gradlew'
def git(repo,*args):
    return subprocess.check_output(['git','-c','core.autocrlf=false','-C',str(repo),*args])
def exportar(repo,rev,salida):
    if salida.exists(): raise FileExistsError(salida)
    datos=git(repo,'ls-tree','-rz',rev)
    nombres=[]; unicos=set()
    for entrada in datos.split(b'\0'):
        if not entrada: continue
        meta,p=entrada.decode().split('\t',1)
        if meta.split()[0] not in {'100644','100755'} or not permitido(p):continue
        if p.casefold() in unicos:raise ValueError('Ruta duplicada en Windows')
        unicos.add(p.casefold());nombres.append(p)
    if not {'LICENSE','NOTICE.md','frontend/package.json'}<=set(nombres):raise ValueError('Estructura no reconocida')
    with tempfile.TemporaryDirectory(dir=salida.parent) as tmp:
        stage=Path(tmp)/'fuentes';stage.mkdir()
        git(repo,'read-tree',rev)
        subprocess.run(['git','-c','core.autocrlf=false','-C',str(repo),'checkout-index','-z','--stdin','--prefix='+stage.as_posix()+'/'],input=('\0'.join(nombres)+'\0').encode(),check=True)
        if not all((stage/p).is_file() for p in nombres):raise ValueError('Copia incompleta')
        if salida.exists():raise FileExistsError(salida)
        stage.rename(salida)
    return len(nombres)
def main():
    salida=ROOT/'openGym-src'
    if salida.exists():raise SystemExit('openGym-src ya existe. Se conserva tal cual.')
    if not shutil.which('git'):raise SystemExit('Falta Git.')
    with tempfile.TemporaryDirectory() as tmp:
        repo=Path(tmp)
        git(repo,'init','-q')
        git(repo,'config','remote.origin.url',URL)
        git(repo,'config','remote.origin.promisor','true')
        git(repo,'config','remote.origin.partialclonefilter','blob:none')
        git(repo,'fetch','--filter=blob:none','--depth=1','--no-tags','origin',SHA)
        if git(repo,'rev-parse','FETCH_HEAD').decode().strip()!=SHA:raise ValueError('Revisión inesperada')
        print('Archivos seleccionados:',exportar(repo,SHA,salida))
    print('Base aislada en openGym-src. Revisar scripts, medios, dependencias y licencias antes de compilar.')
if __name__=='__main__': main()
