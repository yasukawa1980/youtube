"""第2話・第3話ショート 試作v01（縦1080×1920・24fps）。型は 01/short_v01.py と同じ。
/usr/bin/python3 -B short_v01_ep23.py 2|3 [--audio | --sheet 出力.jpg]
各話の本編の音・元絵を使う。新しい生成なし。つなぎの音（雨・列車）だけ計算で作る。既存の動画は上書きしない。"""
import json, subprocess as sp, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal
from scipy.io import wavfile
V=Path(__file__).resolve().parent; EP=int(sys.argv[1]); SR=48000; FPS=24
W,H=1080,1920; PY,PH=170,1350; cv2.setNumThreads(2)
FONT='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
# 本編の秒（始, 終, ショートの秒）。SF=昭和版の消え際の長さ
if EP==2:
    NAME='喫茶みずいろ'; R=V/'02'; SRC='build/全体音声_v02.wav'
    NAR=(42.0,44.4,0.0); SHO=(105.42,120.0,2.75); REI=(194.66,219.21,17.80); SF=.9; CUT=17.50; OUT=216.3; LEN=42.375; BRIDGE='rain'
    TITLE=('第二話　喫茶みずいろ','The Café That Kept a Secret')
else:
    NAME='終電のレモンソーダ'; R=V/'03'; SRC='build/全体音声_v04.wav'
    NAR=(20.66,24.45,0.0); SHO=(123.33,137.13,4.0); REI=(215.04,236.02,18.27); SF=.6; CUT=17.97; OUT=233.1; LEN=39.25; BRIDGE='train'
    TITLE=('第三話　終電のレモンソーダ','Lemon Soda on the Last Train')
