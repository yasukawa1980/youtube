"""DOYO11. Use the v01 camera plates and the untouched AAC track to render v02.
The camera clock is 24 fps, ranges are zero-based with exclusive ends.
"""
import csv, os, sys, subprocess as sp, json, hashlib
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
BASE=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/09_お正月'
V1=BASE/'映画版_v01_20261228'
ROOT=Path(__file__).resolve().parent/'童謡_お正月_映画版_v01'
WORK=ROOT/'_work/仕上げ_v02'
OUT=WORK/'仕上がり'
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT))
import 映画 as old
from 凧 import smooth
old.A=V1
# Never double the kite or superimpose faces during a change of angle.
for i in (6,13,14,15,18,19,20,21,23):old.half[i]=0
SRC=V1/'お正月_映画版_v01.mp4'
W,H,F,N=1920,1080,24,4014
NAME='お正月_映画版_v02'
MAIN=OUT/(NAME+'.mp4')
PRE=OUT/(NAME+'_スマホ試写.mp4')
FF=['ffmpeg','-v','error','-nostdin','-xerror','-n']
JP=next(Path('/System/Library/Fonts').glob('*明朝*ProN.ttc'))
EN='/System/Library/Fonts/Supplemental/Georgia.ttf'
CAPS='/System/Library/Fonts/Supplemental/Baskerville.ttc'
IVORY,GOLD=(255,249,232),(251,216,167)
CARDS=[
(491,407,132,18,JP,0,IVORY,'お正月',10.1,16.6,1,.85),
(491,551,39,6.5,CAPS,0,GOLD,'NEW YEAR’S DAY',10.1,16.6,1,.85),
(491,650,39,9,JP,0,IVORY,'あとひと晩',10.45,16.6,1,.85),
(960,742,40,9,CAPS,0,GOLD,'WHISPERS OF JAPAN',159.,166.25,.85,.92),
(960,810,36,2,JP,0,IVORY,'作曲　瀧廉太郎',159.,166.25,.85,.92),
(960,896,43,2,JP,0,IVORY,'心に残りましたら、チャンネル登録と高評価をお願いします',159.46,166.25,.76,.92),
(960,964,34,.55,EN,0,IVORY,'If this song touched your heart, please like and subscribe.',159.46,166.25,.76,.92)]
@lru_cache(maxsize=48)
def type_layer(text,font,size,tracking,idx,colour):
    # Supersample and centre on the visible ink. Keep a soft dark rim over the snow and sky.
    s=3
    face=ImageFont.truetype(str(font),s*size,index=idx)
    widths=[face.getlength(c) for c in text]
    canvas=Image.new('L',(int(sum(widths)+s*tracking*len(text)+size*s*2),size*s*3))
    draw=ImageDraw.Draw(canvas)
    x=size*s
    for c,w in zip(text,widths):
        draw.text((x,1.5*size*s),c,255,font=face,anchor='lm')
        x+=w+tracking*s
    ink=canvas.crop(canvas.getbbox())
    ink=ink.resize((round(ink.width/s),round(ink.height/s)),Image.Resampling.LANCZOS)
    mask=Image.new('L',(ink.width+48,ink.height+48))
    mask.paste(ink,(24,24))
    result=Image.new('RGBA',mask.size)
    def layer(rgb,m,k,dy=0):
        part=Image.new('RGBA',mask.size,(*rgb,0))
        part.putalpha(m.point(lambda v:round(k*v)))
        result.alpha_composite(part,(0,dy))
    layer((17,11,9),mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(4.3)),.88,3)
    layer((19,13,9),mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.05)),.76)
    layer(colour,mask,.993)
    return result
def cards(dst,n):
    t=n/F
    if t>158.7:
        # Leave the illuminated cloud detail above the credits.
        q=smooth((t-158.7)/1.5)
        fade=1-.47*q*np.clip((np.arange(H,dtype='f')-500)/360,0,1)
        cv.multiply(dst,np.broadcast_to(fade[:,None,None],dst.shape),dst=dst,dtype=cv.CV_8U)
    for cx,cy,sz,spc,font,index,col,txt,a,b,fi,fo in CARDS:
        opacity=smooth((t-a)/fi)*smooth((b-t)/fo)
        if not opacity:continue
        label=np.asarray(type_layer(txt,font,sz,spc,index,col))
        h,w=label.shape[:2]
        x,y=cx-w//2,cy-h//2
        assert x>=0 and y>=0 and x+w<W and y+h<H
        roi=dst[y:y+h,x:x+w]
        roi[:]=roi+(label[:,:,2::-1].astype('f')-roi)*(label[:,:,3:4].astype('f')*(opacity/255))

