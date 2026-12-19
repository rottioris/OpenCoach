"""Lee archivos normales de un directorio local y genera JSON. No altera originales."""
from pathlib import Path
import os,json,hashlib,sys,stat

def inventario(root):
    if not root.is_dir(): raise ValueError('Carpeta inexistente')
    rows=[]; errores=[]; grupos={}
    def fallo(e): errores.append(str(e.filename))
    def enlace(p):
        return p.is_symlink() or bool(getattr(p.lstat(),'st_file_attributes',0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    if enlace(root): raise ValueError('Selecciona una carpeta física')
    for base,dirs,files in os.walk(root,onerror=fallo,followlinks=False):
        for name in dirs.copy():
            p=Path(base)/name
            try:
                if enlace(p): dirs.remove(name); errores.append(str(p.relative_to(root)))
            except OSError: dirs.remove(name); errores.append(str(p.relative_to(root)))
        for name in files:
            p=Path(base)/name; rel=str(p.relative_to(root))
            try:
                if enlace(p) or not p.is_file(): errores.append(rel); continue
                before=p.stat()
                with p.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
                after=p.stat()
                if before.st_size!=after.st_size or before.st_mtime_ns!=after.st_mtime_ns:
                    errores.append(rel);continue
                rows.append(dict(path=rel,bytes=before.st_size,sha256=digest))
                grupos.setdefault(digest,[]).append(rel)
            except OSError: errores.append(rel)
    return dict(total=len(rows),bytes=sum(r['bytes'] for r in rows),pdf=sum(r['path'].lower().endswith('.pdf') for r in rows),duplicados=[v for v in grupos.values() if len(v)>1],omitidos=errores,archivos=rows)
if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit('Indica carpeta local')
    print(json.dumps(inventario(Path(sys.argv[1])),ensure_ascii=True,indent=2))
