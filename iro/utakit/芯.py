"""IROのうた 第2作から共通の組み立て道具。各作の設定は iro/IROのうたNN/設定.py。
窓＝(x,y,幅) は元絵を幅1664とみなした座標。縦は 幅×画面の縦横比。はみ出す分は自動で内側へ寄せる。"""
import os,sys,importlib.util
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 時刻 import 当てる
R=os.path.dirname(os.path.abspath(__file__))+'/../'
F=24;cv2.setNumThreads(3)
G='/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc';G7='/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc';M='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
滑=lambda u:u*u*(3-2*u)
def 設定(n):
    s=importlib.util.spec_from_file_location(f'settei{n}',f'{R}IROのうた0{n}/設定.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    m.n=n;m.B=os.path.expanduser('~/Desktop/BGM/IRO/Songs/'+m.フォルダ+'/');m.A=m.B+'絵/'
    L,o,_=当てる(n);m.歌={}
    for l,q in zip(L,o):m.歌[l[0]]=[q[0],q[1],l[1],l[3]]
    for k,v in m.直し.items():m.歌[k][0]=v
    ks=list(m.歌)
    # 字幕：歌い始めの0.1秒前から、次の行まで。間が空く所は歌い終わり+0.5秒で消す
    # 字頭＝耳で聴いた歌い出し。認識の時刻は間奏を含んで早く出ることがあるので、字幕だけここを使う（場面の切り替えは動かさない）
    聴=m.__dict__.get('字頭',{});assert set(聴)<=set(ks),聴;頭=lambda k:聴[k]-.15 if k in 聴 else m.歌[k][0]-.1
    m.字幕=[]
    for i,k in enumerate(ks):
        a,b,j,e=m.歌[k];z=頭(ks[i+1]) if i<len(ks)-1 else b+m.__dict__.get('結び余白',.8)
        if z-b>.9 and (i==len(ks)-1 or k.rsplit('-')[0]!=ks[i+1].rsplit('-')[0] or z-b>2.2):z=min(z,b+.6)
        m.字幕.append((round(頭(k),2),round(z,2),j,e))
    def t(x):
        if isinstance(x,(int,float)):return float(x)
        k,_,d=x.partition('+');return m.歌[k][0]-.12+(float(d) if d else 0)
    m.時=t;m.場面=[(t(s[0]),)+tuple(s[1:])+((),)*(6-len(s)) for s in m.場面]
    m.場面=[s[:5]+(s[5] if s[5] else {},) for s in m.場面]
    a=[s[0] for s in m.場面];assert a==sorted(a) and a[0]==0,a
    return m
絵={}
def 読(m,p):
    if p not in 絵:
        if len(絵)>5:絵.pop(next(iter(絵)))
        f=m.A+p
        f=next((f+e for e in('.png',) if os.path.exists(f+e)),None) or next((m.A+x for x in sorted(os.listdir(m.A)) if x.startswith(p+'_') and x.endswith('.png')),None)
        if f is None and os.environ.get('KARI'):絵[p]=np.full((936,1664,3),150,np.uint8);return 絵[p]  # 絵が届く前の試し
        絵[p]=cv2.imdecode(np.fromfile(f,np.uint8),1)
    return 絵[p]
def 収(i,w,W,H):
    hh=1664*i.shape[0]/i.shape[1];x,y,b=w;b=min(b,1664,hh*W/H);return max(0,min(x,1664-b)),max(0,min(y,hh-b*H/W)),b
def 切(i,w,W,H):
    z=i.shape[1]/1664;x,y,b=[v*z for v in 収(i,w,W,H)];s=W/b
    if s<.72:i=cv2.GaussianBlur(i,(0,0),.45/s)
    return cv2.warpAffine(i,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
_n={}
def 湯気層(t,h=220,w=120,種=1):
    """ゆらいで昇る湯気（0〜1）。計算で作る"""
    y,x=np.mgrid[0:h,0:w].astype(np.float32);v=(h-y)/h
    a=np.zeros((h,w),np.float32)
    for k in range(3):
        p=種*2.1+k*2.3;c=w/2+(k-1)*w*.13+np.sin(v*5.2-t*1.15+p)*w*.15*v**.8+np.sin(v*9.5-t*1.9+p*1.7)*w*.05*v
        s=w*(.035+.085*v);b=np.exp(-((x-c)/s)**2)*(.62+.38*np.sin(v*7-t*2.0+p*3));a+=b
    a*=np.clip(v/.10,0,1)*np.clip((1-v)/.55,0,1)**1.3
    return cv2.GaussianBlur(np.clip(a*.55,0,1),(0,0),2.2)
def 効かせる(m,o,ef,w,t,W,H):
    """効果。湯気=[(x,y,高さ,濃さ),...]（元絵の座標、yは液面）／雪=濃さ／暗=濃さ"""
    for st in ef.get('湯気',()):
        x,y,h,k=st[:4];s=W/w[2];hp=int(h*s);wp=int(h*.62*s)
        if hp<8:continue
        a=cv2.resize(湯気層(t,種=x%7),(wp,hp),interpolation=cv2.INTER_LINEAR)*k;a=np.minimum(a,.85)
        X=int((x-w[0])*s-wp/2);Y=int((y-w[1])*s-hp);x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+wp),min(H,Y+hp)
        if x1>x0 and y1>y0:
            q=a[y0-Y:y1-Y,x0-X:x1-X,None];r=o[y0:y1,x0:x1].astype(np.float32);o[y0:y1,x0:x1]=(r+(np.float32([238,246,250])-r)*q).astype(np.uint8)
    if ef.get('雪'):
        rs=np.random.RandomState(7);N=130;px,py,sp,sz,ph=rs.rand(N),rs.rand(N),.035+.05*rs.rand(N),rs.rand(N),rs.rand(N)*6.3
        l=np.zeros((H//2,W//2),np.uint8)
        for i in range(N):
            X=(px[i]+.012*np.sin(t*.9+ph[i])+t*.006)%1;Y=(py[i]+t*sp[i]*(1+sz[i]))%1.05
            cv2.circle(l,(int(X*W/2*16),int(Y*H/2*16)),int((.9+2.2*sz[i]**2)*W/1920*16),int(150+100*sz[i]),-1,cv2.LINE_AA,4)
        l=cv2.resize(cv2.GaussianBlur(l,(0,0),.9),(W,H)).astype(np.float32)[...,None]/255*ef['雪'];o=(o+(255-o.astype(np.float32))*l).astype(np.uint8)
    if ef.get('暗'):o=(o.astype(np.float32)*(1-ef['暗'])).astype(np.uint8)
    return o
def 画(m,L,ends,n,t,W,H):
    a,p,w0,w1,_,ef=L[n];i=読(m,p);u=滑(min(1,max(0,(t-a)/max(.01,ends[n]-a))));A=収(i,w0,W,H);Z=収(i,w1,W,H);w=[x+(y-x)*u for x,y in zip(A,Z)]
    o=切(i,w,W,H)
    return 効かせる(m,o.copy(),ef,w,t,W,H) if ef else o
def 場面画(m,L,ends,t,W,H):
    n=max(i for i,s in enumerate(L) if s[0]<=t+1e-6);d=L[n][4];o=画(m,L,ends,n,t,W,H)
    if d and n and t<L[n][0]+d:u=滑((t-L[n][0])/d);o=cv2.addWeighted(画(m,L,ends,n-1,t,W,H),1-u,o,u,0)
    return o
def 字(行,色,縁,x=None,W=1920,H=1080):
    a=Image.new('L',(W,H),0);b=Image.new('L',(W,H),0)
    for s,f,ix,z,y in 行:
        fo=ImageFont.truetype(f,z,index=ix)
        while x is None and fo.getlength(s)>W*.9:z-=1;fo=ImageFont.truetype(f,z,index=ix)
        an='mm' if x is None else 'lm';q=(W//2 if x is None else x,y)
        ImageDraw.Draw(a).text(q,s,font=fo,fill=255,anchor=an);ImageDraw.Draw(b).text(q,s,font=fo,fill=255,anchor=an,stroke_width=縁[1],stroke_fill=255)
    b=np.maximum(np.asarray(b.filter(ImageFilter.GaussianBlur(1.2)),np.float32),np.asarray(b.filter(ImageFilter.GaussianBlur(9)),np.float32)*.95) if 縁[1] else np.zeros((H,W),np.float32)
    a=np.asarray(a,np.float32)/255;b=b/255*縁[2];ys=np.where((a+b).max(1)>.004)[0];y0,y1=ys.min(),ys.max()+1
    return y0,y1,a[y0:y1,:,None],b[y0:y1,:,None],np.float32(色)[::-1],np.float32(縁[0])[::-1]
def 載せる(o,g,k):
    y0,y1,a,b,c,e=g;r=o[y0:y1].astype(np.float32);r=r*(1-b*k)+e*b*k;r=r*(1-a*k)+c*a*k;o=o.copy();o[y0:y1]=r;return o
def ff(入,W,H,音,ss,D,af,出):
    import subprocess
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',str(ss),'-t',str(D),'-i',音,'-af',af,'-map','0:v','-map','1:a','-c:v','h264_videotoolbox','-b:v','14M' if W>H else '12M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','320k','-movflags','+faststart',出],stdin=subprocess.PIPE)
