"""第3話 試写v02の全体音声。/usr/bin/python3 mix_v02.py → build/全体音声_v04.wav・build/audio_v04.json
試写v01の音声（mix.py v02＝全体音声_v02.wav）と同じ計算をなぞり、了承済みの5点だけを替える。元の曲・語り・mix.pyは変えない。
全体音声_v03.wavは丸椅子の音が小さすぎた途中版（不採用）。"""
import json
from pathlib import Path
import numpy as np
R0=Path(__file__).resolve().parent; src=(R0/'mix.py').read_text(); head,tail=src.split('M=np.zeros((L*SR,2),np.float32)'); assert 'room(' in tail
exec(compile(head.replace('__file__',repr(str(R0/'mix.py'))),'mix.py','exec'))      # 曲・語り・v01の音を同じ乱数で用意
OLD,L=372,373.25; CHAIR=-23.4; r2=np.random.default_rng(12)
def env(m,a,b):
    e=np.ones(m); i,j=int(a*SR),int(b*SR); e[:i]=np.sin(np.linspace(0,np.pi/2,i))**2; e[-j:]=np.cos(np.linspace(0,np.pi/2,j))**2; return e
def far(x,db,room=.18,wet=.18):
    """小さな残りだけを足して左右に広げる。最大値をdbに合わせる"""
    m=int(room*SR); t=np.arange(m)/SR; x=np.pad(x,(0,m)); y=np.stack([x,x],1)
    for c in (0,1): h=lp(r2.normal(size=m)*np.exp(-t/(room/6)),1800); y[:,c]+=wet*signal.fftconvolve(x,h/np.sqrt((h**2).sum()))[:len(x)]
    return (y/abs(y).max()*10**(db/20)).astype('f')
def chair2():
    """木の脚が床をこする音。周期のある鳴りをやめ、ざらつきの粒と幅の広い木の響きだけで作る。終わりの打音なし"""
    d=.74; m=int(d*SR); t=np.arange(m)/SR; n=r2.normal(size=m)
    g=np.abs(lp(r2.normal(size=m),55)); g=g/g.mean(); g2=np.abs(lp(r2.normal(size=m),9)); g2=g2/g2.mean()      # 引っかかりのむら
    grit=(r2.random(m)<420/SR)*r2.exponential(1,m)*r2.choice([-1,1],m)                                         # 砂を噛む細かな粒（不規則）
    x=bp(n,220,900)*1.0+bp(n,900,2600)*.55+bp(n,2600,5200)*.10; x=x/x.std()*(.35+.65*g**.8)*(.6+.4*g2**.6)
    z=bp(grit,300,3000,1); x=x+z/z.std()*.55
    s=np.interp(t,[0,.05,.30,.52,d],[.5,1,.82,.62,0]); x=lp(x*s*env(m,.035,.20),4200)
    y=far(x,0,.16,.14); y=y/np.sqrt((y**2).mean()); y=np.tanh(y/2.6)                                             # 粒の飛び出しだけ丸め、全体の大きさをv01より約4dB下にそろえる
    return (y/abs(y).max()*10**(CHAIR/20)).astype('f')
def hook2():
    """樹脂の受話器が二つの受けに順に乗る、低く短い「カチャッ」。鳴り続ける高い成分を入れない"""
    x=np.zeros(int(.22*SR))
    def hit(t0,g,f):
        m=int(.07*SR); t=np.arange(m)/SR; q=bp(r2.normal(size=m),350,2100)*np.exp(-t/.0045)*1.0+bp(r2.normal(size=m),160,620)*np.exp(-t/.011)*1.5
        q=q/abs(q).max()+.55*np.exp(-t/.012)*np.sin(2*np.pi*f*t)+.22*np.exp(-t/.006)*np.sin(2*np.pi*f*3.7*t); q*=np.clip(t/.0006,0,1); i=int(t0*SR); x[i:i+m]+=q*g
    hit(.004,.50,176); hit(.066,1.0,128); hit(.081,.28,205)
    return far(lp(x,2800),-19.5,.12,.10)
def train2(d,db):
    """v01と同じ作りの遠い汽車。ゆっくり近づき、暗転と一緒に引く"""
    m=int(d*SR); x=lp(r2.normal(size=m),160)*6+bp(r2.normal(size=m),180,300)*.9; k=modes([(74,1,.07),(142,.6,.05),(310,.25,.025)],.3)
    for t in np.arange(.35,d-.5,1.35):
        for u,g in ((0,1),(.17,.8)): i=int((t+u)*SR); e=k[:m-i]; x[i:i+len(e)]+=e*g*1.7
    return st(lp(x,900)*env(m,1.5,1.35),db)
new={'冒頭 令和版サビ':(1.66,cut(r0,57.53,62.9,.03,1.2),57.53),'音 受話器を戻す':(60.75,hook2(),0),'音 丸椅子の脚':(361.42,chair2(),0),'音 最初の汽車':(368.9,train2(L-368.9-.05,-29),0)}
T=[(n,*new[n]) if n in new else (n,t,y,a) for n,t,y,a in T if n!='音 売店のシャッター']
M=np.zeros((round(OLD*SR),2),np.float32); info=[]; X=np.zeros((round(L*SR),2),np.float32)
for n,t,y,a in T:
    i=round(t*SR); D=X if n=='音 最初の汽車' else M; y=y[:len(D)-i]; D[i:i+len(y)]+=y; info.append(dict(name=n,start=round(t,3),end=round(t+len(y)/SR,3),source_start=a))
body=tail.split('def room',1)[1].split('q0,q1=',1)[0]; exec('def room'+body)      # 静かな空気もv01と同じ
q0,q1=round(359.15*SR),round(361.3*SR); M[q0:q1]=0
X[:len(M)]+=M
m=round(2.05*SR); a0=round((L-2.05)*SR); f=int(.4*SR); x=np.stack([lp(r2.normal(size=m),380)+.05*lp(r2.normal(size=m),2500) for _ in 'LR'],1); e=np.ones(m); i=round((371.6-(L-2.05))*SR); e[:i]=0; e[i:i+f]=np.linspace(0,1,f)
X[a0:a0+m]+=(x/np.sqrt((x**2).mean())*10**(-56/20)*e[:,None]).astype('f')      # 延ばした分の空気
X[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
assert abs(X).max()<.97; out=R0/'build/全体音声_v04.wav'; assert not out.exists(),out
wavfile.write(out,SR,(X*32767).round().astype(np.int16))
(R0/'build/audio_v04.json').write_text(json.dumps(dict(length=L,base='mix.py v02',cut_reiwa=[p,q],silence=[359.15,361.3],tracks=info),ensure_ascii=False,indent=1))
print('最大',abs(X).max())
