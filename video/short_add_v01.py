"""各話の追加ショート 試作v01（縦1080×1920・24fps）。B=昭和版だけ／C=令和版だけ。
/usr/bin/python3 -B short_add_v01.py 1B|1C|2B|2C|3B|3C [--audio | --sheet 出力.jpg]
各話の本編の音・元絵だけを使う。新しい生成なし。歌は拍の合う所（小節の整数倍）で1か所だけ飛ばす。既存の動画は上書きしない。"""
import json, subprocess as sp, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal
from scipy.io import wavfile
V=Path(__file__).resolve().parent; KEY=sys.argv[1]; EP=int(KEY[0]); SR=48000; FPS=24
W,H=1080,1920; PY,PH=170,1350; cv2.setNumThreads(2)
FONT='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
WAV={1:'01/audio/v05_全体音声_案.wav',2:'02/build/全体音声_v02.wav',3:'03/build/全体音声_v04.wav'}
TITLE={1:('第一話　二番線の約束','The Promise on Platform 2'),2:('第二話　喫茶みずいろ','The Café That Kept a Secret'),
       3:('第三話　終電のレモンソーダ','Lemon Soda on the Last Train')}[EP]
A1,A2,A3='01/絵_差し替え/','02/絵/','03/絵/'
# NAR=(話, 本編の始, 終)／T0=歌の始まり（ショートの秒）／P=歌の区間（本編の秒）／OUT=歌詞の終わり／TAIL=結びの秒
# SHOTS・TX の時刻は本編の秒（語りの部分だけショートの秒を文字列で）
C={
'1B':dict(NAR=(1,37.58,42.0),T0=4.55,P=[(90.78,112.58),(131.78,156.0)],OUT=149.9,ERA='昭和',HOOK='汽車が着くたび、顔を上げる',
 SHOTS=[('0',A1+'v05/S1.png',(.56,.5,1.0),(.56,.44,1.07),0,None),(90.78,A1+'v05/S3.png',(.47,.5,1.0),(.47,.45,1.07),.12,None),
  (102.0,A1+'v05/S4.png',(.60,.5,1.0),(.62,.46,1.07),.12,None),(132.9,A1+'v05/S5.png',(.51,.5,1.0),(.51,.45,1.06),.12,None),(142.2,A1+'kiosk.png',(.72,.5,1.0),(.78,.48,1.10),.12,None)],
 TX=[('0','4.35','それから澄子は、\n汽車が着くたびに、\n顔を上げるのです。','Ever since, whenever a train arrives,\nSumiko looks up.'),
  (92.2,100.6,'ベルが鳴るたび\n髪をなおして','Each time the bell rings,\nI fix my hair,'),(102.1,109.7,'知らない人に\n頭をさげる',"then bow to someone\nI don't know."),
  (133.0,139.9,'泣いてなんかいません\n湯気が染みるの',"I'm not crying.\nIt's just the steam in my eyes."),(142.3,149.8,'汽車は今日も\n定刻どおり','Today, too,\nthe train is right on time.')]),
'1C':dict(NAR=None,T0=0,P=[(247.77,263.14),(285.585,297.0)],OUT=294.2,ERA='令和',HOOK='編みかけの袖、片方だけ',
 SHOTS=[(247.77,A1+'令和版C案_試作01/V34_編みかけの袖.png',(.40,.48,1.0),(.46,.45,1.08),0,None),(252.08,A1+'v03/empty.png',(.30,.29,1.74),(.30,.28,1.84),.42,None),
  (256.08,'01/絵_画風候補/令和の澄子/A_喫茶みずいろ_クリームソーダの回想_v01.png',(.46,.5,1.0),(.46,.46,1.05),.42,None),(259.7,A1+'v03/window.png',(.61,.5,1.0),(.61,.45,1.07),.12,None),
  (285.585,A1+'v03/tear.png',(.55,.42,1.15),(.55,.40,1.23),.12,None),(289.5,A1+'v03/rail.png',(.5,.5,1.0),(.5,.46,1.09),.42,None)],
 TX=[(248.6,252.15,'編みかけの袖\n片方だけで','A half-knit sweater\nwith just one sleeve,'),(252.2,256.15,'季節がひとつ\n先に着いたわ','and the next season\ngot here before you.'),
  (256.2,259.75,'あなたの訛り\nまねてみたなら','When I try to speak\nwith your accent,'),(259.8,263.1,'ガラスに映る\nわたしが笑う','the me in the window\nsmiles.'),
  (285.7,289.55,'泣いてなんかいません\n嘘をつきました',"I'm not crying.\nThat was a lie."),(289.6,294.1,'汽車よ一度\n遅れておいで','Dear train, be late,\njust this once.')]),
'2B':dict(NAR=(2,33.84,36.8),T0=3.05,P=[(90.24,105.44),(120.095,141.0)],OUT=135.3,ERA='昭和',HOOK='聞かれたときは、豆をひく',
 SHOTS=[('0',A2+'b03_koshu.png',(.74,.5,1.0),(.77,.56,1.28),0,'snow'),(90.24,A2+'a04_yokogao.png',(.64,.5,1.0),(.66,.45,1.07),.3,None),
  (98.8,A2+'a06_mame.png',(.44,.5,1.0),(.44,.46,1.09),.42,None),(120.3,A2+'a04_yokogao.png',(.66,.42,1.22),(.66,.40,1.32),.42,None),(127.1,A2+'a07_sato.png',(.38,.5,1.0),(.38,.5,1.12),.42,None)],
 TX=[('0','2.9','「売店の灯りは、\nまだついていますか」','“Is the light at the kiosk\nstill on?”'),
  (91.7,97.6,'聞かれぬかぎり\n言わずにおこう','Unless she asks,\nI will not say.'),(98.95,104.6,'聞かれたときは\n豆をひく',"And if she asks,\nI'll grind the beans."),
  (120.95,127.0,'知っているのに\n知らぬふり',"I know,\nand I pretend I don't."),(127.2,135.2,'砂糖をひとつ\n多めにそえる','I set one extra sugar\nby your cup.')]),
'2C':dict(NAR=None,T0=0,P=[(225.39,245.43),(271.415,296.0)],OUT=290.5,ERA='令和',HOOK='雪の夜ふけに、電話が鳴った',
 SHOTS=[(225.39,A2+'c06_sumaho.png',(.23,.5,1.0),(.23,.5,1.10),0,None),(230.0,A2+'v03_令和確認/K45_青年の電話.png',(.77,.5,1.0),(.77,.45,1.06),.42,'snow'),
  (236.4,A2+'c07_kire.png',(.33,.5,1.0),(.36,.48,1.18),.42,None),(271.5,A2+'c08_isu.png',(.75,.5,1.0),(.77,.5,1.10),.42,None),
  (278.9,A2+'c05_mado.png',(.28,.5,1.0),(.28,.46,1.05),.42,None),(282.4,A2+'c10_akari.png',(.60,.5,1.0),(.62,.46,1.12),.42,None)],
 TX=[(226.2,230.0,'電話が鳴った\n雪の夜ふけに','The telephone rang,\nlate one snowy night.'),(230.05,235.2,'受話器のむこう\n汽車の音','Behind the voice,\nthe sound of a train.'),
  (236.5,240.7,'名前も告げず\n切れたあとには','No name was given,\nand when it went dead,'),(240.75,245.0,'冷めた一杯\n残るだけ','one cold cup\nwas all that remained.'),
  (271.65,279.0,'今夜も椅子を\nひとつ空けとく','Tonight again,\nI keep one chair empty.'),(282.5,290.4,'明かりをひとつ\n消さずにおくよ',"I'll leave one light on\nfor you.")]),
'3B':dict(NAR=(1,24.9,29.75),T0=5.0,P=[(79.54,93.10),(136.90,156.0)],OUT=150.4,ERA='昭和',HOOK='あの娘がくれた、青いみかん',
 SHOTS=[('0',A1+'leave.png',(.60,.5,1.0),(.635,.5,1.0),0,None),('3.5',A1+'mikan.png',(.50,.5,1.0),(.46,.46,1.10),.42,None),(83.08,A3+'B_昭和の人物/B03_v01.png',(.47,.5,1.0),(.47,.46,1.07),.42,None),
  (86.42,A3+'B_昭和の人物/B04_v01.png',(.36,.5,1.0),(.36,.46,1.06),.12,None),(137.1,A3+'B_昭和の人物/B06_v01.png',(.435,.5,1.0),(.43,.45,1.06),.12,None),
  (143.9,A3+'B_昭和の人物/B08_v01.png',(.30,.5,1.0),(.74,.46,1.03),.12,None)],
 TX=[('0','3.4','都会へ発つ青年に、\n澄子が渡したのは、','To the young man leaving for the city,'),('3.55','4.85','みかんをひとつ。','Sumiko gave a single mandarin.'),
  (80.25,84.8,'青いみかんは\n終点まで','The green mandarin lasted\nto the end of the line.'),(86.55,92.4,'むいた指には\n朝まで香った','On the fingers that peeled it,\nthe scent stayed till dawn.'),
  (137.45,143.2,'窓に映った\n僕を相手に','Talking to myself\nin the window glass,'),(144.65,150.3,'ごめん　ごめんと\n言ってみる',"“I'm sorry, I'm sorry,”\nI try to say.")]),
'3C':dict(NAR=(3,57.35,59.65),T0=2.45,P=[(275.05,297.32)],OUT=297.3,ERA='令和',HOOK='僕が言うまで、言わないで',
 SHOTS=[('0',A3+'確認用/showa_S1_電話_v01.png',(.42,.40,1.30),(.42,.39,1.40),0,None),(275.05,A2+'v03_令和確認/K45_青年の電話.png',(.77,.5,1.0),(.77,.45,1.05),0,'snow'),
  (279.8,A3+'C_令和の人物/C10_v01.png',(.45,.5,1.0),(.45,.45,1.06),.42,'snow'),(285.0,A3+'C_令和の人物/C12_v01.png',(.72,.5,1.0),(.72,.48,1.05),.42,'snow'),
  (288.4,A3+'C_令和の人物/C01_v01.png',(.55,.48,1.35),(.55,.47,1.45),.42,None),(292.2,A3+'C_令和の人物/C13_v01.png',(.40,.5,1.0),(.40,.45,1.06),.42,None)],
 TX=[('0','2.3','「あの娘には、\n言わないでください」',"“Please don't tell her.”"),(275.5,279.8,'あの娘にだけは\n言わないで',"Please,\ndon't tell her."),
  (279.95,285.0,'僕が言うまで\n言わないで','Not until\nI tell her myself.'),(288.45,292.15,'終電の\nレモンソーダ','Lemon soda\non the last train'),(292.25,297.2,'最後のひと口\n甘いだけ','The last sip\nis nothing but sweet.')]),
}[KEY]
NAR,T0,P,ERA=C['NAR'],C['T0'],C['P'],C['ERA']
def Q(t):
    if isinstance(t,str): return float(t)
    k=T0
    for i,(a,b) in enumerate(P):
        if t<b or i==len(P)-1: return k+max(t-a,0)
        k+=b-a
