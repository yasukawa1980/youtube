"""赤い尾の紙凧。曲げた和紙を透視投影し、風に遅れて向きを変える短冊とたわんだ糸を描画。"""
import numpy as np, cv2 as cv
from math import sin,cos,pi
from functools import lru_cache
@lru_cache(None)
def washi():
    h,w=720,500
    rng=np.random.default_rng(601)
    y,x=np.mgrid[:h,:w]
    paper=np.zeros((h,w,3),'f')
    paper[:]=(202,237,255)
    sun=(x-250)**2+(y-327)**2<158**2
    paper[sun]=(45,63,223)
    texture=rng.normal(0,5,(h,w)).astype('f')
    for n in [6,25,100]:
        texture+=cv.resize(rng.normal(0,3,(n,n)).astype('f'),(w,h),interpolation=cv.INTER_CUBIC)
    paper+=texture[...,None]
    for k in range(300):
        a,b=rng.integers(0,[w,h])
        cv.line(paper,(a,b),(a+int(rng.normal(0,10)),b+int(rng.normal(0,11))),(170,200,235) if not sun[b,a] else (55,83,212),1)
    for a,b in [(0,0),(0,230),(0,504),(0,719)]:
        cv.line(paper,(a,b),(499,b),(120,168,201),9)
        cv.line(paper,(a,b),(499,b),(184,205,230),3)
    for x in [5,250,494]:
        cv.line(paper,(x,0),(x,719),(126,171,208),7 if x!=250 else 4)
        cv.line(paper,(x-2,0),(x-2,719),(177,209,238),2)
    paper[sun]=paper[sun]*.26+.74*(np.array((40,57,202))+texture[sun,None]*1.6)
    return np.clip(paper,0,255).astype('uint8')
def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
def ribbon(frame,x,y,width,angle,light,shadow=False):
    # 投影された紙の帯を左右の縁で張る
    n=np.arange(len(x))
    dx,dy=np.gradient(x),np.gradient(y)
    r=width/2/np.maximum(.001,np.hypot(dx,dy))
    edge=np.stack([-dy*r,dx*r],1)
    centers=np.stack([x,y],1)
    left=np.rint(centers+edge).astype('int32')
    right=np.rint(centers-edge).astype('int32')
    poly=np.concatenate((left,right[::-1]))
    if shadow:
        x0,y0,w,h=cv.boundingRect(poly)
        x0=max(0,x0-18); y0=max(0,y0-18)
        area=frame[y0:y0+h+44,x0:x0+w+44]
        if area.size:
            mask=np.zeros(area.shape[:2],np.uint8)
            cv.fillPoly(mask,[poly-(x0,y0)+(3,6)],105,cv.LINE_AA)
            mask=cv.GaussianBlur(mask,(21,21),4)
            cv.multiply(area,cv.merge([255-mask]*3),dst=area,scale=1/255)
    col=np.array((33.,48.,196.))*light
    cv.fillPoly(frame,[poly],tuple(col*.8),cv.LINE_AA)
    for i in range(len(x)-1):
        c=tuple(np.minimum(255,col*angle[i]))
        cv.fillConvexPoly(frame,np.array([left[i],left[i+1],right[i+1],right[i]]),c,cv.LINE_AA)
    cv.polylines(frame,[left],False,tuple(col*1.11),1,cv.LINE_AA)
    # 紙の透過光と繊維の細かなムラ
    x0,y0,w,h=cv.boundingRect(poly)
    x0=max(x0-3,0);y0=max(y0-3,0)
    roi=frame[y0:y0+h+8,x0:x0+w+8]
    if roi.size:
        mask=np.zeros(roi.shape[:2],np.uint8)
        cv.fillPoly(mask,[poly-(x0,y0)],255)
        y1,x1=np.nonzero(mask)
        tx=washi()[15+(y1+y0)%137,15+(x1+x0)%219,0].astype('f')
        tint=(tx-202)*.8
        roi[y1,x1]=np.clip(roi[y1,x1].astype('f')+tint[:,None],0,255)
        cv.GaussianBlur(roi,(5,5),1.12 if shadow else .79,dst=roi)
