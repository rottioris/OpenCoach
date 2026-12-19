"""Lector hijo. Una petición limitada por proceso, sin acciones del PDF ni acceso de red de la app."""
import base64
import ctypes as c
import io
import json
import os
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1]/'.local/library'
sys.path.insert(0, str(DATA/'deps'))
os.environ['OMP_THREAD_LIMIT'] = '1'


def limit_memory(mib=640):
    """Límite de memoria del proceso hijo: Job Object en Windows, RLIMIT_AS en POSIX."""
    if os.name != 'nt':
        import resource
        limit = mib * 1024**2
        _, hard = resource.getrlimit(resource.RLIMIT_AS)
        if hard != resource.RLIM_INFINITY:
            limit = min(limit, hard)
        resource.setrlimit(resource.RLIMIT_AS, (limit, hard))
        return
    from ctypes import wintypes as win

    class Basic(c.Structure):
        _fields_ = [('process_time', c.c_longlong), ('job_time', c.c_longlong),
                    ('flags', win.DWORD), ('min', c.c_size_t), ('max', c.c_size_t),
                    ('processes', win.DWORD), ('affinity', c.c_size_t),
                    ('priority', win.DWORD), ('scheduling', win.DWORD)]

    class Extended(c.Structure):
        _fields_ = [('limits', Basic), ('counters', c.c_ulonglong*6),
                    ('memory', c.c_size_t), ('extra', c.c_size_t*3)]

    kernel = c.WinDLL('kernel32', use_last_error=True)
    kernel.CreateJobObjectW.restype = win.HANDLE
    kernel.SetInformationJobObject.argtypes = (win.HANDLE, c.c_int, c.c_void_p, win.DWORD)
    kernel.AssignProcessToJobObject.argtypes = (win.HANDLE, win.HANDLE)
    job = kernel.CreateJobObjectW(None, None)
    conf = Extended()
    conf.limits.flags = 0x100
    conf.memory = mib * 1024**2
    if not (job and kernel.SetInformationJobObject(job, 9, c.byref(conf), c.sizeof(conf))
            and kernel.AssignProcessToJobObject(job, -1)):
        raise OSError('No se pudo limitar la memoria')


def render(page, limit):
    width, height = page.get_size()
    if not 1 <= min(width, height) <= max(width, height) <= 20000:
        raise ValueError()
    bitmap = page.render(scale=min(3.0, limit/max(width, height)), draw_annots=False)
    try:
        return bitmap.to_pil().convert('L')
    finally:
        bitmap.close()


def page_data(page, preview):
    if preview:
        buf = io.BytesIO()
        render(page, 1400).save(buf, 'PNG')
        return dict(img=base64.b64encode(buf.getvalue()).decode('ascii'))
    layer = page.get_textpage()
    try:
        if layer.count_chars() > 90000:
            raise ValueError()
        text = layer.get_text_bounded().strip()
    finally:
        layer.close()
    words = [word for word in text.split() if len(word) >= 3 and word.strip('.,:;!?').isalpha()]
    if len(words) >= 5 and text.count('\ufffd') < 2:
        return dict(text=text, method='texto', quality=None)
    import tesserocr
    with tesserocr.PyTessBaseAPI(path=str(DATA), lang='spa+eng', psm=tesserocr.PSM.AUTO) as reader:
        reader.SetImage(render(page, 2200))
        result = reader.GetUTF8Text().strip()
        score = reader.MeanTextConf()
    if not result:
        return dict(text=text, method='dudosa' if text else 'vacía', quality=0)
    return dict(text=result[:90000], method='OCR', quality=score)


def quill(raw):
    """El directorio de Quill almacena referencias de 24 bytes en bloques enlazados."""
    import struct
    pos,seen,chunks=24,set(),[]
    while pos!=0xffffffff:
        if pos in seen or len(seen)>500 or pos+8>len(raw):
            raise ValueError()
        seen.add(pos)
        count,next_pos=struct.unpack_from('<HI',raw,pos+2)
        if count>2000 or pos+8+count*24>len(raw):
            raise ValueError()
        for i in range(count):
            kind,start,length=struct.unpack_from('<2x4s10xII',raw,pos+8+24*i)
            if kind==b'TEXT':
                if start+length>len(raw) or length%2 or chunks:
                    raise ValueError()
                chunks.append(raw[start:start+length].decode('utf-16-le').replace('\0',' ').strip())
        pos=next_pos
    if not chunks or not chunks[0]:
        raise ValueError()
    return chunks[0]


