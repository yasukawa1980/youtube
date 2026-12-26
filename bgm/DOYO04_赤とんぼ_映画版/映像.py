"""赤とんぼ 映画版の映像。/usr/bin/python3 映像.py [check|part 番号 分割数|times 秒 秒 ...]
音=work/master.wav（音.py）、新しい絵=絵/、動く場面=DOYO04_演奏と回想_v02.py の部品（work/rig/素材/）。
"""
import sys,runpy,subprocess as sp
from pathlib import Path
from math import sin,cos,pi,exp
from types import SimpleNamespace as NS
import numpy as np, cv2 as cv
here=Path(__file__).resolve().parent; W,H,FPS=1920,1080,24; END=161.458; N=round(END*FPS)
argv=sys.argv[1:]; sys.argv=[sys.argv[0],str(here/'work/rig')]
v2=NS(**runpy.run_path(str(here.parent/'DOYO04_演奏と回想_v02.py'))); base=v2.base
cv.setNumThreads(2)
# 音の立ち上がり（音源を測定）。15.34秒以降を爪の動きに追加し、使わない後半は外す
v2.hits[:]=[h for h in v2.hits if h[0]<15]+[(15.34,1),(15.92,0),(16.50,2),(17.08,1),(17.66,0),(18.23,1),(18.81,2)]
S=base.smooth
# 開始, 名前, 前の場面からの重なり秒, 寄り(始,終), 中心x,y, 光の粒
EDL=[(0,'s01_tombo',0,1.10,1.02,.40,.45,.25),(6.23,'play',.9,1.03,1.11,.32,.46,.4),(12.35,'pick',.35,1.40,1.50,.726,.59,.2),
(18.23,'face',.9,1.02,1.08,.68,.36,.3),(25.73,'s05_kago',.9,1.03,1.13,.28,.55,.4),
(31.05,'path',1.5,1.06,1.17,.44,.60,.5),(38.06,'hands',.5,1.045,1.12,.48,.68,.5),(44.51,'s08_kuwa',1.0,1.02,1.12,.45,.42,.5),
(50.07,'girl',.6,1.10,1.16,.33,.29,.3),(55.25,'s10_senaka',1.0,1.10,1.02,.6,.4,.35),
(61.6,'s11_oshieru',1.6,1.02,1.12,.42,.36,.4),(69.3,'s12_kasaneru',.9,1.03,1.12,.55,.4,.3),(76.68,'s13_yuki',1.8,1.10,1.02,.48,.62,0),(84.18,'s14_zabuton',1.2,1.02,1.12,.33,.5,0),
(92.2,'bridge',1.9,1.30,1.08,.54,.18,.3),(99.98,'s16_sao',.9,1.02,1.13,.5,.3,.3),(107.36,'face2',1.0,1.16,1.06,.86,.27,.3),(115.43,'s18_kutsu',1.0,1.02,1.12,.45,.65,.35),
(122.8,'s19_tonari',1.6,1.02,1.13,.42,.34,.4),(129.91,'s20_yubi',.8,1.03,1.12,.5,.5,.3),(136.90,'s21_michi',1.3,1.02,1.10,.46,.62,.5),
(144.79,'s22_miageru',.9,1.03,1.03,.7,.3,.3),(149.47,'s23_sora',.9,1.02,1.08,.4,.4,.3),(154.0,'s24_sato',1.6,1.06,1.01,.5,.5,0)]
gy,gx=np.mgrid[0:H+8:8,0:W+8:8].astype('f')
IMG={}
def load(n):
    if n not in IMG:
        if len(IMG)>3:IMG.pop(next(iter(IMG)))
        IMG[n]=cv.imread(str(here/'絵'/f'{n}.png'))
    return IMG[n]
