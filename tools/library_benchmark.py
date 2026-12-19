"""Cronometra cinco PDF de prueba y comprueba recuperación y retirada sin abrir otros archivos."""
import ctypes as c
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from statistics import median
from library import Library, worker_command


def peak():
    if os.name != 'nt':
        import resource
        return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2)
    from ctypes.wintypes import DWORD
    class Memory(c.Structure):
        _fields_=[('cb',DWORD),('faults',DWORD),('peak',c.c_size_t),('rest',c.c_size_t*7)]
    value=Memory()
    value.cb=c.sizeof(value)
    if not c.WinDLL('psapi').GetProcessMemoryInfo(c.c_void_p(-1),c.byref(value),value.cb):
        raise OSError()
    return round(value.peak/(2**20),2)


def measure(folder):
    files=folder/'casos'
    files.mkdir()
    subprocess.run(worker_command('fixtures')+[str(files)],check=True)
    questions=[('hombro',2),('shoulder',2),('cadera',2),('ankle',1),('movement',1)]
    with Library(folder/'indice') as bank:
        result=bank.index(files)
        print('Indexación en segundos',result['segundos'],'bytes de SQLite',result['indice'])
        print('Páginas OCR',result['ocr'],'confianza media',result['confianza'])
        timings=[]
        count=0
        for term,page in questions:
            started=perf_counter_ns()
            hits=bank.search(term)
            timings.append((perf_counter_ns()-started)/1e6)
            count+=any(x['page']==page for x in hits)
        print('Aciertos en cinco resultados',count,'de',len(questions))
        print('Mediana en ms',round(median(timings),3),'pico de proceso principal en MiB',peak())
        hit=bank.search('cadera')[0]
        bank.remove(hit['sha'])
        if bank.search('cadera') or count!=len(questions):
            raise SystemExit('Error en la prueba de retirada o en la búsqueda.')
        print('Retirada comprobada')


if __name__=='__main__':
    with TemporaryDirectory() as base:
        measure(Path(base))
