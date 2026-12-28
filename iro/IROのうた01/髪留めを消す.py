"""右側・真上から見えている場面の髪留めを、近くの髪で埋める。元の絵は残し、_直し.png に書く。"""
import cv2,numpy as np,os
D=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/絵/')
# 名前, 中心, 半径, 借りる髪までのずれ
L=[('E02_撫でる手とノート',(844,839),(34,28),(-72,8)),('E03_部屋の全景',(557,201),(25,19),(-42,14)),('E04_ノートを直す',(572,33),(36,36),(-66,38)),('E08_目を閉じた犬',(547,32),(38,38),(-62,50))]
def 読む(p):return cv2.imdecode(np.fromfile(p,np.uint8),1)
if __name__=='__main__':
    for n,(x,y),(a,b),(dx,dy) in L:
        im=読む(D+n+'.png');P=80;g=cv2.copyMakeBorder(im,P,P,P,P,cv2.BORDER_REFLECT)
        w=np.zeros(g.shape[:2],np.uint8);cv2.ellipse(w,(x+P,y+P),(a,b),0,0,360,255,-1)
        src=np.roll(g,(-dy,-dx),(0,1));ys,xs=np.where(w);c=((xs.min()+xs.max()+1)//2,(ys.min()+ys.max()+1)//2)
        s=cv2.GaussianBlur(w,(0,0),3).astype(float)/255*1.0
        k=np.clip(cv2.GaussianBlur(cv2.dilate(w,np.ones((7,7))),(0,0),4)/255.,0,1)[...,None]
        o=(g*(1-k)+src*k).astype(np.uint8)[P:-P,P:-P]
        cv2.imencode('.png',o)[1].tofile(D+n+'_直し.png')
