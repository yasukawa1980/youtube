"""第3話の全体音声。元の曲・語りは変えない。/usr/bin/python3 mix.py [版] → build/全体音声_<版>.wav と build/audio_<版>.json
後奏B：令和版の約2:35.9→2:46.0（16拍）を飛ばす。効果音はすべて計算で作る（外部素材なし）。"""
import json, sys, subprocess as sp
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal
R=Path(__file__).resolve().parent; SR=48000; V=sys.argv[1] if len(sys.argv)>1 else 'v01'; L=372
rng=np.random.default_rng(3)
def rd(p,ch=2):
    raw=sp.run(['ffmpeg','-v','error','-i',str(R/'audio'/p),'-ar',str(SR),'-ac',str(ch),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,ch).copy()
def cut(x,a,b,i,o):
    y=x[round(a*SR):round(b*SR) if b else None].copy(); n,m=int(i*SR),int(o*SR)
    if n: y[:n]*=np.linspace(0,1,n)[:,None]
    if m: y[-m:]*=(np.cos(np.linspace(0,np.pi/2,m))**2)[:,None]
    return y
def fine(x,t):
    m=np.abs(x[int((t-.12)*SR):int((t+.12)*SR)].mean(1)); e=np.convolve(m,np.ones(240)/240,'same'); d=e[240:]-e[:-240]
    return t-.12+(int(np.argmax(d))+120)/SR
s,r0=rd('昭和_採用候補2_原本.wav'),rd('令和_採用候補7_原本.wav')
p,q=fine(r0,155.82),fine(r0,165.92); n=int(.02*SR); w=np.linspace(0,1,n)[:,None]
a,b=r0[:round((p-.015+.02)*SR)],r0[round((q-.015)*SR):]
r=np.concatenate([a[:-n],a[-n:]*np.sqrt(1-w)+b[:n]*np.sqrt(w),b[n:]])
SHOWA,REIWA=65.0,171.7
# 番号: (開始秒, 目標LUFS)。静かに読む文は少し小さいままにする
NT={1:(15.0,-16),2:(20.7,-16),3:(25.0,-16),4:(28.5,-16.5),5:(32.4,-16.5),6:(36.2,-16.5),7:(40.0,-16.5),8:(48.4,-16.5),9:(53.2,-18),10:(57.4,-17),
    11:(160.3,-16),12:(162.6,-16),13:(167.0,-16),14:(335.2,-16),15:(345.7,-16.5),16:(350.5,-17.5),17:(354.9,-17),18:(358.1,-18.5),19:(363.4,-16.5)}
meta=json.loads((R/'narration_times_v01.json').read_text())
def lufs(f):
    t=sp.run(['ffmpeg','-nostdin','-i',str(f),'-af','apad=pad_dur=1,ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(t.rsplit('I:',1)[1].split('LUFS')[0])
def nar(k,I):
    f=R/f'audio/語り_v01/{k:02d}.wav'; y=rd(f'語り_v01/{k:02d}.wav'); g=min(10**((I-lufs(f))/20),.84/abs(y).max()); return cut(y*g,0,None,.01,.04)
# ---- 効果音 ----
def bp(x,lo,hi,o=2): return signal.sosfilt(signal.butter(o,[lo,hi],fs=SR,btype='band',output='sos'),x)
def lp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,fs=SR,output='sos'),x)
def modes(ms,d):
    t=np.arange(int(d*SR))/SR; return sum(g*np.exp(-t/T)*np.sin(2*np.pi*f*t) for f,g,T in ms)
def st(x,db,room=0.):
    x=x/abs(x).max()*10**(db/20); y=np.stack([x,x],1)
    if room:
        m=int(room*SR); t=np.arange(m)/SR; h=[lp(rng.normal(size=m)*np.exp(-t/(room/5)),2600) for _ in 'LR']
        z=np.stack([signal.fftconvolve(x,k/np.sqrt((k**2).sum()))[:len(x)+m] for k in h],1); y=np.pad(y,((0,m),(0,0))); y[:len(z)]+=.35*z[:len(y)]
    return y.astype('f')
def train(d,db,cut_hz=420,step=1.18):
    m=int(d*SR); x=lp(rng.normal(size=m),160)*6+bp(rng.normal(size=m),180,cut_hz)*.9
    k=modes([(74,1,.07),(142,.6,.05),(310,.25,.025)],.3)
    for t in np.arange(.35,d-.6,step):
        for u,g in ((0,1),(.17,.8)): i=int((t+u)*SR); x[i:i+len(k)]+=k*g*2.4
    e=np.ones(m); f=int(min(1.2,d/3)*SR); e[:f]=np.sin(np.linspace(0,np.pi/2,f))**2; e[-f:]=np.cos(np.linspace(0,np.pi/2,f))**2
    return st(lp(x,900)*e,db)
def cap():
    x=np.zeros(int(.7*SR)); k=modes([(2900,1,.012),(4700,.7,.009),(1300,.5,.015)],.08); x[:len(k)]+=k
    t=np.arange(len(x))/SR; return st(x+bp(rng.normal(size=len(x)),3500,9000)*np.exp(-t/.16)*np.clip(t/.012,0,1)*.16,-20,.3)
def hook():
    x=np.zeros(int(.8*SR))
    for t,g in ((0,.55),(.085,1)):
        k=modes([(520,1,.014),(1150,.7,.010),(2300,.35,.006)],.09); i=int(t*SR); x[i:i+len(k)]+=k*g
    k=modes([(1480,.05,.22),(1995,.035,.18)],.65); i=int(.09*SR); x[i:i+len(k)]+=k; return st(x,-19,.35)
def shutter():
    d=1.9; m=int(d*SR); x=np.zeros(m+SR//4); t=0
    while t<d-.1:
        k=modes([(430*rng.uniform(.95,1.05),1,.03),(980*rng.uniform(.95,1.05),.7,.022),(1870,.4,.015)],.16); i=int(t*SR); x[i:i+len(k)]+=k*rng.uniform(.3,1)*(.5+.5*np.sin(np.pi*t/d))
        t+=rng.uniform(.028,.05)
    k=modes([(150,1.6,.06),(430,1,.05)],.2); i=int((d-.05)*SR); x[i:i+len(k)]+=k*1.2
    return st(lp(x,2300),-27,.9)
def chair():
    """木の脚が床をこする音。引っかかりと滑りの繰り返しを木の共鳴に通す"""
    d=1.05; m=int(d*SR); x=np.zeros(m+SR//3); t=.03; f=lambda u:62+38*np.sin(np.pi*min(1,u/d))
    body=modes([(196,1,.030),(388,.8,.022),(655,.55,.014),(1080,.35,.009),(1720,.2,.006)],.12)
    while t<d-.02:
        u=t/d; e=np.sin(np.pi*u)**.6*(.75+.25*np.sin(2*np.pi*(2.3*u+.1))); i=int(t*SR); x[i:i+len(body)]+=body*e*rng.uniform(.55,1.1); t+=rng.normal(1,.16)/f(t)
    z=bp(rng.normal(size=m),500,3800)*np.sin(np.pi*np.arange(m)/m)**.7*.06*(1+.6*lp(rng.normal(size=m),40)*8); x[:m]+=z*abs(x).max()*2
    k=modes([(168,1,.05),(330,.7,.035),(720,.3,.015)],.25); i=int((d+.03)*SR); x[i:i+len(k)]+=k*abs(x).max()*.75
    return st(x,-15.5,.35)
T=[('冒頭 令和版サビ',1.55,cut(r0,57.42,62.9,.09,1.2),57.42),('冒頭 昭和版サビ',7.1,cut(s,58.35,64.9,.1,1.3),58.35),
   ('昭和版1番',SHOWA,cut(s,0,94.8,0,3.0),0),('令和版 後奏B',REIWA,cut(r,0,None,0,0),0)]
T+=[(f'語り{k:02d}',t,nar(k,I),0) for k,(t,I) in NT.items()]
T+=[('音 終電の車輪',0,train(7.4,-25),0),('音 電話ごしの汽車',45.4,train(3.6,-30,300),0),('音 受話器を戻す',60.75,hook(),0),('音 王冠',65.0,cap(),0),
    ('音 売店のシャッター',334.35,shutter(),0),('音 丸椅子の脚',361.35,chair(),0),('音 最初の汽車',368.9,train(3.1,-29,300,1.35),0)]
M=np.zeros((L*SR,2),np.float32); info=[]
for name,t,y,src in T:
    i=round(t*SR); y=y[:len(M)-i]; M[i:i+len(y)]+=y; info.append(dict(name=name,start=round(t,3),end=round(t+len(y)/SR,3),source_start=src))
def room(t0,t1):
    m=round((t1-t0)*SR); x=np.stack([lp(rng.normal(size=m),380)+.05*lp(rng.normal(size=m),2500) for _ in 'LR'],1); f=int(.4*SR); e=np.ones(m); e[:f]=np.linspace(0,1,f); e[-f:]=np.linspace(1,0,f)
    M[round(t0*SR):round(t0*SR)+m]+=(x/np.sqrt((x**2).mean())*10**(-56/20)*e[:,None]).astype('f')
for u in ((13.2,65.3),(159.2,172.2),(333.6,359.55),(360.9,372)): room(*u)   # 静かな空気。二秒の沈黙だけは無音
q0,q1=round(359.15*SR),round(361.3*SR); M[q0:q1]=0      # 二秒の沈黙
M[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
print('後奏のつなぎ',p,q,'令和版の終わり',REIWA+len(r)/SR,'最大',abs(M).max()); assert abs(M).max()<.97
out=R/f'build/全体音声_{V}.wav'; assert not out.exists(),out
wavfile.write(out,SR,(M*32767).round().astype(np.int16))
(R/f'build/audio_{V}.json').write_text(json.dumps(dict(length=L,cut_reiwa=[p,q],silence=[359.15,361.3],tracks=info),ensure_ascii=False,indent=1))
for e in info: print(f"{e['name']}\t{e['start']:.2f}\t{e['end']:.2f}")
