"""第1話ショート 試作v01（縦1080×1920・24fps）。/usr/bin/python3 -B short_v01.py [--sheet]
本編v09の音・元絵を使う。新しい生成なし。列車の走行音だけ計算で作る。既存ファイルは上書きしない。"""
import json, subprocess as sp, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal
from scipy.io import wavfile
R=Path(__file__).resolve().parent; O=R/'build/ショート_第1話_試作v01'; SR=48000; FPS=24
W,H=1080,1920; PY,PH=170,1350; LEN=41.75; N=round(LEN*FPS); cv2.setNumThreads(2)
FONT='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
SRC='audio/v05_全体音声_案.wav'
# 音：本編の秒 → ショートの秒
NAR=(30.52,33.85,0.0); SHO=(113.42,132.35,3.35); REI=(210.42,229.42,22.75)
S=lambda x:x-SHO[0]+SHO[2]
Q=lambda x:x-REI[0]+REI[2]
CUT=22.45   # 昭和版と令和版の境目
END=Q(226.5)
def lufs(f):
    t=sp.run(['ffmpeg','-nostdin','-i',str(f),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    t=t.rsplit('Summary',1)[1]
    return float(t.split('I:')[1].split('LUFS')[0]),float(t.split('Peak:')[1].split('dBFS')[0])
def audio():
    sr,x=wavfile.read(R/SRC); assert sr==SR; x=x.astype('f')/32768
    y=np.zeros((round(LEN*SR),2),'f')
    def put(seg,i,o,g=1.):
        a,b,t=seg; z=x[round(a*SR):round(b*SR)].copy()*g; n,m=int(i*SR),int(o*SR)
        z[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2; z[-m:]*=np.cos(np.linspace(0,np.pi/2,m))[:,None]**2
        k=round(t*SR); z=z[:len(y)-k]; y[k:k+len(z)]+=z
    put(NAR,.01,.04); put(SHO,.03,.90,1.09); put(REI,.008,1.3,.96)
    # 列車の走行音（第3話 mix.py と同じ作り方）
    rng=np.random.default_rng(7); d=2.6; m=int(d*SR)
    f=lambda v,c,b='low':signal.sosfilt(signal.butter(2,c,fs=SR,btype=b,output='sos'),v)
    v=f(rng.normal(size=m),160)*6+f(rng.normal(size=m),[180,420],'band')*.9
    t=np.arange(int(.3*SR))/SR; k=sum(g*np.exp(-t/T)*np.sin(2*np.pi*h*t) for h,g,T in ((74,1,.07),(142,.6,.05),(310,.25,.025)))
    for a in (.55,1.55):
        for u,g in ((0,1),(.17,.8)): i=int((a+u)*SR); v[i:i+len(k)]+=k*g*2.4
    v=f(v,900)*np.sin(np.linspace(0,np.pi,m))**2; v*=10**(-15/20)/abs(v).max()
    i=round(20.95*SR); y[i:i+m]+=v[:,None]
    tmp=O/'_音声_調整前.wav'; wavfile.write(tmp,SR,y)
    I,_=lufs(tmp); g=10**((-14.5-I)/20); z=y*g
    p=abs(z).max(); print('調整前',I,'gain dB',round(20*np.log10(g),2),'peak dB',round(20*np.log10(p),2))
    lim=10**(-1.8/20)
    if p>lim:   # 山だけをゆっくり下げる（先読み5ms）
        e=np.minimum(1,lim/np.maximum(abs(z).max(1),1e-9)); n=int(.005*SR)
        from scipy.ndimage import minimum_filter1d,uniform_filter1d
        e=uniform_filter1d(minimum_filter1d(e,2*n+1),n); z*=e[:,None]; print('最大の抑え dB',round(20*np.log10(e.min()),2))
    wavfile.write(O/'音声.wav',SR,(np.clip(z,-1,1)*32767).round().astype('int16')); tmp.unlink()
# 開始, 絵, 時代, (cx,cy,拡大)の始点→終点
SHOTS=[(0,'leave','昭和',(.54,.5,1.0),(.635,.5,1.0)),
 (3.35,'faceS','昭和',(.515,.5,1.0),(.515,.44,1.07)),
 (S(118.3),'S1','昭和',(.50,.45,1.07),(.50,.5,1.0)),
 (S(123.0),'knit_station','昭和',(.715,.5,1.0),(.80,.52,1.28)),
 (CUT,'A','令和',(.50,.5,1.0),(.50,.46,1.05)),
 (Q(214.29),'V28_駅のスマホ','令和',(.57,.5,1.0),(.58,.45,1.07)),
 (Q(218.08),'R6','令和',(.51,.5,1.0),(.51,.45,1.05)),
 (Q(221.79),'platform','令和',(.60,.5,1.0),(.625,.5,1.04))]
TX=[(0.0,3.25,'春には帰る。\nこの二番線に。',"“I'll be back in spring.\nRight here, on Platform 2.”"),
 (S(113.5),S(122.1),'二番線の約束\nまだ捨てられず',"Our promise on Platform 2,\nI still can't let it go."),
 (S(123.3),S(131.5),'時刻表の春に\n折り目をつけた','I folded down the page\nfor spring.'),
 (Q(210.42),Q(214.1),'二番線の約束\nまだ捨てられず',"Our promise on Platform 2,\nI still can't let it go."),
 (Q(214.4),Q(218.1),'時刻表の春に\n折り目をつけた','I folded down the page\nfor spring.'),
 (Q(218.2),Q(221.8),'泣いてなんかいません\n湯気が染みるの',"I'm not crying.\nIt's just the steam in my eyes."),
 (Q(221.9),Q(226.2),'汽車は今日も\n定刻どおり','Today, too,\nthe train is right on time.')]
src={s['img']:s['source'] for s in json.loads((R/'timeline_v09.json').read_text())['shots']}
SEP=np.float32([[.62,.22,.08],[.12,.74,.14],[.10,.26,.72]])
rng=np.random.default_rng(1)
grain=[cv2.resize(rng.normal(0,5,(H//2,W//2)).astype('f'),(W,H)).astype('int8') for _ in range(6)]
art={}
def load(i):
    if i not in art:
        _,k,era,*_=SHOTS[i]; im=cv2.imread(str(R/src[k])); assert im is not None
        if era=='昭和': im=np.clip(cv2.transform(im.astype('f'),SEP)*.93+12,0,255).astype('uint8')
        art[i]=im
    return art[i]
# 絵の下端は歌詞のために暗く、上端は背景になじませる
yy=np.arange(H,dtype='f')
ramp=np.interp(yy,[PY,PY+70,1080,1400,PY+PH],[0,1,1,.30,0]).astype('f')
RM=cv2.merge([np.repeat(ramp[:,None],W,1)]*3)
BG=np.full((H,W,3),(26,16,12),'uint8')   # BGR 濃紺
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def pic(i,t):
    im=load(i); a=SHOTS[i][0]; b=SHOTS[i+1][0] if i+1<len(SHOTS) else LEN
    u=ease((t-a)/(b-a)); p,q=SHOTS[i][3:]; cx,cy,z=[m+(n-m)*u for m,n in zip(p,q)]
    h,w=im.shape[:2]; s=PH/h*z; x,y=cx*w,cy*h
    x=min(max(x,W/2/s),w-W/2/s); y=min(max(y,PH/2/s),h-PH/2/s)
    f=cv2.warpAffine(im,np.float32([[s,0,W/2-s*x],[0,s,PH/2-s*y]]),(W,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    c=BG.copy(); c[PY:PY+PH]=f; c=cv2.add(cv2.multiply(c,RM,dtype=cv2.CV_32F),cv2.multiply(BG,1-RM,dtype=cv2.CV_32F),dtype=cv2.CV_8U)
    if SHOTS[i][2]=='昭和': g=grain[int(t*FPS)//2%6]; c=cv2.add(c,cv2.merge([g]*3),dtype=cv2.CV_8U)
    return c
def fnt(s,w=2): return ImageFont.truetype(FONT,s,index=w)
def line(d,txt,y,size,fill,gap=.05,stroke=6,cx=W/2):
    f=fnt(size); ad=[f.getlength(c)+size*gap for c in txt]; tw=sum(ad)-size*gap; x=cx-tw/2
    assert x>=80 and x+tw<=W-80,(txt,tw)
    for c,a in zip(txt,ad): d.text((x,y),c,font=f,anchor='lm',fill=fill,stroke_width=stroke,stroke_fill='#0c1019'); x+=a
def lyr(ja,en):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for i,l in enumerate(ja.split('\n')): line(d,l,1265+i*98,76,'white')
    for i,l in enumerate(en.split('\n')): line(d,l,1452+i*46,37,'#f0e6d2',gap=0,stroke=4)
    return np.array(im)
def head(txt,col,size):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); line(d,txt,118,size,col,gap=.12 if size>70 else .02,stroke=4); return np.array(im)
def end():
    im=Image.new('RGBA',(W,H)); lg=Image.open(R/'../03/build/共通カード_v01/共通ロゴ_透過.png').convert('RGBA')
    lg=lg.crop(lg.getbbox()); lw=800; lg=lg.resize((lw,round(lg.height*lw/lg.width)),Image.LANCZOS)
    im.alpha_composite(lg,((W-lw)//2,560)); d=ImageDraw.Draw(im); y=560+lg.height
    line(d,'第一話　二番線の約束',y+95,58,'white'); line(d,'The Promise on Platform 2',y+165,37,'#f0e6d2',gap=0,stroke=4)
    line(d,'続きは本編で',y+330,84,'#ffd7a0',gap=.08); line(d,'Watch the full story',y+410,38,'#f0e6d2',gap=0,stroke=4)
    return np.array(im)
T=[(a,b,lyr(j,e),.12) for a,b,j,e in TX]
T+=[(0,3.3,head('昭和版と令和版、どっち派？','#ffe9c4',68),.001),(3.35,CUT-.35,head('昭和版','#ffb86b',88),.15),
    (CUT+.2,END,head('令和版','#9fd4ff',88),.15),(END+.1,LEN+1,end(),.35)]
T=[(a,b,cv2.cvtColor(l[:,:,:3],cv2.COLOR_RGB2BGR),l[:,:,3].astype('f')/255,fd) for a,b,l,fd in T]
def frame(k):
    t=k/FPS; i=max(j for j,s in enumerate(SHOTS) if s[0]<=t+1e-6); f=pic(i,t)
    if i+1<len(SHOTS):
        r=SHOTS[i+1][0]-t
        q=.12 if i==1 else .42   # 昭和の顔から顔へは二重に見えないよう短く
        if r<q and SHOTS[i+1][2]==SHOTS[i][2]: f=cv2.addWeighted(f,r/q,pic(i+1,t),1-r/q,0)
    v=min(1,abs(t-CUT)/.45)     # 境目の短い暗転
    if v<1: f=cv2.convertScaleAbs(f,alpha=max(.0,v))
    if t>END-.2: f=cv2.convertScaleAbs(f,alpha=1-.70*ease((t-END+.2)/.6))
    for a,b,c,m,fd in T:
        if a<=t<b:
            o=min(1,(t-a)/fd if a>0 else 1,(b-t)/fd); ys=np.where(m.any(1))[0]; y0,y1=ys[0],ys[-1]+1
            q=(m[y0:y1]*o)[:,:,None]; f[y0:y1]=(f[y0:y1]*(1-q)+c[y0:y1]*q).astype('uint8')
    if LEN-t<.5: f=cv2.convertScaleAbs(f,alpha=max(0,(LEN-t)/.5))
    return f
if __name__=='__main__':
    if '--sheet' in sys.argv:
        ts=[.0,2.9,5,10,13.5,20,22.2,24,28,32,36,40]
        cv2.imwrite(sys.argv[-1],np.vstack([np.hstack([cv2.resize(frame(round(t*FPS)),(405,720),interpolation=cv2.INTER_AREA) for t in ts[r:r+6]]) for r in (0,6)])); sys.exit()
    if '--audio' in sys.argv: audio(); sys.exit()
    if not (O/'音声.wav').exists(): audio()
    out=O/'二番線の約束_ショート_試作v01.mp4'; assert not out.exists()
    p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(O/'音声.wav'),
      '-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)],stdin=sp.PIPE)
    for k in range(N): p.stdin.write(frame(k).tobytes())
    p.stdin.close(); assert p.wait()==0; print(out,N)
