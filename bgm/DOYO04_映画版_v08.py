"""DOYO04 映画版v08。v07の撮影表で合成し、v07のAACと無変更区間をコピーする。"""
import csv, hashlib, math, subprocess as sp, tempfile
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
import DOYO04_映画版_v06 as old
v=old.v
BASE=old.BASE/'映画版_v07_20261228'
SRC=BASE/'赤とんぼ_映画版_v07.mp4'
OUT=old.ROOT/'_work/映画版_v08/納品'
FULL=OUT/'赤とんぼ_映画版_v08.mp4'
MOBILE=OUT/'赤とんぼ_映画版_v08_スマホ試写.mp4'
TABLE=OUT/'場面表_v08.csv'
old.ART=BASE/'素材'
old.REVISED[3]='s03_pick_v07.png'
v.EDL[2]=(12.35,'pick',.35,1.58,1.705,.74,.785,.2)
def mix(a,b,w):
    a[:]=np.clip(a+(b.astype('f')-a)*w[:,:,None],0,255)
def poly(h,w,pts,blur=.7):
    m=np.zeros((h,w),'u1')
    cv.fillPoly(m,[np.int32(pts)],255,lineType=cv.LINE_AA)
    return cv.GaussianBlur(m,(0,0),blur).astype('f')/255

# 柱は同じ場面の柱を原寸で投影。手前の弦と接地影を保持する。
def ji(a,x,y,dx,dy,w,h):
    x,y,dx,dy,w,h=map(round,(x,y,dx,dy,w,h))
    xx,yy=np.meshgrid(np.arange(-w,w+1),np.arange(-3,h+5))
    def patch(x,y): return a[y-3:y+h+5,x-w:x+w+1]
    src=patch(x,y).copy()
    dst=patch(dx,dy)
    pts=[(-.11,0),(.1,0),(.23,.28),(.9,.95),(.84,1),(.39,1),(.05,.72),(-.24,.85),(-.81,.85),(-.38,.46)]
    m=poly(*dst.shape[:2],[(round(w*(1+u)),round(3+h*q)) for u,q in pts],1)
    shadow=np.exp(-((xx-w*.14)/(.9*w))**2-((yy-h*.96)/(.067*h))**2)
    dst[:]=dst*(1-.26*shadow[:,:,None])
    mix(dst,src,m)
def koto(a,i):
    if i==2:
        # 12+1。横並びの三指に革輪と象牙色の箏爪。
        b=a[480:760,530:]
        ji(b,647,119,841,125,23,43)
        roi=b[110:190,220:315]; overlay=roi.copy()
        for x,y,ang,px,py in [(54,48,-26,59,61),(70,45,-28,79,54),(43,56,-20,48,66)]:
            cv.ellipse(overlay,(x,y),(5,8),ang,0,360,(14,18,34),-1,cv.LINE_AA)
            cv.ellipse(overlay,(x-1,y-3),(4,1),ang,0,360,(49,63,96),-1,cv.LINE_AA)
            cv.line(overlay,(px-2,py),(px+6,py-2),(138,196,233),2,cv.LINE_AA)
        mix(roi,cv.GaussianBlur(overlay,(0,0),.85),np.full(roi.shape[:2],.87,'f'))
    elif i==11:
        b=a[530:780,680:]
        ji(b,445,84,485,87,22,51)
        ji(b,771,99,721,94,21,50)
    return a

class Track:
    # 元動画を等速で読み、母娘の手が重ならない柱の頂点を追う。
    def __init__(self):
        self.ref=None
        self.values=[]
    def place(self,frame,n):
        b=frame[680:900,600:1900]
        g=cv.cvtColor(b,cv.COLOR_BGR2GRAY)
        if self.ref is None:
            self.ref=g.copy()
        k=n-2928
        keys=[0,30,100,160,199]
        x0=[370,429,514,607,720,812,860,972,1100]
        y0=[83,77,68,57,51,54,56,56,68]
        end=[246,290,382,486,609,710,758,879,1015]
        shifts=[0,18,64,100,124]
        pos=[]
        for j,(x,y) in enumerate(zip(x0,y0)):
            target=x-(x-end[j])*np.interp(k,keys,shifts)/124
            t=self.ref[y-5:y+45,x-17:x+17]
            u=round(target)-34
            score=cv.matchTemplate(g[y-11:y+51,u:u+68],t,cv.TM_CCOEFF_NORMED)
            _,q,_,(px,py)=cv.minMaxLoc(score)
            match=(u+17+px,y-6+py)
            pos.append(match if q>.52 and abs(match[0]-target)<11 else (target,y))
        self.values.append(pos)
        return pos
    def finish(self):
        self.p=cv.GaussianBlur(np.float32(self.values).reshape(200,-1),(1,13),2.1).reshape(200,9,2)
    def apply(self,frame,n):
        p=self.p[n-2928];b=frame[680:900,600:1900]
        for j,f,dh in [(2,.52,0),(3,.53,4),(4,.54,-2),(7,.50,1)]:
            x,y=p[j];u,v=p[j+1]
            dx,dy=x+f*(u-x),y+f*(v-y)+dh
            ji(b,x,y,dx,dy,29,[0,0,73,75,73,0,0,65][j])
        return frame

