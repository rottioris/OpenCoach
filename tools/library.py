"""Biblioteca local. SQLite y Tesseract nunca necesitan una clave de proveedor."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import time

if __package__:
    from . import platform_support as platform
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import platform_support as platform

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT/'.local/library'
VERSION = 'pdfium-5.15.2+tesserocr-2.13.0-es-en-v1'
SCHEMA = '''
pragma secure_delete=on;
create table if not exists files(path text primary key, sha text, size integer, modified integer);
create index if not exists by_sha on files(sha);
create table if not exists docs(sha text primary key, version text, total integer, error integer);
create table if not exists pages(sha text, page integer, label text, method text, quality integer,
                                unique(sha,page));
create virtual table if not exists terms using fts5(body, tokenize='unicode61 remove_diacritics 2');
insert into terms(terms, rank) values('secure-delete', 1);
'''
GLOSSARY = [('hombro','shoulder'), ('cadera','hip'), ('tobillo','ankle'), ('rodilla','knee'),
            ('movilidad','mobility'), ('fuerza','strength'), ('movimiento','movement'),
            ('dolor','pain'), ('espalda','back'), ('codo','elbow'), ('muñeca','wrist')]
CLIPS = {'.mp4','.mp3','.avi','.mov','.mkv','.wmv','.flac','.wav','.webm','.m4a'}
ARCHIVES = {'.zip','.7z','.rar','.tar','.gz','.bz2','.xz'}


def available():
    return all((ENGINE/item).exists() for item in ['deps/pypdfium2', 'deps/tesserocr',
                                                   'deps/PIL','eng.traineddata','spa.traineddata'])


def worker_command(job):
    file = ROOT/('tests/test_library_fixtures.py' if job == 'fixtures' else 'tools/library_worker.py')
    return platform.worker_python(ROOT) + ['-I','-B',str(file)]


def read_pdf(path, page, preview=False):
    packet = json.dumps(dict(path=str(path), page=page, preview=preview)).encode('ascii')
    try:
        result = subprocess.run(worker_command('read'), input=packet, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, timeout=100 if path.suffix.lower()=='.mp4' else 45,
                                env=platform.worker_env(), creationflags=platform.CREATE_NO_WINDOW, check=True)
        data = json.loads(result.stdout)
        if data.get('error') or not data.get('rows'):
            raise ValueError()
        return data
    except (subprocess.SubprocessError, ValueError, OSError) as exc:
        raise ValueError('PDF protegido, dañado o fuera de límites. Revisa el lector instalado.') from exc


def link(path):
    if path.is_symlink():
        return True
    return bool(getattr(path.lstat(),'st_file_attributes',0)
                & getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0))


def physical(path):
    return not str(path.absolute()).startswith('\\\\') and not any(link(p) for p in [path,*path.parents])


def overlaps(a,b):
    return a.is_relative_to(b) or b.is_relative_to(a)


def check_roots(folder, data):
    if not physical(folder) or not folder.is_dir() or any(overlaps(first.resolve(),second.resolve())
        for first,second in ((folder,ROOT),(data,ROOT),(folder,data))):
        raise ValueError('Selecciona carpetas locales físicas y separadas del proyecto y del índice.')
    return True


def digest(path, stop=None):
    h = sha256()
    with path.open('rb') as file:
        while part := file.read(1024*1024):
            if stop and stop.is_set():
                raise InterruptedError()
            h.update(part)
    return h.hexdigest()


def walk(folder, errors):
    for base, dirs, files in os.walk(folder,followlinks=False,onerror=lambda _:errors.append(True)):
        for name in list(dirs):
            try:
                if not link(Path(base)/name):
                    continue
            except OSError:
                pass
            dirs.remove(name)
            errors.append(True)
        for name in files:
            yield Path(base)/name


def query(text):
    terms = re.findall(r'\w+',text.casefold()[:200])[:8]
    result = []
    for term in terms:
        pair = next((pair for pair in GLOSSARY if term in pair), (term,))
        result.append('('+' OR '.join('"'+word+'"' for word in pair)+')')
    return ' AND '.join(result)


def paused(stop):
    if stop and stop.is_set():
        raise InterruptedError()


class Library:
    def __init__(self, data, readonly=False):
        self.data = data.resolve()
        if overlaps(self.data,ROOT):
            raise ValueError('El índice debe quedar fuera del proyecto.')
        if not readonly:
            data.mkdir(exist_ok=True,parents=True)
        file = data/'biblioteca.sqlite'
        if not physical(data) or (file.exists() and link(file)):
            raise ValueError('Directorio privado no válido.')
        self.db = sqlite3.connect(file.as_uri()+'?mode=ro',uri=True) if readonly else sqlite3.connect(file)
        self.db.row_factory = sqlite3.Row
        self.db.execute('pragma temp_store=memory')
        if not readonly:
            self.db.executescript(SCHEMA)

    def __enter__(self):
        return self

    def __exit__(self,*args):
        self.db.close()

    def count(self):
        return self.db.execute('select count(*) from pages').fetchone()[0]

    def _forget(self, sha):
        self.db.execute('delete from terms where rowid in (select rowid from pages where sha=?)',(sha,))
        self.db.execute('delete from pages where sha=?',(sha,))
        self.db.execute('delete from docs where sha=?',(sha,))

    def remove(self, sha):
        with self.db:
            self._forget(sha)
            self.db.execute('delete from files where sha=?',(sha,))

    def _prune(self, paths):
        with self.db:
            self.db.executemany('delete from files where path=?',[(p,) for p in paths])
            obsolete = self.db.execute('select sha from docs except select sha from files').fetchall()
            for row in obsolete:
                self._forget(row[0])

    def _register(self,path,stop):
        if not physical(path) or not path.is_file():
            raise ValueError()
        st = path.stat()
        row = self.db.execute('select * from files where path=?',(str(path),)).fetchone()
        meta = st.st_size, st.st_mtime_ns
        if row and meta == (row['size'],row['modified']):
            return row['sha'], st
        sha = digest(path, stop)
        after = path.stat()
        if meta != (after.st_size, after.st_mtime_ns):
            raise ValueError()
        with self.db:
            self.db.execute('insert or replace into files values(?,?,?,?)',(str(path),sha,*meta))
        return sha, st

    def _commit_page(self,sha,row,total):
        with self.db:
            self.db.execute('insert or replace into docs values(?,?,?,0)',(sha,VERSION,total))
            ref = self.db.execute('insert into pages values(?,?,?,?,?)',
                                  (sha,row['page'],row['label'],row['method'],row['quality']))
            self.db.execute('insert into terms(rowid,body) values(?,?)',(ref.lastrowid,row['text']))

    def _index_document(self,path,sha,st,stop,progress,info):
        doc = self.db.execute('select * from docs where sha=?',(sha,)).fetchone()
        if doc and doc['version'] != VERSION:
            with self.db:
                self._forget(sha)
            doc = None
        if doc and doc['error']:
            info['errores'] += 1
            return
        page = self.db.execute('select coalesce(max(page),0)+1 from pages where sha=?',(sha,)).fetchone()[0]
        total = doc['total'] if doc else 1
        while page <= total:
            paused(stop)
            try:
                batch = read_pdf(path,page)
            except ValueError:
                with self.db:
                    self.db.execute('insert or replace into docs values(?,?,?,1)',(sha,VERSION,total))
                info['errores'] += 1
                return
            recent = path.stat()
            if (recent.st_size,recent.st_mtime_ns) != (st.st_size,st.st_mtime_ns):
                raise ValueError()
            total = batch['total']
            for row in batch['rows']:
                paused(stop)
                self._commit_page(sha,row,total)
                info['nuevas'] += 1
                progress(dict(archivo=path.name,pagina=page,total=total,metodo=row['method'],
                              calidad=row['quality']))
                page += 1

    def retry_errors(self):
        with self.db:
            self.db.execute('update docs set error=0 where error=1')

    def _stats(self,info,started):
        metrics = self.db.execute("select method, count(*) n, avg(quality) q from pages group by method")
        for row in metrics:
            if row['method']=='OCR':
                info['confianza'] = round(row['q'])
            info[row['method'].lower()] = row['n']
        info.setdefault('ocr',0)
        info.update(mixtos=0,digitales=0,escaneados=0)
        classes = self.db.execute("""
            select max(method='texto') digital, max(method='OCR') scanned
            from pages join docs using(sha) where error=0 group by sha
            having count(*)=total
        """)
        for digital,scanned in classes:
            if digital or scanned:
                key = 'mixtos' if digital and scanned else 'digitales' if digital else 'escaneados'
                info[key] += 1
        info['segundos'] = round(time.monotonic()-started,2)
        info['indice'] = (self.data/'biblioteca.sqlite').stat().st_size
        return info

    def index(self,folder,selected=None,stop=None,progress=lambda event: None,*,audio=False):
        check_roots(folder,self.data)
        root = folder.resolve()
        started = time.monotonic()
        info = dict(archivos=0,bytes=0,duplicados=0,extensiones=Counter(),pesos=Counter(),errores=0,nuevas=0,
                    audiovisuales=0,comprimidos=0,pausa=False,libre=shutil.disk_usage(self.data).free)
        pending = {p[0] for p in self.db.execute('select path from files')
                   if Path(p[0]).is_relative_to(root)}
        errors, seen, processed = [], set(), set()
        files = walk(folder,errors) if selected is None else iter(selected)
        if audio and selected is None:
            files = sorted(files,key=lambda p: {'.pdf':2,'.mp4':1}.get(p.suffix.lower(),0))
        try:
            for path in files:
                paused(stop)
                if '..' in path.parts or not path.absolute().is_relative_to(folder.absolute()):
                    raise ValueError('Archivo fuera de la carpeta seleccionada.')
                progress(dict(archivo=path.name,numero=info['archivos']+1))
                try:
                    sha, st = self._register(path,stop)
                    pending.discard(str(path))
                    ext = path.suffix.casefold()
                    info['archivos'] += 1
                    info['bytes'] += st.st_size
                    info['extensiones'][ext] += 1
                    info['pesos'][ext] += st.st_size
                    info['audiovisuales'] += ext in CLIPS
                    info['comprimidos'] += ext in ARCHIVES
                    info['duplicados'] += sha in seen
                    seen.add(sha)
                    if (ext in {'.pdf','.docx','.pptx','.pub'} or (audio and ext=='.mp4')) and sha not in processed:
                        if ext=='.pdf' and not available():
                            raise RuntimeError('Falta instalar el lector local.')
                        self._index_document(path,sha,st,stop,progress,info)
                        processed.add(sha)
                except InterruptedError:
                    raise
                except (OSError,ValueError):
                    errors.append(True)
        except InterruptedError:
            info['pausa'] = True
        complete = selected is None and not errors and not info['pausa']
        self._prune(pending if complete else [])
        info['errores'] += len(errors)
        return self._stats(info,started)

    def search(self,text):
        match = query(text)
        if not match:
            return []
        results = self.db.execute("""
            select p.*,d.version,substr(terms.body,1,90000) text,
                   snippet(terms,0,'[',']','…',22) fragment,
                   (select min(path) from files where sha=p.sha) origin
            from terms join pages p on p.rowid=terms.rowid join docs d on d.sha=p.sha
            where terms match ? and d.version=? and d.error=0 order by rank limit 5
        """,(match,VERSION))
        return [dict(row) for row in results]

    def preview(self,citation):
        rows = self.db.execute('''select path from files join pages using(sha)
                  join docs using(sha) where sha=? and page=? and version=? and error=0''',
                  (citation['sha'],citation['page'],VERSION))
        for row in rows:
            path = Path(row['path'])
            try:
                if physical(path) and digest(path) == citation['sha']:
                    return read_pdf(path,citation['page'],preview=True)['rows'][0]
            except OSError:
                continue
        raise ValueError('Original retirado o modificado. Vuelve a indexar para actualizar las citas.')


if __name__ == '__main__':
    from library_ui import run
    run()
