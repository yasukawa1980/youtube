"""赤とんぼ v02。/usr/bin/python3 本ファイル 出力先 [check|render]
出力先に素材/0〜3.png、背景・まぶた素材を置く。音声はv01をそのまま多重化する。
"""
import ctypes as ct, runpy,sys,subprocess as sp
from pathlib import Path
from math import sin,cos,pi,exp
import numpy as np
import cv2 as cv
from types import SimpleNamespace
here=Path(__file__).resolve().parent
base=SimpleNamespace(**runpy.run_path(str(here/'DOYO04_赤とんぼ試作.py')))
root,work,tex=base.root,base.work,base.cuts
v1=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/試作_v01_20261224/赤とんぼ_夕暮れの記憶_v01.mp4'
out=root/'赤とんぼ_夕暮れの記憶_v02.mp4'
lib=work/'mesh.dylib'
src=here/'DOYO04_投影.cpp'
if not lib.exists() or src.stat().st_mtime>lib.stat().st_mtime:
    sp.run(['clang++','-std=c++17','-O3','-dynamiclib',str(src),'-o',str(lib)],check=True)
render=ct.CDLL(str(lib)).project
render.argtypes=[ct.c_int]*4+[ct.c_void_p]*2
render.restype=None
original=dict(tex)
def plate(k,w=826,h=460):
    return cv.resize(cv.imread(str(root/'素材'/(k+'.png'))),(w,h),interpolation=cv.INTER_AREA)
def ramp(a,b,x):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)
def seq(t,*keys):
    for (t0,v),(t1,v1_) in zip(keys,keys[1:]):
        if t<=t1:return v+(v1_-v)*base.smooth((t-t0)/(t1-t0))
    return keys[-1][1]
def matte(sh,pts,blur):
    h,w=sh[:2]
    m=np.zeros((h,w),np.uint8)
    for poly in pts.split(';'):
        xy=np.fromstring(poly,sep=' ',dtype=np.int32).reshape(-1,2)
        cv.fillPoly(m,[xy],255,cv.LINE_AA)
    return cv.GaussianBlur(m,(0,0),blur) if blur else m
def merge(buf,im,m):
    a=cv.cvtColor(m,cv.COLOR_GRAY2BGR)
    return cv.add(cv.multiply(im,a,scale=1/255),cv.multiply(buf,255-a,scale=1/255))
