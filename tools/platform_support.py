"""Diferencias mínimas entre Windows y Linux, en un solo lugar."""
import contextlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

IS_WINDOWS = os.name == 'nt'
CREATE_NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
ENV_KEYS = {
    'SYSTEMROOT', 'WINDIR', 'TEMP', 'TMP', 'TMPDIR', 'LOCALAPPDATA', 'APPDATA',
    'PATH', 'HOME', 'USERPROFILE', 'LANG', 'LC_ALL',
}


def data_dir(*parts):
    """Carpeta de datos del usuario, equivalente a %LOCALAPPDATA% en Windows y XDG en Linux."""
    if IS_WINDOWS:
        base = os.environ.get('LOCALAPPDATA') or str(Path.home()/'AppData'/'Local')
    else:
        base = os.environ.get('XDG_DATA_HOME') or str(Path.home()/'.local'/'share')
    return Path(base).joinpath(*parts)


def worker_env(extra=None):
    """Entorno reducido para procesos hijos, conservando solo claves necesarias."""
    env = {k: v for k, v in os.environ.items() if k.upper() in ENV_KEYS}
    if extra:
        env.update({k: str(v) for k, v in extra.items()})
    return env


def worker_python(root):
    """Intérprete para el lector de biblioteca, con el mismo comportamiento en ambos sistemas."""
    override = os.environ.get('OPENCOACH_PYTHON')
    if override:
        if Path(override).is_file():
            return [override]
        found = shutil.which(override)
        if found:
            return [found]
    saved = Path(root)/'.local'/'library'/'interpreter.txt'
    if saved.is_file():
        value = saved.read_text('utf-8').strip()
        if value and Path(value).is_file():
            return [value]
    if sys.version_info[:2] == (3, 12):
        return [sys.executable]
    if IS_WINDOWS and shutil.which('py'):
        return ['py', '-3.12']
    for name in ('python3.12', 'python3', 'python'):
        found = shutil.which(name)
        if found:
            return [found]
    return [sys.executable]


@contextlib.contextmanager
def exclusive_lock(path):
    """Bloqueo exclusivo no bloqueante por archivo, portable entre plataformas."""
    with Path(path).open('a+b') as lock:
        if IS_WINDOWS:
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            try:
                yield
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
