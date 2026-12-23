"""『赤とんぼ』短編試作 v01。/usr/bin/python3 本ファイル 素材の親フォルダ [--preview]
素材/0.png=ポートレート、1〜3.png=各4カット。原盤はESD-02の単曲フォルダ。
必要なものはffmpeg、Pillow、OpenCV、numpy、macOSの明朝とBaskerville。
"""
from pathlib import Path
from math import pi,sin,cos,exp
import random,subprocess as sp, sys, glob
import numpy as np
import cv2 as cv
from PIL import Image, ImageDraw, ImageFont

root=Path(sys.argv[1])
work=root/'_work'
work.mkdir(exist_ok=True,parents=True)
wav=Path('/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/03_赤とんぼ.wav')
movie=root/'赤とんぼ_夕暮れの記憶_v01.mp4'
W,H,FPS,N=1920,1080,24,1673
cv.setNumThreads(3)
def soundtrack():
    graph=('[0:a]atrim=8.1:39.12,asetpts=PTS-STARTPTS,afade=t=in:d=0.32,volume=2.12[a];'
           '[0:a]atrim=start=376.28,asetpts=PTS-STARTPTS,volume=0.91[b];'
           '[a][b]acrossfade=d=0.2:c1=qsin:c2=qsin,afade=t=out:st=67.25:d=2.3,'
           'equalizer=f=2900:t=q:w=0.72:g=-1.8,alimiter=limit=0.74:attack=5:release=110:level=false:latency=1')
    sp.run(['ffmpeg','-v','error','-y','-i',str(wav),'-filter_complex',graph,'-c:a','pcm_s24le',str(work/'master.wav')],check=True)

# 絵コンテのコマは中央境界と外縁の数ピクセルを除いて独立にフレーミングする
cuts={}
for i,keys in enumerate([['face'],['play','strings','pin','pick'],['path','hands','girl','bridge'],['red','rice','shoes','home']]):
    src=cv.imread(str(root/'素材'/f'{i}.png'))
    assert src.shape[:2]==(941,1672)
    for j,key in enumerate(keys):
        l,t=(j%2)*836,(j//2)*470
        cuts[key]=src[t+5:t+465,l+5:l+831].copy() if i else src

# 切替の時刻・画・ディゾルブ秒数・画角の変化・寄りの中心
edl=[
(0,'red',0,1.11,1.015,.41,.43),
(3.94,'play',.48,1.01,1.10,.34,.45),
(7.40,'strings',.30,1.14,1.025,.89,.46),
(10.87,'face',.85,1.012,1.06,.67,.36),
(15.37,'path',1.08,1.105,1.01,.44,.60),
(18.83,'hands',.32,1.01,1.12,.48,.68),
(22.29,'girl',.44,1.005,1.085,.62,.27),
(25.75,'red',.93,1.10,1.25,.36,.41),
(31.15,'bridge',1.36,1.16,1.006,.54,.20),
(38.08,'rice',.82,1.14,1.02,.13,.6),
(41.54,'shoes',.83,1.01,1.115,.4,.68),
(46.04,'pin',1.18,1.115,1.005,.70,.30),
(49.5,'strings',.74,1.04,1.18,.18,.52),
(52.96,'face',.83,1.22,1.08,.86,.27),
(57.29,'play',1.03,1.12,1.01,.39,.52),
(62.12,'home',1.88,1.06,1.005,.5,.53)]
def sat(x):return min(1,max(0,x))
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)

# 題字は別レイヤー。文字は小さな画面でも読めるよう映像とサムネで組み直す
jp=glob.glob('/System/Library/Fonts/*明朝*')[0]
en='/System/Library/Fonts/Supplemental/Baskerville.ttc'
ivory=(255,249,229,255)
gold=(255,208,142,255)
def letters(layer,s,x,y,h,space=0,color=ivory,face=jp,idx=0):
    f=ImageFont.truetype(face,h,index=idx)
    d=ImageDraw.Draw(layer)
    widths=[f.getlength(c) for c in s]
    pen=x-(sum(widths)+(len(s)-1)*space)/2
    for c,w in zip(s,widths):
        d.text((round(pen),y),c,font=f,fill=color,anchor='lm')
        pen+=w+space

