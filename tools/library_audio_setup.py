"""Whisper.cpp b5907, CPU Windows x64, pesos base multilingües verificados."""
from pathlib import Path
import hashlib, urllib.request, zipfile, shutil, tempfile

ENGINE=Path(__file__).resolve().parents[1]/'.local/library/audio'
URL='https://github.com/ggml-org/whisper.cpp/releases/download/b5907/whisper-bin-x64.zip'
MODEL='https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-base.bin'
def download(url,expected):
    path=ENGINE/url.rsplit('/',1)[1]
    if not path.exists():
        with urllib.request.urlopen(url,timeout=120) as src,tempfile.NamedTemporaryFile(dir=ENGINE,delete=False) as out:
            if not src.geturl().startswith('https://'):raise ValueError
            shutil.copyfileobj(src,out,1<<20)
        path=Path(out.name)
    with path.open('rb') as file:
        if hashlib.file_digest(file,'sha256').hexdigest()!=expected:raise ValueError
    dest=ENGINE/url.rsplit('/',1)[1]
    if path!=dest:path.rename(dest)
    return dest

if __name__=='__main__':
    ENGINE.mkdir(exist_ok=True,parents=True)
    try:
        with zipfile.ZipFile(download(URL,'ecca07b277d943e9b9f4712856a144b857271a6b333104e511e1988e80db582b')) as z:
            for f in z.namelist():
                if not f.endswith(('.dll','whisper-cli.exe')):continue
                p=ENGINE/Path(f).name
                if not p.exists():p.write_bytes(z.read(f))
                if p.read_bytes()!=z.read(f):raise ValueError
        if not (ENGINE/'whisper-cli.exe').is_file():raise ValueError
        print('Motor de voz verificado',flush=True)
        download(MODEL,'60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe')
        print('Pesos verificados')
    except (OSError,ValueError):raise SystemExit('No se verificó la instalación de voz.')
