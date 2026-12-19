"""Lectura por descriptor. FFmpeg solo recibe el archivo abierto y devuelve PCM en memoria."""
import math
from pathlib import Path
import shutil
import subprocess
import os

ROOT=Path(__file__).resolve().parents[1]/'.local/library/audio'
if __package__:
    from . import platform_support as platform
else:
    import platform_support as platform
OPTIONS=['-v','error','-protocol_whitelist','fd,pipe','-f','mov','-enable_drefs','0','-use_absolute_path','0']


def run(args,file=None,buf=None):
    result=subprocess.run(args,input=buf,stdin=file,capture_output=True,timeout=70,check=True,
                          cwd=ROOT,creationflags=platform.CREATE_NO_WINDOW,
                          env=platform.worker_env({'OMP_THREAD_LIMIT':'2'}))
    return result.stdout


def program(name):
    suffix='.exe' if os.name=='nt' else ''
    path=ROOT/(name+suffix)
    if path.is_file():
        return str(path)
    import hashlib
    found=shutil.which(name)
    if not found:
        raise OSError()
    path=Path(found)
    expected={'ffmpeg':'589e50b766d251afdf181dd664d40bd94407e200b019989fd7468c7d118a28d0',
              'ffprobe':'02264dfa4f56baaa31e443ece8aa16d397f6b008200e7fd184d22b9009e75fd3'}
    with path.open('rb') as file:
        if hashlib.file_digest(file,'sha256').hexdigest()!=expected[name]:
            raise ValueError()
    return str(path)


def audio(path,page):
    with open(path,'rb') as source:
        duration=run([program('ffprobe'),*OPTIONS,'-select_streams','a:0','-show_entries','stream=duration',
                      '-of','csv=p=0','-i','fd:'],source)
        total=math.ceil(float(duration.strip())/60)
        if not 1<=page<=total<=720:
            raise ValueError()
        source.seek(0)
        sound=run([program('ffmpeg'),*OPTIONS,'-nostdin','-ss',str((page-1)*60),'-i','fd:',
                   '-t','60','-map','0:a:0','-threads','2','-ac','1','-ar','16000','-f','wav','pipe:1'],source)
    if not 44<len(sound)<2_000_000:
        raise ValueError()
    whisper=ROOT/('whisper-cli'+('.exe' if os.name=='nt' else ''))
    text=run([whisper,'-m','ggml-base.bin','-l','auto','-otxt','-of','-','-nt','-np','-ng','-t','2',
              '-f','-'],buf=sound).decode('utf8').strip()
    return dict(total=total,rows=[dict(page=page,label=f'{page-1}:00',method='Audio',quality=None,text=text[:90000])])
