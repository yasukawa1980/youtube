"""赤とんぼ 映画版 v02。/usr/bin/python3 -B bgm/DOYO04_赤とんぼ_映画版/映画版_v02.py"""
from pathlib import Path
import sys
import numpy as np
import cv2 as cv
from math import cos,exp,pi
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
from bgmkit.patch24 import patch,preview,audio
import 映像 as v
HITS=(131.07,132.79,134.87)

def ramp(z):
    f=np.clip(z,0,1)
    return f*f*(3-2*f)

def ease(t,l,r):
    z=min(1,max(0,(t-l)/(r-l)))
    return z*z*(3-2*z)

def gesture(t):
    # 離れて待つ → 接触 → 押し込み → 離弦。最初の一音を一番大きくする。
    keys=[(129.51,27),(130.04,24),(130.42,19),(130.63,20)]
    for h,dist,depth in zip(HITS,(29,21,24),(7,4.8,5.8)):
        keys.extend([(h-.20,0),(h-.05,-depth),(h+.14,dist),(h+.37,dist*.76),
                     (h+.86,dist*.63)])
    keys.extend([(136.12,9),(136.62,0),(137.55,0)])
    lift=keys[-1][1]
    for (a,u),(b,w) in zip(keys,keys[1:]):
        if t<=b:
            lift=u+(w-u)*ease(t,a,b)
            break
    string=max(-lift,0)
    for h,amp in zip(HITS,(6.2,4.3,5.1)):
        dt=t-h
        if 0<=dt<.85:
            string=amp*exp(-5.7*dt)*cos(2*pi*8.4*dt)
    return lift,string

class Rig:
    def __init__(self):
        self.src=v.load('s20_yubi')
        # 人差し指の輪郭と関節。手の奥にある弦は同じ画角の隣接部分をつなぐ。
        path=np.int32([[802,526],[804,519],[812,510],[824,498],[844,481],
          [855,467],[864,459],[881,446],[897,426],[918,405],[940,383],
          [945,374],[956,363],[973,347],[987,331],[1007,310],[1032,291],
          [1065,262],[1100,260],[1095,369],[1084,380],[1074,392],[1061,404],
          [1041,418],[1022,430],[1000,441],[982,458],[963,474],[947,486],
          [929,496],[913,515],[899,527],[882,537],[872,542],[862,545],
          [836,546],[817,545],[810,542],[805,537]])
        self.roi=np.s_[245:600,690:1120]
        y,x=self.y,self.x=np.mgrid[245:600,690:1120].astype('f')
        matte=np.zeros(x.shape,'u1')
        cv.fillPoly(matte,[path-[690,245]],255,lineType=cv.LINE_AA)
        self.mask=cv.GaussianBlur(matte,(5,5),.87).astype('f')/255
        self.flex=ramp((1043-x+.52*(y-380))/286)
        self.flex*=ramp((1052-x)/52)
        src=self.src[self.roi]
        def side(u):
            return cv.remap(self.src,u,y+(u-x)*.008,cv.INTER_CUBIC).astype('f')
        left=side(734+.32*(x-786))
        right=side(1024+.14*(x-923))
        mix=ramp((x-787)/245)[...,None]
        sky=left*(1-mix)+right*mix
        # 指下の反射を弦の表面へ滑らかに戻す。
        glow=np.exp(-((x-810)/43)**2-((y-551)/32)**2)
        sky+=glow[...,None]*np.float32([23,39,56])
        strand=side(x+144)
        stripe=ramp((y-531)/9)
        strand+=glow[...,None]*np.float32([39,47,55])
        sky=np.clip(sky+(strand-sky)*stripe[...,None],0,255)
        coverage=cv.GaussianBlur(cv.dilate(matte,np.ones((25,25),'u1')),(0,0),4.).astype('f')
        coverage*=ramp((1047-x)/33)*ramp((y-295)/54)/255
        coverage=np.maximum(coverage,ramp((x-764)/37)*ramp((1042-x)/44)*ramp((y-401)/36)*ramp((576-y)/26))
        self.back=self.src.copy()
        self.back[self.roi]=np.rint(src+(sky.astype('f')-src)*coverage[...,None])
        y0,x0=np.mgrid[516:588,0:1664].astype('f')
        self.xx,self.yy=x0,y0
        self.mode=np.clip(np.minimum((x0-48)/784,(1710-x0)/878),0,1)*ramp((28-abs(y0-541-x0*.009))/14)

    def pose(self,t):
        h,bend=gesture(t)
        image=self.back.copy()
        # 弦の両端を固定。接触中の荷重と解放後の減衰を共通の時間軸で表す。
        image[516:588]=cv.remap(self.back,self.xx,self.yy-bend*self.mode,cv.INTER_CUBIC)
        x,y=self.x,self.y
        # 関節を中心にした回転を逆写像し、爪と指腹を同じ軌道で動かす。
        angle=h/208*self.flex
        cs,sn=np.cos(angle),np.sin(angle)
        u=1040+(x-1040)*cs+(y-407)*sn
        w=407-(x-1040)*sn+(y-407)*cs
        finger=cv.remap(self.src,u,w,cv.INTER_CUBIC)
        alpha=cv.remap(self.mask,u-690,w-245,cv.INTER_LINEAR)
        dest=image[self.roi]
        dest[:]=np.rint(dest+(finger.astype('f')-dest)*alpha[...,None])
        return image

def install():
    rig=Rig()
    old=v.scene
    def scene(e,t):
        if e[1]!='s20_yubi': return old(e,t)
        a,_=v.cam(rig.pose(t),e,t,v.sway('s20_yubi'))
        v.base.pollen(a,t,19,e[7])
        return a
    v.scene=scene
    return rig

def soften(x,t):
    # 尺八の残響が再び膨らむ部分を緩く抑え、次の箏の頭より前に等倍へ戻す。
    curve=ramp((t-61.27)/.19)*ramp((61.80-t)/.11)
    return x*10**(-6*curve/20)

def main():
    install()
    wav=R/'work/master_v02.wav'
    audio(R/'work/master.wav',wav,[(61.27,61.80,soften)])
    out=R/'完成/赤とんぼ_映画版_v02.mp4'
    patch(R/'完成/赤とんぼ_映画版_v01.mp4',out,wav,3083,3333,v.N,lambda k:v.frame(k/24),16,'256k')
    preview(out,R/'完成/赤とんぼ_映画版_v02_スマホ試写.mp4')

if __name__=='__main__': main()