END=Q(C['OUT']); LEN=round((END+3.0)*FPS)/FPS; N=round(LEN*FPS)
NAME=TITLE[0].split('　')[1]; O=V/f'0{EP}/build/ショート_追加_試作v01'; O.mkdir(exist_ok=True); AU=O/f'音声_{KEY}.wav'
SHOTS=[(Q(a),k,'昭和' if a.__class__ is str else ERA,p,q,x,f) for a,k,p,q,x,f in C['SHOTS']]
TX=[(Q(a),Q(b),j,e) for a,b,j,e in C['TX']]
def lufs(f):
    t=sp.run(['ffmpeg','-nostdin','-i',str(f),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.rsplit('Summary',1)[1]
    return float(t.split('I:')[1].split('LUFS')[0]),float(t.split('Peak:')[1].split('dBFS')[0])
def wav(e):
    sr,x=wavfile.read(V/WAV[e]); assert sr==SR; return x.astype('f')/32768
def train(d=4.2):   # 列車の走行音（計算）。3Cの結びだけに使う
    r=np.random.default_rng(7); m=int(d*SR); f=lambda v,c,b='low':signal.sosfilt(signal.butter(2,c,fs=SR,btype=b,output='sos'),v)
    v=f(r.normal(size=m),160)*6+f(r.normal(size=m),[180,420],'band')*.9
    t=np.arange(int(.3*SR))/SR; k=sum(g*np.exp(-t/T)*np.sin(2*np.pi*h*t) for h,g,T in ((74,1,.07),(142,.6,.05),(310,.25,.025)))
    for a in (.55,1.55,2.55):
        for u,g in ((0,1),(.17,.8)): i=int((a+u)*SR); v[i:i+len(k)]+=k*g*2.4
    v=f(v,900)*np.sin(np.linspace(0,np.pi,m))**2; return v*10**(-14/20)/abs(v).max()
def audio():
    y=np.zeros((round(LEN*SR)+SR*8,2),'f'); X=wav(EP)
    def put(x,a,b,t,i,o,g):
        z=x[round(a*SR):round(b*SR)].copy()*g; n,m=max(1,int(i*SR)),max(1,int(o*SR))
        z[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]; z[-m:]*=np.cos(np.linspace(0,np.pi/2,m))[:,None]
        k=round(t*SR); y[k:k+len(z)]+=z
    if NAR: put(wav(NAR[0]),NAR[1],NAR[2],0,.01,.04,1.)
    s=np.concatenate([X[round(a*SR):round(min(b,C['OUT'])*SR)] for a,b in P]); g=.17/np.sqrt((s**2).mean())
    k=T0
    for i,(a,b) in enumerate(P):      # つなぎ目は40ミリ秒の重ね
        last=i==len(P)-1; put(X,a-(.02 if i else 0),b+(0 if last else .02),k-(.02 if i else 0),.04 if i else .03,.04 if not last else (.06 if KEY=='3C' else .1),g); k+=b-a
    if KEY=='3C':   # 次の歌詞の直前で止めるので、最後の1.2秒の響き（計算）で余韻を足す
        r=np.random.default_rng(3); n=int(2.2*SR); h=r.normal(size=(n,2))*np.exp(-np.arange(n)/SR/.42)[:,None]; h=signal.sosfilt(signal.butter(2,[200,4500],fs=SR,btype='band',output='sos'),h,axis=0)
        e=round(k*SR); z=y[e-int(1.2*SR):e].copy(); w=signal.fftconvolve(z,h,axes=0); w*=.55*np.sqrt((z[-SR//2:]**2).mean())/np.sqrt((w[len(z):len(z)+SR//4]**2).mean())
        w[:len(z)-int(.12*SR)]=0; q=int(.12*SR); w[len(z)-q:len(z)]*=np.linspace(0,1,q)[:,None]; y[e-len(z):e-len(z)+len(w)]+=w.astype('f')
    if KEY=='3C': v=train(); i=round((END-.9)*SR); y[i:i+len(v)]+=v[:,None]
    y=y[:round(LEN*SR)]; m=int(1.4*SR); y[-m:]*=(np.cos(np.linspace(0,np.pi/2,m))**1.5)[:,None]
    tmp=O/f'_{KEY}_調整前.wav'; wavfile.write(tmp,SR,y); I,_=lufs(tmp); z=y*10**((-14.5-I)/20); p=abs(z).max(); lim=10**(-1.8/20); red=0
    if p>lim:
        from scipy.ndimage import minimum_filter1d,uniform_filter1d
        e=np.minimum(1,lim/np.maximum(abs(z).max(1),1e-9)); n=int(.005*SR); e=uniform_filter1d(minimum_filter1d(e,2*n+1),n); z*=e[:,None]; red=20*np.log10(e.min())
    wavfile.write(AU,SR,(np.clip(z,-1,1)*32767).round().astype('int16')); tmp.unlink(); print(KEY,'LEN',LEN,'END',round(END,2),'継ぎ目',[round(Q(a),2) for a,_ in P],'調整前',I,'抑え',round(float(red),2),'→',lufs(AU))
SEP=np.float32([[.62,.22,.08],[.12,.74,.14],[.10,.26,.72]])
rng=np.random.default_rng(1)
grain=[cv2.resize(rng.normal(0,4,(H//2,W//2)).astype('f'),(W,H)).astype('int8') for _ in range(6)]
art={}
LIFT=np.clip((np.arange(256)/255)**.90*255+3,0,255).astype('uint8')
def load(i):
    if i not in art:
        _,k,*_=SHOTS[i]; im=cv2.imread(str(V/k)); assert im is not None,k
        if k.startswith(A1) and SHOTS[i][2]=='昭和': im=np.clip(cv2.transform(im.astype('f'),SEP)*.93+12,0,255).astype('uint8')   # 第1話の昭和の色
        art[i]=im if k.startswith('01/') else cv2.LUT(im,LIFT)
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
    n=ja.count('\n')
    for i,l in enumerate(ja.split('\n')): line(d,l,1363-(n-i)*98,z,'white')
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
H1=max(T0,3.2)
T+=[(0,H1-.05,head(C['HOOK'],'#ffe9c4',62),.001),(H1,END,head(ERA+'版','#ffb86b' if ERA=='昭和' else '#9fd4ff',88),.15),(END+.1,LEN+1,end(),.35)]
T=[(a,b,cv2.cvtColor(l[:,:,:3],cv2.COLOR_RGB2BGR),l[:,:,3].astype('f')/255,fd) for a,b,l,fd in T]
def frame(k):
    t=k/FPS; i=max(j for j,s in enumerate(SHOTS) if s[0]<=t+1e-6); f=pic(i,t)
    if i+1<len(SHOTS):
        r=SHOTS[i+1][0]-t
        q=SHOTS[i+1][5]
        if q and r<q and SHOTS[i+1][2]==SHOTS[i][2]: f=cv2.addWeighted(f,r/q,pic(i+1,t),1-r/q,0)
    if t>END-.2: f=cv2.convertScaleAbs(f,alpha=1-.70*ease((t-END+.2)/.6))
    for a,b,c,m,fd in T:
        if a<=t<b:
            o=min(1,(t-a)/fd if a>0 else 1,(b-t)/fd); ys=np.where(m.any(1))[0]; y0,y1=ys[0],ys[-1]+1
            q=(m[y0:y1]*o)[:,:,None]; f[y0:y1]=(f[y0:y1]*(1-q)+c[y0:y1]*q).astype('uint8')
    if LEN-t<.5: f=cv2.convertScaleAbs(f,alpha=max(0,(LEN-t)/.5))
    return f
if __name__=='__main__':
    if '--sheet' in sys.argv:
        ts=[0,*[(a+c)/2 for a,c,*_ in TX],*[s[0]+.15 for s in SHOTS[1:]],LEN-1.2]; ts=(sorted(ts)+[LEN-1]*12)[:12]
        cv2.imwrite(sys.argv[-1],np.vstack([np.hstack([cv2.resize(frame(round(t*FPS)),(405,720),interpolation=cv2.INTER_AREA) for t in ts[r:r+6]]) for r in (0,6)])); sys.exit()
    if '--audio' in sys.argv: audio(); sys.exit()
    if not AU.exists(): audio()
    out=O/f'{NAME}_ショート{KEY[1]}_{ERA}版_試作v01.mp4'; assert not out.exists()
    p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(AU),
      '-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)],stdin=sp.PIPE)
    for k in range(N): p.stdin.write(frame(k).tobytes())
    p.stdin.close(); assert p.wait()==0; print(out,N)
