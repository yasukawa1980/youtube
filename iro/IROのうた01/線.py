"""一行目の線。K2の耳の輪郭をなぞった点が唯一の元データ。全場面でこの線を使う。
使い方: /usr/bin/python3 線.py   （確認用の合成を作る）"""
import os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
D=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/確認用の絵/')
# K2（1664x936）上の座標。耳の付け根→下→右上のはね
耳=np.array([(962,58),(932,100),(905,170),(884,255),(875,340),(879,430),(897,515),(938,582),(998,620),(1060,619),(1120,590),(1165,546),(1195,492),(1228,456),(1266,441),(1302,444)],float)
def なめらか(p,n=40):
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.arange(n)/n:o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
線=なめらか(耳)
def ノートへ(p,先,倍,x軸,y軸):
    d=p-耳[-1];return np.array(先)+倍*(d[:,:1]*np.array(x軸)+d[:,1:]*np.array(y軸))
def 鉛筆(im,p,太さ,割合=1.,seed=7):
    """割合まで描いた鉛筆の線を重ねる"""
    r=np.random.RandomState(seed);W,H=im.size;S=3
    n=max(2,int(len(p)*割合));m=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(m);q=p[:n]*S
    seg=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];k=np.arange(0,seg[-1],1.5)
    X=np.interp(k,seg,q[:,0]);Y=np.interp(k,seg,q[:,1]);wob=np.convolve(r.randn(len(k)+400),np.ones(401)/20,'valid')
    for x,y,w,t in zip(X,Y,wob,k/seg[-1]):
        a=太さ*S/2*(.92+.13*w)*(1-.35*max(0,(t-.85)/.15)*割合);d.ellipse((x-a,y-a,x+a,y+a),fill=255)
    m=m.resize((W,H),Image.LANCZOS)
    g=np.asarray(Image.fromarray((r.rand(H,W)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7)),float)
    g=np.clip((g-g.mean())/g.std()*.09+.86,.5,1)
    a=(np.asarray(m,float)/255*g*.9)[...,None];b=np.asarray(im.convert('RGB'),float)
    return Image.fromarray((b*(1-a)+np.array([62,58,60])*a).astype('uint8'))
if __name__=='__main__':
    K1,K2,K3=[Image.open(D+f).convert('RGB') for f in('K1_E06_手首とあご.png','K2_E12_犬の耳.png','K3_E13_白い紙.png')]
    a=鉛筆(K1,ノートへ(線,(893,470),.50,(.99,-.12),(.20,.94)),5.5)
    c=鉛筆(K3,線,9)
    o=鉛筆(K2,線,7)
    for n,i in(('合成1_線がそれる.png',a),('合成2_耳をなぞった線.png',o),('合成3_紙の線.png',c)):i.save(D+n)
    f=ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc',34)
    s=Image.new('RGB',(1664,936+0),(255,255,255));w,h=822,462
    for (i,t),(x,y) in zip(((a,'1 線がそれる（28秒〜）'),(K2,'2 犬の耳（78秒〜）'),(c,'3 線が耳だと気づく（84秒〜）'),(o,'確認用：耳と線を重ねた図')),((0,0),(842,0),(0,474),(842,474))):
        s.paste(i.resize((w,h),Image.LANCZOS),(x,y));d=ImageDraw.Draw(s);b=d.textbbox((x+14,y+h-54),t,font=f);d.rectangle((b[0]-8,b[1]-6,b[2]+8,b[3]+6),fill=(40,38,36));d.text((x+14,y+h-54),t,font=f,fill='white')
    s.save(D+'見比べ_線と耳.jpg',quality=90)