def graphics(typ):
    layer=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(layer)
    if typ=='end':
        letters(layer,'作詞　三木露風　　　作曲　山田耕筰',960,764,48,3)
        letters(layer,'WHISPERS OF JAPAN',960,875,39,9,gold,en)
    elif typ=='title':
        letters(layer,'赤とんぼ',351,502,124,11)
        letters(layer,'A K A   T O M B O',351,641,32,6,gold,en)
    else:
        letters(layer,'和楽器で聴く童謡',531,314,72,10,gold)
        d.line((192,396,870,396),fill=(244,192,125,210),width=2)
        letters(layer,'赤とんぼ',531,556,225,3,ivory,jp,2)
        letters(layer,'箏  ・  尺八  ・  笙',531,785,61,4,ivory)
        letters(layer,'WHISPERS OF JAPAN',530,955,30,9,gold,en)
    data=np.array(layer)
    x,y,w,h=cv.boundingRect(data[:,:,3])
    x-=44;y-=44;w+=88;h+=88
    part=data[y:y+h,x:x+w]
    a=part[:,:,3].astype('float32')/255
    shadow=cv.GaussianBlur(a,(0,0),11)*.9
    op=(a+(1-a)*shadow)
    return (x,y,cv.merge([op]*3),part[:,:,2::-1].astype('float32')*a[:,:,None])

title,end,thumb=map(graphics,['title','end','thumb'])
def overlay(a,g,k):
    if k<=0:return
    x,y,mask,col=g
    h,w=mask.shape[:2]
    tile=a[y:y+h,x:x+w]
    tile[:]=np.clip(tile*(1-mask*k)+col*k,0,255).astype('uint8')

# 夕日に照らされた空中の微粒子。焦点位置により粒の大きさ・移動距離を変える
rng=random.Random(2404)
specks=[(rng.random(),rng.random(),rng.uniform(.3,1),rng.uniform(0,2*pi)) for _ in range(95)]
def glow(a,x,y,r,intensity):
    x,y,r=round(x),round(y),round(r)
    if x<r or x>=W-r or y<r or y>=H-r or intensity<.01:return
    tile=a[y-r:y+r+1,x-r:x+r+1]
    cv.addWeighted(tile,1,lights[r],intensity,0,dst=tile)
lights={}
for r in range(1,28):
    yy,xx=np.mgrid[-r:r+1,-r:r+1]
    gauss=np.exp(-4*(yy**2+xx**2)/r**2)
    lights[r]=(gauss[:,:,None]*np.array([114,197,255])).astype('uint8')
def pollen(a,t,idx,amt):
    for i,(u,v,z,p) in enumerate(specks):
        x=((u+.376*idx+t*z*.017+sin(.9*t+p)*.008)%1.1-.05)*W
        y=((v+.213*idx-t*z*.022+cos(1.1*t+p)*.012)%1.1-.05)*H
        gain=amt*(.5+.48*sin(t*1.7+p))**2
        if i%6==1:
            glow(a,x,y,9+z*14,gain*.19)
        else:
            glow(a,x,y,2+z*2.5,gain*z*.8)

# 飛翔するトンボ。腹部を節に分け、前後二対の翅を位相差つきで投影、露光中の動きを積分
def tombo(a,cx,cy,scale,t,tilt):
    s=scale
    if not (s*110<cx<W-s*110 and s*110<cy<H-s*110):return
    r=int(100*s)+3
    x,y=int(cx),int(cy)
    tile=a[y-r:y+r,x-r:x+r]
    def xy(u,v):
        return (round(cx-x+r+s*(u*cos(tilt)-v*sin(tilt))),round(cy-y+r+s*(v*cos(tilt)+u*sin(tilt))))
    def line(p,q,c,w):
        cv.line(tile,xy(*p),xy(*q),c,max(1,round(w*s)),cv.LINE_AA)
    # 逆光で透ける翅
    for off in [-.005,-.0025,0,.0025,.005]:
        film=tile.copy()
        for side in [-1,1]:
            for j in [0,1]:
                ang=.72*sin((t+off)*2*pi*29-.94*j)+.14
                dx=side*.33*cos(ang)-.42*j+.02
                dy=-sin(ang)+side*.33*cos(ang)
                origin=2-6*j
                pts=[xy(origin+u*dx+v,u*dy) for u,v in [(0,0),(26,-6),(50,-6),(62,-2),(63,1),(55,4),(22,4),(0,0)]]
                cv.fillConvexPoly(film,np.array(pts),(144,195,228),cv.LINE_AA)
                cv.polylines(film,[np.array(pts)],True,(54,71,99),1,cv.LINE_AA)
                cv.line(film,pts[4],pts[6],(205,234,249),1,cv.LINE_AA)
        cv.addWeighted(tile,.89,film,.11,0,dst=tile)
    for i in range(10):
        line((-5-5*i,0),(-10-5*i,-.2),(13,24,88),4.1-i*.14)
        line((-6-5*i,-1),(-9-5*i,-1),(27,46,197),2)
    for i in [-3,0,3]:
        line((i,0),(i+2,6),(16,25,41),1)
        line((i+2,6),(i-3,9),(16,25,41),1)
    for i,rd,c in [(-1,5,(19,39,118)),(6,4,(13,25,57)),(8,2,(13,22,39))]:
        cv.circle(tile,xy(i,0),max(1,int(s*rd)),c,-1,cv.LINE_AA)
    line((-3,-3),(2,-3),(83,135,241),1)
    glow(a,cx,cy-3*s,6,.21)

