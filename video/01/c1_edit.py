"""C1の終わりを整えた音と、v05用の全体音声の案を作る（元の曲は変えない）。/usr/bin/python3 c1_edit.py"""
import numpy as np,subprocess as sp,json
from scipy.io import wavfile
SR=48000;BAR=4*60/127.72
def rd(n):
    raw=sp.run(["ffmpeg","-v","error","-i",f"audio/{n}.wav","-ar",str(SR),"-ac","2","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def wr(n,x): wavfile.write(f"audio/{n}.wav",SR,(np.clip(x,-1,1)*32767).round().astype(np.int16))
def fade(x,i,o):
    a,b=int(i*SR),int(o*SR)
    if a:x[:a]*=np.linspace(0,1,a)[:,None]
    if b:x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
c=rd("新曲C1");d=np.abs(np.diff(c.mean(1)))
def beat(t): # 小節頭の打点を±60msで合わせる
    w=int(.005*SR);i=int((t-.06)*SR);e=np.convolve(d[i:i+int(.12*SR)]**2,np.ones(w),"valid");g=np.diff(np.log(e+1e-9));return i/SR+(np.argmax(g)+w)/SR
j1,j2,end=135.34+4*BAR,135.34+12*BAR,135.34+16*BAR
print("つなぎ目 計算",round(j1,3),round(j2,3),"打点",round(beat(j1),3),round(beat(j2),3))
x=int(.015*SR);a=c[:int(j1*SR)].copy();b=c[int(j2*SR)-x:int((end-.02)*SR)].copy()
r=np.sin(np.linspace(0,np.pi/2,x))[:,None];a[-x:]=a[-x:]*r[::-1]+b[:x]*r
C=np.concatenate([a,b[x:]]);fade(C,0,.8);wr("新曲C1_編集案",C);LC=len(C)/SR
# 全体音声：秒は動画の時刻
def nar(n,s,e):
    p=sp.run(["ffmpeg","-v","error","-i",f"audio/{n}.wav","-af","loudnorm=I=-15:TP=-1.5","-ar",str(SR),"-ac","2","-f","f32le","-"],capture_output=True,check=True).stdout
    y=np.frombuffer(p,np.float32).reshape(-1,2)[int(s*SR):int(e*SR) if e else None].copy();return fade(y,.03,.1)
s=rd("showa");G=10**(.8/20)
N1,N2,N3=nar("narration1",0,None),nar("narration2",0,10.4),nar("narration3",0,None)
T=[("冒頭 C1サビ",0,fade(c[int(45.0*SR):int(52.9*SR)]*G,.05,.4)),("冒頭 昭和サビ",7.9,fade(s[int(78.7*SR):int(86.6*SR)].copy(),.05,.5)),("語り1",15.9,N1)]
t=49.0;SH=fade(s[int(14.5*SR):int(119.6*SR)].copy(),.5,2.5);T.append(("昭和版",t,SH));t+=len(SH)/SR
T.append(("語り2の前半",t+.3,N2));t+=.3+len(N2)/SR+.5
T.append(("令和版 C1",t,C*G));R=t;t+=LC
T.append(("語り3",t+.2,N3));L=t+18.4
M=np.zeros((int(L*SR),2),np.float32)
for n,p,y in T:
    i=int(p*SR);y=y[:len(M)-i];M[i:i+len(y)]+=y;print(f"{n}\t{p:.2f}\t{p+len(y)/SR:.2f}")
print("全長",round(L,2),"C1編集",round(LC,2),"最大",abs(M).max());wr("v05_全体音声_案",M);json.dump({"reiwa":R,"length":L},open("build/v05_audio.json","w"))