def blocks(body,page,preview,method):
    start=0
    chunks=[]
    while start<len(body):
        end=start+5000
        if end<len(body):
            cut=max(body.rfind(' ',start+4000,end),body.rfind('\n',start+4000,end))
            if cut>start:
                end=cut
        chunks.append(body[start:end])
        start=end
    if not 1<=page<=len(chunks):
        raise ValueError()
    return dict(total=len(chunks),rows=[dict(page=i+1,label=str(i+1),method=method,
                quality=None,text=chunks[i]) for i in range(page-1,min(len(chunks),page+(0 if preview else 31)))])


def publisher(path,page,preview):
    import olefile
    key='Quill/QuillSub/CONTENTS'
    with olefile.OleFileIO(path) as doc:
        if doc.get_size(key)>12_000_000:
            raise ValueError()
        return blocks(quill(doc.openstream(key).read()),page,preview,'Bloque Publisher')


def office(path,page,preview):
    import re, zipfile
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(path) as archive:
        if len(archive.infolist())>6000:raise ValueError
        def xml(name):
            info=archive.getinfo(name)
            if info.file_size>12_000_000 or info.flag_bits&1:raise ValueError
            raw=archive.read(name)
            if b'<!' in raw or b'\0' in raw:raise ValueError
            return ET.fromstring(raw)
        def text(name):
            root=xml(name)
            return '\n'.join(''.join(t.text or '' for t in element.iter()
                           if t.tag.rsplit('}',1)[-1]=='t') for element in root.iter()
                           if element.tag.rsplit('}',1)[-1]=='p').strip()
        if path.lower().endswith('.docx'):
            return blocks(text('word/document.xml'),page,preview,'Bloque Word')
        else:
            key=lambda n:int(re.search(r'(\d+)\.xml$',n).group(1))
            names=sorted([n for n in archive.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)],key=key)
            if 'ppt/presentation.xml' in archive.namelist():
                rels=xml('ppt/_rels/presentation.xml.rels')
                targets={r.attrib['Id']:'ppt/'+r.attrib['Target'] for r in rels
                         if r.get('TargetMode')!='External' and 'ppt/'+r.get('Target','') in names}
                slides=(s for s in xml('ppt/presentation.xml').iter() if s.tag.rsplit('}',1)[-1]=='sldId')
                names=[targets[next(v for k,v in s.items() if k.endswith('}id'))] for s in slides]
            total=len(names)
            chunks={i:text(names[i])[:90000] for i in range(page-1,min(total,page+(0 if preview else 31)))}
            method='Diapositiva'
        if not 1<=page<=total:raise ValueError
        return dict(total=total,rows=[dict(page=i+1,label=str(i+1),method=method,
                    quality=None,text=chunks[i]) for i in range(page-1,min(total,page+(0 if preview else 31)))])

def extract(path, page, preview):
    if path.lower().endswith('.pub'):return publisher(path,page,preview)
    if path.lower().endswith(('.docx','.pptx')):return office(path,page,preview)
    if path.lower().endswith('.mp4'):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from library_audio import audio
        return audio(path,page)
    import pypdfium2 as pdf
    rows = []
    with pdf.PdfDocument(path) as doc:
        total = len(doc)
        if not 1 <= page <= total <= 6000:
            raise ValueError()
        for number in range(page, min(total + 1, page + (1 if preview else 24))):
            sheet = doc[number-1]
            try:
                rows.append(dict(page=number, label=doc.get_page_label(number-1)[:64],
                                 **page_data(sheet, preview)))
                if sum(r.get('method')!='texto' for r in rows)>=3:break
            finally:
                sheet.close()
    return dict(total=total, rows=rows)


if __name__ == '__main__':
    try:
        job=json.load(sys.stdin)
        limit_memory(1536 if job['path'].lower().endswith('.mp4') else 640)
        output = extract(**job)
    except Exception:
        output = dict(error=True)
    print(json.dumps(output, ensure_ascii=True))