@lru_cache(None)
def papertex():
    # Texture coordinates on the four bamboo joints of the actual prop in the night shot.
    corners=np.float32([[1157,246],[1370,238],[1300,610],[1082,601]])
    matrix=cv.getPerspectiveTransform(corners,np.float32([[0,0],[359,0],[359,493],[0,493]]))
    face=cv.warpPerspective(old.plate('06'),matrix,(360,494),flags=cv.INTER_CUBIC).astype('f')
    # Remove lamp falloff and simulate backlit washi; retain the actual sun, wrinkles and knots.
    y,x=np.mgrid[:494,:360].astype('f')
    mask=np.float32((face[:,:,1]>face[:,:,2]*.53)&(x>10)&(x<349)&(y>11)&(y<483))
    den=cv.GaussianBlur(mask,(0,0),48)
    albedo=cv.GaussianBlur(face*mask[:,:,None],(0,0),48)/np.maximum(den[:,:,None],.01)
    rgb=face/np.maximum(albedo,20)*np.float32([199,228,244])
    r=np.clip((face[:,:,2]-1.24*face[:,:,1]-40)/62,0,1)[:,:,None]
    rgb=rgb*(1-r)+r*(np.float32([35,42,169])+(face[:,:,2:]-159)*.84)
    rgb*=.96+.035*np.sin(x[:,:,None]*.031)
    return np.clip(rgb,0,255).astype('uint8')
@lru_cache(None)
def redpaper():
    # Material samples from the red streamer below the kite (not the sun).
    tex=old.plate('06')[616:641,1175:1196].astype('f')
    tex=tex[:,:,2]-tex[:,:,2].mean()
    rng=np.random.default_rng(17)
    return cv.resize(tex,(210,200),interpolation=cv.INTER_CUBIC)*.18+rng.normal(0,5,(200,210))