# 独立した4枚の翅の投影に使う素材。元の脚は採用しない。
tex=cv.imread(str(OUT/'素材/wing_source.png'),cv.IMREAD_UNCHANGED)
assert tex.shape==(1024,1536,4)
def texture():
    # 翅の長軸を正規化したUV。透ける翅脈・赤い縁紋を残す。
    u,t=np.meshgrid(np.linspace(-.04,1.05,780),np.linspace(-.24,.24,344))
    x=606+607*u+425*t;y=494-425*u+607*t
    s=cv.remap(tex,x.astype('f'),y.astype('f'),cv.INTER_LINEAR)
    alpha=s[:,:,3].astype('f')/255
    mask=((y<514)&(x>597)&(u>0))
    alpha*=mask*np.clip(u*14,0,1)
    c=s[:,:,:3].astype('f')
    c*=np.float32([.54,.84,1.06])
    # 逆光で膜越しに背景を見せ、翅脈・縁・散乱光は強める。
    vein=np.clip((215-s[:,:,1].astype('f'))/80,0,1)
    rim=cv.morphologyEx(alpha,cv.MORPH_GRADIENT,np.ones((7,7),'u1'))
    spec=np.zeros_like(alpha)
    rng=np.random.default_rng(48)
    for px,py,r in rng.integers([25,20,2],[770,330,6],(734,3)):
        cv.circle(spec,(px,py),r,float(rng.uniform(.32,.78)),-1,cv.LINE_AA)
    spec=cv.GaussianBlur(spec,(0,0),1.65)
    c*=1-.42*vein[:,:,None]
    c+=np.maximum(rim,spec)[:,:,None]*np.float32([70,103,164])
    alpha*=np.clip(.26+.73*vein+.6*rim+spec,.18,1)
    return np.dstack((c,alpha)).astype('f')
WING=texture()
def wing(dst,x,y,dx,dy,width,opacity,clip=None,soft=.6):
    p=np.float32([[0,0],[779,0],[0,343]])
    def xy(u,t):return [x+dx*u-dy*t*width,y+dy*u+dx*t*width]
    q=np.float32([xy(-.04,-.24),xy(1.05,-.24),xy(-.04,.24)])
    h,w=dst.shape[:2]
    z=cv.warpAffine(WING,cv.getAffineTransform(p,q),(w,h),flags=cv.INTER_LINEAR)
    alpha=z[:,:,3]*opacity
    if clip is not None:alpha*=clip
    if soft>0:
        layer=cv.GaussianBlur(np.dstack((z[:,:,:3]*alpha[:,:,None],alpha)),(0,0),soft)
        dst[:]=np.clip(dst*(1-layer[:,:,3:])+layer[:,:,:3],0,255)
    else:mix(dst,z[:,:,:3],alpha)

def backwing(a,i):
    # 奥の翅は前の翅の輪郭の後ろに隠す。脚と胴には触れない。
    if i==1:
        clip=[(465,259),(459,0),(690,0),(576,258),(532,262),(486,292)]
        x,y=380,405
    else:
        clip=[(401,175),(406,0),(633,0),(488,189),(438,217)]
        x,y=320,333
    roi=a[:442,450:1200]
    m=poly(442,750,clip,2)
    wing(roi,x,y,153,-304 if i==1 else -252,1.22,.85,m,1.35)
    return a

def clean_sky(a,i):
    # 合成前の背景面。竿の外縁の後脚まで取り除く。
    if i==9:
        x,y,w,h=1206,30,220,180
        p=[(10,96),(53,97),(86,12),(139,13),(142,47),(181,44),(184,72),(125,113),(203,126),(203,159),(92,148),(86,168),(9,168)]
    else:
        x,y,w,h=1280,92,170,134
        p=[(20,20),(156,5),(162,58),(162,79),(162,91),(162,116),(69,106),(70,124),(63,124),(60,103),(56,100),(29,99),(24,103),(18,102),(17,55)]
    b=a[y:y+h,x:x+w]
    m=poly(h,w,p,.65 if i==22 else 3)
    r=np.linspace(0,1,w,dtype='f')[None,:,None]
    fill=b[:,:6].mean(1,keepdims=True)*(1-r)+b[:,-6:].mean(1,keepdims=True)*r
    fill=cv.GaussianBlur(fill.astype('f'),(0,0),2)
    mix(b,fill,m)
    return a

