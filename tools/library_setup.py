"""Instala únicamente las ruedas binarias revisadas de CPython 3.12 para Windows x64 y Linux x64."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen

TARGET = Path(__file__).resolve().parents[1]/'.local/library'
DATA = 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/87416418657359cb625c412a48b6e1d6d41c29bd/'
HASHES = {
    'eng': '7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2',
    'spa': '6f2e04d02774a18f01bed44b1111f2cd7f3ba7ac9dc4373cd3f898a40ea6b464',
}


def install():
    if sys.version_info[:2] != (3,12) or sys.platform not in ('win32', 'linux'):
        raise SystemExit('Abre con Python 3.12 en Windows x64 o Linux x64: tools/library_setup.py.')
    name = 'library-requirements.txt' if sys.platform == 'win32' else f'library-requirements-{sys.platform}.txt'
    req = Path(__file__).with_name(name)
    if not req.is_file():
        raise SystemExit('Falta un manifiesto de dependencias verificado para esta plataforma: ' + name)
    TARGET.mkdir(exist_ok=True, parents=True)
    subprocess.run([sys.executable, '-I', '-m', 'pip', '--isolated', '--disable-pip-version-check',
                    'install', '--target', str(TARGET/'deps'), '--only-binary=:all:', '--no-deps',
                    '--require-hashes', '--no-compile', '-r', str(req)], check=True)
    for lang, digest in HASHES.items():
        file = TARGET/(lang+'.traineddata')
        if file.exists() and sha256(file.read_bytes()).hexdigest() == digest:
            continue
        with urlopen(DATA+file.name, timeout=45) as response:
            model = response.read(5_000_000)
        if sha256(model).hexdigest() != digest:
            raise SystemExit('Modelo distinto al revisado. No se ha instalado.')
        with file.open('xb') as out:
            out.write(model)
    (TARGET/'interpreter.txt').write_text(sys.executable, encoding='utf-8')
    print('Lector de PDF y OCR local preparados.')


if __name__ == '__main__':
    install()