def shot(idx,t):
    start,key,dis,za,zb,ax,ay=edl[idx]
    stop=edl[idx+1][0]+edl[idx+1][2]/2 if idx+1<len(edl) else N/FPS
    f=sat((t-start+dis/2)/(stop-start+dis/2))
    z=za+(zb-za)*(.39*f+.61*smooth(f))
    img=cuts[key]
    h,w=img.shape[:2]
    k=max(W/w,H/h)*z
    matrix=np.array([[k,0,-(k*w-W)*ax],[0,k,-(k*h-H)*ay]])
    a=cv.warpAffine(img,matrix,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    if key!='home':
        pollen(a,t,idx,.58 if key in ('play','pin','rice','path','hands') else .30)
    if key=='bridge':
        # 水面の夕日を細く瞬かせる
        for j in range(48):
            x,y=(.60+.038*sin(j*45.2))*w*k+matrix[0,2],(.577+.36*(j/48))*h*k+matrix[1,2]
            glow(a,x,y,7,.38*max(0,sin(t*3.6+j*14.1))**4)
        tombo(a,1265+455*f+68*sin(2*pi*f),183+56*sin(2*pi*f)-56*f+7*sin(8*t),.81-.29*f,t,-.11+.21*cos(5*t))
        tombo(a,1322+482*f-70*sin(5*f),265-84*f+28*sin(9*f),.47,t+.15,-.19)
    elif key=='path':
        tombo(a,211+525*f+68*sin(7*f),612-263*f+54*sin(f*10),.84-.42*f,t,-.25)
    elif key=='pin':
        tombo(a,320+416*f-39*sin(7*f),474-127*f+49*sin(10*f),.86,t,.15*sin(12*f))
    elif key=='strings':
        for b in [0,.577,1.154,2.885]:
            glow(a,(.10+.22*b)*w*k+matrix[0,2],(.365-.075*b)*h*k+matrix[1,2],21,.60*exp(-((t-start-b)/.23)**2))
    elif key=='home':
        for i in range(6):
            glow(a,(.395+.006*i)*w*k+matrix[0,2],.655*h*k+matrix[1,2],16,.09+.03*sin(2.3*t+i))
    return a
def frame(t):
    for i in range(1,len(edl)):
        start,key,d,*_=edl[i]
        if t<start-d/2:
            a=shot(i-1,t);break
        if t<start+d/2:
            k=smooth((t-start)/d+.5)
            a=cv.addWeighted(shot(i-1,t),1-k,shot(i,t),k,0);break
    else:a=shot(len(edl)-1,t)
    overlay(a,title,smooth((t-11.05)/.72)*smooth((15.01-t)/.71))
    if t>62:
        dim=smooth((t-62)/1.8)*.42
        a[490:]=np.multiply(a[490:],1-dim*np.linspace(0,1,H-490,dtype=np.float32)[:,None,None]).astype('uint8')
    overlay(a,end,smooth((t-63.0)/1)*smooth((68.84-t)/1.24))
    if t>67.28:a=cv.convertScaleAbs(a,alpha=smooth((69.62-t)/2.34))
    return a

def preview():
    images=[cv.resize(frame(t),(448,252),interpolation=cv.INTER_AREA) for t in [1,5,8.6,12.9,17,21,23.7,27,33.7,40,43.1,47.5,51,55,60,65]]
    cv.imwrite(str(work/'check.jpg'),np.vstack([np.hstack(images[j:j+4]) for j in range(0,16,4)]))
    a=shot(3,11.3)
    shade=np.interp(np.arange(W),[0,463,705,880,1140],[1,.96,.50,.57,1.0])
    a[:]=(a*shade[None,:,None]).astype('uint8')
    overlay(a,thumb,1)
    cv.imwrite(str(root/'赤とんぼ_サムネ.jpg'),cv.resize(a,(1280,720),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':
    preview()
    if '--preview' in sys.argv:sys.exit()
    soundtrack()
    cmd=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-i',str(work/'master.wav'),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-c:a','aac','-b:a','256k','-movflags','+faststart',str(movie)]
    p=sp.Popen(cmd,stdin=sp.PIPE)
    for n in range(N):
        p.stdin.write(frame(n/FPS).tobytes())
        if n%240==0:print(n,N,flush=True)
    p.stdin.close()
    assert p.wait()==0