def fly(frame,num,t):
    if num==18:
        k=smooth((t+.32)/5.25)
        x,y,w=883+122*k,429-246*k,321-221*k
        end=(774,1110)
    elif num==19:
        k=smooth((t+.65)/7.2)
        x,y,w=1265-348*k,532-331*k,112-50*k
        end=(479,1090)
    elif num==23:
        x,y,w=978+49*sin(t*.7),170+25*cos(.9*t),42
        end=(1084,640)
    else:
        x,y,w=1260-145*smooth(t/9),324-67*smooth(t/8),179-58*smooth(t/9)
        end=(450,1120)
    x+=w*.16*sin(t*1.32); y+=w*.085*cos(t*2.11)
    yaw=.24*sin(1.12*t+.4); roll=.22*sin(t*1.31)-.13; pitch=.25+.125*cos(.91*t)
    a,b=cos(roll),sin(roll)
    def proj(u,v):
        z=.12*(1-4*u*u)+v*sin(pitch)
        q=u*cos(yaw)-z*sin(yaw)
        depth=u*sin(yaw)+z*cos(yaw)
        r=v*cos(pitch)
        d=w/(1+.14*depth)
        return x+d*(a*q-b*r), y+d*(a*r+b*q)
    # 尾は長さ一定の節で、弓なりの風向と二つの進行波で揺れる
    u=np.linspace(0,1,70)
    theta=.38+.38*np.sin(t*1.9-6*u)+.23*np.sin(t*4-10*u)+.4*u+roll*(1-u)
    if num==18: theta-=.30*(1-k)+.07
    xx,yy=proj(0,.71)
    x1=xx+np.r_[0,np.cumsum(np.sin(theta[:-1]))]*w*2.12/69
    y1=yy+np.r_[0,np.cumsum(np.cos(theta[:-1]))]*w*2.12/69
    twist=np.cos(7*u-t*2)
    ribbon(frame,x1,y1,np.maximum(1,w*.13*(.23+.77*abs(twist))),.9+.19*twist,1)
    # 横桟のしなりは投影格子で描く
    U,V=np.meshgrid(np.linspace(-.5,.5,17),[-.72,.72])
    px,py=proj(U,V)
    out=np.stack([px,py],axis=2).astype('f')
    tex=washi()
    if w<130: tex=cv.resize(tex,(100,144),interpolation=cv.INTER_AREA)
    h0,w0=tex.shape[:2]
    # 射影した各短冊を、輪郭の合成用マスクと共に1枚に描画
    ox,oy=int(px.min())-4,int(py.min())-4
    crop=frame[oy:int(py.max())+6,ox:int(px.max())+6]
    dest=np.zeros_like(crop); mask=np.zeros(crop.shape[:2],np.uint8)
    for j in range(16):
        quad=out[[0,0,1,1],[j,j+1,j+1,j]]-np.float32([ox,oy])
        aa,bb=(w0-1)*j/16,(w0-1)*(j+1)/16
        coords=np.float32([[aa,0],[bb,0],[bb,h0-1],[aa,h0-1]])
        rect=np.int32(np.round(quad))
        X,Y,W,H=cv.boundingRect(rect)
        H+=1; W+=1
        M=cv.getPerspectiveTransform(coords,quad-np.float32([X,Y]))
        patch=cv.warpPerspective(tex,M,(W,H),borderMode=cv.BORDER_REPLICATE)
        local=np.zeros((H,W),np.uint8)
        cv.fillConvexPoly(local,rect-(X,Y),255)
        cv.copyTo(patch,local,dest[Y:Y+H,X:X+W])
        cv.fillConvexPoly(mask,rect,255)
    alpha=cv.GaussianBlur(mask,(3,3),.7)[...,None]/np.float32(255)
    crop[:]=alpha*dest+(1-alpha)*crop
    # 風下の一点につながる糸
    cx,cy=proj(0,-.11)
    u=np.linspace(0,1,42)
    pts=np.stack([cx+(end[0]-cx)*u-24*u*(1-u),cy+(end[1]-cy)*u+61*u*(1-u)],1)
    cv.polylines(frame,[np.int32(pts*16)],False,(193,204,207),1,cv.LINE_AA,4)