O=R/f'build/ショート_第{EP}話_試作v01'; O.mkdir(exist_ok=True); N=round(LEN*FPS)
S=lambda x:x-SHO[0]+SHO[2]
Q=lambda x:x-REI[0]+REI[2]
END=Q(OUT)
def lufs(f):
    t=sp.run(['ffmpeg','-nostdin','-i',str(f),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    t=t.rsplit('Summary',1)[1]
    return float(t.split('I:')[1].split('LUFS')[0]),float(t.split('Peak:')[1].split('dBFS')[0])
def audio():
    sr,x=wavfile.read(R/SRC); assert sr==SR; x=x.astype('f')/32768
    y=np.zeros((round(LEN*SR),2),'f')
    def put(seg,i,o,g=1.):
        if seg is not NAR: g=.17/np.sqrt((x[round(seg[0]*SR):round((seg[1]-1)*SR)]**2).mean())
        a,b,t=seg; z=x[round(a*SR):round(b*SR)].copy()*g; n,m=int(i*SR),int(o*SR)
        z[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2; z[-m:]*=np.cos(np.linspace(0,np.pi/2,m))[:,None]**2
        k=round(t*SR); z=z[:len(y)-k]; y[k:k+len(z)]+=z
    put(NAR,.01,.04); put(SHO,.03,SF,1.0); put(REI,.008,1.3,1.0)
    # 昭和版と令和版の大きさをそろえる
    rng=np.random.default_rng(7); d=2.6; m=int(d*SR)
    f=lambda v,c,b='low':signal.sosfilt(signal.butter(2,c,fs=SR,btype=b,output='sos'),v)
    v=f(rng.normal(size=m),160)*6+f(rng.normal(size=m),[180,420],'band')*.9
    t=np.arange(int(.3*SR))/SR; k=sum(g*np.exp(-t/T)*np.sin(2*np.pi*h*t) for h,g,T in ((74,1,.07),(142,.6,.05),(310,.25,.025)))
    if BRIDGE=='train':
        for a in (.55,1.55):
            for u,g in ((0,1),(.17,.8)): i=int((a+u)*SR); v[i:i+len(k)]+=k*g*2.4
        v=f(v,900)
    else: v=f(rng.normal(size=m),[700,6500],'band')+.35*f(rng.normal(size=m),[250,700],'band')   # 雨
    v=v*np.sin(np.linspace(0,np.pi,m))**2; v*=10**((-15 if BRIDGE=='train' else -19)/20)/abs(v).max()
    i=round((CUT-1.5)*SR); y[i:i+m]+=v[:,None]
    tmp=O/'_音声_調整前.wav'; wavfile.write(tmp,SR,y)
    I,_=lufs(tmp); g=10**((-14.5-I)/20); z=y*g
    p=abs(z).max(); print('調整前',I,'gain dB',round(20*np.log10(g),2),'peak dB',round(20*np.log10(p),2))
    lim=10**(-1.8/20)
    if p>lim:   # 山だけをゆっくり下げる（先読み5ms）
        e=np.minimum(1,lim/np.maximum(abs(z).max(1),1e-9)); n=int(.005*SR)
        from scipy.ndimage import minimum_filter1d,uniform_filter1d
        e=uniform_filter1d(minimum_filter1d(e,2*n+1),n); z*=e[:,None]; print('最大の抑え dB',round(20*np.log10(e.min()),2))
    wavfile.write(O/'音声.wav',SR,(np.clip(z,-1,1)*32767).round().astype('int16')); tmp.unlink()
# 開始, 元絵（video/ から）, 時代, (cx,cy,拡大)の始点→終点, 前の絵からの重なり秒, 動き
if EP==2:
    G='02/絵/'
    SHOTS=[(0,G+'a05_mado.png','昭和',(.29,.33,1.45),(.29,.33,1.55),0,None),
     (2.75,G+'店名入り/a01_yukimise.png','昭和',(.29,.5,1.0),(.28,.44,1.10),.3,'snow'),
     (S(109.35),G+'a04_yokogao.png','昭和',(.66,.5,1.0),(.66,.45,1.06),.42,None),
     (S(112.92),G+'a03_neru.png','昭和',(.52,.5,1.0),(.525,.5,1.10),.42,None),
     (CUT,G+'c09_glass.png','令和',(.73,.5,1.0),(.735,.45,1.06),0,'rain'),
     (Q(199.21),G+'c07_kire.png','令和',(.505,.40,1.26),(.50,.40,1.29),.42,None),
     (Q(204.29),G+'c03_master.png','令和',(.31,.45,1.12),(.30,.42,1.22),.42,None),
     (Q(208.79),G+'v03_令和確認/K41_角砂糖.png','令和',(.56,.5,1.0),(.55,.48,1.08),.42,None)]
    TX=[(0.0,2.6,'「あの娘には、\n言わないでください」',"“Please don't tell her.”"),
     (S(105.8),S(112.8),'喫茶みずいろ\n苦いのは','Café Mizuiro:\nlet the only bitter thing'),
     (S(113.1),S(119.0),'珈琲だけに\nしておきな','be the coffee\nin your cup.'),
     (Q(195.2),Q(199.15),'喫茶みずいろ\n苦いのは','Café Mizuiro:\nlet the only bitter thing'),
     (Q(199.25),Q(204.3),'珈琲だけに\nしておきな','be the coffee\nin your cup.'),
     (Q(204.4),Q(208.8),'知っているのに\n知らぬふり',"I know,\nand I pretend I don't."),
     (Q(208.9),Q(216.0),'砂糖をひとつ\n多めにそえる','I set one extra sugar\nby your cup.')]
else:
    G='03/絵/'
    SHOTS=[(0,'02/絵/b03_koshu.png','昭和',(.74,.5,1.0),(.77,.56,1.28),0,'snow'),
     (4.0,G+'A_風景小道具/A03_v01.png','昭和',(.42,.5,1.0),(.425,.45,1.10),.3,None),
     (S(130.71),G+'B_昭和の人物/B06_v01.png','昭和',(.435,.5,1.0),(.43,.45,1.05),.42,None),
     (CUT,G+'A_風景小道具/A22_v01.png','令和',(.515,.5,1.0),(.515,.48,1.10),0,'snow'),
     (Q(219.08),G+'C_令和の人物/C06_v01.png','令和',(.455,.5,1.0),(.45,.45,1.04),.42,None),
     (Q(224.3),G+'編集用/C07_反射.png','令和',(.36,.5,1.0),(.735,.5,1.0),.42,None),
     (Q(230.5),G+'編集用/窓_反射.png','令和',(.735,.5,1.0),(.735,.42,1.07),.12,None)]
    TX=[(0.0,3.85,'「春には帰る」と\n約束した、あの青年です。','The young man who had promised,\n“I\'ll be back in spring.”'),
     (S(123.55),S(129.4),'終電の\nレモンソーダ','Lemon soda\non the last train'),
     (S(131.0),S(136.6),'ひと駅ごとに\nひと口ずつ','One sip\nfor every station,'),
     (Q(215.25),Q(219.05),'終電の\nレモンソーダ','Lemon soda\non the last train'),
     (Q(219.2),Q(224.25),'ひと駅ごとに\nひと口ずつ','One sip\nfor every station,'),
     (Q(224.35),Q(229.05),'窓に映った\n僕を相手に','talking to myself\nin the window glass,'),
     (Q(229.15),Q(232.95),'ごめん　ごめんと\n言ってみる',"“I'm sorry, I'm sorry,”\nI try to say.")]
rng=np.random.default_rng(1)
grain=[cv2.resize(rng.normal(0,4,(H//2,W//2)).astype('f'),(W,H)).astype('int8') for _ in range(6)]
art={}
LIFT=np.clip((np.arange(256)/255)**.90*255+3,0,255).astype('uint8')
def load(i):
    if i not in art:
        _,k,*_=SHOTS[i]; im=cv2.imread(str(V/k)); assert im is not None,k
        art[i]=cv2.LUT(im,LIFT)
    return art[i]
# 絵の下端は歌詞のために暗く、上端は背景になじませる
yy=np.arange(H,dtype='f')
ramp=np.interp(yy,[PY,PY+70,1080,1400,PY+PH],[0,1,1,.30,0]).astype('f')
RM=cv2.merge([np.repeat(ramp[:,None],W,1)]*3)
BG=np.full((H,W,3),(26,16,12),'uint8')   # BGR 濃紺
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
flk=rng.random((120,5)); rn=rng.random((150,4))
def weather(f,kind,t):
    o=np.zeros((PH//2,W//2),'uint8')
    if kind=='snow':
        for a,b,z,p,q in flk:
            y=(b*PH+(28+70*z)*t)%(PH+40)-20; x=(a*W+14*np.sin(t*.7+p*6.3)-10*t*z)%W
            cv2.circle(o,(int(x*4),int(y*4)),int((1+2*z)*4),int(70+120*z),-1,cv2.LINE_AA,3)
        o=cv2.GaussianBlur(o,(3,3),.8); g=.50
    else:
        for a,b,z,p in rn:
            y=(b*PH+(900+500*z)*t)%(PH+120)-60; x=a*W; n=22+30*z
            cv2.line(o,(int(x*4),int(y*4)),(int((x-3)*4),int((y+n)*4)),int(60+70*z),1,cv2.LINE_AA,3)
        g=.34
    o=cv2.resize(o,(W,PH)); return cv2.add(f,cv2.convertScaleAbs(cv2.merge([o]*3),alpha=g))
def pic(i,t):
    im=load(i); a=SHOTS[i][0]; b=SHOTS[i+1][0] if i+1<len(SHOTS) else LEN
    u=ease((t-a)/(b-a)); p,q=SHOTS[i][3:5]; cx,cy,z=[m+(n-m)*u for m,n in zip(p,q)]
    h,w=im.shape[:2]; s=PH/h*z; x,y=cx*w,cy*h
    x=min(max(x,W/2/s),w-W/2/s); y=min(max(y,PH/2/s),h-PH/2/s)
    f=cv2.warpAffine(im,np.float32([[s,0,W/2-s*x],[0,s,PH/2-s*y]]),(W,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if SHOTS[i][6]: f=weather(f,SHOTS[i][6],t)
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
    z=76 if max(map(len,ja.split('\n')))<=10 else 66
    for i,l in enumerate(ja.split('\n')): line(d,l,1265+i*98,z,'white')
    for i,l in enumerate(en.split('\n')): line(d,l,1452+i*46,37,'#f0e6d2',gap=0,stroke=4)
    return np.array(im)
def head(txt,col,size):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); line(d,txt,118,size,col,gap=.12 if size>70 else .02,stroke=4); return np.array(im)
def end():
    im=Image.new('RGBA',(W,H)); lg=Image.open(V/'03/build/共通カード_v01/共通ロゴ_透過.png').convert('RGBA')
    lg=lg.crop(lg.getbbox()); lw=800; lg=lg.resize((lw,round(lg.height*lw/lg.width)),Image.LANCZOS)
    im.alpha_composite(lg,((W-lw)//2,560)); d=ImageDraw.Draw(im); y=560+lg.height
    line(d,TITLE[0],y+95,58,'white'); line(d,TITLE[1],y+165,37,'#f0e6d2',gap=0,stroke=4)
    line(d,'続きは本編で',y+330,84,'#ffd7a0',gap=.08); line(d,'Watch the full story',y+410,38,'#f0e6d2',gap=0,stroke=4)
    return np.array(im)
T=[(a,b,lyr(j,e),.12) for a,b,j,e in TX]
T+=[(0,SHO[2]-.05,head('昭和版と令和版、どっち派？','#ffe9c4',68),.001),(SHO[2],CUT-.35,head('昭和版','#ffb86b',88),.15),
    (CUT+.2,END,head('令和版','#9fd4ff',88),.15),(END+.1,LEN+1,end(),.35)]
T=[(a,b,cv2.cvtColor(l[:,:,:3],cv2.COLOR_RGB2BGR),l[:,:,3].astype('f')/255,fd) for a,b,l,fd in T]
def frame(k):
    t=k/FPS; i=max(j for j,s in enumerate(SHOTS) if s[0]<=t+1e-6); f=pic(i,t)
    if i+1<len(SHOTS):
        r=SHOTS[i+1][0]-t
        q=SHOTS[i+1][5]
        if q and r<q and SHOTS[i+1][2]==SHOTS[i][2]: f=cv2.addWeighted(f,r/q,pic(i+1,t),1-r/q,0)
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
        ts=[0,1.5,*[a+.6 for a,*_ in SHOTS[1:]],CUT-1,END-.6,LEN-1.5]; ts=(ts+[LEN-1]*12)[:12]
        cv2.imwrite(sys.argv[-1],np.vstack([np.hstack([cv2.resize(frame(round(t*FPS)),(405,720),interpolation=cv2.INTER_AREA) for t in ts[r:r+6]]) for r in (0,6)])); sys.exit()
    if '--audio' in sys.argv: audio(); sys.exit()
    if not (O/'音声.wav').exists(): audio()
    out=O/f'{NAME}_ショート_試作v01.mp4'; assert not out.exists()
    p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(O/'音声.wav'),
      '-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)],stdin=sp.PIPE)
    for k in range(N): p.stdin.write(frame(k).tobytes())
    p.stdin.close(); assert p.wait()==0; print(out,N)
