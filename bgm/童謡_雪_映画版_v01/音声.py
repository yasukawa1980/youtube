"""既存の冬の童謡から前奏と4回分。テンポ、定位、音高を維持。"""
from pathlib import Path
import subprocess as sp, os, shutil
import numpy as np
os.chdir(Path(__file__).resolve().parent)
d=Path('_work/音声')
d.mkdir(parents=True,exist_ok=True)
src=d/'02_雪.wav'
if not src.exists():
    shutil.copyfile('../DOYO02_冬の童謡/album/02_雪.wav',src)
rate=48000
duration=155.75
pcm=sp.check_output(['ffmpeg','-v','error','-i',str(src),'-t',str(duration),'-ar',str(rate),'-ac','2','-f','f32le','-'])
x=np.frombuffer(pcm,dtype='<f4').reshape(-1,2)
assert len(x)==round(duration*rate)
t=np.arange(len(x),dtype='f')/rate
def smooth(a):
    a=a.clip(0,1)
    return a*a*(3-2*a)
db=1.8+2.4*smooth((t-41.6)/1.5)-5.5*smooth((t-79.4)/1.45)+3.0*smooth((t-117.3)/1.35)
gain=np.power(10.,db/20.)*smooth(t/.28)*(1-smooth((t-152.60)/3.15))
x=x*gain[:,None]
sp.run(['ffmpeg','-y','-v','error','-ar','48000','-ac','2','-f','f32le','-i','-','-af','alimiter=limit=0.738:attack=5:release=110:level=false:latency=1','-c:a','pcm_s24le',str(d/'雪_映画版_v01.wav')],input=x.astype('<f4').tobytes(),check=True)
