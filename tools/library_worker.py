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


def limit_memory():
    """JOB_OBJECT_LIMIT_PROCESS_MEMORY, solo Windows x64."""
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
    conf.memory = 640 * 1024**2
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


def extract(path, page, preview):
    import pypdfium2 as pdf
    rows = []
    with pdf.PdfDocument(path) as doc:
        total = len(doc)
        if not 1 <= page <= total <= 6000:
            raise ValueError()
        for number in range(page, min(total + 1, page + (1 if preview else 4))):
            sheet = doc[number-1]
            try:
                rows.append(dict(page=number, label=doc.get_page_label(number-1)[:64],
                                 **page_data(sheet, preview)))
            finally:
                sheet.close()
    return dict(total=total, rows=rows)


if __name__ == '__main__':
    limit_memory()
    try:
        output = extract(**json.load(sys.stdin))
    except Exception:
        output = dict(error=True)
    print(json.dumps(output, ensure_ascii=True))
