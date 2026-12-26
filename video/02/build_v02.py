"""喫茶みずいろ v02。/usr/bin/python3 -B video/02/build_v02.py"""
import sys,json
from pathlib import Path
import numpy as np
from scipy import signal
import build_v01 as v
sys.path.insert(0,str(v.R.parents[1]/'bgm'))
from bgmkit.patch24 import patch,audio,preview

def deess(x,t):
    high=signal.sosfiltfilt(signal.butter(3,4200,fs=48000,btype='highpass',output='sos'),x,axis=0)
    window=np.sin(.5*np.pi*np.clip(np.minimum((t-127.2)/.035,(127.45-t)/.05),0,1))**2
    return x-(1-10**(-2.8/20))*window*high

def fade(x,t):
    return x*np.cos(.5*np.pi*(t-312.3)/.8)**2

def setup():
    s=v.shots[60]
    assert s['id']=='K61' and s['first']==7694 and s['stop']==7788
    s.update(img='d01_yukiasa',source=v.shots[58]['source'],zoom=[1.74,1.97],
             anchor=[1,.425],description='雪の朝の駅へ寄る。手掛かりは空き瓶だけ')
    # K59・61 共通。遠景の小さなくぼみだけ、同じ雪面を光の方向にずらして合成。
    original=v.art
    def art(p):
        im=original(p)
        if p!=s['source']: return im
        out=im.copy()
        y,x=np.mgrid[520:655,1080:1310]
        a=np.clip((26-abs(y-(615-.41*(x-1145))))/15,0,1)
        a*=np.clip(np.minimum(x-1090,1300-x)/24,0,1)
        a=(a*a*(3-2*a))[...,None]
        out[y,x]=np.rint(im[y,x]*(1-a)+im[y-16,x+208]*a)
        return out
    v.art=art

def main():
    setup()
    wav=v.B/'全体音声_v02.wav'
    timeline=v.R/'timeline_v02.json'
    assert not timeline.exists()
    audio(v.R/v.AUDIO,wav,[(127.14,127.52,deess),(312.3,313.1,fade)])
    data=json.loads((v.R/'timeline_v01.json').read_text())
    assert data['text']==v.E
    data.update(audio=str(wav.relative_to(v.R)),shots=v.shots,
        v02={'K59/K61':'雪面合成はbuild_v02.py setup参照','audio_edits':[[127.2,127.45],[312.3,313.1]]})
    with timeline.open('x') as f: json.dump(data,f,ensure_ascii=False,indent=1)
    for suf in ('','_英語'):
        with (v.R/f'字幕_v02{suf}.srt').open('xb') as f:
            f.write((v.R/f'字幕_v01{suf}.srt').read_bytes())
    for suf in ('','_字幕なし'):
        src=v.B/f'喫茶みずいろ_v01{suf}.mp4'
        out=v.B/f'喫茶みずいろ_v02{suf}.mp4'
        patch(src,out,wav,7311,v.N,v.N,lambda k:v.frame(v.at(k),k,not suf),18,'320k')
    preview(v.B/'喫茶みずいろ_v02.mp4',v.B/'喫茶みずいろ_v02_スマホ試写.mp4')

if __name__=='__main__': main()
