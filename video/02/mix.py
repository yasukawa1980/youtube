"""第2話の全体音声。元の曲・語りは変えない。/usr/bin/python3 mix.py  → build/全体音声_v01.wav と build/audio_v01.json"""
import json, subprocess as sp
import numpy as np
from scipy.io import wavfile
SR=48000
def rd(n,af='anull'):
    raw=sp.run(['ffmpeg','-v','error','-i',f'audio/{n}.wav','-af',af,'-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def cut(x,a,b,i,o):
    y=x[int(a*SR):int(b*SR) if b else None].copy(); n,m=int(i*SR),int(o*SR)
    if n: y[:n]*=np.linspace(0,1,n)[:,None]
    if m: y[-m:]*=np.linspace(1,0,m)[:,None]
    return y
s,r=rd('showa'),rd('reiwa')
N=[cut(rd(f'narration{i}','loudnorm=I=-15:TP=-1.5'),0,None,.03,.1) for i in (1,2,3)]
# (名前, 動画の開始秒, 音, 元の開始秒)
T=[('冒頭 令和版サビ',0,cut(r,41.9,51.5,.05,.5),41.9),
   ('冒頭 昭和版サビ',9.5,cut(s,58.3,65.45,.08,.5),58.3),
   ('語り1',16.9,N[0],0),
   ('昭和版1番',47.4,cut(s,0,94.6,0,3),0),
   ('語り2',142.2,N[1],0),
   ('令和版',153.1,cut(r,0,None,0,0),0),
   ('語り3',313.3,N[2],0)]
L=331
M=np.zeros((L*SR,2),np.float32)
for n,p,y,a in T:
    i=round(p*SR); y=y[:len(M)-i]; M[i:i+len(y)]+=y; print(f'{n}\t{p:.2f}\t{p+len(y)/SR:.2f}')
print('最大',abs(M).max()); assert abs(M).max()<.97
wavfile.write('build/全体音声_v01.wav',SR,(M*32767).round().astype(np.int16))
json.dump([dict(name=n,start=p,end=p+len(y)/SR,source_start=a) for n,p,y,a in T],open('build/audio_v01.json','w'),ensure_ascii=False,indent=1)