class Rig:
    def __init__(self,img,points,box,step=3,soft=.75):
        self.img=img
        self.alpha=matte(img.shape,points,soft)
        y,x=np.mgrid[box[1]:box[3]+step:step,box[0]:box[2]+step:step].astype('f')
        self.u,self.v=x,y
        self.surface=cv.distanceTransform((self.alpha>100).astype('uint8'),cv.DIST_L2,5)
        self.depth=cv.remap(self.surface,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    def pose(self,depth=45):
        self.x,self.y=self.u.copy(),self.v.copy()
        self.z=depth*np.sqrt(np.maximum(0,1-(1-np.minimum(self.depth/depth,1))**2))
        return self.u,self.v
    def rotate(self,pivot,angles,weight=1):
        M=cv.Rodrigues(np.asarray(angles,dtype='f'))[0]
        a,b,c=pivot
        x,y,z=self.x-a,self.y-b,self.z-c
        for ar,row,base_ in zip((self.x,self.y,self.z),M,(a,b,c)):
            ar+=weight*(base_+x*row[0]+y*row[1]+z*row[2]-ar)
    def draw(self,bg,img=None,shadow=False):
        h,w=bg.shape[:2]
        V=np.ascontiguousarray(np.stack((self.u,self.v,self.x,self.y,self.z),axis=-1),dtype='f')
        uv=np.full((h,w,2),-5,dtype='f')
        render(w,h,self.x.shape[1],self.x.shape[0],V.ctypes.data,uv.ctypes.data)
        top=cv.remap(self.img if img is None else img,uv,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
        m=cv.remap(self.alpha,uv,None,cv.INTER_LINEAR)
        if shadow:
            sh=cv.GaussianBlur(np.roll(m,(13,7),(0,1)),(39,39),7)
            sh[:250]=0
            bg=cv.multiply(bg,cv.cvtColor(255-(sh//5),cv.COLOR_GRAY2BGR),scale=1/255)
        return merge(bg,top,m)

# 元の音源中の立ち上がり位置（秒）と爪の選択。新たな音は作らない。
hits=[(.482,0),(1.059,1),(1.636,2),(2.213,1),(2.79,0),(3.367,1),
(3.944,0),(4.52,1),(5.098,2),(5.675,1),(6.251,0),(6.828,2),
(7.405,1),(7.982,0),(8.559,2),(9.136,1),(9.713,0),(10.29,1),
(10.867,2),(12.367,0),(13.117,1),(13.867,2),(14.617,0),
(46.04,1),(47.195,2),(47.77,0),(48.35,1),(48.925,2),(49.5,0),
(50.08,1),(50.66,2),(51.23,1),(51.81,0),(52.39,1),(52.96,2),
(54.11,1),(54.69,0),(55.27,2),(56.42,1),(56.99,2),(57.99,0),
(58.77,1),(59.55,2),(60.33,0),(61.11,1),(61.89,2)]
def phases(t):
    f=np.zeros(3);imp=0
    for beat,j in hits:
        d=t-beat
        if -.35<d<.48:
            f[j]+=seq(d,(-.35,0),(-.19,-.31),(-.015,.92),(.035,1),(.16,-.16),(.38,0))
            imp+=exp(-((d-.003)/.114)**2)
    return f,imp

pick=Rig(tex['pick'],'''-8 -8 103 -8 163 24 191 39 220 52 254 62 285 74 317 83 351 91 390 97 422 102 435 107 449 124 474 144 509 173 516 182 540 229 544 226 556 248 553 251 584 296 553 306 543 287 531 283 522 270 515 267 504 249 508 245 495 227 472 204 489 261 496 287 505 310 502 313 524 351 493 356 485 341 473 335 469 326 465 328 456 305 460 302 447 269 427 233 432 295 436 294 436 319 433 320 435 345 404 348 403 329 394 320 386 308 379 307 366 299 357 286 340 250 317 220 293 214 251 207 230 196 213 173 196 164 172 164 156 213 127 292 94 374 -8 393''',(-15,-12,610,417),2,.65)
pick_bg=plate('pick')
by,bx=np.mgrid[:460,:826].astype('f')
# 指と爪を別々の奥行き面にして、見切れを防ぐ。接合部は手の甲側で重ねる。
parts=[]
for i in range(3):
    b1=425+.285*(by-220)
    b2=478+.52*(by-200)
    keep=[(bx<b1)|(by<191), (bx>b1-2)&((bx<b2)|(by<169)), bx>b2-2][i]
    if i==0:keep=keep & ((bx<b2)|(by<169))
    blend=[1,ramp(155,188,by),ramp(145,166,by)][i]
    parts.append(np.uint8(pick.alpha*blend*keep))
def fingers(t):
    f,q=phases(t)
    r=pick
    # 三本の指を中手指節、近位・遠位の関節に分け、指先を弦の方向へ回す。
    joints=[((339,150,5),(402,217,1),(410,269,0)),((380,136,6),(448,210,0),(473,263,0)),((422,123,2),(499,184,0),(525,224,0))]
    layers=[]
    for i,(p0,p1,p2) in enumerate(joints):
        x,y=r.pose(36)
        r.z[:]=7+.018*(x-300)
        r.alpha=parts[i]
        d=f[i]
        m=ramp(215,333,x)*ramp(190 if i!=2 else 168,251 if i!=2 else 219,y)
        c=.78-d
        r.rotate(p2,(c*.22,-.08*c,.095*c),m*ramp(p2[1]-18,p2[1]+10,y))
        r.rotate(p1,(c*.28,0,.12*c),m*ramp(p1[1]-25,p1[1]+16,y))
        r.rotate(p0,(c*.17,.015,.017*c),m*ramp(p0[1]+10,p0[1]+85,y))
        # 手首の返しと前腕の移動。押弦後に弦が小さく減衰振動する。
        wrist=ramp(47,297,x)
        r.rotate((180,109,2),(.025*cos(t*4),.052*sin(2*t),-.030+.023*q+.009*sin(t*5)),wrist)
        r.x+=wrist*(17*sin(t*2.54)+9*cos(t*4.33))
        r.y+=wrist*(-5+3*cos(t*2.07)+3*q)
        # 爪が着く時だけ弦の高さに合わせ、離した時は関節の運動に戻す
        tx,ty=[(419,346),(509,354),(567,300)][i]
        row,col=round((ty+12)/2),round((tx+15)/2)
        sy=[349.6,340.0,300.4][i]-(r.x[row,col]-[420,500,570][i])*[.134,.134,.142][i]
        strength=base.smooth((d-.12)/.81)
        r.y+=strength*(sy+2.2-r.y[row,col])*ramp(209,ty-5,y)*ramp(300,390,x)
        layers.append((r.x,r.y,r.z,r.alpha))
    beat,i=max((b,j) for b,j in hits if b<t+.045)
    dt=t-beat
    bg=pick_bg
    if -.045<dt<.35:
        v=[349.6,340.0,300.4][i]-(bx-[420,500,570][i])*[.134,.134,.142][i]
        off=(3.2*exp(-dt*12)*cos(dt*2*pi*8.5) if dt>=0 else 3.2*exp(dt*28))
        shift=off*np.exp(-.5*((by-v)/3.7)**2)*np.sin(pi*bx/826)
        bg=cv.remap(bg,bx,by-shift,cv.INTER_LINEAR)
    for i in [2,1,0]:
        r.x,r.y,r.z,r.alpha=layers[i]
        bg=r.draw(bg,shadow=(i==0))
    return bg

player=Rig(tex['play'],'''152 403 158 390 170 375 192 367 181 352 177 325 180 314 171 296 173 279 168 260 178 239 203 214 215 214 230 171 239 158 233 140 244 134 264 134 273 121 252 116 247 102 256 89 274 67 290 52 312 48 331 57 345 75 353 86 349 103 343 111 340 126 336 127 334 133 331 134 330 138 326 138 322 146 315 147 304 140 296 151 307 182 318 217 335 248 357 260 396 279 419 283 430 290 440 307 435 308 422 297 427 307 425 310 413 301 401 297 387 294 394 299 404 302 415 314 416 325 410 324 401 316 407 322 399 322 385 316 365 305 348 301 322 337 316 362 320 381 331 384 330 404 279 407 214 405 197 408''',(140,35,454,422),2,.65)
play_bg=plate('play')
shadow=np.zeros((460,826),'uint8')
cv.ellipse(shadow,(265,405),(112,7),0,0,360,206,-1,cv.LINE_AA)
play_bg=cv.multiply(play_bg,cv.cvtColor(255-cv.GaussianBlur(shadow,(0,0),4),cv.COLOR_GRAY2BGR),scale=1/255)
def play(t):
    r=player
    x,y=r.pose(19)
    r.z*=.47
    f,imp=phases(t)
    # 腰、肩、首。二つの腕は手首と肘でタイミングをずらす。
    head=ramp(185,130,y)
    r.rotate((282,142,0),(.055*sin(1.28*t),.07*sin(1.1*t),.12*sin(1.63*t+.3)+.051),head)
    fore=ramp(282,369,x)*ramp(346,304,y)
    front=ramp(-6,1,y-293-.325*(x-380))
    hand=ramp(350,401,x)*ramp(349,310,y)
    r.rotate((366,293,4),(.13*sin(t*4),0,.20*(imp-.9)),hand*front)
    r.rotate((394,283,2),(.05*sin(4*t),0,.16*sin(4.2*t)-.07),hand*(1-front))
    r.rotate((298,256,0),(.12*sin(t*3),.06*sin(t*2),-.036+.034*sin(t*4.45)),fore)
    r.x+=fore*(front*9*sin(t*3.38)+(1-front)*6*cos(t*3.9))
    r.y+=fore*(front*(imp-1)*5-1)
    arm=ramp(299,389,x)
    r.rotate((248,310,0),(.016*cos(2*t),.038*sin(2*t),.047*sin(t*1.58-.7)),ramp(378,208,y)*(1-arm))
    r.y-=ramp(320,194,y)*2*sin(t*2.4)
    return r.draw(play_bg)

# ポートレート。首の回転に合わせてまぶたの開閉、肩の呼吸を独立させる。
face_img=tex['face'][:740,952:].copy()
portrait=Rig(face_img,'''0 739 22 669 53 591 84 525 112 498 199 460 243 428 204 383 187 358 126 318 106 283 92 219 102 157 124 110 185 53 237 30 273 10 360 3 420 18 466 74 501 112 543 146 547 198 560 228 582 270 568 323 542 363 480 383 483 409 529 416 576 469 613 490 707 542 720 563 724 742''',(-9,-6,725,746),4,2)
closed=plate('rest',720,740)
face_bg=cv.GaussianBlur(plate('face',720,740),(0,0),4)
fy,fx=np.mgrid[:740,:720].astype('f')
# 暗い柱に接する部分だけ背景を差し替え、画面端の木目を保つ。
face_bg=merge(face_img,face_bg,cv.GaussianBlur(cv.dilate(portrait.alpha,np.ones((97,97),np.uint8)),(0,0),7))
def face(t):
    r=portrait
    x,y=r.pose(110)
    z=np.exp(-((x-274)/151)**2-((y-255)/170)**2)
    r.z=34+z*63+np.exp(-((x-210)/28)**2-((y-317)/43)**2)*22
    if t<20:
        close=seq(t,(11.83,0),(11.925,1),(12.00,1),(12.175,0),(14.04,0),(14.27,1))
        nod=seq(t,(10.4,.83),(12.25,.05),(13.83,-.16),(15.48,1.16))
    else:
        close=seq(t,(52.5,1),(53.62,1),(53.93,0),(56.56,0),(56.76,1))
        nod=seq(t,(52.4,1.16),(54.69,-.15),(56.39,0),(57.66,.96))
    skin=face_img.copy()
    if close>.001:
        for x0,y0,rx in [(183,281,28),(267,249,43)]:
            a=np.exp(-(((fx-x0)/rx)**2+((fy-y0+.28*(fx-x0))/28)**2)**2*.55)
            lid=ramp(-7,6,(close*44-19)-(fy-y0+.28*(fx-x0)))
            a*=np.maximum(lid,close**3)
            skin=merge(skin,closed,np.uint8(a*255))
    joint=ramp(542,392,y)*ramp(560,450,x)
    r.rotate((364,352,32),(-.085*nod,.062*sin(.98*t),-.128*nod+.014*sin(2.4*t)),joint)
    r.x+=3*sin(2*t)*ramp(734,301,y)
    r.y+=4*sin(1.85*t)*ramp(730,418,y)
    patch=r.draw(face_bg,skin)
    shot=original['face'].copy()
    shot[:740,952:]=merge(face_img,patch,np.uint8(255*ramp(1,46,fx)*ramp(739,692,fy)*ramp(720,680,fx)))
    return shot

path_bg=plate('path')
family=Rig(tex['path'],'''328 362 334 299 338 279 335 263 336 243 331 240 341 188 345 180 366 168 367 163 356 160 356 149 362 147 371 133 384 131 395 138 395 153 388 168 402 178 408 196 414 239 409 242 416 269 422 271 422 267 431 253 444 250 434 245 437 225 444 217 455 216 464 224 468 245 458 249 472 255 477 271 473 276 480 321 475 322 479 344 461 345 459 377 454 391 458 402 447 404 447 393 443 397 436 394 440 377 437 345 419 342 430 277 421 282 410 279 405 277 402 250 399 251 409 331 403 376 380 376 380 389 390 397 387 402 366 403 367 376 346 376 343 365''',(318,120,488,418),1,.52)
def path(t):
    r=family
    x,y=r.pose(12)
    u=t-15.3
    f=base.sat(u/3.8)
    phase=4.49*u
    child=ramp(410,425,x)
    foot=ramp(321+child*6,392,y)
    pace=phase+child*.22
    # 足が接地する半周期に合わせ、遠近方向の歩幅と裾・体重移動を連動。
    side=np.where(x<410,1,ramp(445,448,x))
    leg=np.sin(pace)*(side*2-1)
    r.z+=leg*23*foot
    r.y-=foot*(13*np.maximum(0,leg)**2+2.8*leg)
    r.x+=foot*(side*2-1)*np.where(x<410,5.2,2.5)
    r.x+=(1-foot)*np.sin(pace)*3.3
    r.y+=(1-foot)*np.cos(2*pace)*2.7
    r.rotate((372,195,0),(.05*cos(phase),.15*sin(phase),.038*sin(phase)),ramp(207,163,y)*(1-child))
    r.rotate((452,255,0),(.03,.13*cos(phase),.068*sin(phase)),ramp(270,238,y)*child)
    r.x+=ramp(267,344,y)*(1-foot)*4*np.sin(phase-.64)
    r.y-=np.exp(-((x-416)/23)**2-((y-274)/22)**2)*(11+9*sin(phase))
    k=1/(1+.070*max(u,0))
    r.x=412+(r.x-412)*k+10*f
    r.y=209+(r.y-209)*k
    bg=path_bg.copy()
    sh=np.zeros(by.shape,'uint8')
    for c in (374,451):
        px=int(412+(c-412)*k+10*f)
        py=int(209+(403-209)*k)
        cv.ellipse(sh,(px,py),(int(20*k),5),0,0,360,120,-1)
        cv.fillPoly(sh,[np.int32([[px-6,py],[px+8,py],[px+123,py+36],[px+94,py+49]])],82)
    bg=cv.multiply(bg,cv.cvtColor(255-cv.GaussianBlur(sh,(0,0),3),cv.COLOR_GRAY2BGR),scale=1/255)
    # 逆光で重なっていた母親の反対側の足を奥に置く。
    a=far_foot
    xx,yy=a.pose(4)
    a.x=731-xx+3*sin(phase)
    a.y-=ramp(350,393,yy)*(14*max(0,-sin(phase))**2-2*sin(phase))
    a.x=412+(a.x-412)*k+10*f
    a.y=209+(a.y-209)*k
    return r.draw(a.draw(bg))

far_foot=Rig(tex['path'],'365 364 380 365 379 388 388 397 387 402 366 403 368 376',(349,352,400,414),1,.6)
hands_bg=plate('hands')
pair=Rig(tex['hands'],'''-8 -5 357 -4 355 62 367 91 350 109 376 191 393 222 431 256 444 280 471 259 513 214 552 184 592 104 551 72 607 -4 839 -3 840 475 576 476 614 307 650 215 638 187 644 154 609 223 539 285 476 323 467 341 462 355 424 377 412 390 387 372 375 372 351 330 337 310 332 242 288 144 272 149 250 130 255 115 237 84 236 57 219 62 244 130 268 239 298 465 -9 464''',(-12,-8,838,469),3,.85)
def hands(t):
    r=pair
    x,y=r.pose(24)
    p=(t-15.3)*4.49
    grip=ramp(255,344,x)*ramp(615,475,x)*ramp(91,283,y)
    r.rotate((408,326,12),(.16*sin(p),.21*cos(p),.09*sin(p)),grip)
    r.x+=grip*16*sin(p+.33)
    r.y+=grip*(16*cos(p+.78)-9)+ramp(0,38,y)*ramp(458,410,y)*5*sin(2*p)
    return r.draw(hands_bg)

child_bg=plate('girl')
kid=Rig(tex['girl'],'''-9 0 17 0 10 42 57 23 134 -10 326 -10 365 19 394 76 385 78 394 114 401 138 420 153 430 174 425 182 434 200 430 234 433 255 435 284 427 298 402 308 357 321 343 332 326 366 312 396 311 422 326 435 338 460 75 475 88 426 114 403 131 386 86 394 48 387 21 353 -7 350''',(-6,-5,455,477),3,1.6)
def girl(t):
    r=kid
    x,y=r.pose(85)
    lift=seq(t,(21.9,-.60),(23.47,.65),(24.05,.54),(25.40,1.04))
    r.z=28+43*np.exp(-((x-326)/107)**2-((y-171)/156)**2)
    r.rotate((215,302,26),(.07*lift,.055*sin(2.1*t),-.105*lift),ramp(419,292,y))
    r.x+=ramp(458,328,y)*4*sin(t*2.6)
    r.y-=ramp(460,324,y)*3*cos(t*2.44)
    # 帽子のように髪全体が動かないように毛先は首より少し遅らせる
    r.x+=3.8*sin(4.4*t)*ramp(242,73,x)*ramp(102,298,y)
    return r.draw(child_bg)

bridge_bg=plate('bridge')
point=Rig(tex['bridge'],'''365 118 368 88 373 81 385 75 376 70 377 63 380 61 381 55 388 50 396 52 399 57 397 70 393 74 405 80 412 116 409 120 414 132 422 129 428 118 435 115 427 111 430 98 439 92 447 97 450 110 455 105 464 94 469 85 472 91 467 95 459 108 454 116 464 168 452 171 453 199 456 207 449 209 444 177 442 174 439 201 440 209 434 208 433 173 428 172 428 132 417 137 410 139 405 124 414 194 397 195 400 206 394 209 389 196 385 194 384 209 378 209 379 195 367 194 370 124''',(348,44,482,218),1,.41)
def bridge(t):
    r=point
    x,y=r.pose(7)
    delta=seq(t,(30.3,1.49),(31.7,1.39),(32.79,.02),(33.45,-.10),(34.4,.06),(35.17,-.075),(36.85,.23),(38.44,.98))
    arm=ramp(447,457,x)*ramp(128,110,y)
    r.rotate((462,99,2),(.075*delta,0,.16*delta),arm*ramp(457,464,x))
    r.rotate((452,112,2),(.12*delta,0,delta),arm)
    r.rotate((438,114,3),(0,.08,.091*cos(t*1.85)),ramp(118,110,y)*ramp(417,427,x)*ramp(451,445,x))
    r.rotate((388,77,3),(.04,.12*sin(1.16*t),.13*sin(1.55*t)),ramp(89,73,y)*ramp(413,401,x))
    r.x+=ramp(192,118,y)*2.4*sin(1.87*t)
    r.y+=ramp(187,120,y)*1.4*sin(2.14*t)
    a=r.draw(bridge_bg)
    # 橋の反射に同じ姿勢を上下反転して写し、小さなさざ波を重ねる。
    reflection=455-by+1.9*np.sin(.72*by+t*4.5)
    op=cv.remap(a,bx+2.4*np.sin(.55*by+4*t)+1.7*np.sin(.29*by-1.5*t),reflection,cv.INTER_LINEAR)
    alpha=(ramp(250,268,by)*ramp(413,386,by)*ramp(325,362,bx)*ramp(493,451,bx)*ramp(113,52,cv.cvtColor(op,cv.COLOR_BGR2GRAY)))
    alpha*=.54+.14*np.sin(.64*by+4*t)
    return merge(a,op,np.uint8(alpha*255))

# 前版のカメラ、文字、光、昆虫のレンダーを利用。カットごとに再投影したフレームを渡す。
base.edl[:]=[
(0,'red',0,1.084,1.013,.41,.43),
(2.27,'play',.42,1.028,1.115,.32,.46),
(4.75,'pick',.24,1.395,1.51,.726,.59),
(9.41,'play',.38,1.28,1.145,.345,.36),
(10.87,'face',.77,1.017,1.073,.68,.36),
(15.37,'path',1.04,1.07,1.18,.44,.60),
(18.83,'hands',.41,1.045,1.12,.48,.68),
(22.29,'girl',.44,1.11,1.16,.33,.29),
(25.75,'red',.93,1.10,1.25,.36,.41),
(31.15,'bridge',1.26,1.32,1.078,.54,.18),
(38.08,'rice',.82,1.14,1.02,.13,.6),
(41.54,'shoes',.83,1.01,1.115,.4,.68),
(46.04,'play',1.04,1.08,1.26,.27,.37),
(49.5,'pick',.51,1.58,1.38,.70,.655),
(52.96,'face',.88,1.22,1.08,.86,.27),
(57.29,'play',.85,1.12,1.01,.39,.52),
(62.12,'home',1.88,1.06,1.005,.5,.53)]
motions=dict(play=play,pick=fingers,face=face,path=path,hands=hands,girl=girl,bridge=bridge)
def shot(i,t):
    key=base.edl[i][1]
    if key in motions:
        tex[key]=motions[key](t)
    a=base.shot(i,t)
    if key=='girl':
        u=t-22.25
        a=cv.flip(a,1)
        base.tombo(a,350+99*u-41*sin(u*2.88),442-53*u+18*sin(5.36*u),1.96,t,-.18+.13*sin(6*t))
        a=cv.flip(a,1)
    return a
base.frame.__globals__['shot']=shot
def frame(t):return base.frame(t)
def test():
    for a,times in enumerate([[2.45,3.85,4.61,5.11,5.44,5.66,7.3,7.86,8.65,9.9,11.35,14.67],[15.61,16.8,18.25,19.57,21.34,22.85,23.77,24.79,25.4,31.9,32.78,34.9],[46.66,47.6,49.2,50.2,51.3,52,53.65,54.43,55.6,56.87,58.46,60.99]]):
        small=[cv.resize(frame(t),(416,234),interpolation=cv.INTER_AREA) for t in times]
        cv.imwrite(str(work/f'test{a}.jpg'),np.vstack([np.hstack(small[i:i+3]) for i in range(0,12,3)]))
def main():
    assert v1.is_file() and not out.exists()
    cmd=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(base.FPS),'-i','-','-i',str(v1),'-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-c:a','copy','-movflags','+faststart',str(out)]
    p=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for n in range(base.N):
            p.stdin.write(frame(n/base.FPS).tobytes())
            if n%120==0:print(n,base.N,flush=True)
    finally:
        p.stdin.close()
        assert p.wait()==0
if __name__=='__main__':
    if 'render' in sys.argv:main()
    else:test()