# 体の中心を(0,0)とし、右向きを+x、鉛直下向きを+yとする。
@lru_cache(None)
def body():
    z=tex[430:662,224:1500].copy()
    z[:,:,3]=np.uint8(z[:,:,3]*poly(*z.shape[:2],[(8,106),(62,72),(93,44),(231,36),(280,31),
        (368,43),(414,65),(485,94),(593,90),(1043,42),(1263,65),(1263,195),
        (612,180),(497,166),(433,194),(297,210),(219,195),(197,180),(127,209),(61,200)],2))
    return cv.resize(z,(500,91),interpolation=cv.INTER_AREA)

def insect(a,x,y,scale,t,angle,flight,fold=1.,tint=1.):
    # 4枚の独立した翅。前後で位相をずらし、露光中の軌跡を積分。
    r=round(118*scale)+3
    x0,y0=round(x)-r,round(y)-r
    x1,y1=max(0,x0),max(0,y0)
    x2,y2=min(a.shape[1],x0+2*r),min(a.shape[0],y0+2*r)
    if x1>=x2 or y1>=y2:return a
    roi=a[y1:y2,x1:x2]
    k=max(2,round(3.7/max(.5,scale)))
    vfx=cv.resize(roi,None,fx=k,fy=k,interpolation=cv.INTER_CUBIC)
    h,w=vfx.shape[:2]; c,s=math.cos(angle),math.sin(angle)
    def xy(u,v):
        return (round(k*(x-x1+scale*(u*c-v*s))),round(k*(y-y1+scale*(v*c+u*s))))
    # 交互に見える3対の脚。脚先は離陸後に胸部の下へ畳む。
    for j in (1,3,5,0,2,4):
        back=j%2
        root=[-9,-7,-4,-2,2,5][j]
        knee=[-15,-11,-5,0,9,14][j]
        foot=[-20,-15,-10,-4,3,11][j]
        lift=fold*([15,16,11,12,7,6][j])
        foot+=fold*[-8,-6,-3,-3,-2,0][j]
        floor=[30,28.6,28,28,28.5,31][j]-lift
        points=np.int32([xy(root,4),xy(knee,([12,15,17,15,14,16][j])-lift*.45),
                         xy(foot,floor-2.5),xy(foot-1.3,floor-.9),xy(foot-1.1,floor)])
        cv.polylines(vfx,[points],False,(31,38,55) if back else (14,20,35),max(1,round(1.05*scale*k)),cv.LINE_AA)
        cv.line(vfx,tuple(points[0]),tuple(points[1]),(21,31,48),max(1,round(1.52*scale*k)),cv.LINE_AA)
    # 投影された奥の翅と手前の翅を描き分ける。
    samples=4 if flight else 1
    accum=np.zeros_like(vfx,'f')
    for z in range(samples):
        layer=vfx.copy()
        phase=2*math.pi*27.7*(t-146.35+(z-1.5)*.004)
        for j,(u,vv,du,dv) in enumerate([(-3,-5,-24,-49),(2,-4,15,-63),(-2,-5,42,-48),(3,-3,68,-24)]):
            if flight:
                beat=math.sin(phase+(.98 if j%2 else 0))
                height=(.34 if j<2 else -.20)+beat*.68
                dv=dv*(1-flight)+height*dv*flight
                du+=flight*(4*beat+(13 if j==1 else -13 if j==2 else 0))
            X,Y=xy(u,vv)
            U,V=xy(u+du,vv+dv)
            wing(layer,X,Y,U-X,V-Y,1.05,.87 if not flight else .78,soft=0)
        accum+=layer/samples
    vfx[:]=np.clip(accum,0,255)
    p=np.float32([xy(-26,-11),xy(86,-11),xy(-26,10)])
    T=cv.getAffineTransform(np.float32([[0,0],[499,0],[0,90]]),p)
    z=cv.warpAffine(body(),T,(w,h),flags=cv.INTER_CUBIC)
    mix(vfx,z[:,:,:3].astype('f')*np.float32([.73,.87,.92])*tint,z[:,:,3].astype('f')/255)
    roi[:]=cv.resize(vfx,(roi.shape[1],roi.shape[0]),interpolation=cv.INTER_AREA)
    return a

