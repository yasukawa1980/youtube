"""白紙の写真・額・スマホ画面へ中身を入れる。合成画.py 3 / 合成画.py 4 → 絵/Qnn.png（元の絵は変えない）"""
from 芯 import *
n=int(sys.argv[1]);m=設定(n)
def 白域(i,種,明=205,彩=60):
    """種(元絵1664座標)を含む白っぽい面。戻り値＝柔らかいマスクと四隅（左上・右上・右下・左下）"""
    z=i.shape[1]/1664;s=i.max(2).astype(int)-i.min(2);g=((i.min(2)>明-彩)&(i.max(2)>明)&(s<彩)).astype(np.uint8)
    g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5)));_,l,st,_=cv2.connectedComponentsWithStats(g,connectivity=4);k=l[int(種[1]*z),int(種[0]*z)];assert k,'種が白でない'
    a=(l==k).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((7,7)))
    c=max(cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea);h=cv2.convexHull(c);e=.01
    while len(q:=cv2.approxPolyDP(h,e*cv2.arcLength(h,True),True))>4:e+=.004
    q=q[:,0].astype(np.float32) if len(q)==4 else cv2.boxPoints(cv2.minAreaRect(h))
    y=q[np.argsort(q[:,1])];u=y[:2][np.argsort(y[:2,0])];d=y[2:][np.argsort(y[2:,0])];q=np.float32([u[0],u[1],d[1],d[0]])
    print('四隅',(q/z).round().tolist(),'面積比',round(a.sum()/cv2.contourArea(q),3));return cv2.GaussianBlur(a.astype(np.float32),(0,0),.9)[...,None],q
def 入れる(i,中,種,四隅=None,mask=None,面=False,**k):
    if 面:mask,_=白域(i,種,**k);q=np.float32(四隅)*i.shape[1]/1664
    elif 四隅 is not None:
        q=np.float32(四隅)*i.shape[1]/1664;a=np.zeros(i.shape[:2],np.uint8);cv2.fillPoly(a,[(q*16).astype(np.int32)],255,cv2.LINE_AA,4);mask=a.astype(np.float32)[...,None]/255
    elif mask is None:mask,q=白域(i,種,**k)
    h,w=中.shape[:2];H=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q);H_,W_=i.shape[:2]
    sm=cv2.GaussianBlur(中,(0,0),max(.1,.42*w/np.linalg.norm(q[1]-q[0])))if w>np.linalg.norm(q[1]-q[0])*1.3 else 中
    v=cv2.warpPerspective(sm,H,(W_,H_),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    f=i.astype(np.float32);光=cv2.GaussianBlur(np.where(mask>.5,f,0),(0,0),9)/np.maximum(cv2.GaussianBlur(mask[...,0],(0,0),9),.05)[...,None];光=np.clip(光/250,0,1.02)
    return np.clip(f*(1-mask)+v*光*mask,0,255).astype(np.uint8)
def 縁つき(p,比=1.805,縁=.035,上=.25):
    """白い縁を付けて、貼る先の縦横比に合わせる（伸ばさず上下か左右を切る）"""
    h,w=p.shape[:2];h2=w*((1+2*縁)/比-2*縁)
    if h2<h:y=int((h-h2)*上);p=p[y:y+int(h2)]
    else:w2=int(h/((1+2*縁)/比-2*縁));p=p[:,(w-w2)//2:(w+w2)//2]
    b=int(p.shape[1]*縁);return cv2.copyMakeBorder(p,b,b,b,b,cv2.BORDER_CONSTANT,value=(246,250,252))
def 台紙(p,比,高=.86):
    h=900;w=int(h*比);o=np.full((h,w,3),(226,236,242),np.uint8);q=int(h*高);r=int(q*p.shape[1]/p.shape[0]);x,y=(w-r)//2,(h-q)//2;o[y:y+q,x:x+r]=cv2.resize(p,(r,q),interpolation=cv2.INTER_AREA);return o
def 出(k,i):cv2.imencode('.png',i)[1].tofile(m.A+k+'.png')
globals().update({k:v for k,v in m.__dict__.items() if not k.startswith('_') and k not in globals()})
exec(open(f'{R}IROのうた0{n}/合成.py').read())