# ゆれ：中心x,y,広がりx,y,動きx,y,速さ,位相（元絵の画素）
SWAY=dict(
s01_tombo=[(880,480,520,260,0,2.2,1.5,0),(300,640,330,130,2,4,1.5,.3)],
s08_kuwa=[(800,1200//2-60,150,110,3,7,1.5,0),(120,200,260,260,5,3,1.1,1)],
s10_senaka=[(330,430,300,420,1.5,2.4,1.3,0),(700,100,330,120,4,3,1.0,1),(1300,880,480,150,6,1,1.3,2)],
s11_oshieru=[(520,140,120,150,1.6,2.2,1.2,0),(810,170,110,150,-1.6,2.4,1.1,1.2),(450,30,300,70,4,2,1,2),(1200,470,500,90,2,0,1.5,0)],
s12_kasaneru=[(560,190,330,170,2,2.6,1.2,0),(1100,420,260,170,1.6,1.8,1.2,.6)],
s16_sao=[(800,350,560,230,1.5,3,1.7,0)],
s19_tonari=[(600,200,130,160,-1.6,2.2,1.1,0),(820,320,100,130,2.4,3,1.35,1),(330,60,260,90,4,3,1,2),(1250,480,500,90,2,0,1.5,0)],
s22_miageru=[(330,300,280,330,1.8,2,1.1,0),(830,560,190,260,-2,2.6,1.3,1)],
s23_sora=[(500,600,400,180,2,5,1.5,0)],
s24_sato=[(330,200,380,180,4,2,.9,0)],s05_kago=[(300,60,330,90,5,3,1,0)],s14_zabuton=[],s13_yuki=[],s18_kutsu=[],
s20_yubi=[(420,250,330,130,1.5,1.5,1.1,0)])
def cam(img,e,t,disp=None):
    i=EDL.index(e);st,name,dis,za,zb,ax,ay,_=e
    stop=(EDL[i+1][0]+EDL[i+1][2]/2) if i+1<len(EDL) else END
    f=min(1,max(0,(t-st+dis/2)/(stop-st+dis/2))); z=za+(zb-za)*(.5*f+.5*S(f))
    h,w=img.shape[:2]; k=max(W/w,H/h)*z; ox,oy=(k*w-W)*ax,(k*h-H)*ay
    ctr=lambda x,y:(x*k-ox,y*k-oy,k)
    if disp is None:
        return cv.warpAffine(img,np.array([[k,0,-ox],[0,k,-oy]]),(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE),ctr
    u,v=(gx+ox)/k,(gy+oy)/k; du,dv=disp(u,v,t)
    big=lambda m:cv.warpAffine(m.astype('f'),np.float32([[8,0,0],[0,8,0]]),(W,H),flags=cv.INTER_LINEAR)
    X=big(u-du);Y=big(v-dv)
    return cv.remap(img,X,Y,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE),ctr
def sway(name):
    B=SWAY[name]
    def f(u,v,t):
        a=np.zeros_like(u);b=np.zeros_like(u)
        for x,y,rx,ry,mx,my,w,p in B:
            g=np.exp(-((u-x)/rx)**2-((v-y)/ry)**2);a+=g*mx*sin(w*t+p);b+=g*my*sin(w*t*.93+p+.8)
        return a,b
    return f if B else None
# 場面21：道を歩く二人。人物・影・背景を分ける
def prep21():
    s=load('s21_michi'); p=cv.resize(cv.imread(str(here/'work/rig/素材/path.png')),(1664,936),interpolation=cv.INTER_LANCZOS4)
    q=cv.warpAffine(p,np.array([[1.01463,-.000372,-4.24],[-.0003,1.00406,-2.3]]),(1664,936),borderMode=cv.BORDER_REFLECT)
    m=cv.imread(str(here/'work/s21_mask.png'),0)
    P=lambda *a:np.int32([a])
    cv.fillPoly(m,P((772,608),(812,592),(868,592),(850,725),(884,732),(882,800),(850,850),(740,850),(757,770)),0)
    for poly in (P((684,785),(714,783),(720,812),(721,860),(714,868),(686,868),(680,850),(683,815)),P((716,812),(733,815),(738,832),(736,849),(720,849)),
                 P((891,778),(915,780),(918,800),(925,803),(922,840),(915,861),(895,861),(890,845),(896,810)),P((918,730),(946,730),(941,790),(940,835),(943,858),(921,862),(917,840),(922,790))):
        cv.fillPoly(m,poly,255)
    m=cv.GaussianBlur(cv.erode(m,np.ones((3,3),'u1')),(0,0),.8)
    fs,fq=[cv.GaussianBlur(x,(0,0),2).astype('f').mean(2) for x in(s,q)]
    r=np.clip(fs/(fq+1),.25,1);yy,xx=np.mgrid[:936,:1664].astype('f')
    zone=v2.ramp(800,850,yy)*v2.ramp(640,680,xx)*v2.ramp(1260,1130,xx)
    r=cv.inpaint(np.uint8(r*255),np.uint8(cv.dilate(m,np.ones((13,13),'u1'))>8),7,cv.INPAINT_TELEA).astype('f')/255
    r=cv.GaussianBlur(1-(1-r)*zone,(0,0),2.5)
    return s,q,m,r
P21=[]
def walk(t):
    if not P21:P21.append(prep21())
    s,q,m,r=P21[0]; u=t-136.3; ph=4.2*u; k=1/(1+.032*max(u,0)); cx,cy=830,505
    yy,xx=np.mgrid[:936,:1664].astype('f')
    X=cx+(xx-cx)/k; Y=cy+(yy-cy)/k
    sh=cv.remap(r.astype('f'),X.astype('f'),Y.astype('f'),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    kid=v2.ramp(800,870,X); p=ph+.35*kid
    bob=2.6*np.cos(2*p); sw=3.2*np.sin(p); foot=v2.ramp(740,810,Y)
    side=np.where(X<790,np.where(X<717,1.,-1.),np.where(X<921,1.,-1.))   # 左右の足を交互に上げる
    lift=np.maximum(0,np.sin(p)*side)
    X2=X-sw*(1-foot)-4*np.sin(p-.7)*v2.ramp(560,720,Y)*(1-foot)
    Y2=Y+bob*(1-foot)+foot*17*lift
    g=np.exp(-((X-825)/45)**2-((Y-565)/45)**2);Y2-=g*5*np.sin(ph)
    X2,Y2=X2.astype('f'),Y2.astype('f')
    a=cv.remap(m,X2,Y2,cv.INTER_LINEAR,borderValue=0);f=cv.remap(s,X2,Y2,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    bg=np.uint8(q*sh[:,:,None])
    return v2.merge(bg,f,a)
rng=np.random.default_rng(7);SN=rng.random((260,5))
def snow(a,t,lo=0,mask=None):
    for x,y,z,p,s in SN:
        r=1.2+3.2*z**2; yy=((y+t*(.035+.05*z))%1.06-.03)*H; xx=((x+.012*sin(t*.7+p*6)-t*.006)%1.04-.02)*W
        if mask and not mask(xx,yy):continue
        ix,iy,ir=int(xx),int(yy),int(r*2+2)
        if ix<ir or iy<ir or ix>=W-ir or iy>=H-ir:continue
        tl=a[iy-ir:iy+ir+1,ix-ir:ix+ir+1]; l=tl.copy();cv.circle(l,(ir,ir),max(1,int(r)),(250,244,238),-1,cv.LINE_AA)
        cv.addWeighted(tl,1-(.25+.45*s),l,.25+.45*s,0,dst=tl)
def clean22():
    s=load('s22_miageru')
    if 'c22' not in IMG:
        c=s.copy();b_=cv.GaussianBlur(s,(0,0),4).astype('f');q=np.linspace(0,1,170,dtype='f')[:,None]
        for y in range(92,215):                 # トンボの部分を、左右の空の色でなめらかに埋める
            row=b_[y,1284]*(1-q)+b_[y,1454]*q
            w=np.clip(np.minimum(np.arange(170),169-np.arange(170))/8,0,1)[:,None]*min(1,(y-92)/8,(214-y)/8)
            if y>=192:w=w*(np.arange(170)>59)[:,None]     # 竿は残す
            c[y,1284:1454]=np.clip(s[y,1284:1454]*(1-w)+row*w,0,255)
        IMG['c22']=c
    return s,IMG['c22']
SP=[]
def fly(a,x,y,s,t,tilt,tint=(1,1,1)):          # 場面22の赤とんぼを切り抜き、翅をはばたかせて飛ばす（左向き）
    if not SP:
        f,c=clean22();f,c=f[92:222,1290:1446],c[92:222,1290:1446]
        d=cv.absdiff(f,c).max(2).astype('f');m=np.clip((d-7)/22,0,1);m[101:,:62]=0;m[88:,:44]=0   # 竿と脚を除く
        body=np.zeros(m.shape,'f');cv.fillPoly(body,np.int32([[(20,60),(48,54),(66,66),(150,92),(150,110),(60,90),(24,88)]]),1.);body=cv.GaussianBlur(body,(0,0),1.5)
        SP.append((f,m,body))
    f,m,body=SP[0];r=int(120*s)+4;x0,y0=int(x)-r,int(y)-r
    yy,xx=np.mgrid[:2*r,:2*r].astype('f');dx,dy=(xx-(x-x0))/s,(yy-(y-y0))/s
    u=dx*cos(tilt)+dy*sin(tilt);v=-dx*sin(tilt)+dy*cos(tilt)
    U=(u+58).astype('f');V=(v+74).astype('f')
    col=np.zeros((2*r,2*r,3),'f');A=np.zeros((2*r,2*r),'f')
    def add(U,V,mm,w):
        nonlocal col,A
        al=cv.remap(mm,U,V,cv.INTER_LINEAR,borderValue=0)*w;c=cv.remap(f,U,V,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        col=col*(1-al[:,:,None])+c*al[:,:,None];A=A+al*(1-A)
    for j in range(5):                       # 露光中のはばたき
        q=.95*sin(2*pi*27*(t+j*.0045));q=q if abs(q)>.16 else .16*(1 if q>=0 else -1)
        add(U,(72+(V-72)/q).astype('f'),m*(1-body),.30)
    add(U,V,m*body,1.)
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+2*r),min(H,y0+2*r)
    if X1<=X0 or Y1<=Y0:return a
    k=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0];T=a[Y0:Y1,X0:X1]
    T[:]=np.clip(T*(1-A[k][:,:,None])+col[k]*np.float32(tint),0,255).astype('u1');return a
def scene(e,t):
    n=e[1];i=EDL.index(e)
    if n in('play','pick','path','hands','girl','bridge','face','face2'):
        lt={'play':t,'pick':t,'path':15.3+(t-30.3)*.72,'hands':15.3+(t-30.3)*.72,'girl':21.9+(t-49.8)*.75,'bridge':30.35+(t-91.3)*.92,'face':10.0+(t-17.8)*.72,'face2':53.95+(t-106.9)*.5}[n]
        im=getattr(v2,{'pick':'fingers','face2':'face'}.get(n,n))(lt)
        im=cv.resize(im,None,fx=2,fy=2,interpolation=cv.INTER_LANCZOS4) if im.shape[1]<1000 else im
        im=cv.addWeighted(im,1.45,cv.GaussianBlur(im,(0,0),1.6),-.45,0)
        a,c=cam(im,e,t)
        if n=='girl':
            u=t-50.1;a=cv.flip(a,1);base.tombo(a,360+74*u-35*sin(u*2.2),452-40*u+16*sin(4*u),1.96,t,-.18+.13*sin(5*t));a=cv.flip(a,1)
        if n=='bridge':
            f=(t-91.3)/9.6;base.tombo(a,1265+455*f+68*sin(2*pi*f),183+56*sin(2*pi*f)-56*f+7*sin(8*t),.81-.29*f,t,-.11+.21*cos(5*t))
    elif n=='s21_michi':
        a,_=cam(walk(t),e,t)
    elif n=='s22_miageru':
        full,cl=clean22();T0=146.35;d=sway(n)
        a,c=cam(full if t<T0 else cl,e,t,d)
        if t>=T0:
            u=t-T0;x,y,k=c(1348,166);g=min(1,u/.5);a=fly(a,x-110*u*g-75*u*u+22*sin(3*u),y-85*u*g+34*u*u-9*u**3+10*sin(5*u),k*max(.42,1-.21*u),t,(.10+.10*sin(6*u))*g)
    elif n=='s20_yubi':
        im=load(n); s=im
        hit=[x for x in(131.07,132.79,134.87) if x<=t+.02]
        def d(u,v,t):
            a,b=sway(n)(u,v,t)
            w=np.exp(-((u-900)/190)**2-((v-470)/110)**2)
            press=sum(exp(-((t-h+.05)/.16)**2) for h in(131.07,132.79,134.87)); return a,b+w*(-3+5*press)*v2.ramp(556,540,v)
        a,c=cam(s,e,t,d)
        if hit:
            q=t-hit[-1];x0,y0,k=c(0,541); amp=6*exp(-q*2.6)*cos(q*2*pi*9)
            y0=int(c(0,549)[1]);b0=max(0,y0-24);tile=a[b0:y0+25].copy();hh=tile.shape[0]
            yy,xx=np.mgrid[:hh,:W].astype('f');px=c(905,0)[0]
            g=np.exp(-((yy-24)/7)**2)*np.where(xx<px-20,np.sin(pi*np.clip(xx/max(px,1),0,1)),0)
            a[b0:y0+25]=cv.remap(tile,xx,yy-(amp*g).astype('f'),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    else:
        a,c=cam(load(n),e,t,sway(n))
        if n=='s23_sora':
            f=min(1,max(0,(t-149.1)/5.2));a=fly(a,1560-900*f+60*sin(5*f),690-400*f+40*sin(8*f),1.9*(1-f)**1.3+.13,t,.12+.1*sin(5*t),(.55,.74,.88))
        if n=='s13_yuki':snow(a,t)
        if n=='s14_zabuton':
            x0,y0,k=c(200,0);x1,y1,_=c(1570,495);snow(a,t,mask=lambda x,y:x0<x<x1 and y<y1-4)
        if n=='s24_sato':
            for j,(x,y) in enumerate(((640,525),(1061,612),(1280,628))):
                gx_,gy_,_=c(x,y);base.glow(a,gx_,gy_,27,.30+.07*sin(1.7*t+j*2))
    if e[7]:base.pollen(a,t,i,e[7])
    return a
def cta():
    from PIL import Image
    L=Image.new('RGBA',(W,H));base.letters(L,'チャンネル登録で、次の歌もお届けします',960,952,30,2)
    a=np.array(L);m=a[:,:,3].astype('f')/255;y,x=np.where(m>0);b=(max(0,y.min()-30),y.max()+30,x.min()-30,x.max()+30)
    m=m[b[0]:b[1],b[2]:b[3]];sh=cv.GaussianBlur(m,(0,0),9)*.8;op=m+(1-m)*sh
    return (b[2],b[0],cv.merge([op]*3),a[b[0]:b[1],b[2]:b[3],2::-1].astype('f')*m[:,:,None])
def credit():
    from PIL import Image
    L=Image.new('RGBA',(W,H));base.letters(L,'作曲　山田耕筰',960,768,48,4);base.letters(L,'WHISPERS OF JAPAN',960,858,36,9,base.gold,base.en)
    a=np.array(L);m=a[:,:,3].astype('f')/255;y,x=np.where(m>0);b=(y.min()-30,y.max()+30,x.min()-30,x.max()+30)
    m=m[b[0]:b[1],b[2]:b[3]];sh=cv.GaussianBlur(m,(0,0),9)*.8;op=m+(1-m)*sh
    return (b[2],b[0],cv.merge([op]*3),a[b[0]:b[1],b[2]:b[3],2::-1].astype('f')*m[:,:,None])
CTA,CRE=cta(),credit()
def frame(t):
    i=max(j for j,e in enumerate(EDL) if t>=e[0]-e[2]/2 or j==0);e=EDL[i]
    if i and t<e[0]+e[2]/2:
        k=S((t-e[0])/e[2]+.5);a=cv.addWeighted(scene(EDL[i-1],t),1-k,scene(e,t),k,0)
    else:a=scene(e,t)
    base.overlay(a,base.title,S((t-19.2)/1)*S((24.9-t)/.9))
    base.overlay(a,CRE,S((t-155.2)/1.1)*S((160.4-t)/1));base.overlay(a,CTA,S((t-156.2)/1.1)*S((160.4-t)/1))
    g=np.random.default_rng(int(t*FPS)+1).normal(0,2.0,(270,480)).astype('f')   # 画質の差をならす薄い粒子
    a=np.clip(a.astype('f')+cv.resize(g,(W,H),interpolation=cv.INTER_CUBIC)[:,:,None],0,255).astype('u1')
    d=S(t/1.0)*S((161.3-t)/1.3)
    return cv.convertScaleAbs(a,alpha=d) if d<1 else a
def sheet(ts,out,c=4,w=480):
    im=[]
    for t in ts:
        x=cv.resize(frame(t),(w,w*9//16),interpolation=cv.INTER_AREA);cv.putText(x,f'{t:.1f}',(6,18),0,.5,(255,255,255),1,cv.LINE_AA);im.append(x)
    while len(im)%c:im.append(im[0]*0)
    cv.imwrite(str(here/'work'/out),np.vstack([np.hstack(im[j:j+c]) for j in range(0,len(im),c)]))
if __name__=='__main__':
    if argv[0]=='check':
        sheet([(e[0]+(EDL[i+1][0] if i+1<len(EDL) else 160))/2+.6 for i,e in enumerate(EDL)],'check.jpg')
    elif argv[0]=='times':sheet([float(x) for x in argv[2:]],argv[1],3,640)
    else:
        j,n=int(argv[1]),int(argv[2]);a,b=N*j//n,N*(j+1)//n;out=here/'work'/f'part{j}.mp4'
        p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16',str(out)],stdin=sp.PIPE)
        for f in range(a,b):
            p.stdin.write(frame(f/FPS).tobytes())
            if (f-a)%240==0:print(j,f-a,b-a,flush=True)
        p.stdin.close();assert p.wait()==0