class Movie(old.Scene):
    def __init__(self):
        super().__init__()
        self.tr=Track()
        for n in range(2928,3128):
            self.tr.place(super().live(19,n),n)
        self.tr.finish()
        self.cap.release();self.number=None;self.cap=None
        for i in (1,16):backwing(self.images[i],i)
        for i in (2,11):koto(self.images[i],i)
        clean_sky(self.images[9],9)
        insect(self.images[9],1263,152,1.42,52,.045,0,.56)
        self.pole=clean_sky(v.load('s22_miageru').copy(),22)
        self.pole_perched=insect(self.pole.copy(),1329,166,1.,146.35,0,0,0)
    def live(self,i,n):
        a=super().live(i,n)
        return self.tr.apply(a,n) if i==19 else a
    def render(self,i,n):
        if i not in (22,23):return super().render(i,n)
        t=n/24
        e=v.EDL[i-1]
        if i==22:
            u=t-146.35
            a,ctr=v.cam(self.pole_perched if u<0 else self.pole,e,t)
            if u>=0:
                x,y,k=ctr(1329,166)
                g=min(1,u/.5)
                x+=-110*u*g-75*u*u+22*math.sin(3*u)
                y+=-85*u*g+34*u*u-9*u**3+10*math.sin(5*u)-11*min(1,u/.16)
                insect(a,x,y,k*max(.42,1-.21*u),t,(.10+.10*math.sin(6*u))*g,min(1,u/.10),min(1,u/.2))
        else:
            a,_=v.cam(v.load(e[1]),e,t,v.sway(e[1]))
            f=min(1,max(0,(t-149.1)/5.2))
            insect(a,1560-900*f+60*math.sin(5*f),690-400*f+40*math.sin(8*f),
                   1.9*(1-f)**1.3+.13,t,.15+.1*math.sin(5*t),1,tint=.83)
        v.base.pollen(a,t,i-1,e[7])
        return a

NOTES={1:'奥の翅の投影、6脚維持',2:'柱12+1・箏爪3',9:'翅4枚・脚3対',11:'柱11+2',
       16:'奥の翅の投影、6脚維持',19:'柱9+4・位置追跡',22:'空と竿を分離、脚3対と翅4枚・離陸',
       23:'場面22と同じ飛翔モデル'}
def main():
    OUT.mkdir(exist_ok=True)
    assert not any(p.exists() for p in (TABLE,FULL,MOBILE))
    assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='64fa20ce31134730c429b9297466b4d0a812da82d939c852c31a891eac7eb032'
    with (BASE/'場面表_v07.csv').open(encoding='utf-8-sig') as f:
        header,*rows=csv.reader(f)
    assert len(rows)==24
    assert all(a[1:4]==b[1:4] and a[6:8]==b[6:8] for a,b in zip(rows,old.rows))
    scene=Movie()
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        tmp=Path(d)
        items=[]
        for a,b in [(0,500),(500,1000),(1000,1750),(1750,2250),(2250,3750),(3750,3875)]:
            path=tmp/f'part{a}.mp4'
            items.append(f"file '{path.name}'\nduration {(b-a)/24:.9f}\n")
            if a in (500,1750,3750):
                old.run('-ss',f'{a/24:.9f}','-i',SRC,'-map','0:v:0','-frames:v',str(b-a),'-c:v','copy',path)
                continue
            cmd=[*old.FF,'-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0',
                 '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*old.ENC,'-crf','13',path]
            with sp.Popen(cmd,stdin=sp.PIPE) as proc:
                for n in range(a,b):
                    if not n%120:print(n,flush=True)
                    proc.stdin.write(memoryview(scene.frame(n)))
                proc.stdin.close()
                assert proc.wait()==0
        manifest=tmp/'parts.txt'
        manifest.write_text(''.join(items))
        old.run('-f','concat','-safe','0','-i',manifest,'-i',SRC,'-map','0:v:0','-map','1:a:0',
                '-c','copy','-movflags','+faststart',tmp/FULL.name)
        audio=old.packets(SRC,'a')
        for p in [FULL,MOBILE]:
            if p==MOBILE:
                old.run('-i',FULL,'-vf','scale=960:540:flags=lanczos',*old.ENC,'-crf','19',
                        '-c:a','copy','-movflags','+faststart',tmp/p.name)
            file=tmp/p.name
            assert audio==old.packets(file,'a')
            assert sorted(int(r.split(b',')[0]) for r in old.packets(file,'v').splitlines() if r)==list(range(0,3875*512,512))
            old.run('-i',file,'-f','null','-')
            file.rename(p)
            print(p.name,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
    with TABLE.open('x',encoding='utf8',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(header+['v08映像合成','補助素材'])
        for i,row in enumerate(rows,1):
            writer.writerow(row+[NOTES.get(i,'v07維持'),'素材/wing_source.png' if i in (1,9,16,22,23) else ''])
if __name__=='__main__':main()