def strip(dst,x,y,width,shade,casts=False):
    # Ribbon cross-sections follow an inextensible centreline. Separate contact shadow.
    d=np.stack([np.gradient(x),np.gradient(y)],1)
    v=np.stack([-d[:,1],d[:,0]],1)
    v*=width[:,None]*.5/np.maximum(.01,np.linalg.norm(v,axis=1)[:,None])
    c=np.stack([x,y],1)
    a,b=c+v,c-v
    xy=np.vstack([a,b[::-1]])
    x0,y0=np.maximum(0,np.floor(xy.min(axis=0)).astype(int)-22)
    x1,y1=np.minimum([W,H],np.ceil(xy.max(axis=0)).astype(int)+22)
    if x1<=x0 or y1<=y0:return
    roi=dst[y0:y1,x0:x1]
    offset=np.array([x0,y0])
    mask=np.zeros(roi.shape[:2],'uint8')
    cv.fillPoly(mask,[np.int32((xy-offset)*16)],255,cv.LINE_AA,4)
    if casts:
        sh=cv.GaussianBlur(mask,(0,0),4.5)
        sh=np.roll(sh,(5,3),axis=(0,1))
        cv.multiply(roi,cv.merge([255-(sh//3)]*3),dst=roi,scale=1/255)
    colour=np.full_like(roi,(33,45,172))
    rim=np.array([17.,23.,22.])
    for j in range(len(c)-1):
        lit=np.minimum(249.,np.array([35.,48.,175.])*shade[j])
        for p,q,k in ((a,c,0.34),(c,b,-.27)):
            poly=np.array([p[j],p[j+1],q[j+1],q[j]])
            cv.fillConvexPoly(colour,np.int32((poly-offset)*16),tuple(lit+rim*k),cv.LINE_AA,4)
    yy,xx=np.nonzero(mask)
    colour[yy,xx]=np.clip(colour[yy,xx].astype('f')+redpaper()[yy%200,xx%210,None],0,255)
    # Soften the edges only, without blurring a moving rectangle into the background.
    alpha=cv.GaussianBlur(mask,(0,0),1.25 if casts else .62)
    cv.GaussianBlur(colour,(3,3),.74,dst=colour)
    cv.blendLinear(roi,colour,(255-alpha).astype('f'),alpha.astype('f'),dst=roi)
def indoor(dst,num,t):
    u=np.linspace(0.,1.,151)
    if num in (10,11):
        # A small tug, a pause, then pull to the door. Both shots share one clock.
        k=.26*smooth((t-64.9)/1.34)+.32*smooth((t-69.35)/1.3)+.42*smooth((t-72.15)/2.58)
        x=710+703*k+u*1300
        y=936-65*k-75*u+21*np.sin(10*u+3*k)-10*np.cos(8*u+k)
        width=(44-18*u)*(1-.34*np.sin(10*u+2*k)**2)
        shade=.95+.16*np.cos(12*u+2*k)+.055*np.sin(36*u)
    else:
        k=.13*smooth((t-74.78)/1.0)+.87*smooth((t-76.67)/3.16)
        s=.09+.96*k+u*1.12
        x=65+2060*s+30*np.sin(12*s+k*3)*(1-s)
        y=880-399*s-75*np.tanh((s-.56)*41)-12*np.sin(s*19+k*5)
        width=np.maximum(10,58-42*s+6*np.sin(s*10-k*5))
        shade=.96+.2*np.sin(20*s-k*7)-.32*np.exp(-((s-.55)/.028)**2)
    strip(dst,x,y,width,shade,True)

def airborne(dst,num,t):
    # Local movement is continuous through each take. Match angle and lift on edits.
    if num==18:
        k=smooth((t+.65)/6.25)
        x,y,w=881+68*k,521-348*k,361-265*k
        end=(816,1100)
    elif num==19:
        k=smooth((t+1.03)/8.25)
        x,y,w=1050-193*k,304-141*k,112-53*k
        end=(472,1100)
    elif num==23:
        x,y,w=1040+40*sin(t*.66),185+20*cos(.8*t),44
        end=(1083,640)
    else:
        k=smooth(t/9)
        x,y,w=1326-157*k,322-119*k,182-64*k
        end=(1482,1120)
    clock=t+{18:0,19:6.16667,23:35.16667,24:43.16667}[num]
    x+=w*.105*sin(clock*1.39)
    y+=w*.06*cos(clock*2.28)
    yaw=.255*sin(1.09*clock+.32)
    roll=.184*sin(clock*1.35)-.085
    pitch=.285+.157*cos(clock*.94)
    a,b=cos(roll),sin(roll)
    def project(u,v,z=0.):
        bow=.093*(1-4*u*u)+z
        dep=bow*cos(pitch)+v*sin(pitch)
        q=u*cos(yaw)-dep*sin(yaw)
        r=v*cos(pitch)-bow*sin(pitch)
        depth=u*sin(yaw)+dep*cos(yaw)
        d=w/(1+.18*depth)
        return np.array([x+d*(a*q-b*r),y+d*(a*r+b*q)])
    # Lagging travelling waves on the single tail; the upper end follows the bottom spar.
    u=np.linspace(0,1,85)
    theta=.32+.38*np.sin(clock*1.75-6*u)+.22*np.sin(clock*3.65-10*u)+.4*u-roll*(1-u)
    if num==18:theta-=.46*(1-k)+.201
    xx,yy=project(0,.675)
    X=xx+np.r_[0,np.cumsum(np.sin(theta[:-1]))]*w*2.64/84
    Y=yy+np.r_[0,np.cumsum(np.cos(theta[:-1]))]*w*2.64/84
    twist=np.cos(7*u-clock*1.52)
    strip(dst,X,Y,np.maximum(1,w*.146*(.27+.73*abs(twist))),1.04+.2*twist)
    # Perspective-correct rasterization in strips. Supersampling retains the bamboo on distant shots.
    uu=np.linspace(-.5,.5,13)
    U,V=np.meshgrid(uu,[-.685,.685])
    coords=np.moveaxis(project(U,V),0,-1)
    corners=coords.reshape(-1,2)
    org=np.floor(corners.min(axis=0)).astype(int)-12
    dx,dy=np.ceil(corners.max(axis=0)).astype(int)+12-org
    assert min(org)>=0 and org[0]+dx<W and org[1]+dy<H
    scale=2 if w>120 else 3
    area=dst[org[1]:org[1]+dy,org[0]:org[0]+dx]
    canvas=cv.resize(area,(dx*scale,dy*scale),interpolation=cv.INTER_LINEAR)
    pts=(coords-org)*scale
    mat=papertex()
    for j in range(len(uu)-1):
        quad=np.float32(pts[[0,0,1,1],[j,j+1,j+1,j]])
        r0,r1=(uu[j]+.5)*359,(uu[j+1]+.5)*359
        tex=np.float32([[r0,0],[r1,0],[r1,493],[r0,493]])
        poly=np.int32(np.round(quad))
        X,Y,P,Q=cv.boundingRect(poly)
        M=cv.getPerspectiveTransform(tex,quad-np.float32([X,Y]))
        tmp=cv.warpPerspective(mat,M,(P,Q),borderMode=cv.BORDER_REPLICATE)
        mask=np.zeros((Q,P),np.uint8)
        cv.fillConvexPoly(mask,poly-(X,Y),255)
        cv.copyTo(tmp,mask,canvas[Y:Y+Q,X:X+P])
    def stick(p,q,thick,colour):
        endpoints=[np.int32(np.rint((project(*pt)-org)*scale)) for pt in (p,q)]
        cv.line(canvas,*endpoints,colour,max(1,round(thick*scale*w)),cv.LINE_AA)
    for side in (-1,1):
        u=.5*side
        stick((u,-.709),(u,.71),.012,(98,151,187))
        for v in (-.685,.685):
            stick((u-side*.019,v),(u+side*.027,v),.012,(115,173,205))
            stick((u-.016,v-.016),(u+.016,v+.016),.009,(152,208,228))
    # Two bridle knots and one tether. At long range keep this finer than the silhouette.
    bridle=project(0,-.066,-.34)
    if w>90:
        for v in (-.29,.275):
            stick((0,v),(0,-.066,-.34),.0024,(198,214,222))
    area[:]=cv.resize(canvas,(dx,dy),interpolation=cv.INTER_AREA)
    u=np.linspace(0,1,85)
    cx,cy=bridle
    knot=1.2*sin(clock*2)
    line=np.stack([cx+(end[0]-cx)*u-(14+knot)*u*(1-u),cy+(end[1]-cy)*u+41*u*(1-u)],1)
    cv.polylines(dst,[np.int32(line*16)],False,(191,206,210),1,cv.LINE_AA,4)

def stage(num,n):
    frame=cv.resize(old.plate(old.ids[num-1]),(W,H),interpolation=cv.INTER_CUBIC)
    if num in (10,11,12):indoor(frame,num,n/F)
    else:airborne(frame,num,(n-old.st[num-1])/F)
    return frame

if __name__=='__main__' and sys.argv[1]=='test':
    test=[(10,65),(11,72),(12,77.75),(18,114.84),(18,115.58),(18,117.3),(18,119.8),(19,121.25),(19,126),(23,154),(24,160),(24,164)]
    frames=[]
    for num,t in test:
        img=stage(num,round(t*24))
        if num==24:cards(img,round(t*24))
        frames.append(cv.resize(img,(480,270),interpolation=cv.INTER_AREA))
    cv.imwrite(str(WORK/'試験.jpg'),np.vstack([np.hstack(frames[i:i+3]) for i in range(0,len(frames),3)]))

# Preserve all 24 cue points. Keep closeups clear of the frame edges.
settings={7:(1.12,1.18,.365,.42),10:(1.01,1.088,.51,.94),11:(1.088,1.20,.51,.94),
          14:(1.64,1.02,.105,.62),15:(1.02,1.11,.48,.16),
          17:(1.225,1.155,.65,.082),18:(1.,2.35,.50,.04),
          22:(1.91,1.018,.995,.67),23:(1.20,1.14,.56,.16)}
notes={3:'題字と副題・英題 10.1–16.6秒',4:'灯りの微動',6:'灯りの微動、和紙と尾の材質の出典',7:'09.pngの閉じた目から42.50秒で07.pngの片目へ切替',8:'障子の隙間に雪',9:'尺八の頭で朝へ直切り',10:'赤い尾の第一の引き 64.90–66.24秒',11:'69.35–70.65秒、72.15–74.73秒の引き',12:'75秒から敷居を越える尾、直前の位置を継承',14:'娘の草履から先に待つ父へ引く',15:'父の顔へ寄る',17:'糸のたわみを補う',18:'114.833秒で離陸、場面06の和紙と竹桟',19:'前カットに風の位相をつなぐ',22:'父のかかとから娘のかかとを見せる',23:'糸巻きへつなぐ',24:'凧、日英カード159–166.25秒、164.75秒から暗転'}
@lru_cache(12)
def field(num):
    y,x=np.mgrid[:H:4,:W:4].astype('f')
    if num==4:g=np.exp(-((x-52)/444)**2-((y-398)/509)**2)
    else:g=np.exp(-((x-1780)/515)**2-((y-604)/480)**2)
    return cv.resize((g*255).astype('uint8'),(W,H))
def ambient(dst,num,t):
    if num in (4,6):
        mask=field(num)
        a=(.033*sin(t*4.35)+.018*sin(t*7.9+1.)+.016*sin(t*1.46))
        cv.addWeighted(dst,1,cv.merge([mask,mask,mask]),a,0,dst)
    elif num==8:
        # Fine flakes outside the narrow open edge of the shoji.
        for i in range(36):
            z=1+(i*.62887)%2
            y=(i*137.734+t*115/z)%1220-60
            x=1630+(i*71.37+t*8+14*sin(t*1.4+i))%255
            lo,hi=1653-.018*y,1785+.029*y
            f=smooth((x-lo)/14)*smooth((hi-x)/14)*smooth((990-y)/20)
            if f>0:cv.circle(dst,(round(x*16),round(y*16)),round(26/z),(65+73*f,48+77*f,37+81*f),-1,cv.LINE_AA,4)
    elif num==17:
        # Line goes out below the frame, on the far side of the girl's shoulder.
        u=np.linspace(0,1,60)
        x=1200-650*u
        y=132+986*u+(125+15*sin(t*2))*u*(1-u)
        line=np.stack([x,y],1)
        # The father grips the sides, no fingers on the bridle.
        cv.polylines(dst,[np.int32(line*16)],False,(194,201,213),1,cv.LINE_AA,4)
    elif num in (20,22):
        # Reflected points in snow or water, outside the figure silhouettes.
        rng=np.random.default_rng(600+num)
        for _ in range(48):
            x,y=rng.integers([1060,590],[1910,867]) if num==20 else rng.integers([12,442],[1890,800])
            pulse=max(0,sin(t*rng.uniform(1,3)+rng.uniform(0,6.28)))**12
            if pulse<.12 or (num==22 and 115<x<1730):continue
            if dst[y,x,1]<145:continue
            r=6
            region=dst[y-r:y+r+1,x-r:x+r+1]
            g=cv.getGaussianKernel(2*r+1,2.4)
            bright=np.minimum(255,region+np.float32((g@g.T)*2100*pulse)[:,:,None])
            region[:]=bright
def camera(i,n):
    num=i+1
    if num not in settings and num not in (4,6,8,12,19,20,24):return old.camera(i,n)
    t=n/F
    start=old.st[i]-old.half[i]; finish=old.st[i+1]+old.half[i+1]
    u=(n-start)/(finish-start)
    q=.55*u+.45*smooth(u)
    z0,z1,cx,cy=settings.get(num,old.edl[i][2:])
    if num==22:q=smooth((u-.12)/.75)
    if num==14:q=smooth((u-.02)/.83)
    if num==18:q=smooth((u-.07)/.84)
    if num in (10,11):q=u
    z=z0+(z1-z0)*q
    if num in (10,11,12,18,19,23,24):
        src=stage(num,n)
    else:
        name='09' if num==7 and t<42.5 else old.ids[i]
        src=old.plate(name)
    h,w=src.shape[:2]
    s=max(W/w,H/h)*z
    M=np.float32([[s,0,-(s*w-W)*cx],[0,s,-(s*h-H)*cy]])
    out=cv.warpAffine(src,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    if num==17:
        img=cv.resize(src,(W,H),interpolation=cv.INTER_CUBIC)
        ambient(img,num,t)
        M=np.float32([[z,0,-(z*W-W)*cx],[0,z,-(z*H-H)*cy]])
        out=cv.warpAffine(img,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    else: ambient(out,num,t)
    return out
def draw(n):
    i=int(np.searchsorted(old.st,n,side='right'))-1
    img=camera(i,n)
    j=i if n<old.st[i]+old.half[i] else i+1
    if old.half[j] and abs(n-old.st[j])<old.half[j]:
        b=smooth(.5+(n-old.st[j])/(2*old.half[j]))
        other=camera(j-1 if i==j else j,n)
        if i==j:b=1-b
        cv.addWeighted(img,1-b,other,b,0,dst=img)
    if 240<n<400 or n>3792: cards(img,n)
    a=smooth(n/(.55*F))*smooth((N-n)/(2.5*F))
    if a<1:img=cv.convertScaleAbs(img,alpha=a)
    return img
def sheet(times,name,width=480,cols=3):
    frames=[cv.resize(draw(round(t*24)),(width,width*9//16),interpolation=cv.INTER_AREA) for t in times]
    cv.imwrite(str(WORK/name),np.vstack([np.hstack(frames[i:i+cols]) for i in range(0,len(times),cols)]))
if __name__=='__main__' and sys.argv[1]=='check':
    sheet([13,40,43,65,71,74.95,75,77.7,79,89,93,97,110,114.833,118,143,146,149,153,161,164],'確認.jpg')

TABLE='場面表_v02.csv'
def write_table():
    rows=list(csv.reader((ROOT/'場面表.csv').open(encoding='utf-8-sig')))
    with (OUT/TABLE).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(rows[0]+['補助素材','補助素材区間F'])
        for i,row in enumerate(rows[1:]):
            num=i+1
            a,b=old.st[i],old.st[i+1]
            row[6:9]=[a-old.half[i],b+old.half[i+1],2*old.half[i]]
            if num in settings:row[10:14]=settings[num]
            if num in notes:row[14]=notes[num]
            ext=['','']
            if num==7:ext=['元絵/09.png',f'[{a-old.half[i]},1020)']
            elif num in (10,11,12,18,19,23,24):ext=['元絵/06.png',f'[{row[6]},{row[7]})']
            w.writerow(row+ext)

def export():
    assert not MAIN.exists() and not PRE.exists()
    write_table()
    cmd=FF+['-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-','-i',str(SRC),
        '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
        '-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','12288',
        '-c:v','libx264','-threads','5','-preset','veryfast','-crf','15','-g','48',
        '-c:a','copy','-movflags','+faststart',str(MAIN)]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for n in range(N):
            if n in old.st:print(n,old.desc[old.st.index(n)],flush=True)
            p.stdin.write(memoryview(draw(n)))
        p.stdin.close()
        assert p.wait()==0
    sp.run(FF+['-i',str(MAIN),'-vf','scale=960:540:flags=lanczos','-c:v','libx264','-preset','veryfast',
        '-crf','19','-c:a','copy','-movflags','+faststart',str(PRE)],check=True)

if __name__=='__main__' and sys.argv[1]=='build':export()

def probe(f,args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(f)]))
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as fi:
        for chunk in iter(lambda:fi.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def verify():
    table=list(csv.DictReader((OUT/TABLE).open(encoding='utf-8-sig')))
    assert len(table)==24
    for i,row in enumerate(table):
        assert int(row['開始F'])==old.st[i] and int(row['終了F除外'])==old.st[i+1]
        assert int(row['描画開始F'])==old.st[i]-old.half[i]
        assert int(row['描画終了F除外'])==old.st[i+1]+old.half[i+1]
        assert (V1/row['元絵']).is_file()
    results={}
    for path in [SRC,MAIN,PRE]:
        v,a=probe(path,['-show_entries','stream=codec_name,width,height,nb_frames,avg_frame_rate,time_base,start_time,duration,sample_rate,channels'])['streams']
        assert int(v['nb_frames'])==N and v['avg_frame_rate']=='24/1'
        assert float(v['duration'])==float(a['duration'])==N/F
        assert (v['width'],v['height'])==((960,540) if path==PRE else (W,H))
        pts=sorted([(p['pts'],p['duration']) for p in probe(path,['-select_streams','v:0','-show_entries','packet=pts,duration'])['packets']])
        aac=probe(path,['-select_streams','a:0','-show_packets','-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256'])['packets']
        assert all(p['data_hash'].startswith('SHA256:') for p in aac)
        if path==SRC:
            assert sha(path)=='b0e9a2eb434db6a72815d90927e579732cade25c8fd8b89fe1cd657c38e34288'
            v0,a0,pts0,aac0=v,a,pts,aac
        assert v0['time_base']==v['time_base'] and pts0==pts and a==a0 and aac==aac0
        assert pts==[(i*512,512) for i in range(N)]
        sp.run(FF+['-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
        results[path.name]=dict(sha256=sha(path),size=path.stat().st_size,video=v,audio=a,decode='OK',video_pts_match=len(pts),aac_packets_match=len(aac),aac_packet_table=hashlib.sha256(json.dumps(aac).encode()).hexdigest())
        print(path.name,len(pts),len(aac),sha(path),flush=True)
    cap=cv.VideoCapture(str(MAIN))
    mids=[(old.st[i]+old.st[i+1])//2 for i in range(24)]
    details=[1018,1020,1495,1496,1656,1789,1800,1863,1885,1935,2279,2280,2700,2755,2756,2798,2870,2903,2904,2960,3444,3511,3570,3680,3791,3792,3860,3948]
    samples=set(range(0,N,24))|set(mids+details+[N-1])
    edges={i for n in old.st[1:-1] for i in (n-1,n,n+1)}
    cache={};err=[]
    for n in range(N):
        assert cap.grab()
        if n in samples or n in edges:
            ok,img=cap.retrieve()
            assert ok
            if n in edges:
                error=cv.absdiff(img,draw(n)).mean()
                assert error<7,(n,error)
                err.append(float(error))
            cache[n]=cv.resize(img,(384,216),interpolation=cv.INTER_AREA)
    cap.release()
    def sheet2(keys,p,width=384,cols=4):
        data=[cache[n] if width==384 else cv.resize(cache[n],(width,width*9//16),interpolation=cv.INTER_AREA) for n in keys]
        while len(data)%cols:data.append(np.zeros_like(data[0]))
        assert cv.imwrite(str(p),np.vstack([np.hstack(data[j:j+cols]) for j in range(0,len(data),cols)]))
    sheet2(mids,OUT/'全24場面_v02.jpg')
    sheet2(details,WORK/'切替確認_確定.jpg')
    for i in range(4):sheet2([24*j for j in range(42*i,42*(i+1))],WORK/f'確定秒{42*i}.jpg',192,6)
    results['boundary_frames']=len(err)
    results['maximum_mean_absolute_error_8bit']=max(err)
    results['scene_source_sha256']={p:sha(V1/p) for p in sorted(set(r['元絵'] for r in table))}
    (OUT/'検査結果_v02.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    print('cuts',len(err),max(err),flush=True)
if __name__=='__main__' and sys.argv[1]=='verify':verify()

# Vertical, silent before/after reel for phone review. Both panels always use the same frame.
def comparison():
    sections=[('題字',276,348),('片目',975,1080),('凧の尾',1680,1920),('凧揚げ',2736,2934),('背伸び',3408,3600),('初空',3756,3888)]
    dest=OUT/(NAME+'_新旧比較_無音.mp4')
    args=FF+['-f','rawvideo','-s','960x1224','-pix_fmt','bgr24','-r','24','-i','-','-an',
             '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
             '-color_trc','bt709','-c:v','libx264','-crf','18','-threads','4','-preset','veryfast','-movflags','+faststart',str(dest)]
    inputs=[cv.VideoCapture(str(x)) for x in (SRC,MAIN)]
    with sp.Popen(args,stdin=sp.PIPE) as proc:
        for title,lo,hi in sections:
            panel=Image.new('RGB',(960,1224),(17,22,32))
            d=ImageDraw.Draw(panel)
            font=ImageFont.truetype(str(JP),34,index=2)
            info=f'{lo//1440}:{lo//24%60:02d}   {title}'
            for text,y,colour in [('v01　元の映像',0,IVORY),('v02　今回の映像',612,GOLD)]:
                d.text((33,y+34),text,font=font,fill=colour,anchor='lm')
                d.text((923,y+34),info,font=font,fill=colour,anchor='rm')
            out=cv.cvtColor(np.asarray(panel),cv.COLOR_RGB2BGR)
            for inp in inputs:assert inp.set(cv.CAP_PROP_POS_FRAMES,lo)
            for n in range(lo,hi):
                for c,inp in enumerate(inputs):
                    ok,frame=inp.read()
                    assert ok and round(inp.get(cv.CAP_PROP_POS_FRAMES))==n+1
                    y=72+c*612
                    cv.resize(frame,(960,540),dst=out[y:y+540],interpolation=cv.INTER_AREA)
                proc.stdin.write(memoryview(out))
        proc.stdin.close()
        assert proc.wait()==0
    for inp in inputs:inp.release()
    count=sum(b-a for _,a,b in sections)
    sp.run(FF+['-i',str(dest),'-f','null','-'],check=True)
    meta=probe(dest,['-show_entries','stream=nb_frames,duration,width,height'])
    assert int(meta['streams'][0]['nb_frames'])==count
    print(meta,count,sha(dest))
if __name__=='__main__' and sys.argv[1]=='compare':comparison()
